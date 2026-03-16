from fastapi import FastAPI, APIRouter, HTTPException
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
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

# Routes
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
    pipeline = [
        {"$group": {"_id": "$category", "count": {"$sum": 1}}}
    ]
    breakdown = {}
    async for doc in db.feedback.aggregate(pipeline):
        breakdown[doc["_id"]] = doc["count"]
    return {"total": total, "breakdown": breakdown}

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
