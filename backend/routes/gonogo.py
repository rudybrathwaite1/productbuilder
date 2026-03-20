"""Go/No-Go routes."""
from fastapi import APIRouter, Query, HTTPException
from datetime import datetime, timezone
from core.database import db
from models.gonogo import GoNoGoVote, GoNoGoVoteCreate, GoNoGoVoteUpdate

router = APIRouter()


@router.get("/gonogo")
async def get_gonogo(product_id: str = Query(None)):
    pf = {"product_id": product_id} if product_id else {}
    return await db.gonogo.find(pf, {"_id": 0}).sort("created_at", -1).to_list(100)


@router.post("/gonogo")
async def create_gonogo(data: GoNoGoVoteCreate):
    pf = {"stakeholder_id": data.stakeholder_id}
    if data.product_id:
        pf["product_id"] = data.product_id
    existing = await db.gonogo.find_one(pf, {"_id": 0})
    if existing:
        result = await db.gonogo.find_one_and_update(
            pf,
            {"$set": {"vote": data.vote, "comment": data.comment, "created_at": datetime.now(timezone.utc).isoformat()}},
            return_document=True, projection={"_id": 0}
        )
        return result
    vote = GoNoGoVote(**data.model_dump())
    await db.gonogo.insert_one(vote.model_dump())
    return vote


@router.patch("/gonogo/{vid}")
async def update_gonogo(vid: str, update: GoNoGoVoteUpdate):
    d = {k: v for k, v in update.model_dump().items() if v is not None}
    if not d:
        raise HTTPException(status_code=400, detail="No fields")
    result = await db.gonogo.find_one_and_update({"id": vid}, {"$set": d}, return_document=True, projection={"_id": 0})
    if not result:
        raise HTTPException(status_code=404, detail="Not found")
    return result


@router.delete("/gonogo/{vid}")
async def delete_gonogo(vid: str):
    r = await db.gonogo.delete_one({"id": vid})
    if r.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Not found")
    return {"status": "deleted"}
