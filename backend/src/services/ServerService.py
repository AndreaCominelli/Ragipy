from collections.abc import AsyncIterable

from pathlib import Path
from fastapi import UploadFile
from constants import NAMESPACE_FILE_NAME, UUID_STR_SIZE, IMAGES_DIR, IMG_REGEX

import uuid
import shutil
import json

from src.utils.pdfs import convertFileInDir
from src.services.VectorDBService import VectorDBService
from src.services.ModelService import ModelService

from fastapi import HTTPException
from fastapi.sse import ServerSentEvent

from typing import Final

from schemas.types import ModelSource

UPLOAD_DIR: Final = "data/papers"

class ServerService:
    serverService: ServerService = None
    uploadDir: Path = None

    def __init__(self):
        self.uploadDir = Path(UPLOAD_DIR)
        self.uploadDir.mkdir(parents=True, exist_ok=True)

    @staticmethod
    def instance():
        if not ServerService.serverService:
            ServerService.serverService = ServerService()
        return ServerService.serverService

    async def upload(self, file: UploadFile, db: VectorDBService) -> Path:
        # non fidarti del nome del client: tieni solo il nome base
        if file is not None and db is not None:
            safeName = Path(file.filename).name
            filePrefix = uuid.uuid5(uuid.UUID("{" + NAMESPACE_FILE_NAME + "}"), safeName)
            
            destination = self.uploadDir / f"{filePrefix}_{safeName}"
            
            # controlla che il file non sia già stato caricato confrontando il filePrefix UUID
            exists = Path.exists(destination)
            if not exists:
                with destination.open("wb") as out:
                    shutil.copyfileobj(file.file, out)
            
                convertFileInDir(destination, "data/json")
                db.syncDb()

            return destination
        else:
            raise HTTPException(status_code=400, detail="file or db are not set")

    # no pagination for now
    def listFiles(self) -> list[str]:
        contents = Path.iterdir(self.uploadDir)
        res: list[str] = []

        for content in contents:
            if content.is_file() and content.suffix == '.pdf':
                fileName = content.name[UUID_STR_SIZE + 1:] # +1 for the last underscore
                res.append(fileName)

        return res

    async def query(self, query: str, db: VectorDBService, model: ModelService) -> AsyncIterable[ServerSentEvent]:
        if query is not None and db is not None and model is not None:
            docs = db.search(query)
            mostRelevantScores = [result.relevance_score for result in docs.results]
            mostRelevantScores.sort(reverse=True)
        
            highestScore = mostRelevantScores[0]

            # fare esperimenti sulla threshold
        
            if highestScore >= 0.7:
                topDocuments = '\n'.join([
                    json.loads(doc.document)["text"]
                    for doc in docs.results
                ])

                images: list[Path] = [
                    Path(IMAGES_DIR).absolute() / name
                    for doc in docs.results
                    for name in IMG_REGEX.findall(json.loads(doc.document)["text"])
                ]
                
                sources: list[ModelSource] = [
                    ModelSource(
                        json.loads(doc.document)["source"],
                        json.loads(doc.document)["page"]
                    )
                    for doc in docs.results
                ]
                
                prompt = f"""\
                    You have been tasked with helping us to answer the following query:
                    <query>
                    {query}
                    </query>
                    You have access to the following documents which are meant to provide context as you answer the query:
                    <documents>
                    {topDocuments}
                    </documents>
                    Please remain faithful to the underlying context, never deviate from it. If you do not know the answer, please just tell us.
                    Answer the question now, and avoid providing preamble such as 'Here is the answer', etc. \
                    You must not mentioned the document in the output. Just use it to build a good response. \
                    """
        
                async for event in model.query(prompt, sources, images):
                    yield event
            else:
                async for event in model.query(query, [], []):
                    yield event
        else:
            raise HTTPException(status_code=400, detail="Query, db or model not initialized")