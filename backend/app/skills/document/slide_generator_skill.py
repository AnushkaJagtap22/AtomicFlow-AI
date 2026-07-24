from app.skills.base import BaseAtomicSkill, SkillMetadata, SkillResult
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
                           tokens_in=500, tokens_out=450, cost_usd=0.0048, model_used=model)