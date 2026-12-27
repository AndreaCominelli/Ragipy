from dataclasses import dataclass

@dataclass
class Chunk:
    docId: str
    context: str
    text: str
    page: int
    id: str

@dataclass
class ChunkScore:
    payload: Chunk
    score: float

@dataclass
class ModelSource:
    file: str
    page: int