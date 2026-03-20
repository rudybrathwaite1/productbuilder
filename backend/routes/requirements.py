"""Requirements routes."""
from fastapi import APIRouter, Query, HTTPException, Depends
from typing import List
from core.database import db
from core.auth import get_current_user
from models.requirement import Requirement, RequirementCreate, RequirementUpdate, RequirementComment, RequirementCommentCreate
from services.notification_service import create_notification_for_users

router = APIRouter()


@router.get("/requirements")
async def get_requirements(product_id: str = Query(None)):
    pf = {"product_id": product_id} if product_id else {}
    return await db.requirements.find(pf, {"_id": 0}).sort([("order", 1), ("created_at", 1)]).to_list(200)


@router.post("/requirements")
async def create_requirement(data: RequirementCreate):
    pf = {"product_id": data.product_id} if data.product_id else {}
    # Get the highest req_number and order for this product, then increment
    last_req = await db.requirements.find_one(pf, sort=[("req_number", -1)])
    next_number = (last_req.get("req_number", 0) if last_req else 0) + 1
    last_order = await db.requirements.find_one(pf, sort=[("order", -1)])
    next_order = (last_order.get("order", 0) if last_order else 0) + 1
    req = Requirement(req_number=next_number, order=next_order, **data.model_dump())
    await db.requirements.insert_one(req.model_dump())
    # Notify assigned users
    if data.assigned_to:
        await create_notification_for_users(
            data.assigned_to, "assignment",
            "New Requirement Assigned",
            f'You were assigned to requirement "{data.title}"' + (f' (due {data.due_date})' if data.due_date else ''),
            product_id=data.product_id, link_panel="tobe-enhancements"
        )
    return req


@router.post("/requirements/reorder")
async def reorder_requirements(data: dict):
    """Reorder requirements by swapping two items"""
    req_id = data.get("id")
    direction = data.get("direction")  # "up" or "down"
    
    if not req_id or direction not in ["up", "down"]:
        raise HTTPException(status_code=400, detail="Invalid parameters")
    
    # Get current requirement
    current = await db.requirements.find_one({"id": req_id}, {"_id": 0})
    if not current:
        raise HTTPException(status_code=404, detail="Requirement not found")
    
    current_order = current.get("order", 0)
    product_id = current.get("product_id", "")
    pf = {"product_id": product_id} if product_id else {}
    
    # Find the adjacent requirement WITHIN THE SAME PRODUCT
    if direction == "up":
        adjacent = await db.requirements.find_one(
            {**pf, "order": {"$lt": current_order}},
            sort=[("order", -1)],
            projection={"_id": 0}
        )
    else:  # down
        adjacent = await db.requirements.find_one(
            {**pf, "order": {"$gt": current_order}},
            sort=[("order", 1)],
            projection={"_id": 0}
        )
    
    if not adjacent:
        return {"status": "no_change", "message": "Already at boundary"}
    
    # Swap order values only
    adjacent_order = adjacent.get("order", 0)
    await db.requirements.update_one({"id": req_id}, {"$set": {"order": adjacent_order}})
    await db.requirements.update_one({"id": adjacent["id"]}, {"$set": {"order": current_order}})
    
    # Re-number all items sequentially within this product
    all_reqs = await db.requirements.find(pf, {"_id": 0}).sort("order", 1).to_list(500)
    for idx, r in enumerate(all_reqs, 1):
        if r.get("req_number") != idx:
            await db.requirements.update_one({"id": r["id"]}, {"$set": {"req_number": idx}})
    
    return {"status": "reordered"}


@router.patch("/requirements/{rid}")
async def update_requirement(rid: str, update: RequirementUpdate):
    d = {k: v for k, v in update.model_dump().items() if v is not None}
    if not d:
        raise HTTPException(status_code=400, detail="No fields")
    # Get old data to check for new assignees
    old = await db.requirements.find_one({"id": rid}, {"_id": 0})
    result = await db.requirements.find_one_and_update({"id": rid}, {"$set": d}, return_document=True, projection={"_id": 0})
    if not result:
        raise HTTPException(status_code=404, detail="Not found")
    # Notify newly assigned users
    if "assigned_to" in d and old:
        old_assigned = set(old.get("assigned_to", []) if isinstance(old.get("assigned_to"), list) else [old.get("assigned_to", "")] if old.get("assigned_to") else [])
        new_assigned = set(d["assigned_to"]) if isinstance(d["assigned_to"], list) else {d["assigned_to"]} if d["assigned_to"] else set()
        newly_added = new_assigned - old_assigned
        if newly_added:
            title_text = result.get("title", "a requirement")
            due_text = f' (due {result.get("due_date")})' if result.get("due_date") else ""
            await create_notification_for_users(
                list(newly_added), "assignment",
                "Requirement Assigned",
                f'You were assigned to requirement "{title_text}"{due_text}',
                product_id=result.get("product_id", ""), link_panel="tobe-enhancements"
            )
    return result


@router.delete("/requirements/{rid}")
async def delete_requirement(rid: str):
    r = await db.requirements.delete_one({"id": rid})
    if r.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Not found")
    # Also delete associated comments
    await db.requirement_comments.delete_many({"requirement_id": rid})
    return {"status": "deleted"}


# Requirement Comments
@router.get("/requirements/{rid}/comments")
async def get_requirement_comments(rid: str):
    return await db.requirement_comments.find({"requirement_id": rid}, {"_id": 0}).sort("created_at", 1).to_list(100)


@router.post("/requirements/{rid}/comments")
async def create_requirement_comment(rid: str, data: RequirementCommentCreate):
    # Verify requirement exists
    existing = await db.requirements.find_one({"id": rid}, {"_id": 0})
    if not existing:
        raise HTTPException(status_code=404, detail="Requirement not found")
    comment = RequirementComment(requirement_id=rid, **data.model_dump())
    await db.requirement_comments.insert_one(comment.model_dump())
    return comment


@router.delete("/requirements/comments/{cid}")
async def delete_requirement_comment(cid: str):
    r = await db.requirement_comments.delete_one({"id": cid})
    if r.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Not found")
    return {"status": "deleted"}
