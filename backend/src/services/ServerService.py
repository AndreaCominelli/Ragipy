from pathlib import Path
from fastapi import UploadFile
from constants import NAMESPACE_FILE_NAME
import uuid
import shutil
from src.utils.pdfs import convertFileInDir
from src.services.VectorDBService import VectorDBService
from fastapi import HTTPException
from typing import Final

UPLOAD_DIR: Final = "data/papers"
UUID_STR_SIZE: Final = 36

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
    async def listFiles(self) -> list[str]:
        contents = Path.iterdir(self.uploadDir)
        res: list[str] = []

        for content in contents:
            if content.is_file() and content.suffix == '.pdf':
                fileName = content.name[UUID_STR_SIZE + 1:] # +1 for the last underscore
                res.append(fileName)

        return res