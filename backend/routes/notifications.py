"""Notification routes."""
from fastapi import APIRouter, Depends, HTTPException
from datetime import datetime, timezone, timedelta
from core.database import db
from core.auth import get_current_user
from core.ws_manager import manager
from core.deadline_scanner import scan_deadlines
from models.notification import Notification

router = APIRouter()


@router.get("/notifications")
async def get_notifications(user: dict = Depends(get_current_user)):
    """Get notifications for the current user."""
    notifs = await db.notifications.find(
        {"user_id": user["id"]},
        {"_id": 0}
    ).sort("created_at", -1).to_list(50)
    return notifs


@router.get("/notifications/unread-count")
async def get_unread_count(user: dict = Depends(get_current_user)):
    """Get count of unread notifications."""
    count = await db.notifications.count_documents({"user_id": user["id"], "is_read": False})
    return {"count": count}


@router.patch("/notifications/{nid}/read")
async def mark_notification_read(nid: str, user: dict = Depends(get_current_user)):
    """Mark a single notification as read."""
    result = await db.notifications.update_one(
        {"id": nid, "user_id": user["id"]},
        {"$set": {"is_read": True}}
    )
    if result.modified_count == 0:
        raise HTTPException(status_code=404, detail="Notification not found")
    # Push updated count via WebSocket
    count = await db.notifications.count_documents({"user_id": user["id"], "is_read": False})
    await manager.send_to_user(user["id"], {"type": "unread_count", "count": count})
    return {"status": "read"}


@router.post("/notifications/mark-all-read")
async def mark_all_read(user: dict = Depends(get_current_user)):
    """Mark all notifications as read for the current user."""
    await db.notifications.update_many(
        {"user_id": user["id"], "is_read": False},
        {"$set": {"is_read": True}}
    )
    # Push updated count via WebSocket
    await manager.send_to_user(user["id"], {"type": "unread_count", "count": 0})
    return {"status": "all_read"}


@router.delete("/notifications/{nid}")
async def delete_notification(nid: str, user: dict = Depends(get_current_user)):
    """Delete a notification."""
    notif = await db.notifications.find_one({"id": nid, "user_id": user["id"]})
    if not notif:
        raise HTTPException(status_code=404, detail="Notification not found")
    await db.notifications.delete_one({"id": nid, "user_id": user["id"]})
    # Push updated count via WebSocket
    count = await db.notifications.count_documents({"user_id": user["id"], "is_read": False})
    await manager.send_to_user(user["id"], {"type": "unread_count", "count": count})
    return {"status": "deleted"}


# ─── Deadline Notification Check ───

@router.post("/notifications/check-deadlines")
async def check_deadline_notifications(user: dict = Depends(get_current_user)):
    """Trigger a deadline scan. The background scanner also runs every 15 minutes."""
    created = await scan_deadlines()
    return {"checked": True, "notifications_created": created}
