from datetime import datetime, timezone
from uuid import UUID

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session, joinedload

from app.api.deps import require_role
from app.core.exceptions import NotFoundError
from app.database import get_db
from app.models.event import Event
from app.models.registration import Registration
from app.models.user import User
from app.schemas.registration import AttendanceUpdate, RegistrationAdminResponse

router = APIRouter()

BOTH_ROLES = Depends(require_role("owner", "admin"))


def _get_or_404(registration_id: UUID, db: Session) -> Registration:
    reg = (
        db.query(Registration)
        .options(joinedload(Registration.visitor))
        .filter(Registration.id == registration_id)
        .first()
    )
    if not reg:
        raise NotFoundError("Регистрация не найдена")
    return reg


@router.get(
    "/admin/events/{event_id}/registrations",
    response_model=list[RegistrationAdminResponse],
    tags=["Admin: Registrations"],
)
def list_registrations(
    event_id: UUID,
    db: Session = Depends(get_db),
    _: User = BOTH_ROLES,
):
    event = db.query(Event).filter(Event.id == event_id).first()
    if not event:
        raise NotFoundError("Мероприятие не найдено")
    return (
        db.query(Registration)
        .options(joinedload(Registration.visitor))
        .filter(Registration.event_id == event_id)
        .order_by(Registration.created_at.desc())
        .all()
    )


@router.patch(
    "/admin/registrations/{registration_id}/attendance",
    response_model=RegistrationAdminResponse,
    tags=["Admin: Registrations"],
)
def update_attendance(
    registration_id: UUID,
    body: AttendanceUpdate,
    db: Session = Depends(get_db),
    _: User = BOTH_ROLES,
):
    reg = _get_or_404(registration_id, db)
    reg.attended = body.attended
    db.flush()
    return reg


@router.post(
    "/admin/registrations/{registration_id}/mark-seen",
    response_model=RegistrationAdminResponse,
    tags=["Admin: Registrations"],
)
def mark_seen(
    registration_id: UUID,
    db: Session = Depends(get_db),
    _: User = BOTH_ROLES,
):
    reg = _get_or_404(registration_id, db)
    if reg.seen_at is None:
        reg.seen_at = datetime.now(timezone.utc)
        db.flush()
    return reg
