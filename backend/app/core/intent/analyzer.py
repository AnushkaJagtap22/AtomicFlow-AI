from typing import Dict, List, Any
from app.config import get_settings
from app.core.registry.skill_registry import get_global_registry
import structlog

logger = structlog.get_logger()
settings = get_settings()

KEYWORD_SKILL_MAP = {
    "pdf": ["PDFReader"], "document": ["PDFReader"], "invoice": ["PDFReader", "OCR"],
    "ocr": ["OCR"], "image": ["OCR", "ImageCaptioning"], "photo": ["OCR", "ImageCaptioning"],
    "caption": ["ImageCaptioning"], "audio": ["SpeechToText"], "speech": ["SpeechToText"],
    "transcribe": ["SpeechToText"], "summarize": ["Summarization"], "summary": ["Summarization"],
    "translate": ["Translation"], "translation": ["Translation"], "language": ["Translation"],
    "sql": ["SQLQueryGen"], "database": ["SQLQueryGen"], "query": ["SQLQueryGen"],
    "search": ["WebSearch"], "web": ["WebSearch"], "google": ["WebSearch"],
    "code": ["CodeGeneration"], "program": ["CodeGeneration"], "script": ["CodeGeneration"],
    "email": ["EmailSender"], "send": ["EmailSender"],
    "slide": ["SlideGenerator"], "presentation": ["SlideGenerator"],
    "fact": ["FactChecker"], "verify": ["FactChecker"], "check": ["FactChecker"],
    "news": ["WebSearch", "Summarization"], "report": ["Summarization", "EmailSender"],
}

class IntentAnalyzer:
    def __init__(self):
        self.registry = get_global_registry()

    async def analyze(self, user_input: str) -> Dict[str, Any]:
        if settings.has_openai and not settings.DEMO_MODE:
            return await self._llm_analyze(user_input)
        return self._keyword_analyze(user_input)

    def _keyword_analyze(self, text: str) -> Dict[str, Any]:
        text_lower = text.lower()
        required_skills = set()
        for keyword, skills in KEYWORD_SKILL_MAP.items():
            if keyword in text_lower:
                required_skills.update(skills)
        if not required_skills:
            required_skills = {"Summarization"}
        skill_list = list(required_skills)
        return {"skills": skill_list, "confidence": min(0.70 + len(skill_list) * 0.04, 0.98),
                "description": f"Detected {len(skill_list)} capabilities",
                "budget_constraint": settings.DEFAULT_BUDGET_USD, "quality_priority": 0.6, "latency_target": 15000}

    async def _llm_analyze(self, text: str) -> Dict[str, Any]:
        import json
        from langchain_openai import ChatOpenAI
        from langchain_core.messages import HumanMessage, SystemMessage
        available = self.registry.get_all_names()
        llm = ChatOpenAI(model="gpt-4o-mini", api_key=settings.OPENAI_API_KEY)
        system = f"""You are an intent analyzer. Available skills: {', '.join(available)}.\nRespond ONLY with JSON: {{"skills": ["Skill1"], "confidence": 0.95, "description": "brief"}}"""
        response = await llm.ainvoke([SystemMessage(content=system), HumanMessage(content=f"Task: {text}")])
        try:
            result = json.loads(response.content)
            result.update({"budget_constraint": settings.DEFAULT_BUDGET_USD, "quality_priority": 0.6, "latency_target": 15000})
            return result
        except:
            return self._keyword_analyze(text)