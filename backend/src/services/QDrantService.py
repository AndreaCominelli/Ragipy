from fastapi import HTTPException

from schemas.types import Chunk

from qdrant_client import QdrantClient, models
from qdrant_client.conversions.common_types import QueryResponse
from qdrant_client.http.exceptions import ResponseHandlingException
from qdrant_client.conversions.common_types import Points

from config import config

class QDrantService:
    qdrant = None

    def __init__(self, host: str | None, port: int | None):
        # just setup the qdrant client. It seems it does not yet connect
        self.qdrant = QdrantClient(
            host=host or 'localhost',
            port=port if port is not None else 6333,
            timeout=5
        )

    def createCollection(self, collectionName: str) -> bool:
        if collectionName is None:
            raise HTTPException(status_code=404, detail="Collection name not specified")
        try:
            collExists: bool = self.qdrant.collection_exists(collectionName)
            if not collExists:
                return self.qdrant.create_collection(
                    collectionName,
                    vectors_config={
                        "dense": models.VectorParams(size=1024, distance=models.Distance.COSINE)
                    },
                    sparse_vectors_config={
                        "bm25": models.SparseVectorParams(modifier=models.Modifier.IDF)
                    },
                )
            return True # collection già esiste, ritorna true e non fare niente
        except ResponseHandlingException as e:
            raise HTTPException(status_code=503, detail=e.source.__str__())


    def queryPoints(self, collectionName: str, queryEmbedded: list[float], **kwargs) -> QueryResponse:
        if collectionName is None:
            raise HTTPException(status_code=404, detail="Collection name not specified")
        try:
            return self.qdrant.query_points(
                collectionName,
                queryEmbedded,
                **kwargs
            )
        except ResponseHandlingException as e:
            raise HTTPException(status_code=503, detail=e.source.__str__())

    def retrieveIds(self, collectionName: str) -> set[str]:
        if collectionName is None:
            raise HTTPException(status_code=404, detail="Collection name not specified")
        try:
            ids: set[str] = set()
            offset = None

            while True:
                points, offset = self.qdrant.scroll(
                    collection_name=collectionName,
                    limit=1000,
                    offset=offset,
                    with_payload=True,
                    with_vectors=False,
                )
                ids.update(
                    Chunk(**p.payload).docId
                    for p in points
                )

                if offset is None:  # ultima pagina
                    return ids
        except ResponseHandlingException as e:
            raise HTTPException(status_code=503, detail=e.source.__str__())

    def getCollSize(self, collectionName: str) -> int | None:
        if collectionName is None:
            raise HTTPException(status_code=404, detail="Collection name not specified")
        try:
            return self.qdrant.get_collection(config.collection_name).points_count
        except ResponseHandlingException as e:
            raise HTTPException(status_code=503, detail=e.source.__str__())

    def upsert(self, collectionName: str, points: Points):
        if collectionName is None or points is None:
            raise HTTPException(status_code=400, detail="Cannot upsert points")
        try:
            self.qdrant.upsert(
                collectionName,
                points
            )
        except ResponseHandlingException as e:
            raise HTTPException(status_code=503, detail=e.source.__str__())

    def close(self):
        try:
            self.qdrant.close()
        except ResponseHandlingException as e:
            raise HTTPException(status_code=503, detail=e.source.__str__())
            