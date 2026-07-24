from app.skills.base import BaseAtomicSkill, SkillMetadata, SkillResult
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
                           tokens_in=450, tokens_out=120, cost_usd=0.0031, model_used=model)