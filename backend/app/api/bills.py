from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc, func
from uuid import UUID
from app.database import get_session
from app.models import Bill, Patient, Medicine
from app.schemas.bill import BillCreate, BillOut, PaginatedBills, BillItem
from app.middleware.auth import get_current_user
from app.models.user import User
from app.services.billing import get_bill_number

router = APIRouter(prefix="/api/bills", tags=["bills"])


@router.post("", response_model=BillOut, status_code=201)
async def create_bill(
    data: BillCreate,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    # Find or create patient
    patient = None
    if data.patient_phone:
        result = await session.execute(
            select(Patient).where(
                Patient.shop_id == current_user.shop_id,
                Patient.phone == data.patient_phone
            )
        )
        patient = result.scalar_one_or_none()

    if not patient:
        patient = Patient(
            shop_id=current_user.shop_id,
            name=data.patient_name,
            phone=data.patient_phone or "",
        )
        session.add(patient)
        await session.flush()

    # Validate stock and calculate total
    total = 0
    validated_items = []
    for item in data.items:
        med_result = await session.execute(
            select(Medicine).where(
                Medicine.id == UUID(item.medicine_id),
                Medicine.shop_id == current_user.shop_id
            )
        )
        med = med_result.scalar_one_or_none()
        if not med:
            raise HTTPException(status_code=404, detail=f"Medicine {item.name} not found")
        if med.stock < item.quantity:
            raise HTTPException(status_code=400, detail=f"Insufficient stock for {item.name}")

        subtotal = item.unit_price * item.quantity
        total += subtotal
        validated_items.append({
            "medicine_id": str(med.id),
            "name": med.name,
            "quantity": item.quantity,
            "unit_price": item.unit_price,
            "subtotal": subtotal,
        })

        # Reduce stock
        med.stock -= item.quantity

    bill_number = await get_bill_number(session, current_user.shop_id)

    bill = Bill(
        shop_id=current_user.shop_id,
        patient_id=patient.id,
        bill_number=bill_number,
        items=validated_items,
        total=total,
    )
    session.add(bill)
    await session.commit()
    await session.refresh(bill)

    return BillOut(
        id=bill.id,
        bill_number=bill.bill_number,
        patient_name=patient.name,
        patient_phone=patient.phone,
        items=validated_items,
        total=total,
        created_at=bill.created_at,
    )


@router.get("", response_model=PaginatedBills)
async def list_bills(
    page: int = 1,
    page_size: int = 20,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    offset = (page - 1) * page_size
    result = await session.execute(
        select(Bill)
        .where(Bill.shop_id == current_user.shop_id)
        .order_by(desc(Bill.created_at))
        .offset(offset)
        .limit(page_size)
    )
    bills = result.scalars().all()

    total_result = await session.execute(
        select(func.count(Bill.id)).where(Bill.shop_id == current_user.shop_id)
    )
    total = total_result.scalar() or 0

    items = []
    for bill in bills:
        patient_name = None
        patient_phone = None
        if bill.patient_id:
            p_result = await session.execute(select(Patient).where(Patient.id == bill.patient_id))
            p = p_result.scalar_one_or_none()
            if p:
                patient_name = p.name
                patient_phone = p.phone

        items.append(BillOut(
            id=bill.id,
            bill_number=bill.bill_number,
            patient_name=patient_name,
            patient_phone=patient_phone,
            items=bill.items or [],
            total=bill.total,
            created_at=bill.created_at,
        ))

    return PaginatedBills(
        items=items,
        total=total,
        page=page,
        page_size=page_size,
        total_pages=(total + page_size - 1) // page_size,
    )


@router.get("/{bill_id}", response_model=BillOut)
async def get_bill(
    bill_id: UUID,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    result = await session.execute(
        select(Bill).where(Bill.id == bill_id, Bill.shop_id == current_user.shop_id)
    )
    bill = result.scalar_one_or_none()
    if not bill:
        raise HTTPException(status_code=404, detail="Bill not found")

    patient_name = None
    patient_phone = None
    if bill.patient_id:
        p_result = await session.execute(select(Patient).where(Patient.id == bill.patient_id))
        p = p_result.scalar_one_or_none()
        if p:
            patient_name = p.name
            patient_phone = p.phone

    return BillOut(
        id=bill.id,
        bill_number=bill.bill_number,
        patient_name=patient_name,
        patient_phone=patient_phone,
        items=bill.items or [],
        total=bill.total,
        created_at=bill.created_at,
    )