from datetime import datetime, timezone
from uuid import UUID

from sqlalchemy.orm import Session

from app.core.exceptions import ConflictError, NotFoundError
from app.models.booking import Booking
from app.models.venue import Venue
from app.models.visit import Visit
from app.models.visitor import Visitor
from app.models.zone import Zone
from app.services.tariff_calculator import calculate_price
from app.services.visitor_service import get_or_create_by_phone


def check_in_from_booking(
    db: Session,
    booking_id: UUID,
    tariff_type: str,
) -> Visit:
    booking = db.query(Booking).filter(Booking.id == booking_id).first()
    if not booking:
        raise NotFoundError("Бронирование не найдено")
    if booking.status not in ("pending", "confirmed"):
        raise ConflictError("Бронирование не активно")

    visit = Visit(
        zone_id=booking.zone_id,
        visitor_id=booking.visitor_id,
        booking_id=booking.id,
        guests_count=booking.guests_count,
        tariff_type=tariff_type,
        check_in_time=datetime.now(timezone.utc),
        status="in_progress",
    )
    booking.status = "confirmed"
    db.add(visit)
    db.flush()
    return visit


def check_in_walkin(
    db: Session,
    name: str,
    phone: str,
    zone_id: UUID,
    guests_count: int,
    tariff_type: str,
) -> Visit:
    zone = db.query(Zone).filter(Zone.id == zone_id, Zone.is_active.is_(True)).first()
    if not zone:
        raise NotFoundError("Зона не найдена или неактивна")

    # Check current occupancy from active visits
    active_visits = (
        db.query(Visit)
        .filter(Visit.zone_id == zone_id, Visit.status == "in_progress")
        .all()
    )
    occupied = sum(v.guests_count for v in active_visits)
    if occupied + guests_count > zone.capacity:
        raise ConflictError("Превышена вместимость зоны")

    visitor = get_or_create_by_phone(db, name, phone)

    visit = Visit(
        zone_id=zone_id,
        visitor_id=visitor.id,
        booking_id=None,
        guests_count=guests_count,
        tariff_type=tariff_type,
        check_in_time=datetime.now(timezone.utc),
        status="in_progress",
    )
    db.add(visit)
    db.flush()
    return visit


def check_out(db: Session, visit_id: UUID) -> Visit:
    visit = db.query(Visit).filter(Visit.id == visit_id).first()
    if not visit:
        raise NotFoundError("Посещение не найдено")
    if visit.status != "in_progress":
        raise ConflictError("Посещение не в статусе in_progress")

    zone = db.query(Zone).filter(Zone.id == visit.zone_id).first()
    venue = db.query(Venue).filter(Venue.id == zone.venue_id).first()

    check_out_time = datetime.now(timezone.utc)
    result = calculate_price(
        visit.check_in_time,
        check_out_time,
        visit.tariff_type,
        venue.tariff_info,
        visit.guests_count,
    )

    visit.check_out_time = check_out_time
    visit.final_price = result["final_price"]
    visit.calculation_details = result["calculation_details"]
    visit.status = "completed"
    db.flush()
    return visit
