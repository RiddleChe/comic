from datetime import date, datetime, timedelta, timezone
from uuid import UUID

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session, joinedload

from app.api.deps import require_role
from app.core.exceptions import NotFoundError, UnprocessableError
from app.database import get_db
from app.models.booking import Booking
from app.models.user import User
from app.schemas.booking import BookingAdminResponse, BookingUpdate

router = APIRouter()

BOTH_ROLES = Depends(require_role("owner", "admin"))

_VALID_TRANSITIONS: dict[str, set[str]] = {
    "pending": {"confirmed", "cancelled"},
    "confirmed": {"cancelled"},
}


def _get_booking_or_404(booking_id: UUID, db: Session) -> Booking:
    booking = (
        db.query(Booking)
        .options(joinedload(Booking.visitor))
        .filter(Booking.id == booking_id)
        .first()
    )
    if not booking:
        raise NotFoundError("Бронирование не найдено")
    return booking


@router.get("/admin/bookings", response_model=list[BookingAdminResponse], tags=["Admin: Bookings"])
def list_bookings(
    db: Session = Depends(get_db),
    _: User = BOTH_ROLES,
    date: date | None = Query(None),
    zone_id: UUID | None = Query(None),
    status: str | None = Query(None),
):
    query = db.query(Booking).options(joinedload(Booking.visitor))
    if date:
        day_start = datetime(date.year, date.month, date.day, 0, 0, 0, tzinfo=timezone.utc)
        day_end = day_start + timedelta(days=1)
        query = query.filter(Booking.start_time >= day_start, Booking.start_time < day_end)
    if zone_id:
        query = query.filter(Booking.zone_id == zone_id)
    if status:
        query = query.filter(Booking.status == status)
    return query.order_by(Booking.start_time.desc()).all()


@router.patch("/admin/bookings/{booking_id}", response_model=BookingAdminResponse, tags=["Admin: Bookings"])
def update_booking(
    booking_id: UUID,
    body: BookingUpdate,
    db: Session = Depends(get_db),
    _: User = BOTH_ROLES,
):
    booking = _get_booking_or_404(booking_id, db)
    if body.status is not None:
        allowed = _VALID_TRANSITIONS.get(booking.status, set())
        if body.status not in allowed:
            raise UnprocessableError(
                f"Переход из статуса '{booking.status}' в '{body.status}' недопустим"
            )
        booking.status = body.status
    db.flush()
    return booking


@router.post("/admin/bookings/{booking_id}/mark-seen", response_model=BookingAdminResponse, tags=["Admin: Bookings"])
def mark_seen(
    booking_id: UUID,
    db: Session = Depends(get_db),
    _: User = BOTH_ROLES,
):
    booking = _get_booking_or_404(booking_id, db)
    if booking.seen_at is None:
        booking.seen_at = datetime.now(timezone.utc)
        db.flush()
    return booking
