"""Mapping routes."""
from fastapi import APIRouter, Query, HTTPException
from core.database import db
from core.config import PROGRAM_TABS, DEFAULT_COLUMNS
from models.mapping import MappingRow, MappingRowCreate, MappingRowUpdate, MappingColumn, MappingColumnCreate

router = APIRouter()


@router.get("/mappings/programs")
async def get_programs():
    return {"programs": list(PROGRAM_TABS.keys()), "program_tabs": PROGRAM_TABS}


@router.get("/mappings/tabs")
async def get_mapping_tabs(program: str = "Program C"):
    tabs = PROGRAM_TABS.get(program, ["Region 1", "Region 3", "Region 4", "Region 5"])
    return {"tabs": tabs}


@router.get("/mappings/{tab}")
async def get_mappings(tab: str, program: str = "Program C", product_id: str = Query(None)):
    pf = {"tab": tab, "program": program}
    if product_id:
        pf["product_id"] = product_id
    items = await db.mappings.find(pf, {"_id": 0}).to_list(500)
    return items


@router.patch("/mappings/{row_id}")
async def update_mapping(row_id: str, update: MappingRowUpdate):
    d = {k: v for k, v in update.model_dump().items() if v is not None}
    if not d:
        raise HTTPException(status_code=400, detail="No fields")
    result = await db.mappings.find_one_and_update({"id": row_id}, {"$set": d}, return_document=True, projection={"_id": 0})
    if not result:
        raise HTTPException(status_code=404, detail="Not found")
    return result


@router.post("/mappings/{tab}")
async def create_mapping(tab: str, row: MappingRowCreate, program: str = "Program C", product_id: str = Query(None)):
    mapping = MappingRow(program=program, tab=tab, product_id=product_id or "", **row.model_dump())
    await db.mappings.insert_one(mapping.model_dump())
    return {k: v for k, v in mapping.model_dump().items() if k != "_id"}


@router.delete("/mappings/{row_id}")
async def delete_mapping(row_id: str):
    r = await db.mappings.delete_one({"id": row_id})
    if r.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Not found")
    return {"status": "deleted"}


# Mapping Columns
@router.get("/mapping-columns")
async def get_mapping_columns():
    columns = await db.mapping_columns.find({}, {"_id": 0}).sort("order", 1).to_list(50)
    if not columns:
        # Seed default columns
        for col in DEFAULT_COLUMNS:
            await db.mapping_columns.insert_one(col)
        columns = DEFAULT_COLUMNS
    return columns


@router.post("/mapping-columns")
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


@router.patch("/mapping-columns/{col_id}")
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


@router.delete("/mapping-columns/{col_id}")
async def delete_mapping_column(col_id: str):
    # Check if column is deletable
    col = await db.mapping_columns.find_one({"id": col_id})
    if col and col.get("deletable") == False:
        raise HTTPException(status_code=400, detail="This column cannot be deleted")
    r = await db.mapping_columns.delete_one({"id": col_id})
    if r.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Not found")
    return {"status": "deleted"}
