import uuid

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import require_role
from app.config import settings
from app.database import get_db
from app.models.user import User
from app.schemas.dashboard import DashboardResponse
from app.services import dashboard_service

router = APIRouter()

BOTH_ROLES = Depends(require_role("owner", "admin"))


@router.get("/admin/dashboard", response_model=DashboardResponse, tags=["Admin: Dashboard"])
def get_dashboard(
    db: Session = Depends(get_db),
    _: User = BOTH_ROLES,
):
    return dashboard_service.get_dashboard(db, uuid.UUID(settings.venue_id))
