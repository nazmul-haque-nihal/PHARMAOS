import uuid
from datetime import datetime
from sqlalchemy import Column, String, DateTime
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from app.database import Base


class Shop(Base):
    __tablename__ = "shops"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(150), nullable=False)
    owner = Column(String(120), nullable=False)
    phone = Column(String(20), nullable=False)
    address = Column(String(300), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    users = relationship("User", back_populates="shop", cascade="all, delete-orphan")
    medicines = relationship("Medicine", back_populates="shop", cascade="all, delete-orphan")
    patients = relationship("Patient", back_populates="shop", cascade="all, delete-orphan")
    bills = relationship("Bill", back_populates="shop", cascade="all, delete-orphan")
    reminders = relationship("Reminder", back_populates="shop", cascade="all, delete-orphan")