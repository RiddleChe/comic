from datetime import date, datetime, timedelta, timezone
from uuid import UUID

from fastapi import APIRouter, Depends, Query
from sqlalchemy import cast, func
from sqlalchemy.dialects.postgresql import INTERVAL
from sqlalchemy.orm import Session

from app.core.exceptions import NotFoundError
from app.database import get_db
from app.models.booking import Booking
from app.models.zone import Zone
from app.schemas.booking import BookingSlot, ZoneAvailabilityResponse
from app.schemas.zone import ZoneResponse

router = APIRouter()


@router.get("/zones", response_model=list[ZoneResponse], tags=["Public: Zones"])
def get_zones(db: Session = Depends(get_db)):
    return db.query(Zone).filter(Zone.is_active.is_(True)).all()


@router.get("/zones/{zone_id}/availability", response_model=ZoneAvailabilityResponse, tags=["Public: Zones"])
def zone_availability(
    zone_id: UUID,
    date: date = Query(..., description="YYYY-MM-DD"),
    db: Session = Depends(get_db),
):
    zone = db.query(Zone).filter(Zone.id == zone_id, Zone.is_active.is_(True)).first()
    if not zone:
        raise NotFoundError("Зона не найдена")

    day_start = datetime(date.year, date.month, date.day, 0, 0, 0, tzinfo=timezone.utc)
    day_end = day_start + timedelta(days=1)

    booking_end_expr = Booking.start_time + cast(
        func.concat(Booking.duration_min, " minutes"),
        INTERVAL,
    )

    bookings = (
        db.query(Booking)
        .filter(
            Booking.zone_id == zone_id,
            Booking.status.in_(["pending", "confirmed"]),
            Booking.start_time < day_end,
            booking_end_expr > day_start,
        )
        .all()
    )

    slots = [
        BookingSlot(
            start_time=b.start_time,
            end_time=b.start_time + timedelta(minutes=b.duration_min),
            guests_occupied=b.guests_count,
        )
        for b in bookings
    ]

    return ZoneAvailabilityResponse(
        zone_id=zone_id,
        date=date,
        capacity=zone.capacity,
        occupied_slots=slots,
    )
