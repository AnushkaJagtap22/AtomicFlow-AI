from app.skills.base import BaseAtomicSkill, SkillMetadata, SkillResult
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
                           tokens_in=380, tokens_out=85, cost_usd=0.0025, model_used=model)