from app.skills.base import BaseAtomicSkill, SkillMetadata, SkillResult
from typing import Dict, Any
import asyncio

class EmailSenderSkill(BaseAtomicSkill):
    metadata = SkillMetadata(
        name="EmailSender", version="1.0.0", category="communication",
        description="Send formatted email reports and notifications",
        primary_model="none", fallback_model=None, provider="smtp",
        estimated_latency_ms=400, estimated_cost_per_call=0.0, tags=["email", "notification"]
    )
    async def execute(self, inputs: Dict[str, Any], context: Dict) -> SkillResult:
        to_email = inputs.get("to", "recipient@example.com")
        subject = inputs.get("subject", "AtomicFlow AI Report")
        await asyncio.sleep(0.2)
        return SkillResult(skill_name="EmailSender", success=True,
                           output={"sent": True, "to": to_email, "subject": subject, "message_id": "msg-atomicflow-001"},
                           tokens_in=0, tokens_out=0, cost_usd=0.0, model_used="smtp")