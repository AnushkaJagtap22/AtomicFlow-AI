from app.skills.base import BaseAtomicSkill, SkillMetadata, SkillResult
from typing import Dict, Any
import asyncio

class CodeGenSkill(BaseAtomicSkill):
    metadata = SkillMetadata(
        name="CodeGeneration", version="1.0.0", category="code",
        description="Generate code in any programming language from natural language",
        primary_model="gpt-4o", fallback_model="gpt-4o-mini", provider="openai",
        estimated_latency_ms=1800, estimated_cost_per_call=0.004, tags=["code", "programming"]
    )
    async def execute(self, inputs: Dict[str, Any], context: Dict) -> SkillResult:
        model = context.get("model", self.metadata.primary_model)
        language = inputs.get("language", "Python")
        await asyncio.sleep(0.9)
        code = 'import psycopg2\ndef insert_invoice(conn_str):\n    with psycopg2.connect(conn_str) as conn:\n        with conn.cursor() as cur:\n            cur.execute("INSERT INTO invoices VALUES (%s,%s,%s,%s)", ("INV-2024-001", "ACME", 7776.00, "2024-02-14"))\n        conn.commit()'
        return SkillResult(skill_name="CodeGeneration", success=True,
                           output={"code": code, "language": language, "lines": len(code.split("\n"))},
                           tokens_in=380, tokens_out=290, cost_usd=0.0037, model_used=model)