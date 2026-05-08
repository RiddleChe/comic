"""
Tests for rate limiting on POST /api/v1/auth/login.
Each IP is allowed 5 attempts per 15 minutes; the 6th returns 429.
"""
import pytest

from app.middleware.rate_limit import _attempts


@pytest.fixture(autouse=True)
def reset_rate_limit():
    """Clear in-memory attempts before and after every test in this module."""
    _attempts.clear()
    yield
    _attempts.clear()


def test_first_five_attempts_are_not_blocked(client):
    """Attempts 1-5 must not return 429 (they return 401 for wrong credentials)."""
    for i in range(5):
        response = client.post(
            "/api/v1/auth/login",
            json={"login": "nobody", "password": "wrong"},
        )
        assert response.status_code == 401, f"attempt {i + 1} should be 401, got {response.status_code}"


def test_sixth_attempt_returns_429(client):
    """The 6th login attempt from the same IP must be blocked with 429."""
    for _ in range(5):
        client.post("/api/v1/auth/login", json={"login": "nobody", "password": "wrong"})

    response = client.post(
        "/api/v1/auth/login",
        json={"login": "nobody", "password": "wrong"},
    )
    assert response.status_code == 429


def test_429_response_has_detail(client):
    """Rate-limit response should include a human-readable detail."""
    for _ in range(5):
        client.post("/api/v1/auth/login", json={"login": "nobody", "password": "wrong"})

    response = client.post(
        "/api/v1/auth/login",
        json={"login": "nobody", "password": "wrong"},
    )
    assert response.status_code == 429
    assert "detail" in response.json()
