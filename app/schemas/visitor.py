from datetime import datetime
from decimal import Decimal
from uuid import UUID

from pydantic import BaseModel


class VisitHistoryItem(BaseModel):
    id: UUID
    zone_id: UUID
    check_in_time: datetime
    check_out_time: datetime | None = None
    duration_minutes: int | None = None
    final_price: Decimal | None = None
    tariff_type: str | None = None
    guests_count: int
    status: str

    model_config = {"from_attributes": True}


class BookingHistoryItem(BaseModel):
    id: UUID
    zone_id: UUID
    start_time: datetime
    duration_min: int
    guests_count: int
    status: str
    created_at: datetime

    model_config = {"from_attributes": True}


class VisitorListItem(BaseModel):
    id: UUID
    name: str
    phone: str
    created_at: datetime
    bookings_count: int
    visits_count: int
    total_spent: Decimal
    last_visit: datetime | None = None


class VisitorDetail(BaseModel):
    id: UUID
    name: str
    phone: str
    created_at: datetime
    bookings_count: int
    visits_count: int
    total_spent: Decimal
    avg_duration_minutes: int | None = None
    last_visit: datetime | None = None
    visits: list[VisitHistoryItem]
    bookings: list[BookingHistoryItem]
