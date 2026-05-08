import uuid

import pytest

from app.config import settings
from app.models.event_category import EventCategory
from app.models.venue import Venue
from app.models.zone import Zone

VENUE_ID = uuid.UUID(settings.venue_id)


# ───────── helpers ─────────

def _make_venue(db) -> Venue:
    venue = Venue(
        id=VENUE_ID,
        name="Комикс",
        address="ул. Тестовая, 1",
        tariff_info={"standard": {"first_hour": 240, "per_minute": 4}},
    )
    db.add(venue)
    db.flush()
    return venue


def _make_zone(db, name: str, capacity: int = 10, is_active: bool = True) -> Zone:
    zone = Zone(venue_id=VENUE_ID, name=name, capacity=capacity, is_active=is_active)
    db.add(zone)
    db.flush()
    return zone


def _make_category(db, name: str) -> EventCategory:
    cat = EventCategory(name=name)
    db.add(cat)
    db.flush()
    return cat


# ───────── GET /api/v1/venue ─────────

class TestGetVenue:
    def test_returns_venue_data(self, client, db):
        _make_venue(db)
        response = client.get("/api/v1/venue")
        assert response.status_code == 200
        data = response.json()
        assert data["name"] == "Комикс"
        assert data["id"] == str(VENUE_ID)
        assert data["tariff_info"] is not None

    def test_returns_404_when_no_venue(self, client):
        response = client.get("/api/v1/venue")
        assert response.status_code == 404

    def test_response_schema(self, client, db):
        _make_venue(db)
        data = client.get("/api/v1/venue").json()
        for field in ("id", "name", "description", "address", "phone", "vk_url", "working_hours", "tariff_info"):
            assert field in data


# ───────── GET /api/v1/zones ─────────

class TestGetZones:
    def test_returns_active_zones(self, client, db):
        _make_venue(db)
        _make_zone(db, "Основная", capacity=20)
        _make_zone(db, "PS4 №1", capacity=5)
        response = client.get("/api/v1/zones")
        assert response.status_code == 200
        names = [z["name"] for z in response.json()]
        assert "Основная" in names
        assert "PS4 №1" in names

    def test_excludes_inactive_zones(self, client, db):
        _make_venue(db)
        _make_zone(db, "Активная")
        _make_zone(db, "Неактивная", is_active=False)
        data = client.get("/api/v1/zones").json()
        names = [z["name"] for z in data]
        assert "Активная" in names
        assert "Неактивная" not in names

    def test_returns_empty_list_when_no_zones(self, client, db):
        _make_venue(db)
        assert client.get("/api/v1/zones").json() == []

    def test_zone_response_schema(self, client, db):
        _make_venue(db)
        _make_zone(db, "Зал", capacity=15)
        zone = client.get("/api/v1/zones").json()[0]
        for field in ("id", "name", "capacity", "description", "is_active"):
            assert field in zone
        assert zone["capacity"] == 15
        assert zone["is_active"] is True


# ───────── GET /api/v1/event-categories ─────────

class TestGetEventCategories:
    def test_returns_all_categories(self, client, db):
        _make_category(db, "Настольные игры")
        _make_category(db, "Киноклуб")
        data = client.get("/api/v1/event-categories").json()
        names = [c["name"] for c in data]
        assert "Настольные игры" in names
        assert "Киноклуб" in names

    def test_returns_empty_list_when_no_categories(self, client):
        assert client.get("/api/v1/event-categories").json() == []

    def test_category_response_schema(self, client, db):
        _make_category(db, "Мафия")
        cat = client.get("/api/v1/event-categories").json()[0]
        assert "id" in cat
        assert "name" in cat
        assert cat["name"] == "Мафия"

    def test_categories_sorted_alphabetically(self, client, db):
        _make_category(db, "Я последний")
        _make_category(db, "А первый")
        data = client.get("/api/v1/event-categories").json()
        names = [c["name"] for c in data]
        assert names == sorted(names)
