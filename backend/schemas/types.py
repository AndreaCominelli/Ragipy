from dataclasses import dataclass
from enum import Enum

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

class ModelStatus(Enum):
    SEARCHING_WEB = 1
    READING_DOCS = 2