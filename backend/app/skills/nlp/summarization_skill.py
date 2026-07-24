from app.skills.base import BaseAtomicSkill, SkillMetadata, SkillResult
from app.config import get_settings
from typing import Dict, Any
import asyncio

settings = get_settings()

class SummarizationSkill(BaseAtomicSkill):
    metadata = SkillMetadata(
        name="Summarization", version="1.0.0", category="nlp",
        description="Generate concise summaries of long text content",
        primary_model="gpt-4o-mini", fallback_model="gpt-4o-mini", provider="openai",
        estimated_latency_ms=800, estimated_cost_per_call=0.0008, tags=["nlp", "summary"]
    )
    async def execute(self, inputs: Dict[str, Any], context: Dict) -> SkillResult:
        model = context.get("model", self.metadata.primary_model)
        text = inputs.get("text", inputs.get("extracted_text", ""))
        if settings.DEMO_MODE or not settings.has_openai:
            await asyncio.sleep(0.5)
            return SkillResult(skill_name="Summarization", success=True,
                               output={"summary": "This invoice from ACME Supplies Inc. to Tech Corp Ltd totals $7,776.00 for office equipment (5 laptops, 10 mice, 10 keyboards). Payment due February 14, 2024. Tax: $576.00.", "word_count": 42},
                               tokens_in=350, tokens_out=85, cost_usd=0.0006, model_used=model)
        from langchain_openai import ChatOpenAI
        from langchain_core.messages import HumanMessage, SystemMessage
        llm = ChatOpenAI(model=model, api_key=settings.OPENAI_API_KEY)
        response = await llm.ainvoke([SystemMessage(content="Summarize concisely."), HumanMessage(content=f"Summarize:\n{text[:4000]}")])
        ti = response.usage_metadata.get("input_tokens", 350)
        to = response.usage_metadata.get("output_tokens", 85)
        return SkillResult(skill_name="Summarization", success=True,
                           output={"summary": response.content, "word_count": len(response.content.split())},
                           tokens_in=ti, tokens_out=to, cost_usd=self._calculate_cost(ti, to, model), model_used=model)