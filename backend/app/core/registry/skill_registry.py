from typing import Dict, List, Optional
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
    return _registry