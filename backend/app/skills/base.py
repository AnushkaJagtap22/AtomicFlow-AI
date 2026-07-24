from abc import ABC, abstractmethod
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
        return (tokens_in * 0.00015 + tokens_out * 0.0006) / 1000