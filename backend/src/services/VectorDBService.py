import voyageai
from schemas.types import Chunk, ChunkScore
from src.utils import common
from .QDrantService import QDrantService
from pathlib import Path
import json

from voyageai.object.embeddings import EmbeddingsObject
from voyageai.object.reranking import RerankingObject

from qdrant_client.conversions.common_types import Points, SparseVector
from config import config
from fastapi import HTTPException
from fastembed import SparseTextEmbedding

from constants import EMBED_OUTPUT_DIM, UUID_STR_SIZE, IMAGES_DIR, IMG_REGEX
from PIL import Image
from PIL.ImageFile import ImageFile

JSON_DESTINATION: str = "data/json"

def dense_input(text) -> list[ImageFile | str]:
    imageDir = Path(IMAGES_DIR).absolute()
    parts = IMG_REGEX.split(text)  # [testo, id, testo, id, testo]
    return [
        Image.open(imageDir / p) if i % 2 else p
        for i, p in enumerate(parts)
        if i % 2 or p.strip()
    ]

class VectorDBService:
    vectorDb = None
    voyage = None
    qdrant = None
    bm25 = None
    embeddedQueryCache: dict[str, list[float]] = None
    inputDataDirPath: Path = None

    def __init__(self, inputDataDirPath: Path):
        self.voyage = voyageai.Client(
            api_key=config.voyage_api_key.get_secret_value()
        )
        self.qdrant = QDrantService(
            host=config.qdrant_host,
            port=int(config.qdrant_port)
        )
        self.bm25 = SparseTextEmbedding("Qdrant/bm25")
        self.embeddedQueryCache = dict()
        self.inputDataDirPath = inputDataDirPath
        if not Path.exists(self.inputDataDirPath):
            self.inputDataDirPath.mkdir(parents=True, exist_ok=True)

    @staticmethod
    def instance(
        inputDataDirPath: Path
    ) -> VectorDBService:
        try:
            if not VectorDBService.vectorDb:
                VectorDBService.vectorDb = VectorDBService(inputDataDirPath)
            VectorDBService.vectorDb.qdrant.createCollection(config.collection_name)
            VectorDBService.syncDb(VectorDBService.vectorDb)
            return VectorDBService.vectorDb
        except (OSError, UnicodeDecodeError) as e:
            raise HTTPException(status_code=400, detail=f"{e}")

    def syncDb(self: VectorDBService):
        if not self.qdrant:
            raise HTTPException(status_code=400, detail="QDrant client not initialized")

        # check already inserted documents
        inserted: set[str] = self.qdrant.retrieveIds(config.collection_name)

        # find what files must be inserted
        allFileNames: set[str] = common.listFileNames(self.inputDataDirPath)

        toAdd = list(allFileNames - inserted)

        if toAdd is not None and toAdd.__len__() > 0:
            # load the json to add
            paths: list[Path] = [ 
                Path(f"{JSON_DESTINATION}/{fileName}.json").absolute()
                for fileName in toAdd
            ]
            
            chunks: list[Chunk] = [
                Chunk(**chunk)
                for p in paths
                for chunk in json.loads(p.read_text(encoding="utf-8"))
            ]

            # il testo dei chunk che devono essere caricati e che mancano
            # vengono usati per generare gli embeddings e i vettori sparsi (bm25)
            chunksImageText: list[list[ImageFile | str]] = [
                dense_input(chunk.context + '\n\n' + chunk.text)
                for chunk in chunks
            ]

            chunksText: list[str] = [
                chunk.context + '\n\n' + chunk.text
                for chunk in chunks
            ]

            sparse = list(self.bm25.embed(chunksText))    
            
            embeddings: EmbeddingsObject = self.voyage.multimodal_embed(
                inputs=chunksImageText,
                model=config.voyage_multimodal_model or "voyage-multimodal-3.5",
                input_type="document",
                output_dimension=EMBED_OUTPUT_DIM,
                output_dtype="float"
            )

            points: Points = common.convertToPoints(embeddings, chunks, sparse)
            if len(points) != 0:
                self.qdrant.upsert(
                    config.collection_name,
                    points
                )

    def search(self: VectorDBService, query: str, k = 10) -> RerankingObject:
        if not self.qdrant:
            raise HTTPException(status_code=400, detail="QDrant client not initialized")

        queryEmbedded: list[float] = []
        if self.embeddedQueryCache.get(query):
            queryEmbedded = self.embeddedQueryCache.get(query)
        else:
            embeddings: EmbeddingsObject = self.voyage.embed(
                texts=[query],
                model=config.voyage_model or "voyage-3.5",
                input_type="document",
                output_dimension=EMBED_OUTPUT_DIM,
                output_dtype="float"
            )
            queryEmbedded = [
                e
                for embed in embeddings.embeddings
                for e in embed
            ]
            self.embeddedQueryCache[query] = queryEmbedded

        response = self.qdrant.queryPoints(
            config.collection_name,
            queryEmbedded,
            using="dense",
            limit=k
        )
        chunkScoresEmbedded: list[ChunkScore] = sorted(
            (
                {"payload": Chunk(**point.payload), "score": point.score}
                for point in response.points
            ),
            key=lambda x: x["score"],
            reverse=True,
        )

        bestDocuments: list[Chunk] = []

        # a partire dalla risposta di Qdrant, prendimi i testi dei punti più simili alla query
        sq = next(self.bm25.query_embed(query))
        lexical = self.qdrant.queryPoints(
            config.collection_name,
            SparseVector(indices=sq.indices.tolist(), values=sq.values.tolist()),
            using="bm25",
            limit=k,
        )
        chunkScoresBM25 = [
            {"payload": Chunk(**p.payload), "score": p.score}
            for p in lexical.points
        ]

        chunkScores = self._rrf([chunkScoresEmbedded, chunkScoresBM25])
    
        for chunkScore in chunkScores:
            document: Chunk = chunkScore.payload
            bestDocuments.append(document)

        return self._rerank(bestDocuments, query)

    def _rerank(self, chunks: list[Chunk], query: str, k=3):
        response: RerankingObject = self.voyage.rerank(
            query,
            documents=[
                json.dumps({
                    "text": chunk.text,
                    "source": chunk.docId[UUID_STR_SIZE + 1:],
                    "page": chunk.page,
                })
                for chunk in chunks
            ],
            model=config.rerank_model or "rerank-2.5",
            top_k=k,
        )

        return response

    def _rrf(
        self, chunkScores: list[list[ChunkScore]], k: int = 60
    ) -> list[ChunkScore]:
        scores: dict[str | int, ChunkScore] = {}

        for chunkScoreList in chunkScores:
            for index, chunkScore in enumerate(chunkScoreList):
                chunk: Chunk = chunkScore.get("payload")
                chunkId: str = f"{chunk.docId}-{chunk.id}"
                newScore: float = (scores.get(chunkId).score if scores.get(chunkId) else 0) + 1 / (k + index + 1)
                scores[chunkId] = ChunkScore(**{
                    "payload": chunk,
                    "score": newScore
                })

        return [
            ChunkScore(**{"payload": chunkScore.payload, "score": chunkScore.score})
            for chunkScore in sorted(list(scores.values()), key=lambda x: x.score, reverse=True)
        ]

    def close(self):
        self.qdrant.close()

