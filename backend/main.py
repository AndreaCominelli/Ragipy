import asyncio
from fastapi import FastAPI, UploadFile, Depends, HTTPException, BackgroundTasks
from contextlib import asynccontextmanager
from schemas.output import ModelOutput
from schemas.input import ModelQuery
from src.initClients import initClaude, initVectorDB, initServerService
from src.services.VectorDBService import VectorDBService
from src.services.ModelService import ModelService
from src.services.ServerService import ServerService
from fastapi.middleware.cors import CORSMiddleware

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


@app.post("/query")
async def query(
    body: ModelQuery,
    db: VectorDBService = Depends(initVectorDB),
    claude: ModelService = Depends(initClaude)
) -> ModelOutput:
    q = body.query

    docs = db.search(q)
    resp = claude.query(q, docs=docs.results)
    output = ModelOutput(resp)

    return output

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
    fileNames: list[str] = await service.listFiles()

    return {"fileNames": fileNames}