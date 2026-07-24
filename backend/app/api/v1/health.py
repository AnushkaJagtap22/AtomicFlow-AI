from fastapi import APIRouter
from datetime import datetime
router = APIRouter()

@router.get("/health")
async def health():
    return {"status": "healthy", "timestamp": datetime.utcnow().isoformat(), "service": "AtomicFlow AI", "version": "1.0.0"}

@router.get("/health/ready")
async def ready():
    return {"ready": True}

@router.get("/health/live")
async def live():
    return {"alive": True}