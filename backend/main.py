import asyncio

from collections.abc import AsyncIterable

from fastapi import FastAPI, UploadFile, Depends, HTTPException, BackgroundTasks
from fastapi.sse import ServerSentEvent, EventSourceResponse

from contextlib import asynccontextmanager

from schemas.output import ModelResponse
from schemas.input import ModelQuery
from schemas.types import ModelSource

from src.initClients import initClaude, initVectorDB, initServerService
from src.services.VectorDBService import VectorDBService
from src.services.ModelService import ModelService
from src.services.ServerService import ServerService
from fastapi.middleware.cors import CORSMiddleware

import json

@asynccontextmanager
async def lifespan(app: FastAPI):
    # startup
    app.state.db = None
    app.state.claude = None
    app.state.server = None
    app.state.init_lock = asyncio.Lock()
    yield
    # shutdown: qui chiudi eventuali connessioni
    # app.state.db.close()

app = FastAPI(lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_methods=["*"],
    allow_headers=["*"]
)


@app.post("/query", response_class=EventSourceResponse)
async def query(
    body: ModelQuery,
    db: VectorDBService = Depends(initVectorDB),
    model: ModelService = Depends(initClaude),
    service: ServerService = Depends(initServerService)
) -> AsyncIterable[ServerSentEvent]:
    q = body.query

    async for event in service.query(q, db, model):
        yield event

@app.post("/upload")
async def upload(
    file: UploadFile,
    backgroundtasks: BackgroundTasks,
    db: VectorDBService = Depends(initVectorDB),
    service: ServerService = Depends(initServerService)
):
    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="You can upload only .pdf files")

    backgroundtasks.add_task(service.upload, file, db)
    
    return {"fileName": file.filename}

@app.get("/list")
async def list(
    service: ServerService = Depends(initServerService)
):
    fileNames: list[str] = service.listFiles()

    return {"fileNames": fileNames}