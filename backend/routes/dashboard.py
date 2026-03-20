"""Dashboard routes."""
from fastapi import APIRouter, Query
import asyncio
from core.database import db

router = APIRouter()


@router.get("/project-goal")
async def get_project_goal(product_id: str = Query(None)):
    key = f"project_goal_{product_id}" if product_id else "project_goal"
    doc = await db.settings.find_one({"key": key}, {"_id": 0})
    return {"text": doc["value"] if doc else ""}


@router.put("/project-goal")
async def update_project_goal(data: dict):
    text = data.get("text", "")
    product_id = data.get("product_id")
    key = f"project_goal_{product_id}" if product_id else "project_goal"
    await db.settings.update_one({"key": key}, {"$set": {"key": key, "value": text}}, upsert=True)
    return {"text": text}


@router.get("/dashboard")
async def get_dashboard(product_id: str = Query(None)):
    # Build filter based on product_id
    pf = {"product_id": product_id} if product_id else {}
    
    # Run all count queries in parallel for better performance
    results = await asyncio.gather(
        db.painpoints.count_documents(pf),
        db.painpoints.count_documents({**pf, "status": "Solution Completed"}),
        db.requirements.count_documents(pf),
        db.requirements.count_documents({**pf, "status": "Completed"}),
        db.uat.count_documents(pf),
        db.uat.count_documents({**pf, "status": "Passed"}),
        db.stakeholders.count_documents(pf),
        db.feedback.count_documents(pf),
        db.feedback.count_documents({**pf, "needs_response": True}),
        db.mappings.count_documents({**pf, "enhancement_status": {"$ne": "New Enhancement"}}),
        db.mappings.count_documents({**pf, "enhancement_status": "New Enhancement"}),
        db.milestones.count_documents(pf),
        db.milestones.count_documents({**pf, "status": "Completed"}),
        db.milestones.count_documents({**pf, "status": "Not Started"}),
        db.milestones.count_documents({**pf, "status": {"$in": ["Delayed", "At Risk", "Off Track"]}}),
        db.gonogo.find(pf, {"_id": 0}).to_list(100),
    )
    
    painpoints, pp_completed, reqs, reqs_completed, uat_total, uat_passed, stakeholders, feedback_total, feedback_needs_response, asis_mappings, tobe_mappings, ms_total, ms_completed, ms_not_started, ms_delayed, votes = results
    ms_in_progress = ms_total - ms_completed - ms_not_started
    go_count = sum(1 for v in votes if v.get("vote") == "Go")
    nogo_count = sum(1 for v in votes if v.get("vote") == "No Go")
    return {
        "painpoints": {"total": painpoints, "completed": pp_completed},
        "requirements": {"total": reqs, "completed": reqs_completed},
        "uat": {"total": uat_total, "completed": uat_passed},
        "stakeholders": stakeholders,
        "feedback": {"total": feedback_total, "needs_response": feedback_needs_response},
        "asis_mappings": asis_mappings,
        "tobe_mappings": tobe_mappings,
        "milestones": {"total": ms_total, "completed": ms_completed, "in_progress": ms_in_progress, "delayed": ms_delayed, "not_started": ms_not_started},
        "gonogo": {"go": go_count, "nogo": nogo_count, "total": len(votes)},
    }
