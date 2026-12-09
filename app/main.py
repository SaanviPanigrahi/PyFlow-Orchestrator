
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.workflows import router as workflow_router
from app.api.tasks import router as task_router
from app.api.dependencies import router as dependency_router
from app.api.execution import router as execution_router
from app.api.history import router as history_router
from app.api.monitoring import router as monitoring_router
from app.api.scheduling import router as scheduling_router
from app.api.backfill import router as backfill_router

from app.scheduler.scheduler import (
    start_scheduler,
    stop_scheduler,
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    start_scheduler()
    yield
    stop_scheduler()


app = FastAPI(
    title="PyFlow Orchestrator",
    description="A workflow orchestration platform with DAG scheduling, retries, and backfills.",
    version="1.0.0",
    lifespan=lifespan,
)


# CORS Configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def root():
    return {
        "message": "Welcome to PyFlow Orchestrator!"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy"
    }


app.include_router(workflow_router)
app.include_router(task_router)
app.include_router(dependency_router)
app.include_router(execution_router)
app.include_router(history_router)
app.include_router(monitoring_router)
app.include_router(scheduling_router)
app.include_router(backfill_router)
