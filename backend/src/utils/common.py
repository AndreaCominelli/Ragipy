from pathlib import Path
from voyageai.object.embeddings import EmbeddingsObject
from qdrant_client.conversions.common_types import Points, PointStruct, SparseVector
from schemas.types import Chunk
from dataclasses import asdict

from fastembed.sparse.sparse_embedding_base import SparseEmbedding

def computeAbsolutePath(file_dir_name: str) -> Path:
    return Path(__file__).resolve().parent / file_dir_name

def convertToPoints(
        embeddings: EmbeddingsObject,
        inputData: list[Chunk],
        sparse: list[SparseEmbedding]
) -> Points:
    if embeddings is not None and embeddings.embeddings:
        return [
            PointStruct(
                id=index,
                vector={
                    "dense": embed,
                    "bm25": SparseVector(
                        indices=sp.indices.tolist(), values=sp.values.tolist()
                    ),
                },
                payload=asdict(chunk)
            )
            for index, (chunk, embed, sp)in enumerate(
                zip(inputData, embeddings.embeddings, sparse, strict=True)
            )
        ]
    return []

from pathlib import Path


def listFileNames(dirPath: str | Path, suffix: str | None = None) -> set[str]:
    return set(
        p.stem
        for p in Path(dirPath).iterdir()
        if p.is_file() and (suffix is None or p.suffix.lower() == suffix.lower())
    )