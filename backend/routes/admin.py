"""Admin routes for user, product, and global stakeholder management."""
from fastapi import APIRouter, Depends, HTTPException
from datetime import datetime, timezone, timedelta
import uuid
import jwt
import logging

from core.database import db
from core.auth import get_admin_user, get_current_user, hash_password, create_token
from core.config import JWT_SECRET, JWT_ALGORITHM, JWT_EXPIRATION_HOURS
from models.user import User, UserCreate, UserUpdate
from models.product import Product, ProductCreate, ProductUpdate
from models.stakeholder import GlobalStakeholder, GlobalStakeholderCreate, GlobalStakeholderUpdate, Stakeholder

router = APIRouter()
logger = logging.getLogger(__name__)


# ─── User Management ───

@router.get("/admin/users")
async def get_users(admin: dict = Depends(get_admin_user)):
    users = await db.users.find({}, {"_id": 0, "password_hash": 0}).sort("created_at", -1).to_list(500)
    return users


@router.post("/admin/users")
async def create_user(data: UserCreate, admin: dict = Depends(get_admin_user)):
    existing = await db.users.find_one({"username": data.username})
    if existing:
        raise HTTPException(status_code=400, detail="Username already exists")
    user = User(
        username=data.username,
        password_hash=hash_password(data.password),
        name=data.name,
        email=data.email,
        role=data.role
    )
    try:
        await db.users.insert_one(user.model_dump())
    except Exception as e:
        if "duplicate key" in str(e).lower():
            raise HTTPException(status_code=400, detail="Username already exists")
        logger.error(f"Failed to create user '{data.username}': {e}")
        raise HTTPException(status_code=500, detail="Failed to create user")
    logger.info(f"User created: username={data.username}, role={data.role}, by admin={admin['username']}")
    return {"id": user.id, "username": user.username, "name": user.name, "role": user.role}


@router.patch("/admin/users/{user_id}")
async def update_user(user_id: str, data: UserUpdate, admin: dict = Depends(get_admin_user)):
    update_data = {k: v for k, v in data.model_dump().items() if v is not None}
    if "password" in update_data:
        update_data["password_hash"] = hash_password(update_data.pop("password"))
    if not update_data:
        raise HTTPException(status_code=400, detail="No fields to update")
    result = await db.users.find_one_and_update(
        {"id": user_id}, {"$set": update_data}, return_document=True, projection={"_id": 0, "password_hash": 0}
    )
    if not result:
        raise HTTPException(status_code=404, detail="User not found")
    logger.info(f"User updated: id={user_id}, fields={list(update_data.keys())}, by admin={admin['username']}")
    return result


@router.delete("/admin/users/{user_id}")
async def delete_user(user_id: str, admin: dict = Depends(get_admin_user)):
    if user_id == admin["id"]:
        raise HTTPException(status_code=400, detail="Cannot delete yourself")
    # Prevent deleting the last admin
    target = await db.users.find_one({"id": user_id}, {"_id": 0})
    if not target:
        raise HTTPException(status_code=404, detail="User not found")
    if target.get("role") == "admin":
        admin_count = await db.users.count_documents({"role": "admin"})
        if admin_count <= 1:
            raise HTTPException(status_code=400, detail="Cannot delete the last admin user")
    result = await db.users.delete_one({"id": user_id})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="User not found")
    # Cascade: remove user from all product assignments
    await db.user_products.delete_many({"user_id": user_id})
    # Cascade: clean up user's notifications
    await db.notifications.delete_many({"user_id": user_id})
    logger.info(f"User deleted: id={user_id}, username={target.get('username')}, by admin={admin['username']}")
    return {"status": "deleted"}


# ─── Product Management ───

@router.get("/admin/products")
async def get_all_products(admin: dict = Depends(get_admin_user)):
    products = await db.products.find({}, {"_id": 0}).sort("created_at", -1).to_list(500)
    return products


@router.post("/admin/products")
async def create_product(data: ProductCreate, admin: dict = Depends(get_admin_user)):
    product = Product(name=data.name, description=data.description, created_by=admin["id"])
    await db.products.insert_one(product.model_dump())
    return {"id": product.id, "name": product.name, "description": product.description}


@router.patch("/admin/products/{product_id}")
async def update_product(product_id: str, data: ProductUpdate, admin: dict = Depends(get_admin_user)):
    update_data = {k: v for k, v in data.model_dump().items() if v is not None}
    if not update_data:
        raise HTTPException(status_code=400, detail="No fields to update")
    result = await db.products.find_one_and_update(
        {"id": product_id}, {"$set": update_data}, return_document=True, projection={"_id": 0}
    )
    if not result:
        raise HTTPException(status_code=404, detail="Product not found")
    return result


@router.delete("/admin/products/{product_id}")
async def delete_product(product_id: str, admin: dict = Depends(get_admin_user)):
    result = await db.products.delete_one({"id": product_id})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Product not found")
    # Remove all user assignments for this product
    await db.user_products.delete_many({"product_id": product_id})
    return {"status": "deleted"}


