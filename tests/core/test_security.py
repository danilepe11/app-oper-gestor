from datetime import timedelta
from types import SimpleNamespace

import pytest

from tests.helpers.fakes import FakeQuery, FakeSession


def test_password_hash_and_verify_roundtrip():
    from app.core.security import get_password_hash, verify_password

    hashed_password = get_password_hash("super-secret")

    assert hashed_password != "super-secret"
    assert verify_password("super-secret", hashed_password) is True
    assert verify_password("wrong", hashed_password) is False


def test_create_access_token_contains_subject_and_expiration():
    from app.core.config import settings
    from app.core.security import create_access_token
    from jose import jwt

    token = create_access_token({"sub": "admin"}, expires_delta=timedelta(minutes=5))
    payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])

    assert payload["sub"] == "admin"
    assert "exp" in payload


def test_get_current_tablet_token_returns_document():
    from app.core.config import settings
    from app.core.security import get_current_tablet_token
    from jose import jwt

    token = jwt.encode({"sub": "123456"}, settings.TABLET_SECRET_KEY, algorithm=settings.TABLET_ALGORITHM)
    credentials = SimpleNamespace(credentials=token)

    document = get_current_tablet_token(credentials)

    assert document == "123456"


def test_get_current_tablet_token_raises_for_invalid_token():
    from app.core.security import get_current_tablet_token
    from fastapi import HTTPException

    credentials = SimpleNamespace(credentials="bad-token")

    with pytest.raises(HTTPException, match="Token inválido o expirado"):
        get_current_tablet_token(credentials)


def test_get_current_admin_returns_user(monkeypatch, admin_user):
    from app.core.security import get_current_admin
    from app.core.config import settings
    from jose import jwt

    token = jwt.encode({"sub": admin_user.username}, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
    db = FakeSession(queries=[FakeQuery(first_result=admin_user)])

    user = get_current_admin(token=token, db=db)

    assert user.username == admin_user.username


def test_get_current_admin_raises_when_user_is_inactive():
    from app.core.security import get_current_admin
    from app.core.config import settings
    from jose import jwt
    from fastapi import HTTPException

    token = jwt.encode({"sub": "admin"}, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
    inactive_user = SimpleNamespace(username="admin", is_active=False)
    db = FakeSession(queries=[FakeQuery(first_result=inactive_user)])

    with pytest.raises(HTTPException, match="No se pudieron validar las credenciales"):
        get_current_admin(token=token, db=db)
