from pydantic import BaseModel, Field
from uuid import UUID
from datetime import date, datetime
from typing import Optional


class MedicineCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=200)
    category: str = Field(default="General", max_length=100)
    unit: str = Field(default="tab", max_length=20)
    price: int = Field(..., ge=0)
    cost_price: int = Field(default=0, ge=0)
    stock: int = Field(..., ge=0)
    expiry_date: Optional[date] = None
    low_stock_threshold: int = Field(default=10, ge=0)


class MedicineUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=200)
    category: Optional[str] = Field(None, max_length=100)
    unit: Optional[str] = Field(None, max_length=20)
    price: Optional[int] = Field(None, ge=0)
    cost_price: Optional[int] = Field(None, ge=0)
    stock: Optional[int] = Field(None, ge=0)
    expiry_date: Optional[date] = None
    low_stock_threshold: Optional[int] = Field(None, ge=0)


class MedicineOut(BaseModel):
    id: UUID
    name: str
    category: str
    unit: str
    price: int
    cost_price: int
    stock: int
    expiry_date: Optional[date]
    low_stock_threshold: int
    created_at: datetime

    model_config = {"from_attributes": True}


class MedicineExpiryOut(BaseModel):
    id: UUID
    name: str
    category: str
    unit: str
    stock: int
    price: int
    expiry_date: Optional[date]
    days_left: Optional[int]
    risk: str
    created_at: datetime

    model_config = {"from_attributes": True}