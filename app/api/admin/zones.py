import uuid
from uuid import UUID

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import require_role
from app.config import settings
from app.core.exceptions import ConflictError, NotFoundError
from app.database import get_db
from app.models.booking import Booking
from app.models.user import User
from app.models.zone import Zone
from app.schemas.zone import ZoneCreate, ZoneResponse, ZoneUpdate

router = APIRouter()


def _get_or_404(zone_id: UUID, db: Session) -> Zone:
    zone = db.query(Zone).filter(Zone.id == zone_id).first()
    if not zone:
        raise NotFoundError("Зона не найдена")
    return zone


@router.get("/admin/zones", response_model=list[ZoneResponse], tags=["Admin: Zones"])
def list_zones(
    db: Session = Depends(get_db),
    _: User = Depends(require_role("owner")),
):
    return (
        db.query(Zone)
        .filter(Zone.venue_id == uuid.UUID(settings.venue_id))
        .all()
    )


@router.post("/admin/zones", response_model=ZoneResponse, status_code=201, tags=["Admin: Zones"])
def create_zone(
    body: ZoneCreate,
    db: Session = Depends(get_db),
    _: User = Depends(require_role("owner")),
):
    zone = Zone(venue_id=uuid.UUID(settings.venue_id), **body.model_dump())
    db.add(zone)
    db.flush()
    return zone


@router.patch("/admin/zones/{zone_id}", response_model=ZoneResponse, tags=["Admin: Zones"])
def update_zone(
    zone_id: UUID,
    body: ZoneUpdate,
    db: Session = Depends(get_db),
    _: User = Depends(require_role("owner")),
):
    zone = _get_or_404(zone_id, db)
    for field, value in body.model_dump(exclude_unset=True).items():
        setattr(zone, field, value)
    db.flush()
    return zone


@router.delete("/admin/zones/{zone_id}", status_code=204, tags=["Admin: Zones"])
def deactivate_zone(
    zone_id: UUID,
    db: Session = Depends(get_db),
    _: User = Depends(require_role("owner")),
):
    zone = _get_or_404(zone_id, db)
    active_bookings = (
        db.query(Booking)
        .filter(
            Booking.zone_id == zone_id,
            Booking.status.in_(["pending", "confirmed"]),
        )
        .count()
    )
    if active_bookings > 0:
        raise ConflictError("Нельзя деактивировать зону с активными бронированиями")
    zone.is_active = False
    db.flush()
