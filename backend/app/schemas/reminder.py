from pydantic import BaseModel, Field
from uuid import UUID
from datetime import datetime
from typing import Optional


class PatientCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=120)
    phone: str = Field(..., min_length=10, max_length=20)


class PatientOut(BaseModel):
    id: UUID
    name: str
    phone: str
    created_at: datetime

    model_config = {"from_attributes": True}


class ReminderOut(BaseModel):
    id: UUID
    patient_name: str
    patient_phone: str
    medicine_name: Optional[str]
    status: str
    sent_at: Optional[datetime]
    confirmed_at: Optional[datetime]
    created_at: datetime

    model_config = {"from_attributes": True}


class ReminderSendResponse(BaseModel):
    message: str
    count: int