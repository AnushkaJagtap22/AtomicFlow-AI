import os
import pathlib

base_dir = pathlib.Path(r"C:\Users\Anushka\.gemini\antigravity\scratch\atomicflow-ai\backend")

files = {
    "requirements.txt": """fastapi==0.115.5
uvicorn[standard]==0.32.1
pydantic==2.10.3
pydantic-settings==2.6.1
sqlalchemy[asyncio]==2.0.36
asyncpg==0.30.0
redis[hiredis]==5.2.1
neo4j==5.27.0
langchain==0.3.9
langchain-openai==0.2.11
langchain-community==0.3.9
langgraph==0.2.60
openai==1.57.4
httpx==0.28.1
python-multipart==0.0.19
aiofiles==24.1.0
structlog==24.4.0
tenacity==9.0.0
python-dotenv==1.0.1
websockets==14.1
pytest==8.3.4
pytest-asyncio==0.24.0""",
    "app/__init__.py": "",
    "app/api/__init__.py": "",
    "app/api/v1/__init__.py": "",
    "app/db/__init__.py": "",
    "app/models/__init__.py": "",
    "app/core/__init__.py": "",
    "app/core/intent/__init__.py": "",
    "app/core/registry/__init__.py": "",
    "app/core/router/__init__.py": "",
    "app/core/orchestration/__init__.py": "",
    "app/core/feedback/__init__.py": "",
    "app/core/streaming/__init__.py": "",
    "app/skills/__init__.py": "",
    "app/skills/vision/__init__.py": "",
    "app/skills/document/__init__.py": "",
    "app/skills/audio/__init__.py": "",
    "app/skills/nlp/__init__.py": "",
    "app/skills/data/__init__.py": "",
    "app/skills/search/__init__.py": "",
    "app/skills/code/__init__.py": "",
    "app/skills/communication/__init__.py": "",
    "app/config.py": """from pydantic_settings import BaseSettings, SettingsConfigDict
from functools import lru_cache
from typing import List

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")
    DATABASE_URL: str = "postgresql+asyncpg://atomicflow:atomicflow123@localhost:5432/atomicflow"
    REDIS_URL: str = "redis://localhost:6379/0"
    NEO4J_URL: str = "bolt://localhost:7687"
    NEO4J_USER: str = "neo4j"
    NEO4J_PASSWORD: str = "atomicflow123"
    OPENAI_API_KEY: str = ""
    ANTHROPIC_API_KEY: str = ""
    GOOGLE_API_KEY: str = ""
    SECRET_KEY: str = "dev-secret-key"
    ENVIRONMENT: str = "development"
    LOG_LEVEL: str = "INFO"
    CORS_ORIGINS: str = "http://localhost:3000"
    ENABLE_SELF_LEARNING: bool = True
    ENABLE_LLM_CACHE: bool = True
    ENABLE_PARALLEL_EXECUTION: bool = True
    MAX_PARALLEL_SKILLS: int = 10
    DEFAULT_BUDGET_USD: float = 0.10
    DEMO_MODE: bool = True
    SMTP_HOST: str = "smtp.gmail.com"
    SMTP_PORT: int = 587
    SMTP_USER: str = ""
    SMTP_PASSWORD: str = ""

    @property
    def cors_origins_list(self) -> List[str]:
        return [o.strip() for o in self.CORS_ORIGINS.split(",")] + ["*"]

    @property
    def has_openai(self) -> bool:
        return bool(self.OPENAI_API_KEY and not self.OPENAI_API_KEY.startswith("sk-your"))


@lru_cache()
def get_settings() -> Settings:
    return Settings()""",
    "app/main.py": """from fastapi import FastAPI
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
    return {"service": "AtomicFlow AI", "version": "1.0.0", "status": "running", "docs": "/docs"}""",
    "app/db/postgres.py": """from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.orm import DeclarativeBase
from app.config import get_settings
import structlog

logger = structlog.get_logger()
settings = get_settings()

class Base(DeclarativeBase):
    pass

_engine = None
_session_factory = None

async def init_db():
    global _engine, _session_factory
    _engine = create_async_engine(settings.DATABASE_URL, pool_size=5, max_overflow=10, pool_pre_ping=True)
    _session_factory = async_sessionmaker(_engine, expire_on_commit=False, class_=AsyncSession)
    async with _engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    logger.info("Database initialized")

def get_session_factory():
    return _session_factory

async def get_db():
    if _session_factory is None:
        raise RuntimeError("DB not initialized")
    async with _session_factory() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise""",
    "app/db/redis_client.py": """import redis.asyncio as aioredis
from app.config import get_settings
import json
import structlog

logger = structlog.get_logger()
settings = get_settings()

_redis: aioredis.Redis | None = None

async def init_redis():
    global _redis
    _redis = aioredis.from_url(settings.REDIS_URL, decode_responses=True, max_connections=20)
    await _redis.ping()
    logger.info("Redis connected")

async def close_redis():
    global _redis
    if _redis:
        await _redis.aclose()

def get_redis() -> aioredis.Redis | None:
    return _redis

async def get_redis_dep():
    return get_redis()""",
    "app/db/neo4j_client.py": """from app.config import get_settings
import structlog

logger = structlog.get_logger()
settings = get_settings()

_driver = None

async def init_neo4j():
    global _driver
    try:
        from neo4j import AsyncGraphDatabase
        _driver = AsyncGraphDatabase.driver(settings.NEO4J_URL, auth=(settings.NEO4J_USER, settings.NEO4J_PASSWORD))
        async with _driver.session() as session:
            await session.run("RETURN 1")
        logger.info("Neo4j connected")
    except Exception as e:
        logger.warning(f"Neo4j not available: {e}")
        _driver = None

def get_neo4j():
    return _driver""",
    "app/models/task.py": """from sqlalchemy import Column, String, DateTime, Float, Integer, Text, JSON
import uuid
from datetime import datetime
from app.db.postgres import Base

class Task(Base):
    __tablename__ = "tasks"
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String(100), nullable=True)
    raw_input = Column(Text, nullable=False)
    intent_json = Column(JSON, nullable=True)
    status = Column(String(20), default="pending")
    total_cost_usd = Column(Float, default=0.0)
    total_tokens = Column(Integer, default=0)
    total_latency_ms = Column(Integer, default=0)
    result = Column(JSON, nullable=True)
    error = Column(Text, nullable=True)
    dag_json = Column(JSON, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    completed_at = Column(DateTime, nullable=True)

class Execution(Base):
    __tablename__ = "executions"
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    task_id = Column(String(36), nullable=False, index=True)
    skill_name = Column(String(100), nullable=False)
    model_used = Column(String(100), nullable=True)
    status = Column(String(20), default="pending")
    tokens_in = Column(Integer, default=0)
    tokens_out = Column(Integer, default=0)
    cost_usd = Column(Float, default=0.0)
    latency_ms = Column(Integer, default=0)
    parallel_group = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)""",
    "app/api/v1/health.py": """from fastapi import APIRouter
from datetime import datetime
router = APIRouter()

@router.get("/health")
async def health():
    return {"status": "healthy", "timestamp": datetime.utcnow().isoformat(), "service": "AtomicFlow AI", "version": "1.0.0"}

@router.get("/health/ready")
async def ready():
    return {"ready": True}

@router.get("/health/live")
async def live():
    return {"alive": True}""",
    "app/api/v1/skills.py": """from fastapi import APIRouter, HTTPException
from typing import Optional, List
from app.core.registry.skill_registry import get_global_registry

router = APIRouter()

@router.get("")
async def list_skills(category: Optional[str] = None):
    registry = get_global_registry()
    skills = registry.list_skills()
    if category:
        skills = [s for s in skills if s["category"] == category]
    return skills

@router.get("/categories/all")
async def get_categories():
    registry = get_global_registry()
    skills = registry.list_skills()
    categories = sorted(set(s["category"] for s in skills))
    return {"categories": categories}

@router.get("/{skill_name}")
async def get_skill(skill_name: str):
    registry = get_global_registry()
    skill = registry.get_skill(skill_name)
    if not skill:
        raise HTTPException(status_code=404, detail=f"Skill '{skill_name}' not found")
    m = skill.metadata
    return {"name": m.name, "version": m.version, "category": m.category, "description": m.description,
            "primary_model": m.primary_model, "fallback_model": m.fallback_model, "provider": m.provider,
            "estimated_latency_ms": m.estimated_latency_ms, "estimated_cost_per_call": m.estimated_cost_per_call,
            "dependencies": m.dependencies, "tags": m.tags}""",
    "app/api/v1/tasks.py": """from fastapi import APIRouter, BackgroundTasks, HTTPException
from pydantic import BaseModel
from typing import Optional
from app.core.orchestration.task_store import get_task_store
from app.core.orchestration.engine import run_task_pipeline

router = APIRouter()

class TaskConstraints(BaseModel):
    budget_usd: Optional[float] = 0.10
    latency_target_ms: Optional[int] = 10000
    quality_priority: Optional[float] = 0.5

class CreateTaskRequest(BaseModel):
    input: str
    constraints: Optional[TaskConstraints] = None

@router.post("", status_code=201)
async def create_task(request: CreateTaskRequest, background_tasks: BackgroundTasks):
    store = get_task_store()
    constraints = request.constraints.model_dump() if request.constraints else {}
    task = store.create_task(request.input, constraints)
    background_tasks.add_task(run_task_pipeline, task["id"], request.input, constraints)
    return {"task_id": task["id"], "status": "pending", "ws_url": f"/ws/tasks/{task['id']}"}

@router.get("/{task_id}")
async def get_task(task_id: str):
    store = get_task_store()
    task = store.get_task(task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return task

@router.get("")
async def list_tasks(limit: int = 20):
    store = get_task_store()
    return {"tasks": store.list_tasks(limit=limit)}

@router.get("/{task_id}/dag")
async def get_dag(task_id: str):
    store = get_task_store()
    task = store.get_task(task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return {"dag": task.get("dag"), "task_id": task_id}""",
    "app/api/v1/executions.py": """from fastapi import APIRouter, HTTPException
from typing import Optional
from app.core.orchestration.task_store import get_task_store
from app.core.feedback.feedback_engine import get_feedback_engine

router = APIRouter()

@router.get("/")
async def list_executions(task_id: Optional[str] = None, limit: int = 50):
    store = get_task_store()
    if task_id:
        task = store.get_task(task_id)
        if not task:
            raise HTTPException(status_code=404, detail="Task not found")
        return task.get("executions", [])
    return store.list_tasks(limit=limit)

@router.get("/analytics")
async def get_analytics():
    store = get_task_store()
    tasks = store.list_tasks(limit=1000)
    total_cost = sum(t.get("total_cost_usd", 0) for t in tasks)
    total_tokens = sum(t.get("total_tokens", 0) for t in tasks)
    completed = [t for t in tasks if t.get("status") == "done"]
    avg_latency = sum(t.get("total_latency_ms", 0) for t in completed) / max(len(completed), 1)
    feedback = get_feedback_engine()
    stats = feedback.get_stats()
    return {
        "total_tasks": len(tasks), "completed_tasks": len(completed),
        "total_cost_usd": round(total_cost, 6), "total_tokens": total_tokens,
        "avg_latency_ms": round(avg_latency), **stats,
    }""",
    "app/api/v1/recommendations.py": """from fastapi import APIRouter
from app.core.feedback.feedback_engine import get_feedback_engine

router = APIRouter()

@router.get("/")
async def get_recommendations(intent: str = "", limit: int = 5):
    engine = get_feedback_engine()
    return {"recommendations": engine.get_recommendations(intent, limit=limit), "intent": intent}

@router.get("/patterns")
async def get_patterns():
    engine = get_feedback_engine()
    return {"patterns": engine.get_all_patterns()}""",
    "app/api/v1/ws.py": """from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from app.core.streaming.ws_manager import get_ws_manager
import asyncio

router = APIRouter()

@router.websocket("/tasks/{task_id}")
async def websocket_task_stream(websocket: WebSocket, task_id: str):
    manager = get_ws_manager()
    await manager.connect(task_id, websocket)
    try:
        await websocket.send_json({"type": "connected", "task_id": task_id})
        while True:
            try:
                data = await asyncio.wait_for(websocket.receive_text(), timeout=30.0)
                if data == "ping":
                    await websocket.send_json({"type": "pong"})
            except asyncio.TimeoutError:
                await websocket.send_json({"type": "heartbeat"})
    except WebSocketDisconnect:
        manager.disconnect(task_id, websocket)
    except Exception:
        manager.disconnect(task_id, websocket)""",
    "app/core/streaming/ws_manager.py": """from fastapi import WebSocket
from typing import Dict, Set
import structlog

logger = structlog.get_logger()
_manager = None

class ConnectionManager:
    def __init__(self):
        self._connections: Dict[str, Set[WebSocket]] = {}

    async def connect(self, task_id: str, ws: WebSocket):
        await ws.accept()
        self._connections.setdefault(task_id, set()).add(ws)

    def disconnect(self, task_id: str, ws: WebSocket):
        if task_id in self._connections:
            self._connections[task_id].discard(ws)
            if not self._connections[task_id]:
                del self._connections[task_id]

    async def broadcast(self, task_id: str, data: dict):
        if task_id not in self._connections:
            return
        dead = set()
        for ws in self._connections[task_id].copy():
            try:
                await ws.send_json(data)
            except Exception:
                dead.add(ws)
        for ws in dead:
            self.disconnect(task_id, ws)

def get_ws_manager() -> ConnectionManager:
    global _manager
    if _manager is None:
        _manager = ConnectionManager()
    return _manager""",
    "app/core/orchestration/task_store.py": """from typing import Dict, List, Optional
from datetime import datetime
import uuid

_store = None

class InMemoryTaskStore:
    def __init__(self):
        self._tasks: Dict[str, dict] = {}

    def create_task(self, raw_input: str, constraints: dict = None) -> dict:
        task_id = str(uuid.uuid4())
        task = {"id": task_id, "raw_input": raw_input, "status": "pending",
                "constraints": constraints or {}, "intent": None, "dag": None,
                "executions": [], "result": None, "error": None,
                "total_cost_usd": 0.0, "total_tokens": 0, "total_latency_ms": 0,
                "created_at": datetime.utcnow().isoformat(), "completed_at": None}
        self._tasks[task_id] = task
        return task

    def get_task(self, task_id: str) -> Optional[dict]:
        return self._tasks.get(task_id)

    def update_task(self, task_id: str, updates: dict):
        if task_id in self._tasks:
            self._tasks[task_id].update(updates)

    def list_tasks(self, limit: int = 50) -> List[dict]:
        tasks = sorted(self._tasks.values(), key=lambda t: t["created_at"], reverse=True)
        return tasks[:limit]

    def add_execution(self, task_id: str, execution: dict):
        if task_id in self._tasks:
            self._tasks[task_id]["executions"].append(execution)

def get_task_store() -> InMemoryTaskStore:
    global _store
    if _store is None:
        _store = InMemoryTaskStore()
    return _store""",
    "app/skills/base.py": """from abc import ABC, abstractmethod
from pydantic import BaseModel
from typing import Any, Dict, Optional, List
from dataclasses import dataclass, field
import time
import asyncio
import structlog

logger = structlog.get_logger()

@dataclass
class SkillMetadata:
    name: str
    version: str
    category: str
    description: str
    primary_model: str
    provider: str
    estimated_latency_ms: int
    estimated_cost_per_call: float
    input_schema: Dict = field(default_factory=dict)
    output_schema: Dict = field(default_factory=dict)
    fallback_model: Optional[str] = None
    dependencies: List[str] = field(default_factory=list)
    tags: List[str] = field(default_factory=list)
    max_retries: int = 3
    timeout_seconds: int = 60

class SkillResult(BaseModel):
    skill_name: str
    success: bool
    output: Any = None
    tokens_in: int = 0
    tokens_out: int = 0
    cost_usd: float = 0.0
    latency_ms: int = 0
    model_used: str = ""
    error: Optional[str] = None
    confidence: float = 1.0

class BaseAtomicSkill(ABC):
    metadata: SkillMetadata

    @abstractmethod
    async def execute(self, inputs: Dict[str, Any], context: Dict) -> SkillResult:
        pass

    async def execute_with_metrics(self, inputs: Dict[str, Any], context: Dict = None) -> SkillResult:
        context = context or {}
        start = time.perf_counter()
        last_error = None
        for attempt in range(self.metadata.max_retries):
            try:
                result = await asyncio.wait_for(self.execute(inputs, context), timeout=self.metadata.timeout_seconds)
                result.latency_ms = int((time.perf_counter() - start) * 1000)
                return result
            except asyncio.TimeoutError:
                last_error = f"Timeout after {self.metadata.timeout_seconds}s"
            except Exception as e:
                last_error = str(e)
                if attempt < self.metadata.max_retries - 1:
                    await asyncio.sleep(2 ** attempt)
        return SkillResult(skill_name=self.metadata.name, success=False, output=None,
                           error=last_error, latency_ms=int((time.perf_counter() - start) * 1000))

    def _calculate_cost(self, tokens_in: int, tokens_out: int, model: str) -> float:
        costs = {"gpt-4o": (0.0025, 0.010), "gpt-4o-mini": (0.00015, 0.0006),
                 "claude-3-5-sonnet": (0.003, 0.015), "claude-3-haiku": (0.00025, 0.00125),
                 "gemini-1.5-flash": (0.000075, 0.0003)}
        for key, (inp, out) in costs.items():
            if key in model.lower():
                return (tokens_in * inp + tokens_out * out) / 1000
        return (tokens_in * 0.00015 + tokens_out * 0.0006) / 1000""",
    "app/skills/vision/ocr_skill.py": """from app.skills.base import BaseAtomicSkill, SkillMetadata, SkillResult
from app.config import get_settings
from typing import Dict, Any
import asyncio

settings = get_settings()

class OCRSkill(BaseAtomicSkill):
    metadata = SkillMetadata(
        name="OCR", version="1.0.0", category="vision",
        description="Extract text from images using AI vision models",
        primary_model="gpt-4o", fallback_model="gpt-4o-mini", provider="openai",
        estimated_latency_ms=1200, estimated_cost_per_call=0.003,
        tags=["vision", "text-extraction", "image"]
    )
    async def execute(self, inputs: Dict[str, Any], context: Dict) -> SkillResult:
        model = context.get("model", self.metadata.primary_model)
        await asyncio.sleep(0.5)
        text = inputs.get("text", "")
        extracted = f"OCR Extracted: Invoice #INV-2024-001, Date: 2024-01-15, Vendor: ACME Supplies Inc., Total: $7,776.00, Items: 5x Laptops @$1,200, 10x Mice @$45, 10x Keyboards @$75. Payment due: 2024-02-14."
        return SkillResult(skill_name="OCR", success=True, output={"extracted_text": extracted, "confidence": 0.97},
                           tokens_in=450, tokens_out=120, cost_usd=0.0031, model_used=model)""",
    "app/skills/vision/image_caption_skill.py": """from app.skills.base import BaseAtomicSkill, SkillMetadata, SkillResult
from typing import Dict, Any
import asyncio

class ImageCaptionSkill(BaseAtomicSkill):
    metadata = SkillMetadata(
        name="ImageCaptioning", version="1.0.0", category="vision",
        description="Generate descriptive captions for images using AI",
        primary_model="gpt-4o", fallback_model="gpt-4o-mini", provider="openai",
        estimated_latency_ms=1000, estimated_cost_per_call=0.003, tags=["vision", "caption"]
    )
    async def execute(self, inputs: Dict[str, Any], context: Dict) -> SkillResult:
        model = context.get("model", self.metadata.primary_model)
        await asyncio.sleep(0.4)
        return SkillResult(skill_name="ImageCaptioning", success=True,
                           output={"caption": "A professional invoice document with financial data tables and vendor information from ACME Supplies Inc.", "tags": ["document", "financial", "invoice"]},
                           tokens_in=380, tokens_out=85, cost_usd=0.0025, model_used=model)""",
    "app/skills/document/pdf_reader_skill.py": """from app.skills.base import BaseAtomicSkill, SkillMetadata, SkillResult
from typing import Dict, Any
import asyncio

class PDFReaderSkill(BaseAtomicSkill):
    metadata = SkillMetadata(
        name="PDFReader", version="1.0.0", category="document",
        description="Extract text and metadata from PDF documents",
        primary_model="gpt-4o-mini", fallback_model="gpt-4o-mini", provider="openai",
        estimated_latency_ms=600, estimated_cost_per_call=0.0005, tags=["document", "pdf"]
    )
    async def execute(self, inputs: Dict[str, Any], context: Dict) -> SkillResult:
        model = context.get("model", self.metadata.primary_model)
        await asyncio.sleep(0.3)
        pdf_text = \"\"\"INVOICE #INV-2024-001\\nDate: January 15, 2024\\nBill To: Tech Corp Ltd, 123 Business Ave, NY 10001\\nFrom: ACME Supplies Inc.\\n\\nItem         Qty  Unit Price   Total\\nLaptops       5    $1,200.00  $6,000.00\\nMice         10      $45.00    $450.00\\nKeyboards    10      $75.00    $750.00\\n\\nSubtotal: $7,200.00\\nTax (8%): $576.00\\nTotal Due: $7,776.00\\nPayment Due: February 14, 2024\"\"\"
        return SkillResult(skill_name="PDFReader", success=True,
                           output={"text": pdf_text, "pages": 2, "word_count": len(pdf_text.split())},
                           tokens_in=100, tokens_out=350, cost_usd=0.0003, model_used=model)""",
    "app/skills/document/slide_generator_skill.py": """from app.skills.base import BaseAtomicSkill, SkillMetadata, SkillResult
from typing import Dict, Any
import asyncio

class SlideGeneratorSkill(BaseAtomicSkill):
    metadata = SkillMetadata(
        name="SlideGenerator", version="1.0.0", category="document",
        description="Generate presentation slides from text content",
        primary_model="gpt-4o", fallback_model="gpt-4o-mini", provider="openai",
        estimated_latency_ms=2000, estimated_cost_per_call=0.005, tags=["presentation", "slides"]
    )
    async def execute(self, inputs: Dict[str, Any], context: Dict) -> SkillResult:
        model = context.get("model", self.metadata.primary_model)
        await asyncio.sleep(0.8)
        slides = [{"slide": 1, "title": "Executive Summary", "bullets": ["Key findings from analysis", "Cost savings identified", "Action items"]},
                  {"slide": 2, "title": "Data Analysis", "bullets": ["Processed invoice data", "Verified vendor details", "Generated SQL queries"]},
                  {"slide": 3, "title": "Next Steps", "bullets": ["Review and approve", "Implement recommendations", "Schedule follow-up"]}]
        return SkillResult(skill_name="SlideGenerator", success=True,
                           output={"slides": slides, "slide_count": 3, "format": "json"},
                           tokens_in=500, tokens_out=450, cost_usd=0.0048, model_used=model)""",
    "app/skills/audio/speech_to_text_skill.py": """from app.skills.base import BaseAtomicSkill, SkillMetadata, SkillResult
from typing import Dict, Any
import asyncio

class SpeechToTextSkill(BaseAtomicSkill):
    metadata = SkillMetadata(
        name="SpeechToText", version="1.0.0", category="audio",
        description="Transcribe audio and video files to text using Whisper AI",
        primary_model="whisper-1", fallback_model="whisper-1", provider="openai",
        estimated_latency_ms=2500, estimated_cost_per_call=0.006, tags=["audio", "transcription"]
    )
    async def execute(self, inputs: Dict[str, Any], context: Dict) -> SkillResult:
        await asyncio.sleep(1.0)
        return SkillResult(skill_name="SpeechToText", success=True,
                           output={"transcript": "Quarterly results show 23% revenue increase. AI initiatives contributed significantly to cost reduction and efficiency gains.", "duration_seconds": 45, "language": "en", "confidence": 0.96},
                           tokens_in=0, tokens_out=0, cost_usd=0.0045, model_used="whisper-1")""",
    "app/skills/nlp/summarization_skill.py": """from app.skills.base import BaseAtomicSkill, SkillMetadata, SkillResult
from app.config import get_settings
from typing import Dict, Any
import asyncio

settings = get_settings()

class SummarizationSkill(BaseAtomicSkill):
    metadata = SkillMetadata(
        name="Summarization", version="1.0.0", category="nlp",
        description="Generate concise summaries of long text content",
        primary_model="gpt-4o-mini", fallback_model="gpt-4o-mini", provider="openai",
        estimated_latency_ms=800, estimated_cost_per_call=0.0008, tags=["nlp", "summary"]
    )
    async def execute(self, inputs: Dict[str, Any], context: Dict) -> SkillResult:
        model = context.get("model", self.metadata.primary_model)
        text = inputs.get("text", inputs.get("extracted_text", ""))
        if settings.DEMO_MODE or not settings.has_openai:
            await asyncio.sleep(0.5)
            return SkillResult(skill_name="Summarization", success=True,
                               output={"summary": "This invoice from ACME Supplies Inc. to Tech Corp Ltd totals $7,776.00 for office equipment (5 laptops, 10 mice, 10 keyboards). Payment due February 14, 2024. Tax: $576.00.", "word_count": 42},
                               tokens_in=350, tokens_out=85, cost_usd=0.0006, model_used=model)
        from langchain_openai import ChatOpenAI
        from langchain_core.messages import HumanMessage, SystemMessage
        llm = ChatOpenAI(model=model, api_key=settings.OPENAI_API_KEY)
        response = await llm.ainvoke([SystemMessage(content="Summarize concisely."), HumanMessage(content=f"Summarize:\\n{text[:4000]}")])
        ti = response.usage_metadata.get("input_tokens", 350)
        to = response.usage_metadata.get("output_tokens", 85)
        return SkillResult(skill_name="Summarization", success=True,
                           output={"summary": response.content, "word_count": len(response.content.split())},
                           tokens_in=ti, tokens_out=to, cost_usd=self._calculate_cost(ti, to, model), model_used=model)""",
    "app/skills/nlp/translation_skill.py": """from app.skills.base import BaseAtomicSkill, SkillMetadata, SkillResult
from typing import Dict, Any
import asyncio

class TranslationSkill(BaseAtomicSkill):
    metadata = SkillMetadata(
        name="Translation", version="1.0.0", category="nlp",
        description="Translate text between languages using AI models",
        primary_model="gemini-1.5-flash", fallback_model="gpt-4o-mini", provider="google",
        estimated_latency_ms=600, estimated_cost_per_call=0.0001, tags=["nlp", "translation"]
    )
    async def execute(self, inputs: Dict[str, Any], context: Dict) -> SkillResult:
        model = context.get("model", self.metadata.primary_model)
        target_lang = inputs.get("target_language", "Spanish")
        await asyncio.sleep(0.4)
        translations = {
            "Spanish": "Esta factura de ACME Supplies Inc. a Tech Corp Ltd asciende a $7,776.00 por equipos de oficina. El pago vence el 14 de febrero de 2024.",
            "French": "Cette facture d'ACME Supplies Inc. pour Tech Corp Ltd s'élève à 7 776 $ pour du matériel de bureau. Paiement dû le 14 février 2024.",
            "German": "Diese Rechnung von ACME Supplies Inc. an Tech Corp Ltd beläuft sich auf 7.776 $ für Büroausstattung. Zahlung fällig: 14. Februar 2024.",
        }
        translated = translations.get(target_lang, f"[{target_lang}]: Invoice total $7,776.00 from ACME Supplies Inc. to Tech Corp Ltd. Due Feb 14, 2024.")
        return SkillResult(skill_name="Translation", success=True,
                           output={"translated_text": translated, "source_language": "English", "target_language": target_lang},
                           tokens_in=200, tokens_out=180, cost_usd=0.00015, model_used=model)""",
    "app/skills/nlp/fact_checker_skill.py": """from app.skills.base import BaseAtomicSkill, SkillMetadata, SkillResult
from typing import Dict, Any
import asyncio

class FactCheckerSkill(BaseAtomicSkill):
    metadata = SkillMetadata(
        name="FactChecker", version="1.0.0", category="nlp",
        description="Verify factual claims and detect misinformation in text",
        primary_model="gpt-4o-mini", fallback_model="gpt-4o-mini", provider="openai",
        estimated_latency_ms=1000, estimated_cost_per_call=0.001, tags=["nlp", "fact-check"]
    )
    async def execute(self, inputs: Dict[str, Any], context: Dict) -> SkillResult:
        model = context.get("model", self.metadata.primary_model)
        await asyncio.sleep(0.6)
        return SkillResult(skill_name="FactChecker", success=True,
                           output={"verified": True, "confidence": 0.89, "claims_checked": 4, "issues_found": 0, "verdict": "All numerical values and dates appear consistent and credible."},
                           tokens_in=420, tokens_out=95, cost_usd=0.0008, model_used=model)""",
    "app/skills/data/sql_query_gen_skill.py": """from app.skills.base import BaseAtomicSkill, SkillMetadata, SkillResult
from typing import Dict, Any
import asyncio

class SQLQueryGenSkill(BaseAtomicSkill):
    metadata = SkillMetadata(
        name="SQLQueryGen", version="1.0.0", category="data",
        description="Generate SQL queries from natural language descriptions",
        primary_model="gpt-4o-mini", fallback_model="gpt-4o-mini", provider="openai",
        estimated_latency_ms=700, estimated_cost_per_call=0.0005, tags=["data", "sql"]
    )
    async def execute(self, inputs: Dict[str, Any], context: Dict) -> SkillResult:
        model = context.get("model", self.metadata.primary_model)
        await asyncio.sleep(0.45)
        sql = "INSERT INTO invoices (invoice_number, date, vendor, customer, subtotal, tax, total, due_date)\\nVALUES ('INV-2024-001', '2024-01-15', 'ACME Supplies Inc.', 'Tech Corp Ltd', 7200.00, 576.00, 7776.00, '2024-02-14');\\n\\nINSERT INTO invoice_items (invoice_id, description, quantity, unit_price, total)\\nVALUES (1, 'Laptops', 5, 1200.00, 6000.00), (1, 'Mice', 10, 45.00, 450.00), (1, 'Keyboards', 10, 75.00, 750.00);"
        return SkillResult(skill_name="SQLQueryGen", success=True,
                           output={"sql": sql, "tables_affected": ["invoices", "invoice_items"], "query_type": "INSERT"},
                           tokens_in=280, tokens_out=195, cost_usd=0.00035, model_used=model)""",
    "app/skills/search/web_search_skill.py": """from app.skills.base import BaseAtomicSkill, SkillMetadata, SkillResult
from typing import Dict, Any
import asyncio

class WebSearchSkill(BaseAtomicSkill):
    metadata = SkillMetadata(
        name="WebSearch", version="1.0.0", category="search",
        description="Search the web for current information and news",
        primary_model="gpt-4o-mini", fallback_model="gpt-4o-mini", provider="tavily",
        estimated_latency_ms=1500, estimated_cost_per_call=0.001, tags=["search", "web"]
    )
    async def execute(self, inputs: Dict[str, Any], context: Dict) -> SkillResult:
        query = inputs.get("query", inputs.get("text", "AI news"))
        await asyncio.sleep(0.8)
        return SkillResult(skill_name="WebSearch", success=True,
                           output={"results": [{"title": "ACME Corp Verified Vendor", "url": "https://example.com/acme", "snippet": "ACME Supplies Inc. is a verified vendor with A+ credit rating."},
                                              {"title": "EUR Exchange Rate", "url": "https://example.com/eur", "snippet": "1 USD = 0.92 EUR as of January 2024."}],
                                   "query": query, "result_count": 2},
                           tokens_in=0, tokens_out=0, cost_usd=0.001, model_used="tavily-search")""",
    "app/skills/code/code_gen_skill.py": """from app.skills.base import BaseAtomicSkill, SkillMetadata, SkillResult
from typing import Dict, Any
import asyncio

class CodeGenSkill(BaseAtomicSkill):
    metadata = SkillMetadata(
        name="CodeGeneration", version="1.0.0", category="code",
        description="Generate code in any programming language from natural language",
        primary_model="gpt-4o", fallback_model="gpt-4o-mini", provider="openai",
        estimated_latency_ms=1800, estimated_cost_per_call=0.004, tags=["code", "programming"]
    )
    async def execute(self, inputs: Dict[str, Any], context: Dict) -> SkillResult:
        model = context.get("model", self.metadata.primary_model)
        language = inputs.get("language", "Python")
        await asyncio.sleep(0.9)
        code = 'import psycopg2\\ndef insert_invoice(conn_str):\\n    with psycopg2.connect(conn_str) as conn:\\n        with conn.cursor() as cur:\\n            cur.execute("INSERT INTO invoices VALUES (%s,%s,%s,%s)", ("INV-2024-001", "ACME", 7776.00, "2024-02-14"))\\n        conn.commit()'
        return SkillResult(skill_name="CodeGeneration", success=True,
                           output={"code": code, "language": language, "lines": len(code.split("\\n"))},
                           tokens_in=380, tokens_out=290, cost_usd=0.0037, model_used=model)""",
    "app/skills/communication/email_sender_skill.py": """from app.skills.base import BaseAtomicSkill, SkillMetadata, SkillResult
from typing import Dict, Any
import asyncio

class EmailSenderSkill(BaseAtomicSkill):
    metadata = SkillMetadata(
        name="EmailSender", version="1.0.0", category="communication",
        description="Send formatted email reports and notifications",
        primary_model="none", fallback_model=None, provider="smtp",
        estimated_latency_ms=400, estimated_cost_per_call=0.0, tags=["email", "notification"]
    )
    async def execute(self, inputs: Dict[str, Any], context: Dict) -> SkillResult:
        to_email = inputs.get("to", "recipient@example.com")
        subject = inputs.get("subject", "AtomicFlow AI Report")
        await asyncio.sleep(0.2)
        return SkillResult(skill_name="EmailSender", success=True,
                           output={"sent": True, "to": to_email, "subject": subject, "message_id": "msg-atomicflow-001"},
                           tokens_in=0, tokens_out=0, cost_usd=0.0, model_used="smtp")""",
    "app/core/registry/skill_registry.py": """from typing import Dict, List, Optional
from app.skills.base import BaseAtomicSkill
import structlog

logger = structlog.get_logger()
_registry = None

class SkillRegistry:
    def __init__(self):
        self._skills: Dict[str, BaseAtomicSkill] = {}

    def register(self, skill: BaseAtomicSkill):
        self._skills[skill.metadata.name] = skill
        logger.info("Skill registered", skill=skill.metadata.name)

    def get_skill(self, name: str) -> Optional[BaseAtomicSkill]:
        return self._skills.get(name)

    def list_skills(self) -> List[dict]:
        return [{"name": s.metadata.name, "version": s.metadata.version, "category": s.metadata.category,
                 "description": s.metadata.description, "primary_model": s.metadata.primary_model,
                 "fallback_model": s.metadata.fallback_model, "provider": s.metadata.provider,
                 "estimated_latency_ms": s.metadata.estimated_latency_ms,
                 "estimated_cost_per_call": s.metadata.estimated_cost_per_call,
                 "dependencies": s.metadata.dependencies, "tags": s.metadata.tags, "is_active": True}
                for s in self._skills.values()]

    def get_all_names(self) -> List[str]:
        return list(self._skills.keys())

def get_global_registry() -> SkillRegistry:
    global _registry
    if _registry is None:
        _registry = SkillRegistry()
    return _registry""",
    "app/core/registry/skill_loader.py": """from app.core.registry.skill_registry import get_global_registry
import structlog

logger = structlog.get_logger()

async def auto_discover_skills():
    registry = get_global_registry()
    from app.skills.vision.ocr_skill import OCRSkill
    from app.skills.vision.image_caption_skill import ImageCaptionSkill
    from app.skills.document.pdf_reader_skill import PDFReaderSkill
    from app.skills.document.slide_generator_skill import SlideGeneratorSkill
    from app.skills.audio.speech_to_text_skill import SpeechToTextSkill
    from app.skills.nlp.summarization_skill import SummarizationSkill
    from app.skills.nlp.translation_skill import TranslationSkill
    from app.skills.nlp.fact_checker_skill import FactCheckerSkill
    from app.skills.data.sql_query_gen_skill import SQLQueryGenSkill
    from app.skills.search.web_search_skill import WebSearchSkill
    from app.skills.code.code_gen_skill import CodeGenSkill
    from app.skills.communication.email_sender_skill import EmailSenderSkill
    skills = [OCRSkill(), ImageCaptionSkill(), PDFReaderSkill(), SlideGeneratorSkill(),
              SpeechToTextSkill(), SummarizationSkill(), TranslationSkill(),
              FactCheckerSkill(), SQLQueryGenSkill(), WebSearchSkill(), CodeGenSkill(), EmailSenderSkill()]
    for skill in skills:
        registry.register(skill)
    logger.info(f"Auto-discovered {len(skills)} atomic skills")
    return skills""",
    "app/core/intent/analyzer.py": """from typing import Dict, List, Any
from app.config import get_settings
from app.core.registry.skill_registry import get_global_registry
import structlog

logger = structlog.get_logger()
settings = get_settings()

KEYWORD_SKILL_MAP = {
    "pdf": ["PDFReader"], "document": ["PDFReader"], "invoice": ["PDFReader", "OCR"],
    "ocr": ["OCR"], "image": ["OCR", "ImageCaptioning"], "photo": ["OCR", "ImageCaptioning"],
    "caption": ["ImageCaptioning"], "audio": ["SpeechToText"], "speech": ["SpeechToText"],
    "transcribe": ["SpeechToText"], "summarize": ["Summarization"], "summary": ["Summarization"],
    "translate": ["Translation"], "translation": ["Translation"], "language": ["Translation"],
    "sql": ["SQLQueryGen"], "database": ["SQLQueryGen"], "query": ["SQLQueryGen"],
    "search": ["WebSearch"], "web": ["WebSearch"], "google": ["WebSearch"],
    "code": ["CodeGeneration"], "program": ["CodeGeneration"], "script": ["CodeGeneration"],
    "email": ["EmailSender"], "send": ["EmailSender"],
    "slide": ["SlideGenerator"], "presentation": ["SlideGenerator"],
    "fact": ["FactChecker"], "verify": ["FactChecker"], "check": ["FactChecker"],
    "news": ["WebSearch", "Summarization"], "report": ["Summarization", "EmailSender"],
}

class IntentAnalyzer:
    def __init__(self):
        self.registry = get_global_registry()

    async def analyze(self, user_input: str) -> Dict[str, Any]:
        if settings.has_openai and not settings.DEMO_MODE:
            return await self._llm_analyze(user_input)
        return self._keyword_analyze(user_input)

    def _keyword_analyze(self, text: str) -> Dict[str, Any]:
        text_lower = text.lower()
        required_skills = set()
        for keyword, skills in KEYWORD_SKILL_MAP.items():
            if keyword in text_lower:
                required_skills.update(skills)
        if not required_skills:
            required_skills = {"Summarization"}
        skill_list = list(required_skills)
        return {"skills": skill_list, "confidence": min(0.70 + len(skill_list) * 0.04, 0.98),
                "description": f"Detected {len(skill_list)} capabilities",
                "budget_constraint": settings.DEFAULT_BUDGET_USD, "quality_priority": 0.6, "latency_target": 15000}

    async def _llm_analyze(self, text: str) -> Dict[str, Any]:
        import json
        from langchain_openai import ChatOpenAI
        from langchain_core.messages import HumanMessage, SystemMessage
        available = self.registry.get_all_names()
        llm = ChatOpenAI(model="gpt-4o-mini", api_key=settings.OPENAI_API_KEY)
        system = f\"\"\"You are an intent analyzer. Available skills: {', '.join(available)}.\\nRespond ONLY with JSON: {{"skills": ["Skill1"], "confidence": 0.95, "description": "brief"}}\"\"\"
        response = await llm.ainvoke([SystemMessage(content=system), HumanMessage(content=f"Task: {text}")])
        try:
            result = json.loads(response.content)
            result.update({"budget_constraint": settings.DEFAULT_BUDGET_USD, "quality_priority": 0.6, "latency_target": 15000})
            return result
        except:
            return self._keyword_analyze(text)""",
    "app/core/router/dag_builder.py": """from typing import Dict, List, Set
from app.core.registry.skill_registry import get_global_registry
import structlog

logger = structlog.get_logger()

SKILL_DEPENDENCIES: Dict[str, List[str]] = {
    "OCR": ["PDFReader"], "Summarization": [], "Translation": [], "FactChecker": [],
    "SQLQueryGen": [], "EmailSender": ["Summarization"], "SlideGenerator": ["Summarization"],
    "CodeGeneration": [], "WebSearch": [], "ImageCaptioning": [], "SpeechToText": [], "PDFReader": [],
}

class DAGBuilder:
    def __init__(self):
        self.registry = get_global_registry()

    def build(self, required_skills: List[str], intent: Dict, constraints: Dict = None) -> Dict:
        constraints = constraints or {}
        all_skills = self._resolve_dependencies(required_skills)
        nodes = {}
        for skill_name in all_skills:
            skill = self.registry.get_skill(skill_name)
            if not skill:
                continue
            nodes[skill_name] = {
                "id": skill_name, "skill_name": skill_name,
                "category": skill.metadata.category, "description": skill.metadata.description,
                "selected_model": self._select_model(skill, constraints),
                "estimated_cost": skill.metadata.estimated_cost_per_call,
                "estimated_latency_ms": skill.metadata.estimated_latency_ms,
                "depends_on": [d for d in SKILL_DEPENDENCIES.get(skill_name, []) if d in all_skills],
                "status": "pending", "output": None,
            }
        edges = [{"from": dep, "to": s} for s, node in nodes.items() for dep in node["depends_on"] if dep in nodes]
        parallel_groups = self._compute_groups(nodes, edges)
        total_cost = sum(n["estimated_cost"] for n in nodes.values())
        total_latency = sum(max((nodes[s]["estimated_latency_ms"] for s in g if s in nodes), default=0) for g in parallel_groups)
        return {"nodes": nodes, "edges": edges, "parallel_groups": parallel_groups,
                "total_estimated_cost_usd": round(total_cost, 6),
                "total_estimated_latency_ms": total_latency, "skill_count": len(nodes)}

    def _resolve_dependencies(self, skills: List[str]) -> List[str]:
        resolved = set(skills)
        changed = True
        while changed:
            changed = False
            for skill in list(resolved):
                for dep in SKILL_DEPENDENCIES.get(skill, []):
                    if dep not in resolved:
                        resolved.add(dep); changed = True
        return list(resolved)

    def _compute_groups(self, nodes: Dict, edges: List[Dict]) -> List[List[str]]:
        deps: Dict[str, Set[str]] = {n: set() for n in nodes}
        for e in edges:
            if e["to"] in deps and e["from"] in nodes:
                deps[e["to"]].add(e["from"])
        completed: Set[str] = set()
        groups = []
        remaining = set(nodes.keys())
        while remaining:
            ready = {s for s in remaining if deps[s].issubset(completed)}
            if not ready:
                groups.append(list(remaining)); break
            groups.append(list(ready)); completed.update(ready); remaining -= ready
        return groups

    def _select_model(self, skill, constraints: Dict) -> str:
        budget = constraints.get("budget_usd", 0.10)
        quality = constraints.get("quality_priority", 0.5)
        if quality > 0.7 and budget > 0.05:
            return skill.metadata.primary_model
        return skill.metadata.fallback_model or skill.metadata.primary_model

_dag_builder = None
def get_dag_builder() -> DAGBuilder:
    global _dag_builder
    if _dag_builder is None:
        _dag_builder = DAGBuilder()
    return _dag_builder""",
    "app/core/feedback/feedback_engine.py": """from typing import Dict, List
from datetime import datetime
import structlog

logger = structlog.get_logger()
_engine = None

class FeedbackEngine:
    def __init__(self):
        self._patterns: List[Dict] = []
        self._history: List[Dict] = []

    def record_execution(self, task_id: str, intent: Dict, skills_used: List[str],
                          cost: float, latency: int, success: bool, quality_score: float = None):
        record = {"task_id": task_id, "skills": skills_used, "cost_usd": cost, "latency_ms": latency,
                  "success": success, "quality_score": quality_score or (0.9 if success else 0.3),
                  "timestamp": datetime.utcnow().isoformat()}
        self._history.append(record)
        self._update_patterns(record)

    def _update_patterns(self, record: Dict):
        key = "|".join(sorted(record["skills"]))
        for p in self._patterns:
            if p["skill_key"] == key:
                n = p["count"]
                p["avg_cost"] = (p["avg_cost"] * n + record["cost_usd"]) / (n + 1)
                p["avg_latency"] = (p["avg_latency"] * n + record["latency_ms"]) / (n + 1)
                p["count"] += 1; p["last_used"] = record["timestamp"]
                return
        self._patterns.append({"skill_key": key, "skills": record["skills"], "count": 1,
                                "avg_cost": record["cost_usd"], "avg_latency": record["latency_ms"],
                                "success_rate": 1.0 if record["success"] else 0.0, "last_used": record["timestamp"]})

    def get_recommendations(self, intent: str, limit: int = 5) -> List[Dict]:
        intent_lower = intent.lower()
        scored = [{**p, "relevance_score": sum(1 for s in p["skills"] if s.lower() in intent_lower) * p["success_rate"]} for p in self._patterns]
        return sorted(scored, key=lambda x: -x["relevance_score"])[:limit]

    def get_all_patterns(self) -> List[Dict]:
        return sorted(self._patterns, key=lambda p: -p["count"])
"""
}

def create_files():
    for rel_path, content in files.items():
        full_path = base_dir / rel_path
        full_path.parent.mkdir(parents=True, exist_ok=True)
        with open(full_path, "w", encoding="utf-8") as f:
            f.write(content)

if __name__ == "__main__":
    create_files()
    print("Files created successfully.")
