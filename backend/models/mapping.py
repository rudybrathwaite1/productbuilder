"""Mapping models."""
from pydantic import BaseModel, Field, ConfigDict
from typing import Optional
import uuid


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
