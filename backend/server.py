"""
Product Builder API - Modular FastAPI Application
==================================================
This is the main entry point for the application.
All routes are organized into separate modules under /routes.
Models are in /models, core config in /core, services in /services.
"""
import os
import logging
import asyncio
from pathlib import Path
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from starlette.middleware.cors import CORSMiddleware
from starlette.middleware.gzip import GZipMiddleware

# Import core modules
from core.database import db, client
from core.config import UPLOADS_DIR
from core.auth import hash_password
from core.deadline_scanner import deadline_scanner_loop
import core.cloudinary_config  # noqa: F401 - Initialize cloudinary

# Import models for type hints
from models.user import User

# Import all routes
from routes import api_router

# Setup logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')

# Create FastAPI app
app = FastAPI(title="Product Builder API", version="2.0.0")

# Add GZip compression for responses
app.add_middleware(GZipMiddleware, minimum_size=500)

# Include all API routes
app.include_router(api_router)

# Mount static uploads directory
app.mount("/api/uploads", StaticFiles(directory=str(UPLOADS_DIR)), name="uploads")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
async def startup_tasks():
    """Initialize database and create default admin user."""
    # Create admin user if no admin exists at all (handles renamed admin)
    admin_exists = await db.users.find_one({"role": "admin"})
    if not admin_exists:
        admin_user = User(
            username="admin",
            password_hash=hash_password("Password123!"),
            name="Administrator",
            email="admin@productbuilder.com",
            role="admin"
        )
        try:
            await db.users.insert_one(admin_user.model_dump())
            logging.info("Admin user created: admin / Password123!")
        except Exception as e:
            logging.warning(f"Admin user creation skipped (may already exist): {e}")
    
    # Tag existing mappings without a program field as Program C
    await db.mappings.update_many({"program": {"$exists": False}}, {"$set": {"program": "Program C"}})
    
    # Initialize order field for existing UAT items that don't have one
    uat_items = await db.uat.find({"order": {"$exists": False}}, {"_id": 0, "id": 1}).to_list(500)
    for i, item in enumerate(uat_items):
        await db.uat.update_one({"id": item["id"]}, {"$set": {"order": i + 1}})
    
    # Initialize uat_number for existing UAT items that don't have one
    uat_no_num = await db.uat.find({"uat_number": {"$exists": False}}).sort([("order", 1)]).to_list(500)
    for i, item in enumerate(uat_no_num):
        await db.uat.update_one({"_id": item["_id"]}, {"$set": {"uat_number": i + 1}})
    
    # Fix uat_number=0 items
    uat_zero = await db.uat.find({"uat_number": 0}).sort([("order", 1)]).to_list(500)
    if uat_zero:
        last_num_doc = await db.uat.find_one({"uat_number": {"$gt": 0}}, sort=[("uat_number", -1)])
        start = (last_num_doc.get("uat_number", 0) if last_num_doc else 0)
        for i, item in enumerate(uat_zero):
            await db.uat.update_one({"_id": item["_id"]}, {"$set": {"uat_number": start + i + 1}})
    
    # Create indexes for performance
    await db.uat.create_index([("order", 1)])
    await db.users.create_index([("username", 1)], unique=True)
    await db.user_products.create_index([("user_id", 1), ("product_id", 1)])
    
    # Fix group_title for old mapping records (P2 task)
    # Handle missing, null, and empty group_title by falling back to section field
    await db.mappings.update_many(
        {"$or": [
            {"group_title": {"$exists": False}},
            {"group_title": None},
        ]},
        [{"$set": {"group_title": {"$ifNull": ["$section", "Other"]}}}]
    )
    
    logging.info("Startup tasks completed")

    # Start background deadline scanner
    asyncio.create_task(deadline_scanner_loop())


@app.on_event("shutdown")
async def shutdown_db_client():
    """Close database connection on shutdown."""
    client.close()
