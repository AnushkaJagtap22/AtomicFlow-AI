from fastapi import APIRouter
from app.core.feedback.feedback_engine import get_feedback_engine

router = APIRouter()

@router.get("/")
async def get_recommendations(intent: str = "", limit: int = 5):
    engine = get_feedback_engine()
    return {"recommendations": engine.get_recommendations(intent, limit=limit), "intent": intent}

@router.get("/patterns")
async def get_patterns():
    engine = get_feedback_engine()
    return {"patterns": engine.get_all_patterns()}