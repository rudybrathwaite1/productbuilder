from fastapi import FastAPI, APIRouter, HTTPException, UploadFile, File, Query, Depends, Header
from fastapi.responses import StreamingResponse, JSONResponse
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from starlette.middleware.gzip import GZipMiddleware
from fastapi.staticfiles import StaticFiles
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
import json
import time
from pathlib import Path
from pydantic import BaseModel, Field, ConfigDict
from typing import List, Optional
import uuid
from datetime import datetime, timezone, timedelta
import cloudinary
import cloudinary.utils
import cloudinary.uploader
from functools import lru_cache
import asyncio
import bcrypt
import jwt

# JWT Configuration
JWT_SECRET = os.getenv("JWT_SECRET", "product-builder-secret-key-2026")
JWT_ALGORITHM = "HS256"
JWT_EXPIRATION_HOURS = 24

security = HTTPBearer()

ROOT_DIR = Path(__file__).parent
UPLOADS_DIR = ROOT_DIR / "uploads"
UPLOADS_DIR.mkdir(exist_ok=True)
load_dotenv(ROOT_DIR / '.env')

# Cloudinary Configuration
cloudinary.config(
    cloud_name=os.getenv("CLOUDINARY_CLOUD_NAME"),
    api_key=os.getenv("CLOUDINARY_API_KEY"),
    api_secret=os.getenv("CLOUDINARY_API_SECRET"),
    secure=True
)

mongo_url = os.environ['MONGO_URL']
# Optimized MongoDB connection with connection pooling
client = AsyncIOMotorClient(
    mongo_url,
    maxPoolSize=50,
    minPoolSize=10,
    maxIdleTimeMS=30000,
    serverSelectionTimeoutMS=5000
)
db = client[os.environ['DB_NAME']]

app = FastAPI()

# Add GZip compression for responses
app.add_middleware(GZipMiddleware, minimum_size=500)

api_router = APIRouter(prefix="/api")

# ─── Auth Helpers ───

def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')

def verify_password(password: str, hashed: str) -> bool:
    return bcrypt.checkpw(password.encode('utf-8'), hashed.encode('utf-8'))

def create_token(user_id: str, username: str, role: str) -> str:
    payload = {
        "user_id": user_id,
        "username": username,
        "role": role,
        "exp": datetime.now(timezone.utc) + timedelta(hours=JWT_EXPIRATION_HOURS)
    }
    return jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGORITHM)

async def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)):
    try:
        payload = jwt.decode(credentials.credentials, JWT_SECRET, algorithms=[JWT_ALGORITHM])
        user = await db.users.find_one({"id": payload["user_id"]}, {"_id": 0})
        if not user:
            raise HTTPException(status_code=401, detail="User not found")
        return user
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token expired")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token")

async def get_admin_user(user: dict = Depends(get_current_user)):
    if user.get("role") != "admin":
        raise HTTPException(status_code=403, detail="Admin access required")
    return user

# ─── User & Product Models ───

class UserCreate(BaseModel):
    username: str
    password: str
    name: str
    email: str = ""
    role: str = "team_member_business"  # admin, product_manager, team_member_business, team_member_it

class UserUpdate(BaseModel):
    name: Optional[str] = None
    email: Optional[str] = None
    role: Optional[str] = None
    password: Optional[str] = None

class UserLogin(BaseModel):
    username: str
    password: str

