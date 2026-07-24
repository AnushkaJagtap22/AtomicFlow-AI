from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from app.core.streaming.ws_manager import get_ws_manager
import asyncio

router = APIRouter()

@router.websocket("/tasks/{task_id}")
async def websocket_task_stream(websocket: WebSocket, task_id: str):
    manager = get_ws_manager()
    await manager.connect(task_id, websocket)
    try:
        await websocket.send_json({"type": "connected", "task_id": task_id})
        while True:
            try:
                data = await asyncio.wait_for(websocket.receive_text(), timeout=30.0)
                if data == "ping":
                    await websocket.send_json({"type": "pong"})
            except asyncio.TimeoutError:
                await websocket.send_json({"type": "heartbeat"})
    except WebSocketDisconnect:
        manager.disconnect(task_id, websocket)
    except Exception:
        manager.disconnect(task_id, websocket)