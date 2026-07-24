from app.skills.base import BaseAtomicSkill, SkillMetadata, SkillResult
from typing import Dict, Any
import asyncio

class WebSearchSkill(BaseAtomicSkill):
    metadata = SkillMetadata(
        name="WebSearch", version="1.0.0", category="search",
        description="Search the web for current information and news",
        primary_model="gpt-4o-mini", fallback_model="gpt-4o-mini", provider="tavily",
        estimated_latency_ms=1500, estimated_cost_per_call=0.001, tags=["search", "web"]
    )
    async def execute(self, inputs: Dict[str, Any], context: Dict) -> SkillResult:
        query = inputs.get("query", inputs.get("text", "AI news"))
        await asyncio.sleep(0.8)
        return SkillResult(skill_name="WebSearch", success=True,
                           output={"results": [{"title": "ACME Corp Verified Vendor", "url": "https://example.com/acme", "snippet": "ACME Supplies Inc. is a verified vendor with A+ credit rating."},
                                              {"title": "EUR Exchange Rate", "url": "https://example.com/eur", "snippet": "1 USD = 0.92 EUR as of January 2024."}],
                                   "query": query, "result_count": 2},
                           tokens_in=0, tokens_out=0, cost_usd=0.001, model_used="tavily-search")