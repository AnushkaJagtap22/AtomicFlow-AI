from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware
from contextlib import asynccontextmanager
import structlog
import logging

from app.config import get_settings
from app.api.v1 import tasks, skills, executions, ws, recommendations, health
from app.db.redis_client import init_redis, close_redis
from app.core.registry.skill_loader import auto_discover_skills

logging.basicConfig(level=logging.INFO)
logger = structlog.get_logger()
settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Starting AtomicFlow AI", environment=settings.ENVIRONMENT)
    try:
        await init_redis()
        logger.info("Redis connected")
    except Exception as e:
        logger.warning(f"Redis not available: {e} - running without cache")
    await auto_discover_skills()
    logger.info("Atomic skills loaded")
    yield
    try:
        await close_redis()
    except:
        pass
    logger.info("AtomicFlow AI stopped")


app = FastAPI(
    title="AtomicFlow AI",
    version="1.0.0",
    description="Self-Evolving Atomic Multi-Agent Service Router",
    lifespan=lifespan,
)

app.add_middleware(GZipMiddleware, minimum_size=1000)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health.router, prefix="/api/v1", tags=["Health"])
app.include_router(tasks.router, prefix="/api/v1/tasks", tags=["Tasks"])
app.include_router(skills.router, prefix="/api/v1/skills", tags=["Skills"])
app.include_router(executions.router, prefix="/api/v1/executions", tags=["Executions"])
app.include_router(recommendations.router, prefix="/api/v1/recommendations", tags=["Recommendations"])
app.include_router(ws.router, prefix="/ws", tags=["WebSocket"])


@app.get("/")
async def root():
    return {"service": "AtomicFlow AI", "version": "1.0.0", "status": "running", "docs": "/docs"}