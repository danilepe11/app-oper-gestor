from types import SimpleNamespace

from tests.helpers.fakes import FakeQuery, FakeSession


def test_authenticate_admin_returns_token_when_credentials_are_valid(monkeypatch):
    from app.services.auth_service import authenticate_admin

    admin = SimpleNamespace(id=7, username="admin", password_hash="hashed", role="admin")
    db = FakeSession(queries=[FakeQuery(first_result=admin)])

    monkeypatch.setattr("app.services.auth_service.verify_password", lambda plain, hashed: True)
    monkeypatch.setattr("app.services.auth_service.create_access_token", lambda data: "token-123")

    token = authenticate_admin(db, "admin", "secret")

    assert token == "token-123"


def test_authenticate_admin_returns_none_when_user_does_not_exist():
    from app.services.auth_service import authenticate_admin

    db = FakeSession(queries=[FakeQuery(first_result=None)])

    token = authenticate_admin(db, "admin", "secret")

    assert token is None


def test_authenticate_admin_returns_none_when_password_is_invalid(monkeypatch):
    from app.services.auth_service import authenticate_admin

    admin = SimpleNamespace(id=7, username="admin", password_hash="hashed", role="admin")
    db = FakeSession(queries=[FakeQuery(first_result=admin)])

    monkeypatch.setattr("app.services.auth_service.verify_password", lambda plain, hashed: False)

    token = authenticate_admin(db, "admin", "bad-password")

    assert token is None
