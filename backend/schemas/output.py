from dataclasses import dataclass
from schemas.types import ModelSource

@dataclass
class ModelResponse:
    message: str
    sources: list[ModelSource]