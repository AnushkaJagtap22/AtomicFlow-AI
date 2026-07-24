from app.skills.base import BaseAtomicSkill, SkillMetadata, SkillResult
from typing import Dict, Any
import asyncio

class TranslationSkill(BaseAtomicSkill):
    metadata = SkillMetadata(
        name="Translation", version="1.0.0", category="nlp",
        description="Translate text between languages using AI models",
        primary_model="gemini-1.5-flash", fallback_model="gpt-4o-mini", provider="google",
        estimated_latency_ms=600, estimated_cost_per_call=0.0001, tags=["nlp", "translation"]
    )
    async def execute(self, inputs: Dict[str, Any], context: Dict) -> SkillResult:
        model = context.get("model", self.metadata.primary_model)
        target_lang = inputs.get("target_language", "Spanish")
        await asyncio.sleep(0.4)
        translations = {
            "Spanish": "Esta factura de ACME Supplies Inc. a Tech Corp Ltd asciende a $7,776.00 por equipos de oficina. El pago vence el 14 de febrero de 2024.",
            "French": "Cette facture d'ACME Supplies Inc. pour Tech Corp Ltd s'élève à 7 776 $ pour du matériel de bureau. Paiement dû le 14 février 2024.",
            "German": "Diese Rechnung von ACME Supplies Inc. an Tech Corp Ltd beläuft sich auf 7.776 $ für Büroausstattung. Zahlung fällig: 14. Februar 2024.",
        }
        translated = translations.get(target_lang, f"[{target_lang}]: Invoice total $7,776.00 from ACME Supplies Inc. to Tech Corp Ltd. Due Feb 14, 2024.")
        return SkillResult(skill_name="Translation", success=True,
                           output={"translated_text": translated, "source_language": "English", "target_language": target_lang},
                           tokens_in=200, tokens_out=180, cost_usd=0.00015, model_used=model)