class User(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    username: str
    password_hash: str
    name: str
    email: str = ""
    role: str = "team_member_business"
    created_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

class ProductCreate(BaseModel):
    name: str
    description: str = ""

class ProductUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None

class Product(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    description: str = ""
    created_by: str = ""
    created_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

class UserProductAssignment(BaseModel):
    user_id: str
    product_id: str

# ─── Global Stakeholder Model (Admin Directory) ───

class GlobalStakeholderCreate(BaseModel):
    name: str
    position: str = ""
    type: str = "business"  # business or it
    email: str = ""

class GlobalStakeholder(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    position: str = ""
    type: str = "business"
    email: str = ""
    created_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

class GlobalStakeholderUpdate(BaseModel):
    name: Optional[str] = None
    position: Optional[str] = None
    type: Optional[str] = None
    email: Optional[str] = None

# ─── Notification Model ───

class Notification(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    user_id: str  # recipient user ID
    type: str = "assignment"  # assignment, deadline, info
    title: str
    message: str
    product_id: str = ""
    product_name: str = ""
    link_panel: str = ""  # e.g. "tobe-enhancements", "uat", "calendar"
    is_read: bool = False
    created_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

# ─── Models ───

class FeedbackCreate(BaseModel):
    stakeholder_name: str
    role: str
    category: str
    comment: str
    product_id: str = ""

class Feedback(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    product_id: str = ""
    stakeholder_name: str
    role: str
    category: str
    comment: str
    timestamp: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    status: str = "Open"
    needs_response: bool = False

class FeedbackStatusUpdate(BaseModel):
    status: str

# Mapping Column Definition
class MappingColumn(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    key: str
    order: int = 0
    width: str = "w-[15%]"

class MappingColumnCreate(BaseModel):
    name: str
    key: str = ""

class MappingRow(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    product_id: str = ""
    program: str = "Program C"
    tab: str
    group_title: str = ""  # The section group header (displayed as badge)
    section: str = ""  # Editable SECTION column in the table
    cas_label: str = ""
    cas_api_field: str = ""
    sf_object: str = ""
    sf_field: str = ""
    logic: str = ""
    enhancement_status: str = "Current"
    custom_fields: dict = Field(default_factory=dict)

class MappingRowUpdate(BaseModel):
    group_title: Optional[str] = None
    section: Optional[str] = None
    cas_label: Optional[str] = None
    cas_api_field: Optional[str] = None
    sf_object: Optional[str] = None
    sf_field: Optional[str] = None
    logic: Optional[str] = None
    enhancement_status: Optional[str] = None
    custom_fields: Optional[dict] = None

class MappingRowCreate(BaseModel):
    group_title: str = ""
    section: str = ""
    cas_label: str = ""
    cas_api_field: str = ""
    sf_object: str = ""
    sf_field: str = ""
    logic: str = ""
    enhancement_status: str = "Current"
    custom_fields: dict = Field(default_factory=dict)

PROGRAM_TABS = {
    "Program A": ["Region 1", "Region 2", "Region 3", "Region 4", "Region 5"],
    "Program B": ["Region 1", "Region 2", "Region 3", "Region 4", "Region 5"],
    "Program C": ["Region 1", "Region 3", "Region 4", "Region 5"],
}

class PainPointCreate(BaseModel):
    title: str
    description: str
    product_id: str = ""
    due_date: str = ""
    assigned_to: List[str] = Field(default_factory=list)

class PainPoint(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    product_id: str = ""
    title: str
    description: str
    status: str = "Solution Out of Scope"
    order: int = 0
    due_date: str = ""
    assigned_to: List[str] = Field(default_factory=list)
    created_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

class PainPointUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    status: Optional[str] = None
    due_date: Optional[str] = None
    assigned_to: Optional[List[str]] = None

class RequirementCreate(BaseModel):
    title: str
    description: str = ""
    priority: str = "P1"
    assigned_to: List[str] = Field(default_factory=list)
    product_id: str = ""
    due_date: str = ""

class Requirement(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    product_id: str = ""
    req_number: int = 0
    order: int = 0
    title: str
    description: str = ""
    priority: str = "P1"
    status: str = "Not Started"
    blocked_reason: str = ""
    assigned_to: List[str] = Field(default_factory=list)
    due_date: str = ""
    approved: bool = False
    approved_by: str = ""
    approved_at: str = ""
    images: List[dict] = Field(default_factory=list)
    created_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

class RequirementUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    priority: Optional[str] = None
    status: Optional[str] = None
    blocked_reason: Optional[str] = None
    assigned_to: Optional[List[str]] = None
    due_date: Optional[str] = None
    order: Optional[int] = None
    req_number: Optional[int] = None
    approved: Optional[bool] = None
    approved_by: Optional[str] = None
    approved_at: Optional[str] = None
    images: Optional[List[dict]] = None

class RequirementCommentCreate(BaseModel):
    author_name: str
    comment: str

class RequirementComment(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    requirement_id: str
    author_name: str
    comment: str
    created_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

class StakeholderCreate(BaseModel):
    name: str
    position: str = ""
    type: str = "business"
    product_id: str = ""

class Stakeholder(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    product_id: str = ""
    name: str
    position: str = ""
    type: str = "business"
    order: int = 0
    created_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

class StakeholderUpdate(BaseModel):
    name: Optional[str] = None
    position: Optional[str] = None
    type: Optional[str] = None
    order: Optional[int] = None

class UATItemCreate(BaseModel):
    title: str
    description: str = ""
    what_testing: str = ""
    how_to_test: str = ""
    expected_result: str = ""
    priority: str = "P1"
    assigned_to: List[str] = Field(default_factory=list)
    product_id: str = ""
    due_date: str = ""

class UATItem(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    product_id: str = ""
    uat_number: int = 0
    title: str
    description: str = ""
    what_testing: str = ""
    how_to_test: str = ""
    expected_result: str = ""
    priority: str = "P1"
    status: str = "Not Started"
    order: int = 0
    assigned_to: List[str] = Field(default_factory=list)
    due_date: str = ""
    tester_name: str = ""
    tested_at: str = ""
    images: List[dict] = Field(default_factory=list)
    created_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

class UATItemUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    what_testing: Optional[str] = None
    how_to_test: Optional[str] = None
    expected_result: Optional[str] = None
    priority: Optional[str] = None
    status: Optional[str] = None
    order: Optional[int] = None
    uat_number: Optional[int] = None
    assigned_to: Optional[List[str]] = None
    due_date: Optional[str] = None
    tester_name: Optional[str] = None
    tested_at: Optional[str] = None
    images: Optional[List[dict]] = None

class GoNoGoVoteCreate(BaseModel):
    stakeholder_id: str
    stakeholder_name: str
    vote: str
    comment: str = ""
    product_id: str = ""

class GoNoGoVote(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    product_id: str = ""
    stakeholder_id: str
    stakeholder_name: str
    vote: str
    comment: str = ""
    created_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

class GoNoGoVoteUpdate(BaseModel):
    vote: Optional[str] = None
    comment: Optional[str] = None

class MilestoneCreate(BaseModel):
    title: str
    target_start: str
    target_end: str
    actual_end: str = ""
    status: str = "Not Started"
    milestone_type: str = "both"  # business, it, both
    product_id: str = ""

class Milestone(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    product_id: str = ""
    title: str
    target_start: str
    target_end: str
    actual_end: str = ""
    status: str = "Not Started"
    milestone_type: str = "both"
    order: int = 0
    created_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

class MilestoneUpdate(BaseModel):
    title: Optional[str] = None
    target_start: Optional[str] = None
    target_end: Optional[str] = None
    actual_end: Optional[str] = None
    status: Optional[str] = None
    milestone_type: Optional[str] = None

# ─── Routes ───

@api_router.get("/")
async def root():
    return {"message": "Product Builder API"}

# ─── Auth Routes ───

@api_router.post("/auth/login")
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

@api_router.get("/auth/me")
async def get_me(user: dict = Depends(get_current_user)):
    return {
        "id": user["id"],
        "username": user["username"],
        "name": user["name"],
        "email": user["email"],
        "role": user["role"]
    }

# ─── Admin: User Management ───

@api_router.get("/admin/users")
async def get_users(admin: dict = Depends(get_admin_user)):
    users = await db.users.find({}, {"_id": 0, "password_hash": 0}).sort("created_at", -1).to_list(500)
    return users

@api_router.post("/admin/users")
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
    await db.users.insert_one(user.model_dump())
    return {"id": user.id, "username": user.username, "name": user.name, "role": user.role}

@api_router.patch("/admin/users/{user_id}")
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
    return result

@api_router.delete("/admin/users/{user_id}")
async def delete_user(user_id: str, admin: dict = Depends(get_admin_user)):
    if user_id == admin["id"]:
        raise HTTPException(status_code=400, detail="Cannot delete yourself")
    result = await db.users.delete_one({"id": user_id})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="User not found")
    # Remove user from all product assignments
    await db.user_products.delete_many({"user_id": user_id})
    return {"status": "deleted"}

# ─── Admin: Product Management ───

@api_router.get("/admin/products")
async def get_all_products(admin: dict = Depends(get_admin_user)):
    products = await db.products.find({}, {"_id": 0}).sort("created_at", -1).to_list(500)
    return products

@api_router.post("/admin/products")
async def create_product(data: ProductCreate, admin: dict = Depends(get_admin_user)):
    product = Product(name=data.name, description=data.description, created_by=admin["id"])
    await db.products.insert_one(product.model_dump())
    return {"id": product.id, "name": product.name, "description": product.description}

@api_router.patch("/admin/products/{product_id}")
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

@api_router.delete("/admin/products/{product_id}")
async def delete_product(product_id: str, admin: dict = Depends(get_admin_user)):
    result = await db.products.delete_one({"id": product_id})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Product not found")
    # Remove all user assignments for this product
    await db.user_products.delete_many({"product_id": product_id})
    # Optionally: delete all product data (requirements, stakeholders, etc.)
    return {"status": "deleted"}

# ─── Admin: User-Product Assignments ───

@api_router.get("/admin/products/{product_id}/users")
async def get_product_users(product_id: str, admin: dict = Depends(get_admin_user)):
    assignments = await db.user_products.find({"product_id": product_id}, {"_id": 0}).to_list(500)
    user_ids = [a["user_id"] for a in assignments]
    users = await db.users.find({"id": {"$in": user_ids}}, {"_id": 0, "password_hash": 0}).to_list(500)
    return users

@api_router.post("/admin/products/{product_id}/users")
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

@api_router.delete("/admin/products/{product_id}/users/{user_id}")
async def remove_user_from_product(product_id: str, user_id: str, admin: dict = Depends(get_admin_user)):
    result = await db.user_products.delete_one({"user_id": user_id, "product_id": product_id})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Assignment not found")
    return {"status": "removed"}

@api_router.get("/admin/users/{user_id}/products")
async def get_user_products(user_id: str, admin: dict = Depends(get_admin_user)):
    assignments = await db.user_products.find({"user_id": user_id}, {"_id": 0}).to_list(500)
    product_ids = [a["product_id"] for a in assignments]
    products = await db.products.find({"id": {"$in": product_ids}}, {"_id": 0}).to_list(500)
    return products

# ─── Admin: Emulate User ───

@api_router.post("/admin/emulate/{user_id}")
async def emulate_user(user_id: str, admin: dict = Depends(get_admin_user)):
    """Generate a token to emulate another user (admin only)"""
    target_user = await db.users.find_one({"id": user_id}, {"_id": 0})
    if not target_user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Create token for the target user with emulation flag
    payload = {
        "user_id": target_user["id"],
        "username": target_user["username"],
        "role": target_user["role"],
        "emulated_by": admin["id"],
        "exp": datetime.now(timezone.utc) + timedelta(hours=JWT_EXPIRATION_HOURS)
    }
    token = jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGORITHM)
    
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

# ─── User: My Products ───

@api_router.get("/my-products")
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

# Cloudinary Signature for Signed Uploads
@api_router.get("/cloudinary/signature")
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

# Save Cloudinary URL to database
@api_router.post("/cloudinary/save-url")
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

# Get Cloudinary URL from database
@api_router.get("/cloudinary/get-url/{key}")
async def get_cloudinary_url(key: str):
    """Get stored Cloudinary URL"""
    doc = await db.settings.find_one({"key": key}, {"_id": 0})
    if doc:
        return {"url": doc.get("value"), "public_id": doc.get("public_id")}
    return {"url": None, "public_id": None}

# Dashboard
@api_router.get("/project-goal")
async def get_project_goal(product_id: str = Query(None)):
    key = f"project_goal_{product_id}" if product_id else "project_goal"
    doc = await db.settings.find_one({"key": key}, {"_id": 0})
    return {"text": doc["value"] if doc else ""}

@api_router.put("/project-goal")
async def update_project_goal(data: dict):
    text = data.get("text", "")
    product_id = data.get("product_id")
    key = f"project_goal_{product_id}" if product_id else "project_goal"
    await db.settings.update_one({"key": key}, {"$set": {"key": key, "value": text}}, upsert=True)
    return {"text": text}

@api_router.get("/dashboard")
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

# Feedback
@api_router.post("/feedback", response_model=Feedback)
async def create_feedback(data: FeedbackCreate):
    fb = Feedback(**data.model_dump())
    await db.feedback.insert_one(fb.model_dump())
    return fb

@api_router.get("/feedback", response_model=List[Feedback])
async def get_feedback(product_id: str = Query(None)):
    pf = {"product_id": product_id} if product_id else {}
    return await db.feedback.find(pf, {"_id": 0}).sort("timestamp", -1).to_list(1000)

@api_router.patch("/feedback/{fid}/status", response_model=Feedback)
async def update_feedback_status(fid: str, update: FeedbackStatusUpdate):
    if update.status not in ["Open", "In Review", "Resolved"]:
        raise HTTPException(status_code=400, detail="Invalid status")
    result = await db.feedback.find_one_and_update({"id": fid}, {"$set": {"status": update.status}}, return_document=True, projection={"_id": 0})
    if not result:
        raise HTTPException(status_code=404, detail="Not found")
    return result

class FeedbackUpdate(BaseModel):
    stakeholder_name: Optional[str] = None
    role: Optional[str] = None
    category: Optional[str] = None
    comment: Optional[str] = None
    status: Optional[str] = None
    needs_response: Optional[bool] = None

class ReplyCreate(BaseModel):
    author_name: str
    comment: str

class Reply(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    feedback_id: str
    author_name: str
    comment: str
    created_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

@api_router.patch("/feedback/{fid}")
async def update_feedback(fid: str, update: FeedbackUpdate):
    d = {k: v for k, v in update.model_dump().items() if v is not None}
    if not d:
        raise HTTPException(status_code=400, detail="No fields")
    result = await db.feedback.find_one_and_update({"id": fid}, {"$set": d}, return_document=True, projection={"_id": 0})
    if not result:
        raise HTTPException(status_code=404, detail="Not found")
    return result

@api_router.delete("/feedback/{fid}")
async def delete_feedback(fid: str):
    r = await db.feedback.delete_one({"id": fid})
    if r.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Not found")
    await db.feedback_replies.delete_many({"feedback_id": fid})
    return {"status": "deleted"}

@api_router.get("/feedback/{fid}/replies")
async def get_replies(fid: str):
    return await db.feedback_replies.find({"feedback_id": fid}, {"_id": 0}).sort("created_at", 1).to_list(100)

@api_router.post("/feedback/{fid}/replies")
async def create_reply(fid: str, data: ReplyCreate):
    existing = await db.feedback.find_one({"id": fid}, {"_id": 0})
    if not existing:
        raise HTTPException(status_code=404, detail="Feedback not found")
    reply = Reply(feedback_id=fid, **data.model_dump())
    await db.feedback_replies.insert_one(reply.model_dump())
    return reply

@api_router.delete("/feedback/replies/{rid}")
async def delete_reply(rid: str):
    r = await db.feedback_replies.delete_one({"id": rid})
    if r.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Not found")
    return {"status": "deleted"}

@api_router.get("/feedback/summary")
async def get_feedback_summary():
    total = await db.feedback.count_documents({})
    pipeline = [{"$group": {"_id": "$category", "count": {"$sum": 1}}}]
    breakdown = {}
    async for doc in db.feedback.aggregate(pipeline):
        breakdown[doc["_id"]] = doc["count"]
    return {"total": total, "breakdown": breakdown}

# ─── Quad Chart ───

@api_router.get("/quadchart")
async def get_quadchart():
    doc = await db.quadchart.find_one({}, {"_id": 0})
    if not doc:
        # Return a default structure
        return {
            "project_name": "Prospective Student Consent, Preferences, and website compliance",
            "owner": "",
            "report_date": datetime.now(timezone.utc).strftime("%m/%d/%Y"),
            "overall_status": "G",
            "goals": "",
            "highlights": [],
            "upcoming": [],
            "selected_milestones": [],
            "issues": []
        }
    return doc

@api_router.put("/quadchart")
async def save_quadchart(data: dict):
    # Remove _id if present
    data.pop("_id", None)
    existing = await db.quadchart.find_one({})
    if existing:
        await db.quadchart.replace_one({"_id": existing["_id"]}, data)
    else:
        await db.quadchart.insert_one(data)
    return {"status": "saved"}

@api_router.get("/quadchart/export/pptx")
async def export_quadchart_pptx():
    from pptx import Presentation
    from pptx.util import Inches, Pt, Emu
    from pptx.enum.text import PP_ALIGN
    from pptx.dml.color import RGBColor
    import io

    doc = await db.quadchart.find_one({}, {"_id": 0})
    if not doc:
        raise HTTPException(status_code=404, detail="No quad chart data")

    # Get milestones data
    selected_ids = doc.get("selected_milestones", [])
    milestones = []
    if selected_ids:
        milestones = await db.milestones.find({"id": {"$in": selected_ids}}, {"_id": 0}).sort("order", 1).to_list(100)

    # Also get completed requirements for highlights
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    slide = prs.slides.add_slide(prs.slide_layouts[6])  # Blank layout

    # Colors
    TEAL = RGBColor(0, 128, 128)
    WHITE = RGBColor(255, 255, 255)
    BLACK = RGBColor(0, 0, 0)
    DARK_GRAY = RGBColor(51, 51, 51)
    LIGHT_GRAY = RGBColor(240, 240, 240)
    GREEN = RGBColor(34, 139, 34)
    YELLOW = RGBColor(204, 204, 0)
    RED = RGBColor(220, 20, 60)
    BLUE = RGBColor(0, 102, 204)
    GRAY = RGBColor(169, 169, 169)

    status_colors = {"G": GREEN, "Y": YELLOW, "R": RED, "C": BLUE, "N": GRAY}
    status_labels = {"G": "On Track", "Y": "At Risk", "R": "Off Track", "C": "Complete", "N": "Not Started"}

    # ─── Header ───
    # Project name
    txBox = slide.shapes.add_textbox(Inches(0.3), Inches(0.2), Inches(8), Inches(0.6))
    tf = txBox.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = f"Project Name: {doc.get('project_name', '')}"
    p.font.size = Pt(12)
    p.font.color.rgb = DARK_GRAY

    # Owner
    txBox2 = slide.shapes.add_textbox(Inches(0.3), Inches(0.7), Inches(8), Inches(0.3))
    tf2 = txBox2.text_frame
    p2 = tf2.paragraphs[0]
    p2.text = f"Owner: {doc.get('owner', '')}  {doc.get('report_date', '')}"
    p2.font.size = Pt(10)
    p2.font.color.rgb = DARK_GRAY

    # Status box
    status_val = doc.get("overall_status", "G")
    s_color = status_colors.get(status_val, GREEN)

    txBox3 = slide.shapes.add_textbox(Inches(8.5), Inches(0.3), Inches(1), Inches(0.3))
    tf3 = txBox3.text_frame
    p3 = tf3.paragraphs[0]
    p3.text = "Status"
    p3.font.size = Pt(9)
    p3.alignment = PP_ALIGN.CENTER
    p3.font.color.rgb = DARK_GRAY

    shape = slide.shapes.add_shape(1, Inches(8.7), Inches(0.6), Inches(0.5), Inches(0.35))  # rectangle
    shape.fill.solid()
    shape.fill.fore_color.rgb = s_color
    shape.line.fill.background()
    tf_s = shape.text_frame
    tf_s.paragraphs[0].text = status_val
    tf_s.paragraphs[0].font.size = Pt(14)
    tf_s.paragraphs[0].font.bold = True
    tf_s.paragraphs[0].font.color.rgb = WHITE
    tf_s.paragraphs[0].alignment = PP_ALIGN.CENTER

    # ─── Quadrant Headers ───
    left_w = Inches(6.2)
    right_w = Inches(5.8)
    header_h = Inches(0.35)
    top_y = Inches(1.2)

    def add_header_bar(x, y, w, h, text):
        shape = slide.shapes.add_shape(1, x, y, w, h)
        shape.fill.solid()
        shape.fill.fore_color.rgb = TEAL
        shape.line.fill.background()
        tf = shape.text_frame
        tf.paragraphs[0].text = text
        tf.paragraphs[0].font.size = Pt(11)
        tf.paragraphs[0].font.bold = True
        tf.paragraphs[0].font.color.rgb = WHITE
        tf.paragraphs[0].alignment = PP_ALIGN.CENTER

    # Q1: Project Description/Goals header
    add_header_bar(Inches(0.3), top_y, left_w, header_h, "Project Description/Goals")

    # Q2: Milestones header
    add_header_bar(Inches(6.6), top_y, right_w, header_h, "Milestones")

    # Q1 Content: Goals
    goals_y = top_y + header_h + Inches(0.05)
    txBox_g = slide.shapes.add_textbox(Inches(0.3), goals_y, left_w, Inches(1.5))
    tf_g = txBox_g.text_frame
    tf_g.word_wrap = True
    for line in (doc.get("goals", "") or "").split("\n"):
        if line.strip():
            p = tf_g.add_paragraph() if tf_g.paragraphs[0].text else tf_g.paragraphs[0]
            p.text = line
            p.font.size = Pt(9)
            p.font.color.rgb = DARK_GRAY
            p.space_after = Pt(2)

    # Q3/Q4: Highlights and Upcoming
    mid_y = Inches(3.0)
    half_left = Inches(3.05)

    add_header_bar(Inches(0.3), mid_y, half_left, header_h, "Highlights / Major Accomplishments")
    add_header_bar(Inches(3.4), mid_y, half_left, header_h, "Upcoming Activities")

    # Highlights content
    hl_y = mid_y + header_h + Inches(0.05)
    txBox_h = slide.shapes.add_textbox(Inches(0.3), hl_y, half_left, Inches(1.8))
    tf_h = txBox_h.text_frame
    tf_h.word_wrap = True
    for hl in doc.get("highlights", []):
        p = tf_h.add_paragraph() if tf_h.paragraphs[0].text else tf_h.paragraphs[0]
        p.text = f"• {hl}"
        p.font.size = Pt(9)
        p.font.color.rgb = DARK_GRAY
        p.space_after = Pt(2)

    # Upcoming content
    txBox_u = slide.shapes.add_textbox(Inches(3.4), hl_y, half_left, Inches(1.8))
    tf_u = txBox_u.text_frame
    tf_u.word_wrap = True
    for up in doc.get("upcoming", []):
        p = tf_u.add_paragraph() if tf_u.paragraphs[0].text else tf_u.paragraphs[0]
        p.text = f"• {up}"
        p.font.size = Pt(9)
        p.font.color.rgb = DARK_GRAY
        p.space_after = Pt(2)

    # Q2 Content: Milestones table
    ms_y = top_y + header_h + Inches(0.05)
    # Table with columns: Milestone, End Date, Status
    if milestones:
        rows = len(milestones) + 1
        table = slide.shapes.add_table(rows, 3, Inches(6.6), ms_y, right_w, Inches(0.3 * rows)).table
        table.columns[0].width = Inches(3.5)
        table.columns[1].width = Inches(1.2)
        table.columns[2].width = Inches(1.1)
        # Header row
        for i, h in enumerate(["Milestone", "End Date", "Status"]):
            cell = table.cell(0, i)
            cell.text = h
            cell.fill.solid()
            cell.fill.fore_color.rgb = RGBColor(230, 230, 230)
            for p in cell.text_frame.paragraphs:
                p.font.size = Pt(9)
                p.font.bold = True
                p.font.color.rgb = DARK_GRAY
        # Data rows
        ms_status_map = {"Completed": "C", "In Progress": "G", "At Risk": "Y", "Delayed": "R", "Off Track": "R", "Not Started": "N"}
        for idx, ms in enumerate(milestones):
            table.cell(idx + 1, 0).text = ms.get("title", "")
            table.cell(idx + 1, 1).text = ms.get("target_end", "")
            ms_st = ms_status_map.get(ms.get("status", "Not Started"), "N")
            table.cell(idx + 1, 2).text = ms_st
            for col in range(3):
                for p in table.cell(idx + 1, col).text_frame.paragraphs:
                    p.font.size = Pt(8)
                    p.font.color.rgb = DARK_GRAY

    # ─── Issues/Risks Table ───
    issues = doc.get("issues", [])
    issue_y = Inches(5.0)
    add_header_bar(Inches(0.3), issue_y, Inches(12.1), header_h, "Issues/Risks")

    if issues:
        i_rows = len(issues) + 1
        i_table = slide.shapes.add_table(i_rows, 5, Inches(0.3), issue_y + header_h + Inches(0.05), Inches(12.1), Inches(0.3 * i_rows)).table
        i_table.columns[0].width = Inches(3.5)
        i_table.columns[1].width = Inches(1.5)
        i_table.columns[2].width = Inches(4)
        i_table.columns[3].width = Inches(1.2)
        i_table.columns[4].width = Inches(1.9)
        for i, h in enumerate(["Issue / Risks", "Owner(s)", "Mitigation / Next Steps", "Impact (H/M/L)", "Due Date"]):
            cell = i_table.cell(0, i)
            cell.text = h
            cell.fill.solid()
            cell.fill.fore_color.rgb = RGBColor(230, 230, 230)
            for p in cell.text_frame.paragraphs:
                p.font.size = Pt(9)
                p.font.bold = True
                p.font.color.rgb = DARK_GRAY
        for idx, issue in enumerate(issues):
            i_table.cell(idx + 1, 0).text = issue.get("issue", "")
            i_table.cell(idx + 1, 1).text = issue.get("owner", "")
            i_table.cell(idx + 1, 2).text = issue.get("mitigation", "")
            i_table.cell(idx + 1, 3).text = issue.get("impact", "")
            i_table.cell(idx + 1, 4).text = issue.get("due_date", "")
            for col in range(5):
                for p in i_table.cell(idx + 1, col).text_frame.paragraphs:
                    p.font.size = Pt(8)
                    p.font.color.rgb = DARK_GRAY

    # ─── Legend ───
    legend_y = Inches(7.0)
    txBox_l = slide.shapes.add_textbox(Inches(0.3), legend_y, Inches(10), Inches(0.3))
    tf_l = txBox_l.text_frame
    p_l = tf_l.paragraphs[0]
    p_l.font.size = Pt(8)
    legend_items = [("G", "On Track", GREEN), ("Y", "At Risk", YELLOW), ("R", "Off Track", RED), ("N", "Not Started", GRAY), ("C", "Complete", BLUE)]
    for code, label, color in legend_items:
        run = p_l.add_run()
        run.text = f"  {code} {label}  "
        run.font.size = Pt(8)
        run.font.color.rgb = color

    # Save
    buffer = io.BytesIO()
    prs.save(buffer)
    buffer.seek(0)
    filename = f"QuadChart_{doc.get('report_date', 'export').replace('/', '-')}.pptx"
    return StreamingResponse(
        buffer,
        media_type="application/vnd.openxmlformats-officedocument.presentationml.presentation",
        headers={"Content-Disposition": f"attachment; filename={filename}"}
    )



# Pain Points

@api_router.get("/painpoints")
async def get_painpoints(product_id: str = Query(None)):
    pf = {"product_id": product_id} if product_id else {}
    items = await db.painpoints.find(pf, {"_id": 0}).sort("order", 1).to_list(100)
    return items

@api_router.post("/painpoints")
async def create_painpoint(data: PainPointCreate):
    pf = {"product_id": data.product_id} if data.product_id else {}
    count = await db.painpoints.count_documents(pf)
    point = PainPoint(title=data.title, description=data.description, product_id=data.product_id, order=count)
    await db.painpoints.insert_one(point.model_dump())
    return point

@api_router.patch("/painpoints/{pid}")
async def update_painpoint(pid: str, update: PainPointUpdate):
    d = {k: v for k, v in update.model_dump().items() if v is not None}
    if not d:
        raise HTTPException(status_code=400, detail="No fields")
    result = await db.painpoints.find_one_and_update({"id": pid}, {"$set": d}, return_document=True, projection={"_id": 0})
    if not result:
        raise HTTPException(status_code=404, detail="Not found")
    return result

@api_router.delete("/painpoints/{pid}")
async def delete_painpoint(pid: str):
    r = await db.painpoints.delete_one({"id": pid})
    if r.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Not found")
    return {"status": "deleted"}

# Requirements (To-Be Enhancements)
@api_router.get("/requirements")
async def get_requirements(product_id: str = Query(None)):
    pf = {"product_id": product_id} if product_id else {}
    return await db.requirements.find(pf, {"_id": 0}).sort([("order", 1), ("created_at", 1)]).to_list(200)

@api_router.post("/requirements")
async def create_requirement(data: RequirementCreate):
    pf = {"product_id": data.product_id} if data.product_id else {}
    # Get the highest req_number and order for this product, then increment
    last_req = await db.requirements.find_one(pf, sort=[("req_number", -1)])
    next_number = (last_req.get("req_number", 0) if last_req else 0) + 1
    last_order = await db.requirements.find_one(pf, sort=[("order", -1)])
    next_order = (last_order.get("order", 0) if last_order else 0) + 1
    req = Requirement(req_number=next_number, order=next_order, **data.model_dump())
    await db.requirements.insert_one(req.model_dump())
    # Notify assigned users
    if data.assigned_to:
        await create_notification_for_users(
            data.assigned_to, "assignment",
            "New Requirement Assigned",
            f'You were assigned to requirement "{data.title}"' + (f' (due {data.due_date})' if data.due_date else ''),
            product_id=data.product_id, link_panel="tobe-enhancements"
        )
    return req

@api_router.post("/requirements/reorder")
async def reorder_requirements(data: dict):
    """Reorder requirements by swapping two items"""
    req_id = data.get("id")
    direction = data.get("direction")  # "up" or "down"
    
    if not req_id or direction not in ["up", "down"]:
        raise HTTPException(status_code=400, detail="Invalid parameters")
    
    # Get current requirement
    current = await db.requirements.find_one({"id": req_id}, {"_id": 0})
    if not current:
        raise HTTPException(status_code=404, detail="Requirement not found")
    
    current_order = current.get("order", 0)
    product_id = current.get("product_id", "")
    pf = {"product_id": product_id} if product_id else {}
    
    # Find the adjacent requirement WITHIN THE SAME PRODUCT
    if direction == "up":
        adjacent = await db.requirements.find_one(
            {**pf, "order": {"$lt": current_order}},
            sort=[("order", -1)],
            projection={"_id": 0}
        )
    else:  # down
        adjacent = await db.requirements.find_one(
            {**pf, "order": {"$gt": current_order}},
            sort=[("order", 1)],
            projection={"_id": 0}
        )
    
    if not adjacent:
        return {"status": "no_change", "message": "Already at boundary"}
    
    # Swap order values only
    adjacent_order = adjacent.get("order", 0)
    await db.requirements.update_one({"id": req_id}, {"$set": {"order": adjacent_order}})
    await db.requirements.update_one({"id": adjacent["id"]}, {"$set": {"order": current_order}})
    
    # Re-number all items sequentially within this product
    all_reqs = await db.requirements.find(pf, {"_id": 0}).sort("order", 1).to_list(500)
    for idx, r in enumerate(all_reqs, 1):
        if r.get("req_number") != idx:
            await db.requirements.update_one({"id": r["id"]}, {"$set": {"req_number": idx}})
    
    return {"status": "reordered"}

@api_router.patch("/requirements/{rid}")
async def update_requirement(rid: str, update: RequirementUpdate):
    d = {k: v for k, v in update.model_dump().items() if v is not None}
    if not d:
        raise HTTPException(status_code=400, detail="No fields")
    # Get old data to check for new assignees
    old = await db.requirements.find_one({"id": rid}, {"_id": 0})
    result = await db.requirements.find_one_and_update({"id": rid}, {"$set": d}, return_document=True, projection={"_id": 0})
    if not result:
        raise HTTPException(status_code=404, detail="Not found")
    # Notify newly assigned users
    if "assigned_to" in d and old:
        old_assigned = set(old.get("assigned_to", []) if isinstance(old.get("assigned_to"), list) else [old.get("assigned_to", "")] if old.get("assigned_to") else [])
        new_assigned = set(d["assigned_to"]) if isinstance(d["assigned_to"], list) else {d["assigned_to"]} if d["assigned_to"] else set()
        newly_added = new_assigned - old_assigned
        if newly_added:
            title_text = result.get("title", "a requirement")
            due_text = f' (due {result.get("due_date")})' if result.get("due_date") else ""
            await create_notification_for_users(
                list(newly_added), "assignment",
                "Requirement Assigned",
                f'You were assigned to requirement "{title_text}"{due_text}',
                product_id=result.get("product_id", ""), link_panel="tobe-enhancements"
            )
    return result

@api_router.delete("/requirements/{rid}")
async def delete_requirement(rid: str):
    r = await db.requirements.delete_one({"id": rid})
    if r.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Not found")
    # Also delete associated comments
    await db.requirement_comments.delete_many({"requirement_id": rid})
    return {"status": "deleted"}

# Requirement Comments
@api_router.get("/requirements/{rid}/comments")
async def get_requirement_comments(rid: str):
    return await db.requirement_comments.find({"requirement_id": rid}, {"_id": 0}).sort("created_at", 1).to_list(100)

@api_router.post("/requirements/{rid}/comments")
async def create_requirement_comment(rid: str, data: RequirementCommentCreate):
    # Verify requirement exists
    existing = await db.requirements.find_one({"id": rid}, {"_id": 0})
    if not existing:
        raise HTTPException(status_code=404, detail="Requirement not found")
    comment = RequirementComment(requirement_id=rid, **data.model_dump())
    await db.requirement_comments.insert_one(comment.model_dump())
    return comment

@api_router.delete("/requirements/comments/{cid}")
async def delete_requirement_comment(cid: str):
    r = await db.requirement_comments.delete_one({"id": cid})
    if r.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Not found")
    return {"status": "deleted"}

# Stakeholders
@api_router.get("/stakeholders")
async def get_stakeholders(product_id: str = Query(None)):
    pf = {"product_id": product_id} if product_id else {}
    return await db.stakeholders.find(pf, {"_id": 0}).sort("order", 1).to_list(100)

@api_router.post("/stakeholders")
async def create_stakeholder(data: StakeholderCreate):
    pf = {"product_id": data.product_id, "type": data.type} if data.product_id else {"type": data.type}
    count = await db.stakeholders.count_documents(pf)
    s = Stakeholder(**data.model_dump(), order=count)
    await db.stakeholders.insert_one(s.model_dump())
    return s

@api_router.patch("/stakeholders/{sid}")
async def update_stakeholder(sid: str, update: StakeholderUpdate):
    d = {k: v for k, v in update.model_dump().items() if v is not None}
    if not d:
        raise HTTPException(status_code=400, detail="No fields")
    result = await db.stakeholders.find_one_and_update({"id": sid}, {"$set": d}, return_document=True, projection={"_id": 0})
    if not result:
        raise HTTPException(status_code=404, detail="Not found")
    return result

@api_router.delete("/stakeholders/{sid}")
async def delete_stakeholder(sid: str):
    r = await db.stakeholders.delete_one({"id": sid})
    if r.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Not found")
    return {"status": "deleted"}

class ReorderItem(BaseModel):
    id: str
    order: int

class ReorderRequest(BaseModel):
    items: List[ReorderItem]

@api_router.post("/stakeholders/reorder")
async def reorder_stakeholders(data: ReorderRequest):
    for item in data.items:
        await db.stakeholders.update_one({"id": item.id}, {"$set": {"order": item.order}})
    return {"status": "ok"}

# UAT
@api_router.get("/uat")
async def get_uat(product_id: str = Query(None)):
    pf = {"product_id": product_id} if product_id else {}
    return await db.uat.find(pf, {"_id": 0}).sort([("order", 1), ("created_at", 1)]).to_list(200)

@api_router.post("/uat")
async def create_uat(data: UATItemCreate):
    pf = {"product_id": data.product_id} if data.product_id else {}
    last_order = await db.uat.find_one(pf, sort=[("order", -1)])
    next_order = (last_order.get("order", 0) if last_order else 0) + 1
    last_num = await db.uat.find_one(pf, sort=[("uat_number", -1)])
    next_number = (last_num.get("uat_number", 0) if last_num else 0) + 1
    item = UATItem(order=next_order, uat_number=next_number, **data.model_dump())
    await db.uat.insert_one(item.model_dump())
    # Notify assigned users
    if data.assigned_to:
        await create_notification_for_users(
            data.assigned_to, "assignment",
            "New UAT Item Assigned",
            f'You were assigned to UAT item "{data.title}"' + (f' (due {data.due_date})' if data.due_date else ''),
            product_id=data.product_id, link_panel="uat"
        )
    return item

@api_router.post("/uat/reorder")
async def reorder_uat(data: dict):
    item_id = data.get("id")
    direction = data.get("direction")
    if not item_id or direction not in ["up", "down"]:
        raise HTTPException(status_code=400, detail="Invalid parameters")
    current = await db.uat.find_one({"id": item_id}, {"_id": 0})
    if not current:
        raise HTTPException(status_code=404, detail="UAT item not found")
    current_order = current.get("order", 0)
    product_id = current.get("product_id", "")
    pf = {"product_id": product_id} if product_id else {}
    
    if direction == "up":
        adjacent = await db.uat.find_one(
            {**pf, "order": {"$lt": current_order}},
            sort=[("order", -1)],
            projection={"_id": 0}
        )
    else:
        adjacent = await db.uat.find_one(
            {**pf, "order": {"$gt": current_order}},
            sort=[("order", 1)],
            projection={"_id": 0}
        )
    if not adjacent:
        return {"status": "no_change", "message": "Already at boundary"}
    adjacent_order = adjacent.get("order", 0)
    await db.uat.update_one({"id": item_id}, {"$set": {"order": adjacent_order}})
    await db.uat.update_one({"id": adjacent["id"]}, {"$set": {"order": current_order}})
    
    # Re-number all items sequentially within this product
    all_items = await db.uat.find(pf, {"_id": 0}).sort("order", 1).to_list(500)
    for idx, item in enumerate(all_items, 1):
        if item.get("uat_number") != idx:
            await db.uat.update_one({"id": item["id"]}, {"$set": {"uat_number": idx}})
    
    return {"status": "reordered"}

@api_router.patch("/uat/{uid}")
async def update_uat(uid: str, update: UATItemUpdate):
    d = {k: v for k, v in update.model_dump().items() if v is not None}
    if not d:
        raise HTTPException(status_code=400, detail="No fields")
    if "tester_name" in d and d["tester_name"]:
        d["tested_at"] = datetime.now(timezone.utc).isoformat()
    old = await db.uat.find_one({"id": uid}, {"_id": 0})
    result = await db.uat.find_one_and_update({"id": uid}, {"$set": d}, return_document=True, projection={"_id": 0})
    if not result:
        raise HTTPException(status_code=404, detail="Not found")
    # Notify newly assigned users
    if "assigned_to" in d and old:
        old_assigned = set(old.get("assigned_to", []) if isinstance(old.get("assigned_to"), list) else [old.get("assigned_to", "")] if old.get("assigned_to") else [])
        new_assigned = set(d["assigned_to"]) if isinstance(d["assigned_to"], list) else {d["assigned_to"]} if d["assigned_to"] else set()
        newly_added = new_assigned - old_assigned
        if newly_added:
            title_text = result.get("title", "a UAT item")
            due_text = f' (due {result.get("due_date")})' if result.get("due_date") else ""
            await create_notification_for_users(
                list(newly_added), "assignment",
                "UAT Item Assigned",
                f'You were assigned to UAT item "{title_text}"{due_text}',
                product_id=result.get("product_id", ""), link_panel="uat"
            )
    return result

@api_router.delete("/uat/{uid}")
async def delete_uat(uid: str):
    r = await db.uat.delete_one({"id": uid})
    if r.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Not found")
    return {"status": "deleted"}

# Go/No-Go
@api_router.get("/gonogo")
async def get_gonogo(product_id: str = Query(None)):
    pf = {"product_id": product_id} if product_id else {}
    return await db.gonogo.find(pf, {"_id": 0}).sort("created_at", -1).to_list(100)

@api_router.post("/gonogo")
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

@api_router.patch("/gonogo/{vid}")
async def update_gonogo(vid: str, update: GoNoGoVoteUpdate):
    d = {k: v for k, v in update.model_dump().items() if v is not None}
    if not d:
        raise HTTPException(status_code=400, detail="No fields")
    result = await db.gonogo.find_one_and_update({"id": vid}, {"$set": d}, return_document=True, projection={"_id": 0})
    if not result:
        raise HTTPException(status_code=404, detail="Not found")
    return result

@api_router.delete("/gonogo/{vid}")
async def delete_gonogo(vid: str):
    r = await db.gonogo.delete_one({"id": vid})
    if r.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Not found")
    return {"status": "deleted"}

# Mappings
@api_router.get("/mappings/programs")
async def get_programs():
    return {"programs": list(PROGRAM_TABS.keys()), "program_tabs": PROGRAM_TABS}

@api_router.get("/mappings/tabs")
async def get_mapping_tabs(program: str = "Program C"):
    tabs = PROGRAM_TABS.get(program, ["Region 1", "Region 3", "Region 4", "Region 5"])
    return {"tabs": tabs}

@api_router.get("/mappings/{tab}")
async def get_mappings(tab: str, program: str = "Program C", product_id: str = Query(None)):
    pf = {"tab": tab, "program": program}
    if product_id:
        pf["product_id"] = product_id
    items = await db.mappings.find(pf, {"_id": 0}).to_list(500)
    return items

@api_router.patch("/mappings/{row_id}")
async def update_mapping(row_id: str, update: MappingRowUpdate):
    d = {k: v for k, v in update.model_dump().items() if v is not None}
    if not d:
        raise HTTPException(status_code=400, detail="No fields")
    result = await db.mappings.find_one_and_update({"id": row_id}, {"$set": d}, return_document=True, projection={"_id": 0})
    if not result:
        raise HTTPException(status_code=404, detail="Not found")
    return result

@api_router.post("/mappings/{tab}")
async def create_mapping(tab: str, row: MappingRowCreate, program: str = "Program C", product_id: str = Query(None)):
    mapping = MappingRow(program=program, tab=tab, product_id=product_id or "", **row.model_dump())
    await db.mappings.insert_one(mapping.model_dump())
    return {k: v for k, v in mapping.model_dump().items() if k != "_id"}

@api_router.delete("/mappings/{row_id}")
async def delete_mapping(row_id: str):
    r = await db.mappings.delete_one({"id": row_id})
    if r.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Not found")
    return {"status": "deleted"}

# Mapping Columns
DEFAULT_COLUMNS = [
    {"id": "col_section", "name": "Section", "key": "section", "order": 0, "width": "w-[12%]", "editable": True, "deletable": False},
    {"id": "col_source_label", "name": "Source Label", "key": "cas_label", "order": 1, "width": "w-[15%]", "editable": True, "deletable": True},
    {"id": "col_source_field", "name": "Source Field", "key": "cas_api_field", "order": 2, "width": "w-[15%]", "editable": True, "deletable": True},
    {"id": "col_sf_object", "name": "SF Object", "key": "sf_object", "order": 3, "width": "w-[12%]", "editable": True, "deletable": True},
    {"id": "col_sf_field", "name": "SF Field", "key": "sf_field", "order": 4, "width": "w-[15%]", "editable": True, "deletable": True},
]

@api_router.get("/mapping-columns")
async def get_mapping_columns():
    columns = await db.mapping_columns.find({}, {"_id": 0}).sort("order", 1).to_list(50)
    if not columns:
        # Seed default columns
        for col in DEFAULT_COLUMNS:
            await db.mapping_columns.insert_one(col)
        columns = DEFAULT_COLUMNS
    return columns

@api_router.post("/mapping-columns")
async def create_mapping_column(data: MappingColumnCreate):
    # Generate key from name if not provided
    key = data.key if data.key else data.name.lower().replace(" ", "_")
    # Get next order
    last_col = await db.mapping_columns.find_one({}, sort=[("order", -1)])
    next_order = (last_col.get("order", 0) if last_col else 0) + 1
    col = MappingColumn(name=data.name, key=key, order=next_order)
    col_dict = col.model_dump()
    col_dict["editable"] = True
    col_dict["deletable"] = True
    await db.mapping_columns.insert_one(col_dict)
    return col_dict

@api_router.patch("/mapping-columns/{col_id}")
async def update_mapping_column(col_id: str, name: str):
    result = await db.mapping_columns.find_one_and_update(
        {"id": col_id}, 
        {"$set": {"name": name}}, 
        return_document=True, 
        projection={"_id": 0}
    )
    if not result:
        raise HTTPException(status_code=404, detail="Not found")
    return result

@api_router.delete("/mapping-columns/{col_id}")
async def delete_mapping_column(col_id: str):
    # Check if column is deletable
    col = await db.mapping_columns.find_one({"id": col_id})
    if col and col.get("deletable") == False:
        raise HTTPException(status_code=400, detail="This column cannot be deleted")
    r = await db.mapping_columns.delete_one({"id": col_id})
    if r.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Not found")
    return {"status": "deleted"}

# Milestones
@api_router.get("/milestones")
async def get_milestones(product_id: str = Query(None)):
    pf = {"product_id": product_id} if product_id else {}
    return await db.milestones.find(pf, {"_id": 0}).sort("order", 1).to_list(100)

@api_router.post("/milestones")
async def create_milestone(data: MilestoneCreate):
    pf = {"product_id": data.product_id} if data.product_id else {}
    count = await db.milestones.count_documents(pf)
    m = Milestone(**data.model_dump(), order=count)
    await db.milestones.insert_one(m.model_dump())
    return m

@api_router.patch("/milestones/{mid}")
async def update_milestone(mid: str, update: MilestoneUpdate):
    d = {k: v for k, v in update.model_dump().items() if v is not None}
    if not d:
        raise HTTPException(status_code=400, detail="No fields")
    result = await db.milestones.find_one_and_update({"id": mid}, {"$set": d}, return_document=True, projection={"_id": 0})
    if not result:
        raise HTTPException(status_code=404, detail="Not found")
    return result

@api_router.delete("/milestones/{mid}")
async def delete_milestone(mid: str):
    r = await db.milestones.delete_one({"id": mid})
    if r.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Not found")
    return {"status": "deleted"}

@api_router.post("/milestones/reorder")
async def reorder_milestones(data: ReorderRequest):
    for item in data.items:
        await db.milestones.update_one({"id": item.id}, {"$set": {"order": item.order}})
    return {"status": "ok"}

# Process flow image upload
CHUNK_SIZE = 1024 * 1024  # 1MB chunks

@api_router.post("/process-flow/upload/{flow_type}")
async def upload_process_flow_image(flow_type: str, file: UploadFile = File(...)):
    if flow_type not in ("asis", "tobe"):
        raise HTTPException(status_code=400, detail="Invalid flow type")
    ext = file.filename.split(".")[-1] if "." in file.filename else "png"
    filename = f"{flow_type}_flow_{uuid.uuid4().hex[:8]}.{ext}"
    filepath = UPLOADS_DIR / filename
    with open(filepath, "wb") as f:
        while chunk := await file.read(CHUNK_SIZE):
            f.write(chunk)
    url = f"/api/uploads/{filename}"
    await db.settings.update_one(
        {"key": f"{flow_type}_process_flow_image"},
        {"$set": {"key": f"{flow_type}_process_flow_image", "value": url}},
        upsert=True
    )
    return {"url": url, "filename": filename}

@api_router.get("/process-flow/image/{flow_type}")
async def get_process_flow_image(flow_type: str):
    doc = await db.settings.find_one({"key": f"{flow_type}_process_flow_image"}, {"_id": 0})
    return {"url": doc["value"] if doc else ""}

@api_router.delete("/process-flow/image/{flow_type}")
async def delete_process_flow_image(flow_type: str):
    doc = await db.settings.find_one({"key": f"{flow_type}_process_flow_image"}, {"_id": 0})
    if doc and doc.get("value"):
        fname = doc["value"].split("/")[-1]
        fpath = UPLOADS_DIR / fname
        if fpath.exists():
            fpath.unlink()
    await db.settings.delete_one({"key": f"{flow_type}_process_flow_image"})
    return {"status": "deleted"}

# ─── Export Endpoints ───
import io
from fpdf import FPDF
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH

async def gather_prd_data():
    goal_doc = await db.settings.find_one({"key": "project_goal"}, {"_id": 0})
    goal_text = goal_doc["value"] if goal_doc else ""
    # Strip HTML tags for plain text export
    import re
    goal_plain = re.sub(r'<[^>]+>', ' ', goal_text).strip()
    goal_plain = re.sub(r'\s+', ' ', goal_plain)

    stakeholders = await db.stakeholders.find({}, {"_id": 0}).sort("order", 1).to_list(100)
    painpoints = await db.painpoints.find({}, {"_id": 0}).to_list(100)
    requirements = await db.requirements.find({}, {"_id": 0}).to_list(100)
    uat_items = await db.uat.find({}, {"_id": 0}).to_list(100)
    milestones = await db.milestones.find({}, {"_id": 0}).sort("order", 1).to_list(100)
    feedback = await db.feedback.find({}, {"_id": 0}).to_list(100)
    votes = await db.gonogo.find({}, {"_id": 0}).to_list(100)
    return {
        "goal": goal_plain,
        "stakeholders_business": [s for s in stakeholders if s.get("type") != "it"],
        "stakeholders_it": [s for s in stakeholders if s.get("type") == "it"],
        "painpoints": painpoints,
        "requirements": requirements,
        "uat": uat_items,
        "milestones": milestones,
        "feedback": feedback,
        "votes": votes,
    }

def sanitize(text):
    """Replace unicode chars not supported by standard PDF fonts."""
    replacements = {'\u2013': '-', '\u2014': '--', '\u2018': "'", '\u2019': "'", '\u201c': '"', '\u201d': '"', '\u2026': '...', '\u00a0': ' ', '\u2022': '-', '\u00b7': '-', '\u2192': '->', '\u2190': '<-'}
    for k, v in replacements.items():
        text = text.replace(k, v)
    return text.encode('latin-1', 'replace').decode('latin-1')

@api_router.get("/export/pdf")
async def export_pdf():
    data = await gather_prd_data()
    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=20)
    pdf.add_page()

    # Title
    pdf.set_font("Helvetica", "B", 24)
    pdf.cell(0, 14, "Product Builder PRD", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "", 11)
    pdf.set_text_color(100, 100, 100)
    pdf.cell(0, 8, "Student Consent Compliance Initiative", new_x="LMARGIN", new_y="NEXT")
    pdf.set_text_color(0, 0, 0)
    pdf.ln(6)

    # Project Overview
    if data["goal"]:
        pdf.set_font("Helvetica", "B", 14)
        pdf.cell(0, 10, "Project Overview", new_x="LMARGIN", new_y="NEXT")
        pdf.set_font("Helvetica", "", 10)
        pdf.multi_cell(0, 6, sanitize(data["goal"]))
        pdf.ln(4)

    # Business Stakeholders
    if data["stakeholders_business"]:
        pdf.set_font("Helvetica", "B", 14)
        pdf.cell(0, 10, "Business Stakeholders", new_x="LMARGIN", new_y="NEXT")
        pdf.set_font("Helvetica", "", 10)
        for s in data["stakeholders_business"]:
            line = f"  - {s['name']}"
            if s.get("position"): line += f" ({s['position']})"
            pdf.cell(0, 6, sanitize(line), new_x="LMARGIN", new_y="NEXT")
        pdf.ln(4)

    # IT Stakeholders
    if data["stakeholders_it"]:
        pdf.set_font("Helvetica", "B", 14)
        pdf.cell(0, 10, "IT Stakeholders", new_x="LMARGIN", new_y="NEXT")
        pdf.set_font("Helvetica", "", 10)
        for s in data["stakeholders_it"]:
            line = f"  - {s['name']}"
            if s.get("position"): line += f" ({s['position']})"
            pdf.cell(0, 6, sanitize(line), new_x="LMARGIN", new_y="NEXT")
        pdf.ln(4)

    # Pain Points
    if data["painpoints"]:
        pdf.set_font("Helvetica", "B", 14)
        pdf.cell(0, 10, "Pain Points", new_x="LMARGIN", new_y="NEXT")
        pdf.set_font("Helvetica", "", 10)
        for p in data["painpoints"]:
            pdf.cell(0, 6, sanitize(f"  [{p.get('status','')}] {p['title']}"), new_x="LMARGIN", new_y="NEXT")
            if p.get("description"):
                pdf.set_font("Helvetica", "", 9)
                pdf.set_text_color(100, 100, 100)
                pdf.multi_cell(0, 5, sanitize(f"    {p['description']}"))
                pdf.set_text_color(0, 0, 0)
                pdf.set_font("Helvetica", "", 10)
        pdf.ln(4)

    # Requirements
    if data["requirements"]:
        pdf.set_font("Helvetica", "B", 14)
        pdf.cell(0, 10, "Requirements", new_x="LMARGIN", new_y="NEXT")
        pdf.set_font("Helvetica", "", 10)
        for r in data["requirements"]:
            pdf.cell(0, 6, sanitize(f"  [{r.get('priority','')}] [{r.get('status','')}] {r['title']}"), new_x="LMARGIN", new_y="NEXT")
            if r.get("description"):
                pdf.set_font("Helvetica", "", 9)
                pdf.set_text_color(100, 100, 100)
                pdf.multi_cell(0, 5, sanitize(f"    {r['description']}"))
                pdf.set_text_color(0, 0, 0)
                pdf.set_font("Helvetica", "", 10)
        pdf.ln(4)

    # Milestones
    if data["milestones"]:
        pdf.set_font("Helvetica", "B", 14)
        pdf.cell(0, 10, "Milestones", new_x="LMARGIN", new_y="NEXT")
        pdf.set_font("Helvetica", "", 10)
        for m in data["milestones"]:
            line = f"  [{m.get('status','')}] {m['title']} | Target: {m.get('target_start','')} - {m.get('target_end','')}"
            if m.get("actual_end"): line += f" | Actual End: {m['actual_end']}"
            pdf.cell(0, 6, sanitize(line), new_x="LMARGIN", new_y="NEXT")
        pdf.ln(4)

    # UAT
    if data["uat"]:
        pdf.set_font("Helvetica", "B", 14)
        pdf.cell(0, 10, "UAT Items", new_x="LMARGIN", new_y="NEXT")
        pdf.set_font("Helvetica", "", 10)
        for u in data["uat"]:
            line = f"  [{u.get('priority','')}] [{u.get('status','')}] {u['title']}"
            if u.get("tester_name"): line += f" | Tester: {u['tester_name']}"
            pdf.cell(0, 6, sanitize(line), new_x="LMARGIN", new_y="NEXT")
        pdf.ln(4)

    # Go/No-Go
    if data["votes"]:
        pdf.set_font("Helvetica", "B", 14)
        pdf.cell(0, 10, "Go / No-Go Votes", new_x="LMARGIN", new_y="NEXT")
        pdf.set_font("Helvetica", "", 10)
        for v in data["votes"]:
            line = f"  {v.get('stakeholder_name','Unknown')}: {v.get('vote','')}"
            if v.get("comment"): line += f" - {v['comment']}"
            pdf.cell(0, 6, sanitize(line), new_x="LMARGIN", new_y="NEXT")
        pdf.ln(4)

    # Feedback
    if data["feedback"]:
        pdf.set_font("Helvetica", "B", 14)
        pdf.cell(0, 10, "Stakeholder Feedback", new_x="LMARGIN", new_y="NEXT")
        pdf.set_font("Helvetica", "", 10)
        for f in data["feedback"]:
            pdf.cell(0, 6, sanitize(f"  [{f.get('category','')}] [{f.get('status','')}] {f.get('stakeholder_name','')}"), new_x="LMARGIN", new_y="NEXT")
            pdf.set_font("Helvetica", "", 9)
            pdf.set_text_color(100, 100, 100)
            pdf.multi_cell(0, 5, sanitize(f"    {f.get('comment','')}"))
            pdf.set_text_color(0, 0, 0)
            pdf.set_font("Helvetica", "", 10)

    buf = io.BytesIO()
    pdf.output(buf)
    buf.seek(0)
    return StreamingResponse(buf, media_type="application/pdf", headers={"Content-Disposition": "attachment; filename=Product_Builder_PRD.pdf"})


@api_router.get("/export/word")
async def export_word():
    data = await gather_prd_data()
    doc = Document()
    style = doc.styles["Normal"]
    style.font.size = Pt(10)
    style.font.name = "Calibri"

    # Title
    title = doc.add_heading("Product Builder PRD", level=0)
    title.alignment = WD_ALIGN_PARAGRAPH.LEFT
    sub = doc.add_paragraph("Student Consent Compliance Initiative")
    sub.runs[0].font.color.rgb = RGBColor(100, 100, 100)
    sub.runs[0].font.size = Pt(12)

    # Project Overview
    if data["goal"]:
        doc.add_heading("Project Overview", level=1)
        doc.add_paragraph(data["goal"])

    # Business Stakeholders
    if data["stakeholders_business"]:
        doc.add_heading("Business Stakeholders", level=1)
        for s in data["stakeholders_business"]:
            txt = s["name"]
            if s.get("position"): txt += f" - {s['position']}"
            doc.add_paragraph(txt, style="List Bullet")

    # IT Stakeholders
    if data["stakeholders_it"]:
        doc.add_heading("IT Stakeholders", level=1)
        for s in data["stakeholders_it"]:
            txt = s["name"]
            if s.get("position"): txt += f" - {s['position']}"
            doc.add_paragraph(txt, style="List Bullet")

    # Pain Points
    if data["painpoints"]:
        doc.add_heading("Pain Points", level=1)
        for p in data["painpoints"]:
            para = doc.add_paragraph(style="List Bullet")
            run = para.add_run(f"[{p.get('status','')}] ")
            run.bold = True
            para.add_run(p["title"])
            if p.get("description"):
                desc = doc.add_paragraph(p["description"])
                desc.paragraph_format.left_indent = Inches(0.5)
                desc.runs[0].font.color.rgb = RGBColor(100, 100, 100)

    # Requirements
    if data["requirements"]:
        doc.add_heading("Requirements", level=1)
        for r in data["requirements"]:
            para = doc.add_paragraph(style="List Bullet")
            run = para.add_run(f"[{r.get('priority','')}] [{r.get('status','')}] ")
            run.bold = True
            para.add_run(r["title"])
            if r.get("description"):
                desc = doc.add_paragraph(r["description"])
                desc.paragraph_format.left_indent = Inches(0.5)
                desc.runs[0].font.color.rgb = RGBColor(100, 100, 100)

    # Milestones
    if data["milestones"]:
        doc.add_heading("Milestones", level=1)
        table = doc.add_table(rows=1, cols=5)
        table.style = "Table Grid"
        hdr = table.rows[0].cells
        for i, h in enumerate(["Milestone", "Status", "Target Start", "Target End", "Actual End"]):
            hdr[i].text = h
            hdr[i].paragraphs[0].runs[0].bold = True
        for m in data["milestones"]:
            row = table.add_row().cells
            row[0].text = m["title"]
            row[1].text = m.get("status", "")
            row[2].text = m.get("target_start", "")
            row[3].text = m.get("target_end", "")
            row[4].text = m.get("actual_end", "")

    # UAT
    if data["uat"]:
        doc.add_heading("UAT Items", level=1)
        table = doc.add_table(rows=1, cols=5)
        table.style = "Table Grid"
        hdr = table.rows[0].cells
        for i, h in enumerate(["Title", "Priority", "Status", "Assigned To", "Tester"]):
            hdr[i].text = h
            hdr[i].paragraphs[0].runs[0].bold = True
        for u in data["uat"]:
            row = table.add_row().cells
            row[0].text = u["title"]
            row[1].text = u.get("priority", "")
            row[2].text = u.get("status", "")
            row[3].text = u.get("assigned_to", "")
            row[4].text = u.get("tester_name", "")

    # Go/No-Go
    if data["votes"]:
        doc.add_heading("Go / No-Go Votes", level=1)
        for v in data["votes"]:
            para = doc.add_paragraph(style="List Bullet")
            run = para.add_run(f"{v.get('stakeholder_name','Unknown')}: ")
            run.bold = True
            vote_text = v.get("vote", "")
            para.add_run(vote_text)
            if v.get("comment"): para.add_run(f" - {v['comment']}")

    # Feedback
    if data["feedback"]:
        doc.add_heading("Stakeholder Feedback", level=1)
        for f in data["feedback"]:
            para = doc.add_paragraph(style="List Bullet")
            run = para.add_run(f"[{f.get('category','')}] [{f.get('status','')}] {f.get('stakeholder_name','')} ")
            run.bold = True
            if f.get("comment"):
                desc = doc.add_paragraph(f["comment"])
                desc.paragraph_format.left_indent = Inches(0.5)
                desc.runs[0].font.color.rgb = RGBColor(100, 100, 100)

    buf = io.BytesIO()
    doc.save(buf)
    buf.seek(0)
    return StreamingResponse(buf, media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document", headers={"Content-Disposition": "attachment; filename=Product_Builder_PRD.docx"})

# ─── Admin Global Stakeholder Directory ───

@api_router.get("/admin/stakeholders")
async def get_global_stakeholders(user: dict = Depends(get_admin_user)):
    """Get all global stakeholders (admin only)."""
    return await db.global_stakeholders.find({}, {"_id": 0}).sort("name", 1).to_list(500)

@api_router.post("/admin/stakeholders")
async def create_global_stakeholder(data: GlobalStakeholderCreate, user: dict = Depends(get_admin_user)):
    """Create a global stakeholder (admin only)."""
    gs = GlobalStakeholder(**data.model_dump())
    await db.global_stakeholders.insert_one(gs.model_dump())
    return gs

@api_router.patch("/admin/stakeholders/{sid}")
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

@api_router.delete("/admin/stakeholders/{sid}")
async def delete_global_stakeholder(sid: str, user: dict = Depends(get_admin_user)):
    """Delete a global stakeholder (admin only)."""
    r = await db.global_stakeholders.delete_one({"id": sid})
    if r.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Global stakeholder not found")
    return {"status": "deleted"}


# ─── Import Global Stakeholders into a Product ───

@api_router.post("/stakeholders/import-global")
async def import_global_stakeholders(data: dict, user: dict = Depends(get_current_user)):
    """Import selected global stakeholders into a product. Body: {product_id, stakeholder_ids: [...]}"""
    product_id = data.get("product_id", "")
    stakeholder_ids = data.get("stakeholder_ids", [])
    if not product_id or not stakeholder_ids:
        raise HTTPException(status_code=400, detail="product_id and stakeholder_ids required")
    
    imported = []
    for sid in stakeholder_ids:
        gs = await db.global_stakeholders.find_one({"id": sid}, {"_id": 0})
        if not gs:
            continue
        # Check if already exists in product by name
        existing = await db.stakeholders.find_one({"product_id": product_id, "name": gs["name"]}, {"_id": 0})
        if existing:
            continue
        last_order = await db.stakeholders.find_one({"product_id": product_id}, sort=[("order", -1)])
        next_order = (last_order.get("order", 0) if last_order else 0) + 1
        new_s = Stakeholder(
            product_id=product_id,
            name=gs["name"],
            position=gs.get("position", ""),
            type=gs.get("type", "business"),
            order=next_order,
        )
        await db.stakeholders.insert_one(new_s.model_dump())
        imported.append(new_s.model_dump())
    
    return {"imported": len(imported), "stakeholders": imported}


# ─── Notification Helper ───

async def create_notification_for_users(user_names: list, notification_type: str, title: str, message: str, product_id: str = "", link_panel: str = ""):
    """Create notifications for users by their display name."""
    if not user_names:
        return
    product_name = ""
    if product_id:
        prod = await db.products.find_one({"id": product_id}, {"_id": 0})
        if prod:
            product_name = prod.get("name", "")
    
    # Find user IDs by name
    for name in user_names:
        user_doc = await db.users.find_one({"name": name}, {"_id": 0})
        if user_doc:
            notif = Notification(
                user_id=user_doc["id"],
                type=notification_type,
                title=title,
                message=message,
                product_id=product_id,
                product_name=product_name,
                link_panel=link_panel,
            )
            await db.notifications.insert_one(notif.model_dump())


# ─── Notification Endpoints ───

@api_router.get("/notifications")
async def get_notifications(user: dict = Depends(get_current_user)):
    """Get notifications for the current user."""
    notifs = await db.notifications.find(
        {"user_id": user["id"]},
        {"_id": 0}
    ).sort("created_at", -1).to_list(50)
    return notifs

@api_router.get("/notifications/unread-count")
async def get_unread_count(user: dict = Depends(get_current_user)):
    """Get count of unread notifications."""
    count = await db.notifications.count_documents({"user_id": user["id"], "is_read": False})
    return {"count": count}

@api_router.patch("/notifications/{nid}/read")
async def mark_notification_read(nid: str, user: dict = Depends(get_current_user)):
    """Mark a single notification as read."""
    result = await db.notifications.update_one(
        {"id": nid, "user_id": user["id"]},
        {"$set": {"is_read": True}}
    )
    if result.modified_count == 0:
        raise HTTPException(status_code=404, detail="Notification not found")
    return {"status": "read"}

@api_router.post("/notifications/mark-all-read")
async def mark_all_read(user: dict = Depends(get_current_user)):
    """Mark all notifications as read for the current user."""
    await db.notifications.update_many(
        {"user_id": user["id"], "is_read": False},
        {"$set": {"is_read": True}}
    )
    return {"status": "all_read"}

@api_router.delete("/notifications/{nid}")
async def delete_notification(nid: str, user: dict = Depends(get_current_user)):
    """Delete a notification."""
    result = await db.notifications.delete_one({"id": nid, "user_id": user["id"]})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Notification not found")
    return {"status": "deleted"}


# ─── Deadline Notification Check ───

@api_router.post("/notifications/check-deadlines")
async def check_deadline_notifications(user: dict = Depends(get_current_user)):
    """Check for approaching deadlines and create notifications if not already sent."""
    from datetime import timedelta
    user_name = user.get("name", "")
    user_id = user.get("id", "")
    now = datetime.now(timezone.utc)
    three_days = now + timedelta(days=3)
    
    # Get user's products
    if user.get("role") == "admin":
        products = await db.products.find({}, {"_id": 0}).to_list(500)
    else:
        assignments = await db.user_products.find({"user_id": user_id}, {"_id": 0}).to_list(100)
        product_ids = [a["product_id"] for a in assignments]
        products = await db.products.find({"id": {"$in": product_ids}}, {"_id": 0}).to_list(100)
    
    product_map = {p["id"]: p["name"] for p in products}
    pids = list(product_map.keys())
    created = 0
    
    # Check requirements
    reqs = await db.requirements.find({"product_id": {"$in": pids}, "due_date": {"$ne": ""}}, {"_id": 0}).to_list(500)
    for r in reqs:
        assigned = r.get("assigned_to", [])
        if isinstance(assigned, str):
            assigned = [assigned] if assigned else []
        if user_name not in assigned:
            continue
        try:
            due = datetime.fromisoformat(r["due_date"]).replace(tzinfo=timezone.utc)
        except Exception:
            continue
        if now.date() <= due.date() <= three_days.date():
            # Check if notification already exists for this item + user
            exists = await db.notifications.find_one({
                "user_id": user_id, 
                "type": "deadline",
                "title": {"$regex": "^Deadline"},
                "message": {"$regex": r["id"][:8]}
            })
            if not exists:
                days_left = (due.date() - now.date()).days
                urgency = "tomorrow" if days_left <= 1 else f"in {days_left} days"
                notif = Notification(
                    user_id=user_id, type="deadline",
                    title="Deadline Approaching",
                    message=f'Requirement "{r["title"]}" is due {urgency} ({r["due_date"]})',
                    product_id=r.get("product_id", ""),
                    product_name=product_map.get(r.get("product_id", ""), ""),
                    link_panel="tobe-enhancements",
                )
                await db.notifications.insert_one(notif.model_dump())
                created += 1
    
    # Check UAT items
    uats = await db.uat.find({"product_id": {"$in": pids}, "due_date": {"$ne": ""}}, {"_id": 0}).to_list(500)
    for u in uats:
        assigned = u.get("assigned_to", [])
        if isinstance(assigned, str):
            assigned = [assigned] if assigned else []
        if user_name not in assigned:
            continue
        try:
            due = datetime.fromisoformat(u["due_date"]).replace(tzinfo=timezone.utc)
        except Exception:
            continue
        if now.date() <= due.date() <= three_days.date():
            exists = await db.notifications.find_one({
                "user_id": user_id,
                "type": "deadline",
                "title": {"$regex": "^Deadline"},
                "message": {"$regex": u["id"][:8]}
            })
            if not exists:
                days_left = (due.date() - now.date()).days
                urgency = "tomorrow" if days_left <= 1 else f"in {days_left} days"
                notif = Notification(
                    user_id=user_id, type="deadline",
                    title="Deadline Approaching",
                    message=f'UAT item "{u["title"]}" is due {urgency} ({u["due_date"]})',
                    product_id=u.get("product_id", ""),
                    product_name=product_map.get(u.get("product_id", ""), ""),
                    link_panel="uat",
                )
                await db.notifications.insert_one(notif.model_dump())
                created += 1
    
    return {"checked": True, "notifications_created": created}


# ─── Calendar Endpoints ───

@api_router.get("/my-calendar")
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


@api_router.get("/master-calendar")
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


app.include_router(api_router)
app.mount("/api/uploads", StaticFiles(directory=str(UPLOADS_DIR)), name="uploads")

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=["*"],
    allow_headers=["*"],
)

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')

@app.on_event("startup")
async def startup_tasks():
    # Create admin user if not exists
    admin_exists = await db.users.find_one({"username": "admin"})
    if not admin_exists:
        admin_user = User(
            username="admin",
            password_hash=hash_password("Password123!"),
            name="Administrator",
            email="admin@productbuilder.com",
            role="admin"
        )
        await db.users.insert_one(admin_user.model_dump())
        logging.info("Admin user created: admin / Password123!")
    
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
    # Create index for UAT ordering
    await db.uat.create_index([("order", 1)])
    # Create indexes for user/product lookups
    await db.users.create_index([("username", 1)], unique=True)
    await db.user_products.create_index([("user_id", 1), ("product_id", 1)])


@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()
