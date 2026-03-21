"""Authentication routes."""
from fastapi import APIRouter, Depends
from pydantic import BaseModel
from typing import Optional
from core.database import db
from core.auth import get_current_user, verify_password, create_token, hash_password
from models.user import UserLogin
from fastapi import HTTPException

router = APIRouter()


class ProfileUpdate(BaseModel):
    name: Optional[str] = None
    email: Optional[str] = None


class PasswordChange(BaseModel):
    current_password: str
    new_password: str


class UserPreferences(BaseModel):
    theme: str = "light"  # light, dark, system
    notifications_enabled: bool = True
    email_notifications: bool = True
    compact_view: bool = False


@router.post("/auth/login")
async def login(data: UserLogin):
    user = await db.users.find_one({"username": data.username}, {"_id": 0})
    if not user or not verify_password(data.password, user["password_hash"]):
        raise HTTPException(status_code=401, detail="Invalid username or password")
    token = create_token(user["id"], user["username"], user["role"])
    return {
        "token": token,
        "user": {
            "id": user["id"],
            "username": user["username"],
            "name": user["name"],
            "email": user["email"],
            "role": user["role"]
        }
    }


@router.get("/auth/me")
async def get_me(user: dict = Depends(get_current_user)):
    return {
        "id": user["id"],
        "username": user["username"],
        "name": user["name"],
        "email": user.get("email", ""),
        "role": user["role"],
        "created_at": user.get("created_at", "")
    }


@router.patch("/auth/profile")
async def update_profile(data: ProfileUpdate, user: dict = Depends(get_current_user)):
    """Update the current user's profile (name, email)."""
    update_data = {k: v for k, v in data.model_dump().items() if v is not None}
    if not update_data:
        raise HTTPException(status_code=400, detail="No fields to update")
    
    result = await db.users.find_one_and_update(
        {"id": user["id"]},
        {"$set": update_data},
        return_document=True,
        projection={"_id": 0, "password_hash": 0}
    )
    if not result:
        raise HTTPException(status_code=404, detail="User not found")
    
    return {
        "id": result["id"],
        "username": result["username"],
        "name": result["name"],
        "email": result.get("email", ""),
        "role": result["role"]
    }


@router.post("/auth/change-password")
async def change_password(data: PasswordChange, user: dict = Depends(get_current_user)):
    """Change the current user's password."""
    # Verify current password
    full_user = await db.users.find_one({"id": user["id"]})
    if not full_user:
        raise HTTPException(status_code=404, detail="User not found")
    
    if not verify_password(data.current_password, full_user["password_hash"]):
        raise HTTPException(status_code=400, detail="Current password is incorrect")
    
    # Validate new password
    if len(data.new_password) < 6:
        raise HTTPException(status_code=400, detail="Password must be at least 6 characters")
    
    # Update password
    new_hash = hash_password(data.new_password)
    await db.users.update_one(
        {"id": user["id"]},
        {"$set": {"password_hash": new_hash}}
    )
    
    return {"status": "success", "message": "Password changed successfully"}


@router.get("/auth/preferences")
async def get_preferences(user: dict = Depends(get_current_user)):
    """Get user preferences."""
    prefs = await db.user_preferences.find_one({"user_id": user["id"]}, {"_id": 0})
    if not prefs:
        # Return defaults
        return {
            "user_id": user["id"],
            "theme": "light",
            "notifications_enabled": True,
            "email_notifications": True,
            "compact_view": False
        }
    return prefs


@router.put("/auth/preferences")
async def update_preferences(data: UserPreferences, user: dict = Depends(get_current_user)):
    """Update user preferences."""
    prefs_data = data.model_dump()
    prefs_data["user_id"] = user["id"]
    
    await db.user_preferences.update_one(
        {"user_id": user["id"]},
        {"$set": prefs_data},
        upsert=True
    )
    
    return prefs_data
