from pydantic import BaseModel, Field
from uuid import UUID
from datetime import datetime
from typing import Optional
from app.schemas.medicine import MedicineOut


class BillItem(BaseModel):
    medicine_id: str = Field(..., min_length=1)
    name: str = Field(..., min_length=1)
    quantity: int = Field(..., ge=1)
    unit_price: int = Field(..., ge=0)
    subtotal: int = Field(..., ge=0)


class BillCreate(BaseModel):
    patient_name: str = Field(..., min_length=1, max_length=120)
    patient_phone: Optional[str] = Field(None, max_length=20)
    items: list[BillItem] = Field(..., min_length=1)


class BillOut(BaseModel):
    id: UUID
    bill_number: int
    patient_name: Optional[str]
    patient_phone: Optional[str]
    items: list
    total: int
    created_at: datetime

    model_config = {"from_attributes": True}


class PaginatedBills(BaseModel):
    items: list[BillOut]
    total: int
    page: int
    page_size: int
    total_pages: int