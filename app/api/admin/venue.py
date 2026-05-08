import uuid

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import require_role
from app.config import settings
from app.core.exceptions import NotFoundError
from app.database import get_db
from app.models.user import User
from app.models.venue import Venue
from app.schemas.venue import VenueResponse, VenueUpdate

router = APIRouter()


@router.patch("/admin/venue", response_model=VenueResponse, tags=["Admin: Venue"])
def update_venue(
    body: VenueUpdate,
    db: Session = Depends(get_db),
    _: User = Depends(require_role("owner")),
):
    venue = db.query(Venue).filter(Venue.id == uuid.UUID(settings.venue_id)).first()
    if not venue:
        raise NotFoundError("Заведение не найдено")
    for field, value in body.model_dump(exclude_unset=True).items():
        setattr(venue, field, value)
    db.flush()
    return venue
