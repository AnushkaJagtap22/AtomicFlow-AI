from fastapi import APIRouter, BackgroundTasks, HTTPException
from pydantic import BaseModel
from typing import Optional
from app.core.orchestration.task_store import get_task_store
from app.core.orchestration.engine import run_task_pipeline

router = APIRouter()

class TaskConstraints(BaseModel):
    budget_usd: Optional[float] = 0.10
    latency_target_ms: Optional[int] = 10000
    quality_priority: Optional[float] = 0.5

class CreateTaskRequest(BaseModel):
    input: str
    constraints: Optional[TaskConstraints] = None

@router.post("", status_code=201)
async def create_task(request: CreateTaskRequest, background_tasks: BackgroundTasks):
    store = get_task_store()
    constraints = request.constraints.model_dump() if request.constraints else {}
    task = store.create_task(request.input, constraints)
    background_tasks.add_task(run_task_pipeline, task["id"], request.input, constraints)
    return {"task_id": task["id"], "status": "pending", "ws_url": f"/ws/tasks/{task['id']}"}

@router.get("/{task_id}")
async def get_task(task_id: str):
    store = get_task_store()
    task = store.get_task(task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return task

@router.get("")
async def list_tasks(limit: int = 20):
    store = get_task_store()
    return {"tasks": store.list_tasks(limit=limit)}

@router.get("/{task_id}/dag")
async def get_dag(task_id: str):
    store = get_task_store()
    task = store.get_task(task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return {"dag": task.get("dag"), "task_id": task_id}