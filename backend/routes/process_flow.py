"""Process flow image routes."""
from fastapi import APIRouter, UploadFile, File, HTTPException
import uuid
from core.database import db
from core.config import UPLOADS_DIR, CHUNK_SIZE

router = APIRouter()


@router.post("/process-flow/upload/{flow_type}")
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


@router.get("/process-flow/image/{flow_type}")
async def get_process_flow_image(flow_type: str):
    doc = await db.settings.find_one({"key": f"{flow_type}_process_flow_image"}, {"_id": 0})
    return {"url": doc["value"] if doc else ""}


@router.delete("/process-flow/image/{flow_type}")
async def delete_process_flow_image(flow_type: str):
    doc = await db.settings.find_one({"key": f"{flow_type}_process_flow_image"}, {"_id": 0})
    if doc and doc.get("value"):
        fname = doc["value"].split("/")[-1]
        fpath = UPLOADS_DIR / fname
        if fpath.exists():
            fpath.unlink()
    await db.settings.delete_one({"key": f"{flow_type}_process_flow_image"})
    return {"status": "deleted"}
