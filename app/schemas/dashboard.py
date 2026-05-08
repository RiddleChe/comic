from datetime import datetime
from uuid import UUID

from pydantic import BaseModel

from app.schemas.booking import BookingAdminResponse


class BookingsTodayWidget(BaseModel):
    count: int
    new_count: int
    bookings: list[BookingAdminResponse]


class UpcomingEventItem(BaseModel):
    event_id: UUID
    title: str
    event_date: datetime
    registered_count: int
    attended_count: int
    free_spots: int | None  # None when event has no participant limit


class ZoneOccupancyItem(BaseModel):
    zone_id: UUID
    zone_name: str
    capacity: int
    currently_booked_guests: int
    active_visitors: int
    occupancy_percent: float


class DashboardResponse(BaseModel):
    bookings_today: BookingsTodayWidget
    upcoming_events: list[UpcomingEventItem]
    zone_occupancy: list[ZoneOccupancyItem]
