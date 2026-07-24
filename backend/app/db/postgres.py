from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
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
            raise