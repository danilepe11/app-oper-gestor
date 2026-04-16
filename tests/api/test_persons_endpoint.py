from types import SimpleNamespace

import pytest
from fastapi import HTTPException

from tests.helpers.fakes import FakeQuery, FakeSession


def test_create_person_rejects_duplicate(admin_user):
    from app.api.v1.endpoints.person import create_person
    from app.schemas.person import PersonCreate

    existing_person = SimpleNamespace(id=123456)
    db = FakeSession(queries=[FakeQuery(first_result=existing_person)])

    with pytest.raises(HTTPException, match="La persona ya existe"):
        create_person(
            data=PersonCreate(id=123456, full_name="Carlos"),
            db=db,
            _=admin_user,
        )


def test_list_persons_returns_paginated_result(admin_user):
    from app.api.v1.endpoints.person import list_persons

    person = SimpleNamespace(id=123456, full_name="Carlos", is_active=True)
    db = FakeSession(queries=[FakeQuery(count_result=1, all_result=[person])])

    response = list_persons(page=1, size=20, db=db, _=admin_user)

    assert response["total"] == 1
    assert response["items"] == [person]


def test_get_person_returns_404_when_not_found(admin_user):
    from app.api.v1.endpoints.person import get_person

    db = FakeSession(queries=[FakeQuery(first_result=None)])

    with pytest.raises(HTTPException, match="Persona no encontrada"):
        get_person(document=123456, db=db, _=admin_user)


def test_update_person_updates_requested_fields(admin_user):
    from app.api.v1.endpoints.person import update_person
    from app.schemas.person import PersonUpdate

    person = SimpleNamespace(id=123456, full_name="Carlos", role="user")
    db = FakeSession(queries=[FakeQuery(first_result=person)])

    response = update_person(
        document=123456,
        data=PersonUpdate(full_name="Carlos Enrique", role="analista"),
        db=db,
        _=admin_user,
    )

    assert response.full_name == "Carlos Enrique"
    assert response.role == "analista"
    assert db.committed is True


def test_change_person_status_returns_updated_state(admin_user):
    from app.api.v1.endpoints.person import change_person_status
    from app.schemas.person import PersonStatusUpdate

    person = SimpleNamespace(id=123456, is_active=True)
    db = FakeSession(queries=[FakeQuery(first_result=person)])

    response = change_person_status(
        person_id=123456,
        data=PersonStatusUpdate(is_active=False),
        db=db,
        _=admin_user,
    )

    assert response == {
        "message": "Estado actualizado correctamente",
        "person_id": 123456,
        "is_active": False,
    }
