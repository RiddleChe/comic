from datetime import datetime, timedelta, timezone

import pytest
from jose import jwt

from app.core.security import (
    create_access_token,
    decode_access_token,
    hash_password,
    verify_password,
)
from app.config import settings


class TestPasswordHashing:
    def test_hash_produces_different_value(self):
        hashed = hash_password("secret")
        assert hashed != "secret"

    def test_verify_correct_password(self):
        hashed = hash_password("owner123")
        assert verify_password("owner123", hashed) is True

    def test_verify_wrong_password(self):
        hashed = hash_password("owner123")
        assert verify_password("wrong", hashed) is False

    def test_same_password_different_hashes(self):
        h1 = hash_password("abc")
        h2 = hash_password("abc")
        assert h1 != h2  # bcrypt использует соль


class TestJWT:
    def test_create_and_decode_token(self):
        token = create_access_token({"sub": "owner", "role": "owner"})
        payload = decode_access_token(token)
        assert payload is not None
        assert payload["sub"] == "owner"
        assert payload["role"] == "owner"

    def test_token_contains_exp(self):
        token = create_access_token({"sub": "admin"})
        payload = decode_access_token(token)
        assert "exp" in payload

    def test_invalid_token_returns_none(self):
        assert decode_access_token("invalid.token.here") is None

    def test_tampered_token_returns_none(self):
        token = create_access_token({"sub": "owner"})
        tampered = token[:-5] + "XXXXX"
        assert decode_access_token(tampered) is None

    def test_expired_token_returns_none(self):
        payload = {
            "sub": "owner",
            "exp": datetime.now(timezone.utc) - timedelta(seconds=1),
        }
        expired = jwt.encode(payload, settings.jwt_secret, algorithm="HS256")
        assert decode_access_token(expired) is None

    def test_wrong_secret_returns_none(self):
        token = jwt.encode({"sub": "owner"}, "wrong-secret", algorithm="HS256")
        assert decode_access_token(token) is None
