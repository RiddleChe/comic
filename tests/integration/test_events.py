import uuid
from datetime import datetime, timedelta, timezone

import pytest

from app.config import settings
from app.models.booking import Booking
from app.models.event import Event
from app.models.event_category import EventCategory
from app.models.venue import Venue
from app.models.visitor import Visitor
from app.models.zone import Zone

VENUE_ID = uuid.UUID(settings.venue_id)

# ───────── helpers ─────────

def _make_venue(db) -> Venue:
    venue = Venue(
        id=VENUE_ID,
        name="Комикс",
        address="ул. Тестовая, 1",
        tariff_info={},
    )
    db.add(venue)
    db.flush()
    return venue


def _make_category(db, name: str = "Категория") -> EventCategory:
    cat = EventCategory(name=name)
    db.add(cat)
    db.flush()
    return cat


def _make_event(db, *, title: str = "Тест", days_ahead: int = 3, is_published: bool = True, category=None) -> Event:
    event = Event(
        venue_id=VENUE_ID,
        category_id=category.id if category else None,
        title=title,
        event_date=datetime.now(timezone.utc) + timedelta(days=days_ahead),
        is_published=is_published,
    )
    db.add(event)
    db.flush()
    return event


def _make_zone(db, name: str = "Зона", capacity: int = 10) -> Zone:
    zone = Zone(venue_id=VENUE_ID, name=name, capacity=capacity)
    db.add(zone)
    db.flush()
    return zone


def _make_visitor(db, phone: str = "+79001234567") -> Visitor:
    visitor = Visitor(name="Посетитель", phone=phone)
    db.add(visitor)
    db.flush()
    return visitor


def _make_booking(db, zone: Zone, visitor: Visitor, status: str = "pending") -> Booking:
    booking = Booking(
        zone_id=zone.id,
        visitor_id=visitor.id,
        start_time=datetime.now(timezone.utc) + timedelta(hours=1),
        duration_min=60,
        guests_count=1,
        status=status,
    )
    db.add(booking)
    db.flush()
    return booking


# ───────── GET /api/v1/events ─────────

class TestGetPublicEvents:
    def test_returns_published_events(self, client, db):
        _make_venue(db)
        _make_event(db, title="Опубликованное")
        response = client.get("/api/v1/events")
        assert response.status_code == 200
        titles = [e["title"] for e in response.json()]
        assert "Опубликованное" in titles

    def test_excludes_unpublished(self, client, db):
        _make_venue(db)
        _make_event(db, title="Публичное", is_published=True)
        _make_event(db, title="Черновик", is_published=False)
        data = client.get("/api/v1/events").json()
        titles = [e["title"] for e in data]
        assert "Публичное" in titles
        assert "Черновик" not in titles

    def test_filter_by_category(self, client, db):
        _make_venue(db)
        cat1 = _make_category(db, "Игры")
        cat2 = _make_category(db, "Кино")
        _make_event(db, title="Игровой вечер", category=cat1)
        _make_event(db, title="Фильм", category=cat2)
        data = client.get("/api/v1/events", params={"category_id": str(cat1.id)}).json()
        titles = [e["title"] for e in data]
        assert "Игровой вечер" in titles
        assert "Фильм" not in titles

    def test_filter_by_date_range(self, client, db):
        _make_venue(db)
        _make_event(db, title="Ближайшее", days_ahead=2)
        _make_event(db, title="Далёкое", days_ahead=20)
        cutoff = (datetime.now(timezone.utc) + timedelta(days=10)).isoformat()
        data = client.get("/api/v1/events", params={"date_to": cutoff}).json()
        titles = [e["title"] for e in data]
        assert "Ближайшее" in titles
        assert "Далёкое" not in titles

    def test_sorted_by_event_date(self, client, db):
        _make_venue(db)
        _make_event(db, title="Третье", days_ahead=7)
        _make_event(db, title="Первое", days_ahead=1)
        _make_event(db, title="Второе", days_ahead=3)
        data = client.get("/api/v1/events").json()
        titles = [e["title"] for e in data]
        assert titles == ["Первое", "Второе", "Третье"]

    def test_response_schema(self, client, db):
        _make_venue(db)
        _make_event(db)
        event = client.get("/api/v1/events").json()[0]
        for field in ("id", "venue_id", "title", "event_date"):
            assert field in event


