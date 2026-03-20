"""Pain Point routes."""
from fastapi import APIRouter, Query, HTTPException
from core.database import db
from models.painpoint import PainPoint, PainPointCreate, PainPointUpdate

router = APIRouter()


@router.get("/painpoints")
async def get_painpoints(product_id: str = Query(None)):
    pf = {"product_id": product_id} if product_id else {}
    items = await db.painpoints.find(pf, {"_id": 0}).sort("order", 1).to_list(100)
    return items


@router.post("/painpoints")
async def create_painpoint(data: PainPointCreate):
    pf = {"product_id": data.product_id} if data.product_id else {}
    count = await db.painpoints.count_documents(pf)
    point = PainPoint(title=data.title, description=data.description, product_id=data.product_id, order=count)
    await db.painpoints.insert_one(point.model_dump())
    return point


@router.patch("/painpoints/{pid}")
async def update_painpoint(pid: str, update: PainPointUpdate):
    d = {k: v for k, v in update.model_dump().items() if v is not None}
    if not d:
        raise HTTPException(status_code=400, detail="No fields")
    result = await db.painpoints.find_one_and_update({"id": pid}, {"$set": d}, return_document=True, projection={"_id": 0})
    if not result:
        raise HTTPException(status_code=404, detail="Not found")
    return result


@router.delete("/painpoints/{pid}")
async def delete_painpoint(pid: str):
    r = await db.painpoints.delete_one({"id": pid})
    if r.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Not found")
    return {"status": "deleted"}
