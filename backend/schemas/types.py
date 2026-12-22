from dataclasses import dataclass
import json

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