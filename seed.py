"""Seed script: populates the database with initial data for development."""
import uuid
from datetime import datetime, timedelta, timezone

from passlib.context import CryptContext
from sqlalchemy.orm import Session

from app.config import settings
from app.database import SessionLocal
from app.models import (  # noqa: F401 — ensures all tables exist
    Booking, Event, EventCategory, User, Venue, Visitor, Zone,
)

pwd = CryptContext(schemes=["bcrypt"], deprecated="auto")

VENUE_ID = uuid.UUID(settings.venue_id)

TARIFF_INFO = {
    "standard": {"first_hour": 240, "per_minute": 4},
    "group": {"first_hour": 210, "per_minute": 3.5},
    "stop_check": {
        "rules": [
            {"days": [0, 1, 2, 3, 4], "window": ["00:00", "06:00"], "price": 720, "applies_after_minutes": 360},
            {"days": [5], "window": ["00:00", "06:00"], "price": 720, "applies_after_minutes": 360},
            {"days": [6], "window": ["01:00", "07:00"], "price": 720, "applies_after_minutes": 360},
        ]
    },
    "holidays": [
        {"date_from": "2025-12-31", "date_to": "2026-01-08", "multiplier": 2.0, "disable_stop_check": True}
    ],
}


def seed(db: Session) -> None:
    # Venue
    venue = Venue(
        id=VENUE_ID,
        name="Комикс",
        description="Антикафе «Комикс» — место, где можно провести время за настольными играми, кино и общением.",
        address="г. Ростов-на-Дону, ул. Пушкинская, д. 1",
        phone="+78632000000",
        vk_url="https://vk.com/comic_anticafe",
        working_hours="Пн–Чт 10:00–23:00, Пт–Вс 10:00–02:00",
        tariff_info=TARIFF_INFO,
    )
    db.add(venue)
    db.flush()

    # Zones
    zone_main = Zone(venue_id=VENUE_ID, name="Основная", capacity=20, description="Большой зал с настольными играми")
    zone_ps1 = Zone(venue_id=VENUE_ID, name="PS4 №1", capacity=5, description="Комната с PlayStation 4")
    zone_ps2 = Zone(venue_id=VENUE_ID, name="PS4 №2", capacity=5, description="Комната с PlayStation 4")
    zone_cinema = Zone(venue_id=VENUE_ID, name="Кинозал", capacity=15, description="Уютный зал для просмотра фильмов")
    db.add_all([zone_main, zone_ps1, zone_ps2, zone_cinema])
    db.flush()

    # Event categories
    cat_board = EventCategory(name="Настольные игры")
    cat_cinema = EventCategory(name="Киноклуб")
    cat_mafia = EventCategory(name="Мафия")
    db.add_all([cat_board, cat_cinema, cat_mafia])
    db.flush()

    # Users
    owner = User(login="owner", password=pwd.hash("owner123"), role="owner")
    admin = User(login="admin", password=pwd.hash("admin123"), role="admin")
    db.add_all([owner, admin])
    db.flush()

    # Events
    now = datetime.now(timezone.utc)
    event_published = Event(
        venue_id=VENUE_ID,
        category_id=cat_board.id,
        title="Вечер настольных игр",
        description="Приходи поиграть в Колонизаторов, Каркассон и другие хиты!",
        event_date=now + timedelta(days=3),
        max_participants=20,
        is_published=True,
    )
    event_draft = Event(
        venue_id=VENUE_ID,
        category_id=cat_cinema.id,
        title="Киноклуб: Оскароносные фильмы 2024",
        description="Смотрим и обсуждаем лучшие фильмы прошлого года.",
        event_date=now + timedelta(days=7),
        max_participants=15,
        is_published=False,
    )
    db.add_all([event_published, event_draft])
    db.flush()

    # Visitors
    visitor1 = Visitor(name="Алексей Иванов", phone="+79001112233")
    visitor2 = Visitor(name="Мария Петрова", phone="+79004445566")
    db.add_all([visitor1, visitor2])
    db.flush()

    # Bookings
    booking1 = Booking(
        zone_id=zone_main.id,
        visitor_id=visitor1.id,
        start_time=now + timedelta(days=1, hours=2),
        duration_min=120,
        guests_count=3,
        status="confirmed",
    )
    booking2 = Booking(
        zone_id=zone_ps1.id,
        visitor_id=visitor2.id,
        start_time=now + timedelta(days=2, hours=4),
        duration_min=60,
        guests_count=2,
        status="pending",
    )
    db.add_all([booking1, booking2])
    db.commit()

    print("Seed completed:")
    print(f"  Venue:      {venue.name} (id={venue.id})")
    print(f"  Zones:      4 zones")
    print(f"  Categories: 3 categories")
    print(f"  Users:      owner / admin")
    print(f"  Events:     1 published, 1 draft")
    print(f"  Bookings:   2 test bookings")


if __name__ == "__main__":
    db = SessionLocal()
    try:
        seed(db)
    finally:
        db.close()
