import logging
from datetime import datetime, timezone
from uuid import UUID

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session, joinedload

from app.api.deps import require_role
from app.core.exceptions import NotFoundError
from app.database import get_db
from app.models.user import User
from app.models.venue import Venue
from app.models.visit import Visit
from app.models.zone import Zone
from app.schemas.visit import CheckInRequest, VisitCalculationResponse, VisitResponse
from app.services.tariff_calculator import calculate_price
from app.services.visit_service import check_in_from_booking, check_in_walkin, check_out

router = APIRouter()
logger = logging.getLogger(__name__)

BOTH_ROLES = Depends(require_role("owner", "admin"))


def _get_visit_with_visitor(visit_id: UUID, db: Session) -> Visit:
    visit = (
        db.query(Visit)
        .options(joinedload(Visit.visitor))
        .filter(Visit.id == visit_id)
        .first()
    )
    if not visit:
        raise NotFoundError("Посещение не найдено")
    return visit


@router.post(
    "/admin/visits/check-in",
    response_model=VisitResponse,
    status_code=201,
    tags=["Admin: Visits"],
)
def check_in_endpoint(
    body: CheckInRequest,
    db: Session = Depends(get_db),
    _: User = BOTH_ROLES,
):
    if body.booking_id:
        visit = check_in_from_booking(db, body.booking_id, body.tariff_type)
    else:
        visit = check_in_walkin(
            db, body.name, body.phone, body.zone_id, body.guests_count, body.tariff_type
        )
    logger.info("CHECK_IN visit_id=%s visitor_id=%s zone_id=%s tariff=%s", visit.id, visit.visitor_id, visit.zone_id, visit.tariff_type)
    return _get_visit_with_visitor(visit.id, db)


@router.post(
    "/admin/visits/{visit_id}/check-out",
    response_model=VisitResponse,
    tags=["Admin: Visits"],
)
def check_out_endpoint(
    visit_id: UUID,
    db: Session = Depends(get_db),
    _: User = BOTH_ROLES,
):
    visit = check_out(db, visit_id)
    duration = visit.calculation_details.get("duration_minutes") if visit.calculation_details else None
    logger.info("CHECK_OUT visit_id=%s final_price=%s duration_min=%s", visit.id, visit.final_price, duration)
    return _get_visit_with_visitor(visit.id, db)


@router.get(
    "/admin/visits",
    response_model=list[VisitResponse],
    tags=["Admin: Visits"],
)
def list_visits(
    status: str | None = Query(None),
    db: Session = Depends(get_db),
    _: User = BOTH_ROLES,
):
    query = db.query(Visit).options(joinedload(Visit.visitor))
    if status:
        query = query.filter(Visit.status == status)
    return query.order_by(Visit.check_in_time.desc()).all()


@router.get(
    "/admin/visits/{visit_id}/calculation",
    response_model=VisitCalculationResponse,
    tags=["Admin: Visits"],
)
def get_calculation(
    visit_id: UUID,
    db: Session = Depends(get_db),
    _: User = BOTH_ROLES,
):
    visit = _get_visit_with_visitor(visit_id, db)
    now = datetime.now(timezone.utc)
    current_duration = int((now - visit.check_in_time).total_seconds() / 60)

    if visit.status == "in_progress" and visit.tariff_type:
        zone = db.query(Zone).filter(Zone.id == visit.zone_id).first()
        venue = db.query(Venue).filter(Venue.id == zone.venue_id).first()
        result = calculate_price(
            visit.check_in_time, now, visit.tariff_type, venue.tariff_info, visit.guests_count
        )
        estimated_price = result["final_price"]
        details = result["calculation_details"]
    else:
        estimated_price = float(visit.final_price) if visit.final_price is not None else None
        details = visit.calculation_details

    return {
        "visit_id": visit.id,
        "status": visit.status,
        "check_in_time": visit.check_in_time,
        "current_duration_minutes": current_duration,
        "estimated_price": estimated_price,
        "calculation_details": details,
    }
