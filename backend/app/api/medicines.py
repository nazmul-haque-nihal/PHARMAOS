from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update, delete
from uuid import UUID
from app.database import get_session
from app.models import Medicine
from app.schemas.medicine import MedicineCreate, MedicineUpdate, MedicineOut
from app.middleware.auth import get_current_user
from app.models.user import User

router = APIRouter(prefix="/api/medicines", tags=["medicines"])


@router.get("", response_model=list[MedicineOut])
async def list_medicines(
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    result = await session.execute(
        select(Medicine).where(Medicine.shop_id == current_user.shop_id).order_by(Medicine.name)
    )
    return [MedicineOut.model_validate(m) for m in result.scalars().all()]


@router.post("", response_model=MedicineOut, status_code=201)
async def create_medicine(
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
    return MedicineOut.model_validate(med)


@router.patch("/{medicine_id}", response_model=MedicineOut)
async def update_medicine(
    medicine_id: UUID,
    data: MedicineUpdate,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    result = await session.execute(
        select(Medicine).where(Medicine.id == medicine_id, Medicine.shop_id == current_user.shop_id)
    )
    med = result.scalar_one_or_none()
    if not med:
        raise HTTPException(status_code=404, detail="Medicine not found")

    update_data = data.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(med, key, value)

    await session.commit()
    await session.refresh(med)
    return MedicineOut.model_validate(med)


@router.delete("/{medicine_id}", status_code=204)
async def delete_medicine(
    medicine_id: UUID,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    result = await session.execute(
        delete(Medicine).where(Medicine.id == medicine_id, Medicine.shop_id == current_user.shop_id)
    )
    if result.rowcount == 0:
        raise HTTPException(status_code=404, detail="Medicine not found")
    await session.commit()