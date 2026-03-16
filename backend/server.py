from fastapi import FastAPI, APIRouter, HTTPException
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
import json
from pathlib import Path
from pydantic import BaseModel, Field, ConfigDict
from typing import List, Optional
import uuid
from datetime import datetime, timezone

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

app = FastAPI()
api_router = APIRouter(prefix="/api")

# Models
class FeedbackCreate(BaseModel):
    stakeholder_name: str
    role: str
    category: str
    comment: str

class Feedback(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    stakeholder_name: str
    role: str
    category: str
    comment: str
    timestamp: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    status: str = "Open"

class FeedbackStatusUpdate(BaseModel):
    status: str

class MappingRow(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    tab: str
    section: str = ""
    cas_label: str = ""
    cas_api_field: str = ""
    sf_object: str = ""
    sf_field: str = ""
    logic: str = ""
    enhancement_status: str = "Current"

class MappingRowUpdate(BaseModel):
    section: Optional[str] = None
    cas_label: Optional[str] = None
    cas_api_field: Optional[str] = None
    sf_object: Optional[str] = None
    sf_field: Optional[str] = None
    logic: Optional[str] = None
    enhancement_status: Optional[str] = None

class MappingRowCreate(BaseModel):
    section: str = ""
    cas_label: str = ""
    cas_api_field: str = ""
    sf_object: str = ""
    sf_field: str = ""
    logic: str = ""
    enhancement_status: str = "Current"

# Feedback routes
@api_router.get("/")
async def root():
    return {"message": "CAS Enhancements PRD API"}

@api_router.post("/feedback", response_model=Feedback)
async def create_feedback(input_data: FeedbackCreate):
    feedback = Feedback(**input_data.model_dump())
    doc = feedback.model_dump()
    await db.feedback.insert_one(doc)
    return feedback

@api_router.get("/feedback", response_model=List[Feedback])
async def get_feedback():
    items = await db.feedback.find({}, {"_id": 0}).sort("timestamp", -1).to_list(1000)
    return items

@api_router.patch("/feedback/{feedback_id}/status", response_model=Feedback)
async def update_feedback_status(feedback_id: str, update: FeedbackStatusUpdate):
    if update.status not in ["Open", "In Review", "Resolved"]:
        raise HTTPException(status_code=400, detail="Invalid status")
    result = await db.feedback.find_one_and_update(
        {"id": feedback_id},
        {"$set": {"status": update.status}},
        return_document=True,
        projection={"_id": 0}
    )
    if not result:
        raise HTTPException(status_code=404, detail="Feedback not found")
    return result

@api_router.get("/feedback/summary")
async def get_feedback_summary():
    total = await db.feedback.count_documents({})
    pipeline = [{"$group": {"_id": "$category", "count": {"$sum": 1}}}]
    breakdown = {}
    async for doc in db.feedback.aggregate(pipeline):
        breakdown[doc["_id"]] = doc["count"]
    return {"total": total, "breakdown": breakdown}

# Mapping routes
@api_router.get("/mappings/tabs")
async def get_mapping_tabs():
    tabs = await db.mappings.distinct("tab")
    if not tabs:
        return {"tabs": ["FLSA", "CASM", "TXAU", "TXDA"]}
    return {"tabs": sorted(tabs)}

@api_router.get("/mappings/{tab}")
async def get_mappings(tab: str):
    items = await db.mappings.find({"tab": tab}, {"_id": 0}).to_list(500)
    if not items:
        # Auto-seed from file if empty
        await seed_tab(tab)
        items = await db.mappings.find({"tab": tab}, {"_id": 0}).to_list(500)
    return items

@api_router.patch("/mappings/{row_id}")
async def update_mapping(row_id: str, update: MappingRowUpdate):
    update_dict = {k: v for k, v in update.model_dump().items() if v is not None}
    if not update_dict:
        raise HTTPException(status_code=400, detail="No fields to update")
    result = await db.mappings.find_one_and_update(
        {"id": row_id},
        {"$set": update_dict},
        return_document=True,
        projection={"_id": 0}
    )
    if not result:
        raise HTTPException(status_code=404, detail="Mapping row not found")
    return result

@api_router.post("/mappings/{tab}")
async def create_mapping(tab: str, row: MappingRowCreate):
    mapping = MappingRow(tab=tab, **row.model_dump())
    doc = mapping.model_dump()
    await db.mappings.insert_one(doc)
    return mapping

@api_router.delete("/mappings/{row_id}")
async def delete_mapping(row_id: str):
    result = await db.mappings.delete_one({"id": row_id})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Mapping row not found")
    return {"status": "deleted"}

@api_router.post("/mappings/seed")
async def seed_all_mappings():
    count = await db.mappings.count_documents({})
    if count > 0:
        return {"message": f"Already seeded with {count} rows", "seeded": False}
    seed_file = ROOT_DIR / "mapping_seed_data.json"
    if not seed_file.exists():
        raise HTTPException(status_code=500, detail="Seed data file not found")
    with open(seed_file) as f:
        data = json.load(f)
    total = 0
    for tab_name, rows in data.items():
        docs = []
        for row in rows:
            mapping = MappingRow(tab=tab_name, **row)
            docs.append(mapping.model_dump())
        if docs:
            await db.mappings.insert_many(docs)
            total += len(docs)
    return {"message": f"Seeded {total} rows", "seeded": True}

async def seed_tab(tab: str):
    seed_file = ROOT_DIR / "mapping_seed_data.json"
    if not seed_file.exists():
        return
    with open(seed_file) as f:
        data = json.load(f)
    if tab not in data:
        return
    docs = []
    for row in data[tab]:
        mapping = MappingRow(tab=tab, **row)
        docs.append(mapping.model_dump())
    if docs:
        await db.mappings.insert_many(docs)

app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=["*"],
    allow_headers=["*"],
)

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()
