"""Background task to scan deadlines and create real-time notifications."""
import asyncio
import logging
from datetime import datetime, timezone, timedelta
from core.database import db
from core.ws_manager import manager
from models.notification import Notification

logger = logging.getLogger(__name__)

SCAN_INTERVAL_SECONDS = 900  # 15 minutes
THRESHOLDS = [7, 3, 1]  # Days before deadline


def _urgency_label(days: int) -> str:
    if days <= 0:
        return "today"
    if days == 1:
        return "tomorrow"
    return f"in {days} days"


async def _get_product_recipients(product_id: str) -> list:
    """Get user IDs of admins, PMs, and assigned users for a product."""
    recipients = set()
    # Admins always get notified
    admins = await db.users.find({"role": "admin"}, {"_id": 0, "id": 1}).to_list(100)
    for a in admins:
        recipients.add(a["id"])
    # Product managers
    pms = await db.users.find({"role": "product_manager"}, {"_id": 0, "id": 1}).to_list(100)
    for p in pms:
        recipients.add(p["id"])
    # Users assigned to this product
    assignments = await db.user_products.find({"product_id": product_id}, {"_id": 0, "user_id": 1}).to_list(500)
    for a in assignments:
        recipients.add(a["user_id"])
    return list(recipients)


async def _get_user_ids_by_names(names: list) -> list:
    """Convert a list of user display names to user IDs."""
    if not names:
        return []
    users = await db.users.find({"name": {"$in": names}}, {"_id": 0, "id": 1}).to_list(100)
    return [u["id"] for u in users]


async def _create_and_push(user_id: str, item_type: str, item_title: str,
                           days_left: int, due_str: str, product_id: str,
                           product_name: str, link_panel: str, item_id: str):
    """Create a notification and push via WebSocket if not already sent."""
    dedup_key = f"{item_id}_{days_left}"
    exists = await db.notifications.find_one({
        "user_id": user_id,
        "type": "deadline",
        "metadata.dedup_key": dedup_key,
    })
    if exists:
        return False

    urgency = _urgency_label(days_left)
    notif = Notification(
        user_id=user_id,
        type="deadline",
        title=f"{item_type} Due {urgency.title()}",
        message=f'"{item_title}" is due {urgency} ({due_str})',
        product_id=product_id,
        product_name=product_name,
        link_panel=link_panel,
    )
    doc = notif.model_dump()
    doc["metadata"] = {"dedup_key": dedup_key}
    await db.notifications.insert_one(doc)

    # Push real-time update via WebSocket
    count = await db.notifications.count_documents({"user_id": user_id, "is_read": False})
    await manager.send_to_user(user_id, {
        "type": "unread_count",
        "count": count,
        "latest": {
            "id": notif.id,
            "title": notif.title,
            "message": notif.message,
            "type": notif.type,
            "product_name": product_name,
            "created_at": notif.created_at,
        },
    })
    return True


async def scan_deadlines():
    """Scan milestones, requirements, and UAT items for approaching deadlines."""
    now = datetime.now(timezone.utc)
    products = await db.products.find({}, {"_id": 0}).to_list(500)
    product_map = {p["id"]: p["name"] for p in products}
    created = 0

    for pid, pname in product_map.items():
        recipients = await _get_product_recipients(pid)

        # --- Milestones (use target_end) ---
        milestones = await db.milestones.find(
            {"product_id": pid, "target_end": {"$ne": ""}, "status": {"$ne": "Completed"}},
            {"_id": 0}
        ).to_list(500)
        for ms in milestones:
            try:
                due = datetime.fromisoformat(ms["target_end"]).replace(tzinfo=timezone.utc)
            except Exception:
                continue
            days_left = (due.date() - now.date()).days
            if days_left < 0:
                continue
            for threshold in THRESHOLDS:
                if days_left <= threshold:
                    for uid in recipients:
                        ok = await _create_and_push(
                            uid, "Milestone", ms["title"], days_left,
                            ms["target_end"], pid, pname, "milestones", ms["id"]
                        )
                        if ok:
                            created += 1
                    break  # Only fire the tightest threshold

        # --- Requirements (use due_date) ---
        reqs = await db.requirements.find(
            {"product_id": pid, "due_date": {"$ne": ""}, "status": {"$nin": ["Completed", "Done"]}},
            {"_id": 0}
        ).to_list(500)
        for req in reqs:
            try:
                due = datetime.fromisoformat(req["due_date"]).replace(tzinfo=timezone.utc)
            except Exception:
                continue
            days_left = (due.date() - now.date()).days
            if days_left < 0:
                continue
            # Determine who to notify: assigned users + product admins/PMs
            assigned_names = req.get("assigned_to", [])
            if isinstance(assigned_names, str):
                assigned_names = [assigned_names] if assigned_names else []
            assigned_ids = await _get_user_ids_by_names(assigned_names)
            notify_ids = list(set(assigned_ids) | set(recipients))
            for threshold in THRESHOLDS:
                if days_left <= threshold:
                    for uid in notify_ids:
                        ok = await _create_and_push(
                            uid, "Requirement", req["title"], days_left,
                            req["due_date"], pid, pname, "tobe-enhancements", req["id"]
                        )
                        if ok:
                            created += 1
                    break

        # --- UAT items (use due_date) ---
        uats = await db.uat.find(
            {"product_id": pid, "due_date": {"$ne": ""}, "status": {"$nin": ["Passed", "Done"]}},
            {"_id": 0}
        ).to_list(500)
        for uat in uats:
            try:
                due = datetime.fromisoformat(uat["due_date"]).replace(tzinfo=timezone.utc)
            except Exception:
                continue
            days_left = (due.date() - now.date()).days
            if days_left < 0:
                continue
            assigned_names = uat.get("assigned_to", [])
            if isinstance(assigned_names, str):
                assigned_names = [assigned_names] if assigned_names else []
            assigned_ids = await _get_user_ids_by_names(assigned_names)
            notify_ids = list(set(assigned_ids) | set(recipients))
            for threshold in THRESHOLDS:
                if days_left <= threshold:
                    for uid in notify_ids:
                        ok = await _create_and_push(
                            uid, "UAT", uat["title"], days_left,
                            uat["due_date"], pid, pname, "uat", uat["id"]
                        )
                        if ok:
                            created += 1
                    break

    return created


async def deadline_scanner_loop():
    """Background loop that runs scan_deadlines periodically."""
    logger.info("Deadline scanner started (interval=%ds)", SCAN_INTERVAL_SECONDS)
    while True:
        try:
            created = await scan_deadlines()
            if created > 0:
                logger.info(f"Deadline scan: {created} new notifications created")
        except Exception as e:
            logger.error(f"Deadline scan error: {e}")
        await asyncio.sleep(SCAN_INTERVAL_SECONDS)
