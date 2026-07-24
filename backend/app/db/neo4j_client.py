from app.config import get_settings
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
    return _driver