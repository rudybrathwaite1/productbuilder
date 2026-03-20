"""Calendar routes."""
from fastapi import APIRouter, Query, Depends
from core.database import db
from core.auth import get_current_user, get_admin_user

router = APIRouter()


@router.get("/my-calendar")
async def get_my_calendar(user: dict = Depends(get_current_user)):
    """Get all tasks assigned to the current user across all their products."""
    user_name = user.get("name", "")
    user_id = user.get("id", "")
    
    # Get all product IDs the user has access to
    if user.get("role") == "admin":
        # Admin sees all products
        products = await db.products.find({}, {"_id": 0}).to_list(500)
    else:
        assignments = await db.user_products.find({"user_id": user_id}, {"_id": 0}).to_list(100)
        product_ids = [a["product_id"] for a in assignments]
        products = await db.products.find({"id": {"$in": product_ids}}, {"_id": 0}).to_list(100)
    
    product_map = {p["id"]: p["name"] for p in products}
    product_ids = list(product_map.keys())
    
    tasks = []
    
    # Get requirements assigned to user
    reqs = await db.requirements.find(
        {"product_id": {"$in": product_ids}, "due_date": {"$ne": ""}},
        {"_id": 0}
    ).to_list(500)
    for r in reqs:
        assigned_list = r.get("assigned_to", [])
        if isinstance(assigned_list, str):
            assigned_list = [assigned_list] if assigned_list else []
        if user_name in assigned_list or not assigned_list:
            tasks.append({
                "id": r["id"],
                "type": "requirement",
                "title": r.get("title", ""),
                "due_date": r.get("due_date", ""),
                "status": r.get("status", "Not Started"),
                "priority": r.get("priority", "P1"),
                "assigned_to": assigned_list,
                "product_id": r.get("product_id", ""),
                "product_name": product_map.get(r.get("product_id", ""), "Unknown"),
            })
    
    # Get UAT items assigned to user
    uats = await db.uat.find(
        {"product_id": {"$in": product_ids}, "due_date": {"$ne": ""}},
        {"_id": 0}
    ).to_list(500)
    for u in uats:
        assigned_list = u.get("assigned_to", [])
        if isinstance(assigned_list, str):
            assigned_list = [assigned_list] if assigned_list else []
        if user_name in assigned_list or not assigned_list:
            tasks.append({
                "id": u["id"],
                "type": "uat",
                "title": u.get("title", ""),
                "due_date": u.get("due_date", ""),
                "status": u.get("status", "Not Started"),
                "priority": u.get("priority", "P1"),
                "assigned_to": assigned_list,
                "product_id": u.get("product_id", ""),
                "product_name": product_map.get(u.get("product_id", ""), "Unknown"),
            })
    
    # Get pain points assigned to user
    pps = await db.painpoints.find(
        {"product_id": {"$in": product_ids}, "due_date": {"$ne": ""}},
        {"_id": 0}
    ).to_list(500)
    for p in pps:
        assigned_list = p.get("assigned_to", [])
        if isinstance(assigned_list, str):
            assigned_list = [assigned_list] if assigned_list else []
        if user_name in assigned_list or not assigned_list:
            tasks.append({
                "id": p["id"],
                "type": "painpoint",
                "title": p.get("title", ""),
                "due_date": p.get("due_date", ""),
                "status": p.get("status", ""),
                "priority": "",
                "assigned_to": assigned_list,
                "product_id": p.get("product_id", ""),
                "product_name": product_map.get(p.get("product_id", ""), "Unknown"),
            })
    
    # Get milestones filtered by user role
    user_role = user.get("role", "")
    milestones = await db.milestones.find(
        {"product_id": {"$in": product_ids}},
        {"_id": 0}
    ).to_list(500)
    for m in milestones:
        if m.get("target_end"):
            m_type = m.get("milestone_type", "both")
            # Filter: IT users see only IT/both, Business users see only business/both, admins see all
            if user_role == "team_member_it" and m_type not in ("it", "both"):
                continue
            if user_role == "team_member_business" and m_type not in ("business", "both"):
                continue
            tasks.append({
                "id": m["id"],
                "type": "milestone",
                "title": m.get("title", ""),
                "due_date": m.get("target_end", ""),
                "status": m.get("status", "Not Started"),
                "priority": "",
                "assigned_to": [],
                "milestone_type": m_type,
                "product_id": m.get("product_id", ""),
                "product_name": product_map.get(m.get("product_id", ""), "Unknown"),
            })
    
    return tasks


