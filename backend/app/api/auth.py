from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.database import get_session
from app.models import Shop, User
from app.schemas.auth import (
    UserRegister, UserLogin, TokenResponse, RefreshRequest,
    RegisterResponse, UserOut, ShopOut
)
from app.utils.security import (
    hash_password, verify_password, create_access_token, create_refresh_token, decode_token
)
from app.middleware.auth import get_current_user

router = APIRouter(prefix="/api/auth", tags=["auth"])


@router.post("/register", response_model=RegisterResponse)
async def register(data: UserRegister, session: AsyncSession = Depends(get_session)):
    # Check if email already exists
    result = await session.execute(select(User).where(User.email == data.email))
    if result.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="Email already registered")

    from app.services.billing import create_shop_and_user
    shop, user = await create_shop_and_user(
        session,
        shop_name=data.shop_name,
        shop_owner=data.shop_owner,
        shop_phone=data.shop_phone,
        shop_address=data.shop_address,
        user_name=data.name,
        email=data.email,
        password=data.password,
    )
    await session.commit()

    access_token = create_access_token({"sub": str(user.id), "shop_id": str(shop.id)})
    refresh_token = create_refresh_token({"sub": str(user.id), "shop_id": str(shop.id)})

    return RegisterResponse(
        user=UserOut.model_validate(user),
        shop=ShopOut.model_validate(shop),
        tokens=TokenResponse(access_token=access_token, refresh_token=refresh_token),
    )


@router.post("/login", response_model=TokenResponse)
async def login(data: UserLogin, session: AsyncSession = Depends(get_session)):
    result = await session.execute(select(User).where(User.email == data.email))
    user = result.scalar_one_or_none()
    if not user or not verify_password(data.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid email or password")
    if not user.is_active:
        raise HTTPException(status_code=401, detail="Account is inactive")

    access_token = create_access_token({"sub": str(user.id), "shop_id": str(user.shop_id)})
    refresh_token = create_refresh_token({"sub": str(user.id), "shop_id": str(user.shop_id)})

    return TokenResponse(access_token=access_token, refresh_token=refresh_token)


@router.post("/refresh", response_model=TokenResponse)
async def refresh_token(data: RefreshRequest):
    payload = decode_token(data.refresh_token)
    if payload is None or payload.get("type") != "refresh":
        raise HTTPException(status_code=401, detail="Invalid refresh token")

    user_id = payload.get("sub")
    shop_id = payload.get("shop_id")

    access_token = create_access_token({"sub": user_id, "shop_id": shop_id})
    new_refresh = create_refresh_token({"sub": user_id, "shop_id": shop_id})

    return TokenResponse(access_token=access_token, refresh_token=new_refresh)


@router.get("/me", response_model=UserOut)
async def get_me(current_user: User = Depends(get_current_user)):
    return UserOut.model_validate(current_user)