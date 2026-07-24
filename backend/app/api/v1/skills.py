from fastapi import APIRouter, HTTPException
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
            "dependencies": m.dependencies, "tags": m.tags}