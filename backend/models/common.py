"""Common models used across modules."""
from pydantic import BaseModel
from typing import List


class ReorderItem(BaseModel):
    id: str
    order: int


class ReorderRequest(BaseModel):
    items: List[ReorderItem]
