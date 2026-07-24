from fastapi import APIRouter, HTTPException
from typing import Optional
from app.core.orchestration.task_store import get_task_store
from app.core.feedback.feedback_engine import get_feedback_engine

router = APIRouter()

@router.get("/")
async def list_executions(task_id: Optional[str] = None, limit: int = 50):
    store = get_task_store()
    if task_id:
        task = store.get_task(task_id)
        if not task:
            raise HTTPException(status_code=404, detail="Task not found")
        return task.get("executions", [])
    return store.list_tasks(limit=limit)

@router.get("/analytics")
async def get_analytics():
    store = get_task_store()
    tasks = store.list_tasks(limit=1000)
    total_cost = sum(t.get("total_cost_usd", 0) for t in tasks)
    total_tokens = sum(t.get("total_tokens", 0) for t in tasks)
    completed = [t for t in tasks if t.get("status") == "done"]
    avg_latency = sum(t.get("total_latency_ms", 0) for t in completed) / max(len(completed), 1)
    feedback = get_feedback_engine()
    stats = feedback.get_stats()
    return {
        "total_tasks": len(tasks), "completed_tasks": len(completed),
        "total_cost_usd": round(total_cost, 6), "total_tokens": total_tokens,
        "avg_latency_ms": round(avg_latency), **stats,
    }