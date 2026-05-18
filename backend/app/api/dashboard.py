from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_session
from app.middleware.auth import get_current_user
from app.models.user import User
from app.services.billing import (
    get_dashboard_summary,
    get_weekly_revenue,
    get_recent_activity,
    get_top_sellers,
    get_expiry_risk,
)
from app.services.analytics import (
    get_profit_summary,
    get_profit_by_category,
    get_top_profit_medicines,
    get_monthly_revenue,
)
from app.schemas.dashboard import (
    DashboardSummary, WeeklyRevenuePoint, RecentActivity, TopSeller,
    ExpiryRisk, AiInsight, ProfitSummary, ProfitCategory, TopProfitMedicine
)

router = APIRouter(prefix="/api/dashboard", tags=["dashboard"])


@router.get("/summary", response_model=DashboardSummary)
async def dashboard_summary(
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    data = await get_dashboard_summary(session, current_user.shop_id)
    return DashboardSummary(**data)


@router.get("/weekly-revenue", response_model=list[WeeklyRevenuePoint])
async def weekly_revenue(
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    data = await get_weekly_revenue(session, current_user.shop_id)
    return [WeeklyRevenuePoint(**d) for d in data]


@router.get("/recent-activity", response_model=list[RecentActivity])
async def recent_activity(
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    data = await get_recent_activity(session, current_user.shop_id)
    return [RecentActivity(**d) for d in data]


@router.get("/top-sellers", response_model=list[TopSeller])
async def top_sellers(
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    data = await get_top_sellers(session, current_user.shop_id)
    return [TopSeller(**d) for d in data]


@router.get("/expiry-risk", response_model=ExpiryRisk)
async def expiry_risk(
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    data = await get_expiry_risk(session, current_user.shop_id)
    return ExpiryRisk(**data)


@router.get("/ai-insight", response_model=AiInsight)
async def ai_insight():
    text = (
        "Napa 500mg stock will run out in ~3 days based on current sell rate. "
        "Metformin 500mg has 48 units expiring in 18 days — consider a 10% discount bundle. "
        "4 patients haven't refilled their weekly prescription yet."
    )
    return AiInsight(text=text)


@router.get("/profit/summary", response_model=ProfitSummary)
async def profit_summary(
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    data = await get_profit_summary(session, current_user.shop_id)
    return ProfitSummary(**data)


@router.get("/profit/by-category", response_model=list[ProfitCategory])
async def profit_by_category(
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    data = await get_profit_by_category(session, current_user.shop_id)
    return [ProfitCategory(**d) for d in data]


@router.get("/profit/top-medicines", response_model=list[TopProfitMedicine])
async def top_profit_medicines(
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    data = await get_top_profit_medicines(session, current_user.shop_id)
    return [TopProfitMedicine(**d) for d in data]


@router.get("/profit/monthly", response_model=list[WeeklyRevenuePoint])
async def monthly_revenue_chart(
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    data = await get_monthly_revenue(session, current_user.shop_id)
    return [WeeklyRevenuePoint(**d) for d in data]