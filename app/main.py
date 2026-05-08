import logging

from fastapi import Depends, FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.core.logging import setup_logging
from app.database import get_db

setup_logging()

logger = logging.getLogger(__name__)

from app.api.admin.auth import router as auth_router
from app.api.admin.dashboard import router as admin_dashboard_router
from app.api.admin.bookings import router as admin_bookings_router
from app.api.admin.event_categories import router as admin_event_categories_router
from app.api.admin.events import router as admin_events_router
from app.api.admin.registrations import router as admin_registrations_router
from app.api.admin.visits import router as admin_visits_router
from app.api.admin.visitors import router as admin_visitors_router
from app.api.admin.venue import router as admin_venue_router
from app.api.admin.zones import router as admin_zones_router
from app.api.public.bookings import router as public_bookings_router
from app.api.public.events import router as public_events_router
from app.api.public.registrations import router as public_registrations_router
from app.api.public.venue import router as public_venue_router
from app.api.public.zones import router as public_zones_router

app = FastAPI(title="Антикафе Комикс API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router, prefix="/api/v1")
app.include_router(admin_dashboard_router, prefix="/api/v1")
app.include_router(public_venue_router, prefix="/api/v1")
app.include_router(public_zones_router, prefix="/api/v1")
app.include_router(public_events_router, prefix="/api/v1")
app.include_router(public_bookings_router, prefix="/api/v1")
app.include_router(public_registrations_router, prefix="/api/v1")
app.include_router(admin_venue_router, prefix="/api/v1")
app.include_router(admin_zones_router, prefix="/api/v1")
app.include_router(admin_events_router, prefix="/api/v1")
app.include_router(admin_event_categories_router, prefix="/api/v1")
app.include_router(admin_bookings_router, prefix="/api/v1")
app.include_router(admin_registrations_router, prefix="/api/v1")
app.include_router(admin_visits_router, prefix="/api/v1")
app.include_router(admin_visitors_router, prefix="/api/v1")


app.mount("/static", StaticFiles(directory="static"), name="static")


@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    logger.exception("UNHANDLED_ERROR %s %s", request.method, request.url.path)
    return JSONResponse(status_code=500, content={"detail": "Внутренняя ошибка сервера"})


@app.get("/health", tags=["System"])
def health(db: Session = Depends(get_db)):
    try:
        db.execute(text("SELECT 1"))
        return {"status": "ok"}
    except Exception:
        return JSONResponse(status_code=503, content={"status": "error", "detail": "База данных недоступна"})
