from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, desc
from uuid import UUID
from app.models import Shop, User, Medicine, Patient, Bill, Reminder
from app.utils.security import hash_password
from datetime import datetime, timedelta, date


async def create_shop_and_user(
    session: AsyncSession,
    shop_name: str,
    shop_owner: str,
    shop_phone: str,
    shop_address: str,
    user_name: str,
    email: str,
    password: str,
) -> tuple[Shop, User]:
    shop = Shop(name=shop_name, owner=shop_owner, phone=shop_phone, address=shop_address)
    session.add(shop)
    await session.flush()

    user = User(
        shop_id=shop.id,
        name=user_name,
        email=email,
        password_hash=hash_password(password),
        role="admin",
    )
    session.add(user)
    await session.flush()
    return shop, user


async def get_bill_number(session: AsyncSession, shop_id: UUID) -> int:
    result = await session.execute(
        select(func.coalesce(func.max(Bill.bill_number), 0) + 1).where(Bill.shop_id == shop_id)
    )
    return result.scalar()


async def get_dashboard_summary(session: AsyncSession, shop_id: UUID) -> dict:
    today_start = datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)

    revenue_result = await session.execute(
        select(func.coalesce(func.sum(Bill.total), 0)).where(
            Bill.shop_id == shop_id, Bill.created_at >= today_start
        )
    )
    today_revenue = revenue_result.scalar()

    bills_result = await session.execute(
        select(func.count(Bill.id)).where(
            Bill.shop_id == shop_id, Bill.created_at >= today_start
        )
    )
    bills_today = bills_result.scalar()

    thirty_days = date.today() + timedelta(days=30)
    expiry_result = await session.execute(
        select(func.count(Medicine.id)).where(
            Medicine.shop_id == shop_id,
            Medicine.expiry_date <= thirty_days,
            Medicine.expiry_date >= date.today(),
            Medicine.stock > 0,
        )
    )
    expiring_soon = expiry_result.scalar()

    reminders_sent_result = await session.execute(
        select(func.count(Reminder.id)).where(
            Reminder.shop_id == shop_id,
            Reminder.sent_at >= today_start,
        )
    )
    reminders_sent = reminders_sent_result.scalar()

    confirmed_result = await session.execute(
        select(func.count(Reminder.id)).where(
            Reminder.shop_id == shop_id,
            Reminder.status == "confirmed",
            Reminder.confirmed_at >= today_start,
        )
    )
    confirmed_refills = confirmed_result.scalar()

    return {
        "today_revenue": today_revenue or 0,
        "bills_today": bills_today or 0,
        "expiring_soon": expiring_soon or 0,
        "reminders_sent": reminders_sent or 0,
        "confirmed_refills": confirmed_refills or 0,
    }


async def get_weekly_revenue(session: AsyncSession, shop_id: UUID) -> list[dict]:
    days = []
    results = []
    for i in range(6, -1, -1):
        day = datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0) - timedelta(days=i)
        next_day = day + timedelta(days=1)
        label = day.strftime("%a")

        result = await session.execute(
            select(func.coalesce(func.sum(Bill.total), 0)).where(
                Bill.shop_id == shop_id,
                Bill.created_at >= day,
                Bill.created_at < next_day,
            )
        )
        total = result.scalar() or 0
        results.append({"label": label, "value": total})
    return results


async def get_recent_activity(session: AsyncSession, shop_id: UUID) -> list[dict]:
    result = await session.execute(
        select(Bill).where(Bill.shop_id == shop_id).order_by(desc(Bill.created_at)).limit(20)
    )
    bills = result.scalars().all()
    activities = []
    for bill in bills:
        patient_name = bill.patient.name if bill.patient else "Unknown"
        activities.append({
            "type": "bill",
            "text": f"Bill #{bill.bill_number} — {patient_name} · ৳{bill.total}",
            "time": bill.created_at.strftime("%H:%M"),
        })
    return activities


async def get_top_sellers(session: AsyncSession, shop_id: UUID) -> list[dict]:
    today_start = datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)
    result = await session.execute(
        select(Bill).where(Bill.shop_id == shop_id, Bill.created_at >= today_start)
    )
    bills = result.scalars().all()
    sales: dict[str, int] = {}
    for bill in bills:
        for item in (bill.items or []):
            name = item.get("name", "Unknown")
            qty = item.get("quantity", 0)
            sales[name] = sales.get(name, 0) + qty
    sorted_sales = sorted(sales.items(), key=lambda x: x[1], reverse=True)[:5]
    max_val = sorted_sales[0][1] if sorted_sales else 1
    return [
        {"name": name, "units": qty, "percentage": round((qty / max_val) * 100)}
        for name, qty in sorted_sales
    ]


async def get_expiry_risk(session: AsyncSession, shop_id: UUID) -> dict:
    today = date.today()
    seven_days = today + timedelta(days=7)
    thirty_days = today + timedelta(days=30)

    critical = await session.execute(
        select(func.count(Medicine.id)).where(
            Medicine.shop_id == shop_id,
            Medicine.expiry_date <= seven_days,
            Medicine.stock > 0,
        )
    )
    warning = await session.execute(
        select(func.count(Medicine.id)).where(
            Medicine.shop_id == shop_id,
            Medicine.expiry_date > seven_days,
            Medicine.expiry_date <= thirty_days,
            Medicine.stock > 0,
        )
    )
    safe = await session.execute(
        select(func.count(Medicine.id)).where(
            Medicine.shop_id == shop_id,
            Medicine.stock > 0,
        )
    )
    total_medicines = safe.scalar() or 0
    warning_count = warning.scalar() or 0
    critical_count = critical.scalar() or 0

    return {
        "critical": critical_count,
        "warning": warning_count,
        "safe": total_medicines - warning_count - critical_count,
    }