"""Cloudinary routes for image uploads."""
from fastapi import APIRouter, Query, HTTPException
import os
import time
import cloudinary.utils
from core.database import db

router = APIRouter()


@router.get("/cloudinary/signature")
async def generate_cloudinary_signature(
    resource_type: str = Query("image", enum=["image", "video", "auto", "raw"]),
    folder: str = Query("consent-project")
):
    """Generate a signature for secure frontend uploads to Cloudinary"""
    ALLOWED_FOLDERS = ("consent-project", "asis-flow", "tobe-flow", "uploads", "requirements", "uat")
    if folder not in ALLOWED_FOLDERS:
        raise HTTPException(status_code=400, detail="Invalid folder path")

    timestamp = int(time.time())
    params = {
        "timestamp": timestamp,
        "folder": folder,
    }

    signature = cloudinary.utils.api_sign_request(
        params,
        os.getenv("CLOUDINARY_API_SECRET")
    )

    return {
        "signature": signature,
        "timestamp": timestamp,
        "cloud_name": os.getenv("CLOUDINARY_CLOUD_NAME"),
        "api_key": os.getenv("CLOUDINARY_API_KEY"),
        "folder": folder,
        "resource_type": resource_type
    }


@router.post("/cloudinary/save-url")
async def save_cloudinary_url(data: dict):
    """Save the Cloudinary URL after successful upload"""
    key = data.get("key")  # e.g., "asis_flow_image" or "tobe_flow_image"
    url = data.get("url")
    public_id = data.get("public_id")
    
    if not key or not url:
        raise HTTPException(status_code=400, detail="Missing key or url")
    
    await db.settings.update_one(
        {"key": key},
        {"$set": {"key": key, "value": url, "public_id": public_id}},
        upsert=True
    )
    return {"status": "saved", "url": url}


@router.get("/cloudinary/get-url/{key}")
async def get_cloudinary_url(key: str):
    """Get stored Cloudinary URL"""
    doc = await db.settings.find_one({"key": key}, {"_id": 0})
    if doc:
        return {"url": doc.get("value"), "public_id": doc.get("public_id")}
    return {"url": None, "public_id": None}
