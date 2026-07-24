from app.skills.base import BaseAtomicSkill, SkillMetadata, SkillResult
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
        pdf_text = """INVOICE #INV-2024-001\nDate: January 15, 2024\nBill To: Tech Corp Ltd, 123 Business Ave, NY 10001\nFrom: ACME Supplies Inc.\n\nItem         Qty  Unit Price   Total\nLaptops       5    $1,200.00  $6,000.00\nMice         10      $45.00    $450.00\nKeyboards    10      $75.00    $750.00\n\nSubtotal: $7,200.00\nTax (8%): $576.00\nTotal Due: $7,776.00\nPayment Due: February 14, 2024"""
        return SkillResult(skill_name="PDFReader", success=True,
                           output={"text": pdf_text, "pages": 2, "word_count": len(pdf_text.split())},
                           tokens_in=100, tokens_out=350, cost_usd=0.0003, model_used=model)