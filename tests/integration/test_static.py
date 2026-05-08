"""Stage 10: static files are served by FastAPI."""


def test_public_html_returns_200(client):
    response = client.get("/static/public.html")
    assert response.status_code == 200
    assert "text/html" in response.headers["content-type"]


def test_admin_html_returns_200(client):
    response = client.get("/static/admin.html")
    assert response.status_code == 200
    assert "text/html" in response.headers["content-type"]


def test_public_html_contains_booking_form(client):
    body = client.get("/static/public.html").text
    assert "booking-form" in body


def test_admin_html_contains_login_form(client):
    body = client.get("/static/admin.html").text
    assert "login-form" in body


def test_missing_static_file_returns_404(client):
    response = client.get("/static/nonexistent.html")
    assert response.status_code == 404
