from datetime import datetime, timedelta, timezone
from uuid import UUID

from sqlalchemy import cast, func
from sqlalchemy.dialects.postgresql import INTERVAL
from sqlalchemy.orm import Session

from app.core.exceptions import ConflictError, NotFoundError, UnprocessableError
from app.core.timezone import MOSCOW, today_moscow
from app.models.booking import Booking
from app.models.zone import Zone
from app.services.visitor_service import get_or_create_by_phone

MAX_BOOKING_HORIZON_DAYS = 7


def bookings_overlap(
    start1: datetime,
    duration1_min: int,
    start2: datetime,
    duration2_min: int,
) -> bool:
    """True if two time slots overlap (exclusive boundary: start == end is NOT overlap)."""
    end1 = start1 + timedelta(minutes=duration1_min)
    end2 = start2 + timedelta(minutes=duration2_min)
    return start1 < end2 and end1 > start2


def check_zone_availability(
    db: Session,
    zone_id: UUID,
    start_time: datetime,
    duration_min: int,
    guests_count: int,
) -> bool:
    """Returns True if guests_count people can be added to the zone at the given slot."""
    end_time = start_time + timedelta(minutes=duration_min)

    # booking_end_expr: SQL expression computing booking's end time from duration_min column
    booking_end_expr = Booking.start_time + cast(
        func.concat(Booking.duration_min, " minutes"),
        INTERVAL,
    )

    overlapping = (
        db.query(Booking)
        .filter(
            Booking.zone_id == zone_id,
            Booking.status.in_(["pending", "confirmed"]),
            Booking.start_time < end_time,
            booking_end_expr > start_time,
        )
        .all()
    )

    occupied = sum(b.guests_count for b in overlapping)
    zone = db.query(Zone).filter(Zone.id == zone_id).first()
    return occupied + guests_count <= zone.capacity


def create_booking(
    db: Session,
    name: str,
    phone: str,
    zone_id: UUID,
    start_time: datetime,
    duration_min: int,
    guests_count: int,
) -> Booking:
    now_utc = datetime.now(timezone.utc)
    if start_time < now_utc:
        raise UnprocessableError("Нельзя забронировать прошедшее время")

    if start_time.astimezone(MOSCOW).date() > today_moscow() + timedelta(days=MAX_BOOKING_HORIZON_DAYS):
        raise UnprocessableError("Бронирование доступно не более чем на 7 дней вперёд")

    zone = db.query(Zone).filter(Zone.id == zone_id).first()
    if not zone or not zone.is_active:
        raise NotFoundError("Зона не найдена или неактивна")

    if not check_zone_availability(db, zone_id, start_time, duration_min, guests_count):
        raise ConflictError("Недостаточно мест в зоне на выбранное время")

    visitor = get_or_create_by_phone(db, name, phone)

    booking = Booking(
        zone_id=zone_id,
        visitor_id=visitor.id,
        start_time=start_time,
        duration_min=duration_min,
        guests_count=guests_count,
    )
    db.add(booking)
    db.flush()
    return booking