# ───────── GET /api/v1/events/{event_id} ─────────

class TestGetPublicEventById:
    def test_returns_published_event(self, client, db):
        _make_venue(db)
        event = _make_event(db, title="Найдём")
        response = client.get(f"/api/v1/events/{event.id}")
        assert response.status_code == 200
        assert response.json()["title"] == "Найдём"

    def test_returns_404_for_unpublished(self, client, db):
        _make_venue(db)
        event = _make_event(db, is_published=False)
        assert client.get(f"/api/v1/events/{event.id}").status_code == 404

    def test_returns_404_for_nonexistent(self, client):
        assert client.get(f"/api/v1/events/{uuid.uuid4()}").status_code == 404


# ───────── PATCH /api/v1/admin/venue ─────────

class TestAdminVenue:
    def test_patch_venue(self, client, db, owner_headers):
        _make_venue(db)
        response = client.patch(
            "/api/v1/admin/venue",
            json={"phone": "+79001112233", "working_hours": "10:00-22:00"},
            headers=owner_headers,
        )
        assert response.status_code == 200
        data = response.json()
        assert data["phone"] == "+79001112233"
        assert data["working_hours"] == "10:00-22:00"
        assert data["name"] == "Комикс"

    def test_requires_auth(self, client):
        assert client.patch("/api/v1/admin/venue", json={"phone": "x"}).status_code == 401

    def test_admin_role_forbidden(self, client, db, admin_headers):
        _make_venue(db)
        assert client.patch("/api/v1/admin/venue", json={}, headers=admin_headers).status_code == 403


# ───────── CRUD /api/v1/admin/zones ─────────

class TestAdminZones:
    def test_create_zone(self, client, db, owner_headers):
        _make_venue(db)
        response = client.post(
            "/api/v1/admin/zones",
            json={"name": "VIP-зал", "capacity": 8},
            headers=owner_headers,
        )
        assert response.status_code == 201
        data = response.json()
        assert data["name"] == "VIP-зал"
        assert data["capacity"] == 8
        assert data["is_active"] is True

    def test_list_zones_includes_inactive(self, client, db, owner_headers):
        _make_venue(db)
        z1 = _make_zone(db, "Активная")
        z2 = _make_zone(db, "Неактивная")
        z2.is_active = False
        db.flush()
        data = client.get("/api/v1/admin/zones", headers=owner_headers).json()
        names = [z["name"] for z in data]
        assert "Активная" in names
        assert "Неактивная" in names

    def test_update_zone(self, client, db, owner_headers):
        _make_venue(db)
        zone = _make_zone(db, "Обычная", capacity=5)
        response = client.patch(
            f"/api/v1/admin/zones/{zone.id}",
            json={"capacity": 15, "description": "Большой зал"},
            headers=owner_headers,
        )
        assert response.status_code == 200
        data = response.json()
        assert data["capacity"] == 15
        assert data["description"] == "Большой зал"

    def test_soft_delete_zone(self, client, db, owner_headers):
        _make_venue(db)
        zone = _make_zone(db)
        response = client.delete(f"/api/v1/admin/zones/{zone.id}", headers=owner_headers)
        assert response.status_code == 204
        db.expire(zone)
        assert zone.is_active is False

    def test_delete_zone_with_active_booking_returns_409(self, client, db, owner_headers):
        _make_venue(db)
        zone = _make_zone(db)
        visitor = _make_visitor(db)
        _make_booking(db, zone, visitor, status="pending")
        response = client.delete(f"/api/v1/admin/zones/{zone.id}", headers=owner_headers)
        assert response.status_code == 409

    def test_delete_zone_with_cancelled_booking_ok(self, client, db, owner_headers):
        _make_venue(db)
        zone = _make_zone(db)
        visitor = _make_visitor(db)
        _make_booking(db, zone, visitor, status="cancelled")
        response = client.delete(f"/api/v1/admin/zones/{zone.id}", headers=owner_headers)
        assert response.status_code == 204

    def test_requires_auth(self, client):
        assert client.get("/api/v1/admin/zones").status_code == 401


