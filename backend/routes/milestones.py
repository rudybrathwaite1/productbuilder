"""Milestone routes."""
from fastapi import APIRouter, Query, HTTPException
from core.database import db
from models.milestone import Milestone, MilestoneCreate, MilestoneUpdate
from models.common import ReorderRequest

router = APIRouter()


@router.get("/milestones")
async def get_milestones(product_id: str = Query(None)):
    pf = {"product_id": product_id} if product_id else {}
    return await db.milestones.find(pf, {"_id": 0}).sort("order", 1).to_list(100)


@router.post("/milestones")
async def create_milestone(data: MilestoneCreate):
    pf = {"product_id": data.product_id} if data.product_id else {}
    count = await db.milestones.count_documents(pf)
    m = Milestone(**data.model_dump(), order=count)
    await db.milestones.insert_one(m.model_dump())
    return m


@router.patch("/milestones/{mid}")
async def update_milestone(mid: str, update: MilestoneUpdate):
    d = {k: v for k, v in update.model_dump().items() if v is not None}
    if not d:
        raise HTTPException(status_code=400, detail="No fields")
    result = await db.milestones.find_one_and_update({"id": mid}, {"$set": d}, return_document=True, projection={"_id": 0})
    if not result:
        raise HTTPException(status_code=404, detail="Not found")
    return result


@router.delete("/milestones/{mid}")
async def delete_milestone(mid: str):
    r = await db.milestones.delete_one({"id": mid})
    if r.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Not found")
    return {"status": "deleted"}


@router.post("/milestones/reorder")
async def reorder_milestones(data: ReorderRequest):
    for item in data.items:
        await db.milestones.update_one({"id": item.id}, {"$set": {"order": item.order}})
    return {"status": "ok"}
