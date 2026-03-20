"""Notification service for creating notifications."""
from core.database import db
from models.notification import Notification


async def create_notification_for_users(user_names: list, notification_type: str, title: str, message: str, product_id: str = "", link_panel: str = ""):
    """Create notifications for users by their display name."""
    if not user_names:
        return
    product_name = ""
    if product_id:
        prod = await db.products.find_one({"id": product_id}, {"_id": 0})
        if prod:
            product_name = prod.get("name", "")
    
    # Find user IDs by name
    for name in user_names:
        user_doc = await db.users.find_one({"name": name}, {"_id": 0})
        if user_doc:
            notif = Notification(
                user_id=user_doc["id"],
                type=notification_type,
                title=title,
                message=message,
                product_id=product_id,
                product_name=product_name,
                link_panel=link_panel,
            )
            await db.notifications.insert_one(notif.model_dump())