# ───────── CRUD /api/v1/admin/event-categories ─────────

class TestAdminEventCategories:
    def test_create_category(self, client, db, owner_headers):
        _make_venue(db)
        response = client.post(
            "/api/v1/admin/event-categories",
            json={"name": "Лекции"},
            headers=owner_headers,
        )
        assert response.status_code == 201
        assert response.json()["name"] == "Лекции"

    def test_duplicate_category_returns_409(self, client, db, owner_headers):
        _make_venue(db)
        _make_category(db, "Игры")
        response = client.post(
            "/api/v1/admin/event-categories",
            json={"name": "Игры"},
            headers=owner_headers,
        )
        assert response.status_code == 409

    def test_list_categories(self, client, db, owner_headers):
        _make_category(db, "Б-категория")
        _make_category(db, "А-категория")
        data = client.get("/api/v1/admin/event-categories", headers=owner_headers).json()
        names = [c["name"] for c in data]
        assert names == sorted(names)

    def test_update_category(self, client, db, owner_headers):
        cat = _make_category(db, "Старое название")
        response = client.patch(
            f"/api/v1/admin/event-categories/{cat.id}",
            json={"name": "Новое название"},
            headers=owner_headers,
        )
        assert response.status_code == 200
        assert response.json()["name"] == "Новое название"

    def test_delete_category(self, client, db, owner_headers):
        cat = _make_category(db, "Удаляемая")
        response = client.delete(f"/api/v1/admin/event-categories/{cat.id}", headers=owner_headers)
        assert response.status_code == 204

    def test_requires_auth(self, client):
        assert client.get("/api/v1/admin/event-categories").status_code == 401


# ───────── CRUD /api/v1/admin/events ─────────

class TestAdminEvents:
    def test_create_event(self, client, db, owner_headers):
        _make_venue(db)
        cat = _make_category(db, "Игры")
        event_date = (datetime.now(timezone.utc) + timedelta(days=5)).isoformat()
        response = client.post(
            "/api/v1/admin/events",
            json={
                "title": "Турнир по Мафии",
                "event_date": event_date,
                "category_id": str(cat.id),
                "max_participants": 12,
            },
            headers=owner_headers,
        )
        assert response.status_code == 201
        data = response.json()
        assert data["title"] == "Турнир по Мафии"
        assert data["is_published"] is False
        assert data["max_participants"] == 12

    def test_list_includes_drafts(self, client, db, owner_headers):
        _make_venue(db)
        _make_event(db, title="Черновик", is_published=False)
        _make_event(db, title="Публичное", is_published=True)
        data = client.get("/api/v1/admin/events", headers=owner_headers).json()
        titles = [e["title"] for e in data]
        assert "Черновик" in titles
        assert "Публичное" in titles

    def test_publish_event(self, client, db, owner_headers):
        _make_venue(db)
        event = _make_event(db, is_published=False)
        response = client.patch(f"/api/v1/admin/events/{event.id}/publish", headers=owner_headers)
        assert response.status_code == 200
        assert response.json()["is_published"] is True
        # verify now visible publicly
        pub = client.get(f"/api/v1/events/{event.id}")
        assert pub.status_code == 200

    def test_update_event(self, client, db, owner_headers):
        _make_venue(db)
        event = _make_event(db, title="Старое")
        response = client.patch(
            f"/api/v1/admin/events/{event.id}",
            json={"title": "Новое", "max_participants": 20},
            headers=owner_headers,
        )
        assert response.status_code == 200
        data = response.json()
        assert data["title"] == "Новое"
        assert data["max_participants"] == 20

    def test_delete_event(self, client, db, owner_headers):
        _make_venue(db)
        event = _make_event(db)
        response = client.delete(f"/api/v1/admin/events/{event.id}", headers=owner_headers)
        assert response.status_code == 204
        assert client.get(f"/api/v1/events/{event.id}").status_code == 404

    def test_requires_auth(self, client):
        assert client.get("/api/v1/admin/events").status_code == 401

    def test_admin_role_forbidden(self, client, db, admin_headers):
        _make_venue(db)
        assert client.get("/api/v1/admin/events", headers=admin_headers).status_code == 403
