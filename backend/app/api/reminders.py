from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update
from uuid import UUID
from datetime import datetime
from app.database import get_session
from app.models import Reminder, Patient, Medicine
from app.schemas.reminder import ReminderOut, ReminderSendResponse
from app.middleware.auth import get_current_user
from app.models.user import User
from app.utils.whatsapp import send_whatsapp_message

router = APIRouter(prefix="/api/reminders", tags=["reminders"])


@router.get("", response_model=list[ReminderOut])
async def list_reminders(
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    result = await session.execute(
        select(Reminder)
        .where(Reminder.shop_id == current_user.shop_id)
        .order_by(Reminder.created_at.desc())
    )
    reminders = result.scalars().all()

    items = []
    for r in reminders:
        patient_name = ""
        patient_phone = ""
        if r.patient_id:
            p_result = await session.execute(select(Patient).where(Patient.id == r.patient_id))
            p = p_result.scalar_one_or_none()
            if p:
                patient_name = p.name
                patient_phone = p.phone

        med_name = None
        if r.medicine_id:
            m_result = await session.execute(select(Medicine).where(Medicine.id == r.medicine_id))
            m = m_result.scalar_one_or_none()
            if m:
                med_name = m.name

        items.append(ReminderOut(
            id=r.id,
            patient_name=patient_name,
            patient_phone=patient_phone,
            medicine_name=med_name,
            status=r.status,
            sent_at=r.sent_at,
            confirmed_at=r.confirmed_at,
            created_at=r.created_at,
        ))
    return items


@router.post("/send/{reminder_id}", response_model=ReminderSendResponse)
async def send_reminder(
    reminder_id: UUID,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    result = await session.execute(
        select(Reminder).where(Reminder.id == reminder_id, Reminder.shop_id == current_user.shop_id)
    )
    reminder = result.scalar_one_or_none()
    if not reminder:
        return ReminderSendResponse(message="Reminder not found", count=0)

    p_result = await session.execute(select(Patient).where(Patient.id == reminder.patient_id))
    patient = p_result.scalar_one_or_none()

    if patient and patient.phone:
        message = f"Dear {patient.name}, your refill for medicine is due. Please visit Rahman Medical."
        send_whatsapp_message(patient.phone, message)

    reminder.status = "sent"
    reminder.sent_at = datetime.utcnow()
    await session.commit()

    return ReminderSendResponse(message="Reminder sent", count=1)


@router.post("/send-all", response_model=ReminderSendResponse)
async def send_all_reminders(
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    result = await session.execute(
        select(Reminder).where(
            Reminder.shop_id == current_user.shop_id,
            Reminder.status == "pending"
        )
    )
    pending = result.scalars().all()
    count = 0
    for r in pending:
        p_result = await session.execute(select(Patient).where(Patient.id == r.patient_id))
        patient = p_result.scalar_one_or_none()
        if patient and patient.phone:
            message = f"Dear {patient.name}, your refill is due."
            send_whatsapp_message(patient.phone, message)
        r.status = "sent"
        r.sent_at = datetime.utcnow()
        count += 1

    await session.commit()
    return ReminderSendResponse(message=f"{count} reminders sent", count=count)


@router.post("/confirm/{reminder_id}")
async def confirm_refill(
    reminder_id: UUID,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    result = await session.execute(
        select(Reminder).where(Reminder.id == reminder_id, Reminder.shop_id == current_user.shop_id)
    )
    reminder = result.scalar_one_or_none()
    if reminder:
        reminder.status = "confirmed"
        reminder.confirmed_at = datetime.utcnow()
        await session.commit()
    return {"message": "Refill confirmed"}