import logging
from uuid import UUID

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.exceptions import ForbiddenError, NotFoundError
from app.database import get_db
from app.models.registration import Registration
from app.models.visitor import Visitor
from app.schemas.registration import RegistrationCreate, RegistrationPublicResponse
from app.services.event_service import register_visitor

router = APIRouter()
logger = logging.getLogger(__name__)


@router.post(
    "/events/{event_id}/register",
    response_model=RegistrationPublicResponse,
    status_code=201,
    tags=["Public: Registrations"],
)
def register_for_event(
    event_id: UUID,
    body: RegistrationCreate,
    db: Session = Depends(get_db),
):
    registration = register_visitor(db, event_id, body.name, body.phone)
    logger.info("REGISTRATION_CREATED id=%s event=%s phone=%s", registration.id, event_id, body.phone)
    return registration


@router.delete(
    "/registrations/{registration_id}",
    status_code=200,
    tags=["Public: Registrations"],
)
def cancel_registration(
    registration_id: UUID,
    phone: str = Query(...),
    db: Session = Depends(get_db),
):
    registration = db.query(Registration).filter(Registration.id == registration_id).first()
    if not registration:
        raise NotFoundError("Регистрация не найдена")

    visitor = db.query(Visitor).filter(Visitor.id == registration.visitor_id).first()
    if not visitor or visitor.phone != phone:
        raise ForbiddenError("Телефон не совпадает")

    db.delete(registration)
    db.flush()
    return {"message": "Регистрация отменена"}