@router.get("/master-calendar")
async def get_master_calendar(
    product_id: str = Query(None),
    user: dict = Depends(get_admin_user)
):
    """Admin-only: Get all tasks across all products."""
    products = await db.products.find({}, {"_id": 0}).to_list(500)
    product_map = {p["id"]: p["name"] for p in products}
    
    if product_id:
        filter_pids = [product_id]
    else:
        filter_pids = list(product_map.keys())
    
    tasks = []
    
    # Requirements
    reqs = await db.requirements.find(
        {"product_id": {"$in": filter_pids}, "due_date": {"$ne": ""}},
        {"_id": 0}
    ).to_list(1000)
    for r in reqs:
        assigned_list = r.get("assigned_to", [])
        if isinstance(assigned_list, str):
            assigned_list = [assigned_list] if assigned_list else []
        tasks.append({
            "id": r["id"],
            "type": "requirement",
            "title": r.get("title", ""),
            "due_date": r.get("due_date", ""),
            "status": r.get("status", "Not Started"),
            "priority": r.get("priority", "P1"),
            "assigned_to": assigned_list,
            "product_id": r.get("product_id", ""),
            "product_name": product_map.get(r.get("product_id", ""), "Unknown"),
        })
    
    # UAT
    uats = await db.uat.find(
        {"product_id": {"$in": filter_pids}, "due_date": {"$ne": ""}},
        {"_id": 0}
    ).to_list(1000)
    for u in uats:
        assigned_list = u.get("assigned_to", [])
        if isinstance(assigned_list, str):
            assigned_list = [assigned_list] if assigned_list else []
        tasks.append({
            "id": u["id"],
            "type": "uat",
            "title": u.get("title", ""),
            "due_date": u.get("due_date", ""),
            "status": u.get("status", "Not Started"),
            "priority": u.get("priority", "P1"),
            "assigned_to": assigned_list,
            "product_id": u.get("product_id", ""),
            "product_name": product_map.get(u.get("product_id", ""), "Unknown"),
        })
    
    # Pain Points
    pps = await db.painpoints.find(
        {"product_id": {"$in": filter_pids}, "due_date": {"$ne": ""}},
        {"_id": 0}
    ).to_list(1000)
    for p in pps:
        assigned_list = p.get("assigned_to", [])
        if isinstance(assigned_list, str):
            assigned_list = [assigned_list] if assigned_list else []
        tasks.append({
            "id": p["id"],
            "type": "painpoint",
            "title": p.get("title", ""),
            "due_date": p.get("due_date", ""),
            "status": p.get("status", ""),
            "priority": "",
            "assigned_to": assigned_list,
            "product_id": p.get("product_id", ""),
            "product_name": product_map.get(p.get("product_id", ""), "Unknown"),
        })
    
    # Milestones
    milestones = await db.milestones.find(
        {"product_id": {"$in": filter_pids}},
        {"_id": 0}
    ).to_list(1000)
    for m in milestones:
        if m.get("target_end"):
            tasks.append({
                "id": m["id"],
                "type": "milestone",
                "title": m.get("title", ""),
                "due_date": m.get("target_end", ""),
                "status": m.get("status", "Not Started"),
                "priority": "",
                "assigned_to": [],
                "product_id": m.get("product_id", ""),
                "product_name": product_map.get(m.get("product_id", ""), "Unknown"),
            })
    
    return tasks
