import os

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

from app.core.security import create_access_token, hash_password
from app.database import get_db
from app.main import app
from app.models import Base  # noqa: F401 — registers all models
from app.models.user import User

TEST_DB_URL = os.getenv("DATABASE_URL")


def _ensure_test_db_exists() -> None:
    server_url = TEST_DB_URL.rsplit("/", 1)[0] + "/postgres"
    engine = create_engine(server_url, isolation_level="AUTOCOMMIT")
    with engine.connect() as conn:
        row = conn.execute(
            text("SELECT 1 FROM pg_database WHERE datname = 'anticafe_test'")
        ).fetchone()
        if not row:
            conn.execute(text("CREATE DATABASE anticafe_test"))
    engine.dispose()


@pytest.fixture(scope="session")
def engine():
    _ensure_test_db_exists()
    eng = create_engine(TEST_DB_URL)
    Base.metadata.create_all(eng)
    yield eng
    Base.metadata.drop_all(eng)


@pytest.fixture(scope="function")
def db(engine):
    connection = engine.connect()
    transaction = connection.begin()
    Session = sessionmaker(bind=connection)
    session = Session()
    yield session
    session.close()
    transaction.rollback()
    connection.close()


@pytest.fixture(scope="function")
def client(db):
    def override_get_db():
        yield db

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()


@pytest.fixture
def owner_user(db):
    user = User(login="test_owner", password=hash_password("pass123"), role="owner")
    db.add(user)
    db.flush()
    return user


@pytest.fixture
def admin_user(db):
    user = User(login="test_admin", password=hash_password("pass123"), role="admin")
    db.add(user)
    db.flush()
    return user


@pytest.fixture
def owner_headers(owner_user):
    token = create_access_token({"sub": str(owner_user.id), "role": owner_user.role})
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def admin_headers(admin_user):
    token = create_access_token({"sub": str(admin_user.id), "role": admin_user.role})
    return {"Authorization": f"Bearer {token}"}
