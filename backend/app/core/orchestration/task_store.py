from typing import Dict, List, Optional
from datetime import datetime
import uuid

_store = None

class InMemoryTaskStore:
    def __init__(self):
        self._tasks: Dict[str, dict] = {}

    def create_task(self, raw_input: str, constraints: dict = None) -> dict:
        task_id = str(uuid.uuid4())
        task = {"id": task_id, "raw_input": raw_input, "status": "pending",
                "constraints": constraints or {}, "intent": None, "dag": None,
                "executions": [], "result": None, "error": None,
                "total_cost_usd": 0.0, "total_tokens": 0, "total_latency_ms": 0,
                "created_at": datetime.utcnow().isoformat(), "completed_at": None}
        self._tasks[task_id] = task
        return task

    def get_task(self, task_id: str) -> Optional[dict]:
        return self._tasks.get(task_id)

    def update_task(self, task_id: str, updates: dict):
        if task_id in self._tasks:
            self._tasks[task_id].update(updates)

    def list_tasks(self, limit: int = 50) -> List[dict]:
        tasks = sorted(self._tasks.values(), key=lambda t: t["created_at"], reverse=True)
        return tasks[:limit]

    def add_execution(self, task_id: str, execution: dict):
        if task_id in self._tasks:
            self._tasks[task_id]["executions"].append(execution)

def get_task_store() -> InMemoryTaskStore:
    global _store
    if _store is None:
        _store = InMemoryTaskStore()
    return _store