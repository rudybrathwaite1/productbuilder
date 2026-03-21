"""WebSocket route for real-time notifications."""
import jwt
from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Query
from core.config import JWT_SECRET, JWT_ALGORITHM
from core.database import db
from core.ws_manager import manager

router = APIRouter()


@router.websocket("/ws/notifications")
async def ws_notifications(websocket: WebSocket, token: str = Query(None)):
    """WebSocket endpoint for real-time notification updates."""
    if not token:
        await websocket.close(code=4001, reason="Token required")
        return
    try:
        payload = jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])
        user_id = payload["user_id"]
        user = await db.users.find_one({"id": user_id}, {"_id": 0})
        if not user:
            await websocket.close(code=4001, reason="User not found")
            return
    except (jwt.ExpiredSignatureError, jwt.InvalidTokenError):
        await websocket.close(code=4001, reason="Invalid token")
        return

    await manager.connect(user_id, websocket)
    try:
        # Send initial unread count
        count = await db.notifications.count_documents({"user_id": user_id, "is_read": False})
        await websocket.send_json({"type": "unread_count", "count": count})
        # Keep connection alive, listen for pings
        while True:
            data = await websocket.receive_text()
            if data == "ping":
                await websocket.send_text("pong")
    except WebSocketDisconnect:
        manager.disconnect(user_id, websocket)
    except Exception:
        manager.disconnect(user_id, websocket)
