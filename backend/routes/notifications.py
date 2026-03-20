"""Notification routes."""
from fastapi import APIRouter, Depends, HTTPException
from datetime import datetime, timezone, timedelta
from core.database import db
from core.auth import get_current_user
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
    return {"status": "read"}


@router.post("/notifications/mark-all-read")
async def mark_all_read(user: dict = Depends(get_current_user)):
    """Mark all notifications as read for the current user."""
    await db.notifications.update_many(
        {"user_id": user["id"], "is_read": False},
        {"$set": {"is_read": True}}
    )
    return {"status": "all_read"}


@router.delete("/notifications/{nid}")
async def delete_notification(nid: str, user: dict = Depends(get_current_user)):
    """Delete a notification."""
    result = await db.notifications.delete_one({"id": nid, "user_id": user["id"]})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Notification not found")
    return {"status": "deleted"}


# ─── Deadline Notification Check ───

@router.post("/notifications/check-deadlines")
async def check_deadline_notifications(user: dict = Depends(get_current_user)):
    """Check for approaching deadlines and create notifications if not already sent."""
    user_name = user.get("name", "")
    user_id = user.get("id", "")
    now = datetime.now(timezone.utc)
    three_days = now + timedelta(days=3)
    
    # Get user's products
    if user.get("role") == "admin":
        products = await db.products.find({}, {"_id": 0}).to_list(500)
    else:
        assignments = await db.user_products.find({"user_id": user_id}, {"_id": 0}).to_list(100)
        product_ids = [a["product_id"] for a in assignments]
        products = await db.products.find({"id": {"$in": product_ids}}, {"_id": 0}).to_list(100)
    
    product_map = {p["id"]: p["name"] for p in products}
    pids = list(product_map.keys())
    created = 0
    
    # Check requirements
    reqs = await db.requirements.find({"product_id": {"$in": pids}, "due_date": {"$ne": ""}}, {"_id": 0}).to_list(500)
    for r in reqs:
        assigned = r.get("assigned_to", [])
        if isinstance(assigned, str):
            assigned = [assigned] if assigned else []
        if user_name not in assigned:
            continue
        try:
            due = datetime.fromisoformat(r["due_date"]).replace(tzinfo=timezone.utc)
        except Exception:
            continue
        if now.date() <= due.date() <= three_days.date():
            # Check if notification already exists for this item + user
            exists = await db.notifications.find_one({
                "user_id": user_id, 
                "type": "deadline",
                "title": {"$regex": "^Deadline"},
                "message": {"$regex": r["id"][:8]}
            })
            if not exists:
                days_left = (due.date() - now.date()).days
                urgency = "tomorrow" if days_left <= 1 else f"in {days_left} days"
                notif = Notification(
                    user_id=user_id, type="deadline",
                    title="Deadline Approaching",
                    message=f'Requirement "{r["title"]}" is due {urgency} ({r["due_date"]})',
                    product_id=r.get("product_id", ""),
                    product_name=product_map.get(r.get("product_id", ""), ""),
                    link_panel="tobe-enhancements",
                )
                await db.notifications.insert_one(notif.model_dump())
                created += 1
    
    # Check UAT items
    uats = await db.uat.find({"product_id": {"$in": pids}, "due_date": {"$ne": ""}}, {"_id": 0}).to_list(500)
    for u in uats:
        assigned = u.get("assigned_to", [])
        if isinstance(assigned, str):
            assigned = [assigned] if assigned else []
        if user_name not in assigned:
            continue
        try:
            due = datetime.fromisoformat(u["due_date"]).replace(tzinfo=timezone.utc)
        except Exception:
            continue
        if now.date() <= due.date() <= three_days.date():
            exists = await db.notifications.find_one({
                "user_id": user_id,
                "type": "deadline",
                "title": {"$regex": "^Deadline"},
                "message": {"$regex": u["id"][:8]}
            })
            if not exists:
                days_left = (due.date() - now.date()).days
                urgency = "tomorrow" if days_left <= 1 else f"in {days_left} days"
                notif = Notification(
                    user_id=user_id, type="deadline",
                    title="Deadline Approaching",
                    message=f'UAT item "{u["title"]}" is due {urgency} ({u["due_date"]})',
                    product_id=u.get("product_id", ""),
                    product_name=product_map.get(u.get("product_id", ""), ""),
                    link_panel="uat",
                )
                await db.notifications.insert_one(notif.model_dump())
                created += 1
    
    return {"checked": True, "notifications_created": created}
