from pydantic import BaseModel
from datetime import date
from typing import Optional


class DashboardSummary(BaseModel):
    today_revenue: int
    bills_today: int
    expiring_soon: int
    reminders_sent: int
    confirmed_refills: int


class WeeklyRevenuePoint(BaseModel):
    label: str
    value: int


class RecentActivity(BaseModel):
    type: str
    text: str
    time: str


class TopSeller(BaseModel):
    name: str
    units: int
    percentage: int


class ExpiryRisk(BaseModel):
    critical: int
    warning: int
    safe: int


class AiInsight(BaseModel):
    text: str


class ProfitSummary(BaseModel):
    monthly_revenue: int
    net_profit: int
    profit_margin: float
    expiry_loss_prevented: int
    reminder_revenue: int


class ProfitCategory(BaseModel):
    name: str
    profit: int
    percentage: int


class TopProfitMedicine(BaseModel):
    name: str
    units_sold: int
    revenue: int
    cost: int
    profit: int
    margin: float