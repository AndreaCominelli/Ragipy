from fastapi import HTTPException, Request
from src.services.VectorDBService import VectorDBService
from src.services.ModelService import ModelService
from src.services.ServerService import ServerService
from pathlib import Path

async def initVectorDB(request: Request) -> VectorDBService:
    state = request.app.state

    if getattr(state, "db", None) is not None:
        return state.db

    async with state.init_lock:
        # ricontrollo: un'altra richiesta potrebbe aver finito mentre aspettavo il lock
        if getattr(state, "db", None) is None:
            try:
                state.db = VectorDBService.instance(Path("data/json/").absolute())
            except Exception as e:
                raise HTTPException(status_code=503, detail=e.__str__())

    return state.db

async def initClaude(request: Request) -> ModelService:
    state = request.app.state

    if getattr(state, "claude", None) is not None:
        return state.claude

    async with state.init_lock:
        # ricontrollo: un'altra richiesta potrebbe aver finito mentre aspettavo il lock
        if getattr(state, "claude", None) is None:
            try:
                state.claude = ModelService()
            except Exception as e:
                raise HTTPException(status_code=503, detail=e.__str__())

    return state.claude

async def initServerService(request: Request) -> ServerService:
    state = request.app.state
    
    if getattr(state, "server", None) is not None:
        return state.server
    
    async with state.init_lock:
        # ricontrollo: un'altra richiesta potrebbe aver finito mentre aspettavo il lock
        if getattr(state, "server", None) is None:
            try:
                state.server = ServerService.instance()
            except Exception as e:
                raise HTTPException(status_code=503, detail=e.__str__())
    
    return state.server
    