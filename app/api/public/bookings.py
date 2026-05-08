import logging
from uuid import UUID

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.exceptions import ConflictError, ForbiddenError, NotFoundError
from app.database import get_db
from app.models.booking import Booking
from app.schemas.booking import BookingCreate, BookingPublicResponse
from app.services.booking_service import create_booking

router = APIRouter()
logger = logging.getLogger(__name__)


@router.post("/bookings", response_model=BookingPublicResponse, status_code=201, tags=["Public: Bookings"])
def create_booking_endpoint(body: BookingCreate, db: Session = Depends(get_db)):
    booking = create_booking(
        db=db,
        name=body.name,
        phone=body.phone,
        zone_id=body.zone_id,
        start_time=body.start_time,
        duration_min=body.duration_min,
        guests_count=body.guests_count,
    )
    logger.info("BOOKING_CREATED id=%s zone=%s phone=%s guests=%d", booking.id, body.zone_id, body.phone, body.guests_count)
    return booking


@router.delete("/bookings/{booking_id}", status_code=200, tags=["Public: Bookings"])
def cancel_booking(
    booking_id: UUID,
    phone: str = Query(...),
    db: Session = Depends(get_db),
):
    booking = db.query(Booking).filter(Booking.id == booking_id).first()
    if not booking:
        raise NotFoundError("Бронирование не найдено")
    if booking.status == "cancelled":
        raise ConflictError("Бронирование уже отменено")
    if booking.visitor.phone != phone:
        raise ForbiddenError()
    booking.status = "cancelled"
    db.flush()
    return {"message": "Бронирование отменено"}
