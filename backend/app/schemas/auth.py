from pydantic import BaseModel, EmailStr, Field
from uuid import UUID
from datetime import datetime


class UserRegister(BaseModel):
    shop_name: str = Field(..., min_length=2, max_length=150)
    shop_owner: str = Field(..., min_length=2, max_length=120)
    shop_phone: str = Field(..., min_length=10, max_length=20)
    shop_address: str = Field(..., min_length=5, max_length=300)
    name: str = Field(..., min_length=2, max_length=120)
    email: EmailStr
    password: str = Field(..., min_length=8, max_length=128)


class UserLogin(BaseModel):
    email: EmailStr
    password: str = Field(..., min_length=1)


class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class RefreshRequest(BaseModel):
    refresh_token: str = Field(..., min_length=10)


class UserOut(BaseModel):
    id: UUID
    name: str
    email: str
    role: str
    shop_id: UUID
    created_at: datetime

    model_config = {"from_attributes": True}


class ShopOut(BaseModel):
    id: UUID
    name: str
    owner: str
    phone: str
    address: str

    model_config = {"from_attributes": True}


class RegisterResponse(BaseModel):
    user: UserOut
    shop: ShopOut
    tokens: TokenResponse