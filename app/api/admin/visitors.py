from decimal import Decimal
from uuid import UUID

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import require_role
from app.core.exceptions import NotFoundError
from app.database import get_db
from app.models.booking import Booking
from app.models.user import User
from app.models.visit import Visit
from app.models.visitor import Visitor
from app.schemas.visitor import VisitorDetail, VisitorListItem, VisitHistoryItem, BookingHistoryItem

router = APIRouter()

BOTH_ROLES = Depends(require_role("owner", "admin"))


def _build_list_item(visitor: Visitor, db: Session) -> VisitorListItem:
    bookings = db.query(Booking).filter(Booking.visitor_id == visitor.id).all()
    visits   = db.query(Visit).filter(Visit.visitor_id == visitor.id).all()

    completed = [v for v in visits if v.status == "completed" and v.final_price is not None]
    total_spent = sum(v.final_price for v in completed) if completed else Decimal("0")

    last_visit = max((v.check_in_time for v in visits), default=None)

    return VisitorListItem(
        id=visitor.id,
        name=visitor.name,
        phone=visitor.phone,
        created_at=visitor.created_at,
        bookings_count=len(bookings),
        visits_count=len(visits),
        total_spent=total_spent,
        last_visit=last_visit,
    )


@router.get("/admin/visitors", response_model=list[VisitorListItem], tags=["Admin: Visitors"])
def list_visitors(
    db: Session = Depends(get_db),
    _: User = BOTH_ROLES,
):
    visitors = db.query(Visitor).order_by(Visitor.created_at.desc()).all()
    return [_build_list_item(v, db) for v in visitors]


@router.get("/admin/visitors/{visitor_id}", response_model=VisitorDetail, tags=["Admin: Visitors"])
def get_visitor(
    visitor_id: UUID,
    db: Session = Depends(get_db),
    _: User = BOTH_ROLES,
):
    visitor = db.query(Visitor).filter(Visitor.id == visitor_id).first()
    if not visitor:
        raise NotFoundError("Посетитель не найден")

    bookings = (
        db.query(Booking)
        .filter(Booking.visitor_id == visitor_id)
        .order_by(Booking.start_time.desc())
        .all()
    )
    visits = (
        db.query(Visit)
        .filter(Visit.visitor_id == visitor_id)
        .order_by(Visit.check_in_time.desc())
        .all()
    )

    completed = [v for v in visits if v.status == "completed" and v.final_price is not None]
    total_spent = sum(v.final_price for v in completed) if completed else Decimal("0")
    last_visit  = max((v.check_in_time for v in visits), default=None)

    durations = []
    for v in completed:
        if v.check_out_time:
            dur = int((v.check_out_time - v.check_in_time).total_seconds() / 60)
            durations.append(dur)
    avg_dur = int(sum(durations) / len(durations)) if durations else None

    visit_items = [
        VisitHistoryItem(
            id=v.id,
            zone_id=v.zone_id,
            check_in_time=v.check_in_time,
            check_out_time=v.check_out_time,
            duration_minutes=int((v.check_out_time - v.check_in_time).total_seconds() / 60)
                             if v.check_out_time else None,
            final_price=v.final_price,
            tariff_type=v.tariff_type,
            guests_count=v.guests_count,
            status=v.status,
        )
        for v in visits
    ]

    booking_items = [
        BookingHistoryItem(
            id=b.id,
            zone_id=b.zone_id,
            start_time=b.start_time,
            duration_min=b.duration_min,
            guests_count=b.guests_count,
            status=b.status,
            created_at=b.created_at,
        )
        for b in bookings
    ]

    return VisitorDetail(
        id=visitor.id,
        name=visitor.name,
        phone=visitor.phone,
        created_at=visitor.created_at,
        bookings_count=len(bookings),
        visits_count=len(visits),
        total_spent=total_spent,
        avg_duration_minutes=avg_dur,
        last_visit=last_visit,
        visits=visit_items,
        bookings=booking_items,
    )
