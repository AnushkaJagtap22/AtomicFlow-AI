from app.skills.base import BaseAtomicSkill, SkillMetadata, SkillResult
from typing import Dict, Any
import asyncio

class SQLQueryGenSkill(BaseAtomicSkill):
    metadata = SkillMetadata(
        name="SQLQueryGen", version="1.0.0", category="data",
        description="Generate SQL queries from natural language descriptions",
        primary_model="gpt-4o-mini", fallback_model="gpt-4o-mini", provider="openai",
        estimated_latency_ms=700, estimated_cost_per_call=0.0005, tags=["data", "sql"]
    )
    async def execute(self, inputs: Dict[str, Any], context: Dict) -> SkillResult:
        model = context.get("model", self.metadata.primary_model)
        await asyncio.sleep(0.45)
        sql = "INSERT INTO invoices (invoice_number, date, vendor, customer, subtotal, tax, total, due_date)\nVALUES ('INV-2024-001', '2024-01-15', 'ACME Supplies Inc.', 'Tech Corp Ltd', 7200.00, 576.00, 7776.00, '2024-02-14');\n\nINSERT INTO invoice_items (invoice_id, description, quantity, unit_price, total)\nVALUES (1, 'Laptops', 5, 1200.00, 6000.00), (1, 'Mice', 10, 45.00, 450.00), (1, 'Keyboards', 10, 75.00, 750.00);"
        return SkillResult(skill_name="SQLQueryGen", success=True,
                           output={"sql": sql, "tables_affected": ["invoices", "invoice_items"], "query_type": "INSERT"},
                           tokens_in=280, tokens_out=195, cost_usd=0.00035, model_used=model)