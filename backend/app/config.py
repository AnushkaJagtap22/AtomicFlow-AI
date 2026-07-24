from pydantic_settings import BaseSettings, SettingsConfigDict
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
    return Settings()