# ─── User-Product Assignments ───

@router.get("/admin/products/{product_id}/users")
async def get_product_users(product_id: str, admin: dict = Depends(get_admin_user)):
    assignments = await db.user_products.find({"product_id": product_id}, {"_id": 0}).to_list(500)
    user_ids = [a["user_id"] for a in assignments]
    users = await db.users.find({"id": {"$in": user_ids}}, {"_id": 0, "password_hash": 0}).to_list(500)
    return users


@router.post("/admin/products/{product_id}/users")
async def assign_user_to_product(product_id: str, data: dict, admin: dict = Depends(get_admin_user)):
    user_id = data.get("user_id")
    if not user_id:
        raise HTTPException(status_code=400, detail="user_id required")
    # Check product exists
    product = await db.products.find_one({"id": product_id})
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    # Check user exists
    user = await db.users.find_one({"id": user_id})
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    # Check if already assigned
    existing = await db.user_products.find_one({"user_id": user_id, "product_id": product_id})
    if existing:
        return {"status": "already_assigned"}
    await db.user_products.insert_one({
        "id": str(uuid.uuid4()),
        "user_id": user_id,
        "product_id": product_id,
        "assigned_at": datetime.now(timezone.utc).isoformat()
    })
    return {"status": "assigned"}


@router.delete("/admin/products/{product_id}/users/{user_id}")
async def remove_user_from_product(product_id: str, user_id: str, admin: dict = Depends(get_admin_user)):
    result = await db.user_products.delete_one({"user_id": user_id, "product_id": product_id})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Assignment not found")
    return {"status": "removed"}


@router.get("/admin/users/{user_id}/products")
async def get_user_products(user_id: str, admin: dict = Depends(get_admin_user)):
    assignments = await db.user_products.find({"user_id": user_id}, {"_id": 0}).to_list(500)
    product_ids = [a["product_id"] for a in assignments]
    products = await db.products.find({"id": {"$in": product_ids}}, {"_id": 0}).to_list(500)
    return products


# ─── Emulate User ───

@router.post("/admin/emulate/{user_id}")
async def emulate_user(user_id: str, admin: dict = Depends(get_admin_user)):
    """Generate a token to emulate another user (admin only)"""
    target_user = await db.users.find_one({"id": user_id}, {"_id": 0})
    if not target_user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Create token for the target user with emulation flag
    token = create_token(target_user["id"], target_user["username"], target_user["role"], emulated_by=admin["id"])
    
    return {
        "token": token,
        "user": {
            "id": target_user["id"],
            "username": target_user["username"],
            "name": target_user["name"],
            "email": target_user.get("email", ""),
            "role": target_user["role"]
        },
        "emulated_by": {
            "id": admin["id"],
            "name": admin["name"]
        }
    }


# ─── Global Stakeholder Directory ───

@router.get("/admin/stakeholders")
async def get_global_stakeholders(user: dict = Depends(get_admin_user)):
    """Get all global stakeholders (admin only)."""
    return await db.global_stakeholders.find({}, {"_id": 0}).sort("name", 1).to_list(500)


@router.post("/admin/stakeholders")
async def create_global_stakeholder(data: GlobalStakeholderCreate, user: dict = Depends(get_admin_user)):
    """Create a global stakeholder (admin only)."""
    gs = GlobalStakeholder(**data.model_dump())
    await db.global_stakeholders.insert_one(gs.model_dump())
    return gs


@router.patch("/admin/stakeholders/{sid}")
async def update_global_stakeholder(sid: str, update: GlobalStakeholderUpdate, user: dict = Depends(get_admin_user)):
    """Update a global stakeholder (admin only)."""
    d = {k: v for k, v in update.model_dump().items() if v is not None}
    if not d:
        raise HTTPException(status_code=400, detail="No fields")
    result = await db.global_stakeholders.find_one_and_update(
        {"id": sid}, {"$set": d}, return_document=True, projection={"_id": 0}
    )
    if not result:
        raise HTTPException(status_code=404, detail="Global stakeholder not found")
    return result


@router.delete("/admin/stakeholders/{sid}")
async def delete_global_stakeholder(sid: str, user: dict = Depends(get_admin_user)):
    """Delete a global stakeholder (admin only)."""
    r = await db.global_stakeholders.delete_one({"id": sid})
    if r.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Global stakeholder not found")
    return {"status": "deleted"}


# ─── My Products (for regular users) ───

@router.get("/my-products")
async def get_my_products(user: dict = Depends(get_current_user)):
    if user["role"] == "admin":
        # Admin sees all products
        products = await db.products.find({}, {"_id": 0}).sort("created_at", -1).to_list(500)
    else:
        # Regular users see only assigned products
        assignments = await db.user_products.find({"user_id": user["id"]}, {"_id": 0}).to_list(500)
        product_ids = [a["product_id"] for a in assignments]
        products = await db.products.find({"id": {"$in": product_ids}}, {"_id": 0}).to_list(500)
    return products
