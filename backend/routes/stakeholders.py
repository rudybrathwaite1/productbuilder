"""Stakeholder routes."""
from fastapi import APIRouter, Query, HTTPException, Depends
from core.database import db
from core.auth import get_current_user
from models.stakeholder import Stakeholder, StakeholderCreate, StakeholderUpdate
from models.common import ReorderRequest

router = APIRouter()


@router.get("/stakeholders")
async def get_stakeholders(product_id: str = Query(None)):
    pf = {"product_id": product_id} if product_id else {}
    return await db.stakeholders.find(pf, {"_id": 0}).sort("order", 1).to_list(100)


@router.post("/stakeholders")
async def create_stakeholder(data: StakeholderCreate):
    pf = {"product_id": data.product_id, "type": data.type} if data.product_id else {"type": data.type}
    count = await db.stakeholders.count_documents(pf)
    s = Stakeholder(**data.model_dump(), order=count)
    await db.stakeholders.insert_one(s.model_dump())
    return s


@router.patch("/stakeholders/{sid}")
async def update_stakeholder(sid: str, update: StakeholderUpdate):
    d = {k: v for k, v in update.model_dump().items() if v is not None}
    if not d:
        raise HTTPException(status_code=400, detail="No fields")
    result = await db.stakeholders.find_one_and_update({"id": sid}, {"$set": d}, return_document=True, projection={"_id": 0})
    if not result:
        raise HTTPException(status_code=404, detail="Not found")
    return result


@router.delete("/stakeholders/{sid}")
async def delete_stakeholder(sid: str):
    r = await db.stakeholders.delete_one({"id": sid})
    if r.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Not found")
    return {"status": "deleted"}


@router.post("/stakeholders/reorder")
async def reorder_stakeholders(data: ReorderRequest):
    for item in data.items:
        await db.stakeholders.update_one({"id": item.id}, {"$set": {"order": item.order}})
    return {"status": "ok"}


# ─── Import Global Stakeholders into a Product ───

@router.post("/stakeholders/import-global")
async def import_global_stakeholders(data: dict, user: dict = Depends(get_current_user)):
    """Import selected global stakeholders into a product. Body: {product_id, stakeholder_ids: [...]}"""
    product_id = data.get("product_id", "")
    stakeholder_ids = data.get("stakeholder_ids", [])
    if not product_id or not stakeholder_ids:
        raise HTTPException(status_code=400, detail="product_id and stakeholder_ids required")
    
    imported = []
    for sid in stakeholder_ids:
        gs = await db.global_stakeholders.find_one({"id": sid}, {"_id": 0})
        if not gs:
            continue
        # Check if already exists in product by name
        existing = await db.stakeholders.find_one({"product_id": product_id, "name": gs["name"]}, {"_id": 0})
        if existing:
            continue
        last_order = await db.stakeholders.find_one({"product_id": product_id}, sort=[("order", -1)])
        next_order = (last_order.get("order", 0) if last_order else 0) + 1
        new_s = Stakeholder(
            product_id=product_id,
            name=gs["name"],
            position=gs.get("position", ""),
            type=gs.get("type", "business"),
            order=next_order,
        )
        await db.stakeholders.insert_one(new_s.model_dump())
        imported.append(new_s.model_dump())
    
    return {"imported": len(imported), "stakeholders": imported}
