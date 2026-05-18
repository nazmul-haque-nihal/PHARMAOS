from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update
from uuid import UUID
from app.database import get_session
from app.models import Medicine
from app.schemas.medicine import MedicineCreate, MedicineExpiryOut
from app.middleware.auth import get_current_user
from app.models.user import User
from app.services.analytics import get_expiry_list

router = APIRouter(prefix="/api/expiry", tags=["expiry"])


@router.get("", response_model=list[MedicineExpiryOut])
async def list_expiry(
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    expiry_data = await get_expiry_list(session, current_user.shop_id)
    return [
        MedicineExpiryOut(
            id=item["id"],
            name=item["name"],
            category=item["category"],
            unit=item["unit"],
            stock=item["stock"],
            price=item["price"],
            expiry_date=item["expiry_date"],
            days_left=item["days_left"],
            risk=item["risk"],
            created_at=item.get("created_at", item["expiry_date"]),
        )
        for item in expiry_data
    ]


@router.post("", response_model=MedicineExpiryOut, status_code=201)
async def add_medicine_expiry(
    data: MedicineCreate,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    med = Medicine(
        shop_id=current_user.shop_id,
        name=data.name,
        category=data.category,
        unit=data.unit,
        price=data.price,
        cost_price=data.cost_price,
        stock=data.stock,
        expiry_date=data.expiry_date,
        low_stock_threshold=data.low_stock_threshold,
    )
    session.add(med)
    await session.commit()
    await session.refresh(med)

    days_left = (med.expiry_date - med.created_at.date()).days if med.expiry_date else None
    risk = "Safe"
    if days_left is not None:
        if days_left <= 7:
            risk = "Critical"
        elif days_left <= 20:
            risk = "Warning"

    return MedicineExpiryOut(
        id=med.id,
        name=med.name,
        category=med.category,
        unit=med.unit,
        stock=med.stock,
        price=med.price,
        expiry_date=med.expiry_date,
        days_left=days_left,
        risk=risk,
        created_at=med.created_at,
    )


@router.patch("/{medicine_id}/discount")
async def apply_discount(
    medicine_id: UUID,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    result = await session.execute(
        select(Medicine).where(Medicine.id == medicine_id, Medicine.shop_id == current_user.shop_id)
    )
    med = result.scalar_one_or_none()
    if not med:
        raise HTTPException(status_code=404, detail="Medicine not found")

    # Apply 15% discount
    med.price = int(med.price * 0.85)
    await session.commit()
    return {"message": f"15% discount applied to {med.name}"}