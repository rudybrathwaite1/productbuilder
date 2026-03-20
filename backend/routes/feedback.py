"""Feedback routes."""
from fastapi import APIRouter, Query, HTTPException
from typing import List
from core.database import db
from models.feedback import Feedback, FeedbackCreate, FeedbackUpdate, FeedbackStatusUpdate, Reply, ReplyCreate

router = APIRouter()


@router.post("/feedback", response_model=Feedback)
async def create_feedback(data: FeedbackCreate):
    fb = Feedback(**data.model_dump())
    await db.feedback.insert_one(fb.model_dump())
    return fb


@router.get("/feedback", response_model=List[Feedback])
async def get_feedback(product_id: str = Query(None)):
    pf = {"product_id": product_id} if product_id else {}
    return await db.feedback.find(pf, {"_id": 0}).sort("timestamp", -1).to_list(1000)


@router.patch("/feedback/{fid}/status", response_model=Feedback)
async def update_feedback_status(fid: str, update: FeedbackStatusUpdate):
    if update.status not in ["Open", "In Review", "Resolved"]:
        raise HTTPException(status_code=400, detail="Invalid status")
    result = await db.feedback.find_one_and_update({"id": fid}, {"$set": {"status": update.status}}, return_document=True, projection={"_id": 0})
    if not result:
        raise HTTPException(status_code=404, detail="Not found")
    return result


@router.patch("/feedback/{fid}")
async def update_feedback(fid: str, update: FeedbackUpdate):
    d = {k: v for k, v in update.model_dump().items() if v is not None}
    if not d:
        raise HTTPException(status_code=400, detail="No fields")
    result = await db.feedback.find_one_and_update({"id": fid}, {"$set": d}, return_document=True, projection={"_id": 0})
    if not result:
        raise HTTPException(status_code=404, detail="Not found")
    return result


@router.delete("/feedback/{fid}")
async def delete_feedback(fid: str):
    r = await db.feedback.delete_one({"id": fid})
    if r.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Not found")
    await db.feedback_replies.delete_many({"feedback_id": fid})
    return {"status": "deleted"}


@router.get("/feedback/{fid}/replies")
async def get_replies(fid: str):
    return await db.feedback_replies.find({"feedback_id": fid}, {"_id": 0}).sort("created_at", 1).to_list(100)


@router.post("/feedback/{fid}/replies")
async def create_reply(fid: str, data: ReplyCreate):
    existing = await db.feedback.find_one({"id": fid}, {"_id": 0})
    if not existing:
        raise HTTPException(status_code=404, detail="Feedback not found")
    reply = Reply(feedback_id=fid, **data.model_dump())
    await db.feedback_replies.insert_one(reply.model_dump())
    return reply


@router.delete("/feedback/replies/{rid}")
async def delete_reply(rid: str):
    r = await db.feedback_replies.delete_one({"id": rid})
    if r.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Not found")
    return {"status": "deleted"}


@router.get("/feedback/summary")
async def get_feedback_summary():
    total = await db.feedback.count_documents({})
    pipeline = [{"$group": {"_id": "$category", "count": {"$sum": 1}}}]
    breakdown = {}
    async for doc in db.feedback.aggregate(pipeline):
        breakdown[doc["_id"]] = doc["count"]
    return {"total": total, "breakdown": breakdown}
