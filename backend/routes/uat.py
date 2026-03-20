"""UAT routes."""
from fastapi import APIRouter, Query, HTTPException
from datetime import datetime, timezone
from core.database import db
from models.uat import UATItem, UATItemCreate, UATItemUpdate
from services.notification_service import create_notification_for_users

router = APIRouter()


@router.get("/uat")
async def get_uat(product_id: str = Query(None)):
    pf = {"product_id": product_id} if product_id else {}
    return await db.uat.find(pf, {"_id": 0}).sort([("order", 1), ("created_at", 1)]).to_list(200)


@router.post("/uat")
async def create_uat(data: UATItemCreate):
    pf = {"product_id": data.product_id} if data.product_id else {}
    last_order = await db.uat.find_one(pf, sort=[("order", -1)])
    next_order = (last_order.get("order", 0) if last_order else 0) + 1
    last_num = await db.uat.find_one(pf, sort=[("uat_number", -1)])
    next_number = (last_num.get("uat_number", 0) if last_num else 0) + 1
    item = UATItem(order=next_order, uat_number=next_number, **data.model_dump())
    await db.uat.insert_one(item.model_dump())
    # Notify assigned users
    if data.assigned_to:
        await create_notification_for_users(
            data.assigned_to, "assignment",
            "New UAT Item Assigned",
            f'You were assigned to UAT item "{data.title}"' + (f' (due {data.due_date})' if data.due_date else ''),
            product_id=data.product_id, link_panel="uat"
        )
    return item


@router.post("/uat/reorder")
async def reorder_uat(data: dict):
    item_id = data.get("id")
    direction = data.get("direction")
    if not item_id or direction not in ["up", "down"]:
        raise HTTPException(status_code=400, detail="Invalid parameters")
    current = await db.uat.find_one({"id": item_id}, {"_id": 0})
    if not current:
        raise HTTPException(status_code=404, detail="UAT item not found")
    current_order = current.get("order", 0)
    product_id = current.get("product_id", "")
    pf = {"product_id": product_id} if product_id else {}
    
    if direction == "up":
        adjacent = await db.uat.find_one(
            {**pf, "order": {"$lt": current_order}},
            sort=[("order", -1)],
            projection={"_id": 0}
        )
    else:
        adjacent = await db.uat.find_one(
            {**pf, "order": {"$gt": current_order}},
            sort=[("order", 1)],
            projection={"_id": 0}
        )
    if not adjacent:
        return {"status": "no_change", "message": "Already at boundary"}
    adjacent_order = adjacent.get("order", 0)
    await db.uat.update_one({"id": item_id}, {"$set": {"order": adjacent_order}})
    await db.uat.update_one({"id": adjacent["id"]}, {"$set": {"order": current_order}})
    
    # Re-number all items sequentially within this product
    all_items = await db.uat.find(pf, {"_id": 0}).sort("order", 1).to_list(500)
    for idx, item in enumerate(all_items, 1):
        if item.get("uat_number") != idx:
            await db.uat.update_one({"id": item["id"]}, {"$set": {"uat_number": idx}})
    
    return {"status": "reordered"}


@router.patch("/uat/{uid}")
async def update_uat(uid: str, update: UATItemUpdate):
    d = {k: v for k, v in update.model_dump().items() if v is not None}
    if not d:
        raise HTTPException(status_code=400, detail="No fields")
    if "tester_name" in d and d["tester_name"]:
        d["tested_at"] = datetime.now(timezone.utc).isoformat()
    old = await db.uat.find_one({"id": uid}, {"_id": 0})
    result = await db.uat.find_one_and_update({"id": uid}, {"$set": d}, return_document=True, projection={"_id": 0})
    if not result:
        raise HTTPException(status_code=404, detail="Not found")
    # Notify newly assigned users
    if "assigned_to" in d and old:
        old_assigned = set(old.get("assigned_to", []) if isinstance(old.get("assigned_to"), list) else [old.get("assigned_to", "")] if old.get("assigned_to") else [])
        new_assigned = set(d["assigned_to"]) if isinstance(d["assigned_to"], list) else {d["assigned_to"]} if d["assigned_to"] else set()
        newly_added = new_assigned - old_assigned
        if newly_added:
            title_text = result.get("title", "a UAT item")
            due_text = f' (due {result.get("due_date")})' if result.get("due_date") else ""
            await create_notification_for_users(
                list(newly_added), "assignment",
                "UAT Item Assigned",
                f'You were assigned to UAT item "{title_text}"{due_text}',
                product_id=result.get("product_id", ""), link_panel="uat"
            )
    return result


@router.delete("/uat/{uid}")
async def delete_uat(uid: str):
    r = await db.uat.delete_one({"id": uid})
    if r.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Not found")
    return {"status": "deleted"}
