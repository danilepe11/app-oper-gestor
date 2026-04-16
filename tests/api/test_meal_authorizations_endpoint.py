from datetime import date
from types import SimpleNamespace

import pytest
from fastapi import HTTPException

from tests.helpers.fakes import FakeQuery, FakeSession


def test_create_authorization_rejects_inactive_or_missing_person(admin_user):
    from app.api.v1.endpoints.meal_authorization import create_authorization
    from app.schemas.meal_authorization import MealAuthorizationCreate

    db = FakeSession(queries=[FakeQuery(first_result=None)])

    with pytest.raises(HTTPException, match="Persona no válida o inactiva"):
        create_authorization(
            data=MealAuthorizationCreate(
                person_id=123456,
                date=date(2026, 4, 7),
                allowed=True,
                delivery_place="Cafetería",
            ),
            db=db,
            _=admin_user,
        )


def test_create_authorization_rejects_duplicate(admin_user):
    from app.api.v1.endpoints.meal_authorization import create_authorization
    from app.schemas.meal_authorization import MealAuthorizationCreate

    person = SimpleNamespace(id=123456, is_active=True)
    existing_authorization = SimpleNamespace(id=99)

    db = FakeSession(
        queries=[
            FakeQuery(first_result=person),
            FakeQuery(first_result=existing_authorization),
        ]
    )

    with pytest.raises(HTTPException, match="Ya existe una autorización para esa persona en esa fecha"):
        create_authorization(
            data=MealAuthorizationCreate(
                person_id=123456,
                date=date(2026, 4, 7),
                allowed=True,
                delivery_place="Cafetería",
            ),
            db=db,
            _=admin_user,
        )


def test_list_authorizations_returns_paginated_result(admin_user):
    from app.api.v1.endpoints.meal_authorization import list_authorizations

    item = SimpleNamespace(id=1, person_id=123456)
    db = FakeSession(queries=[FakeQuery(count_result=1, all_result=[item])])

    response = list_authorizations(page=1, size=20, db=db, _=admin_user)

    assert response["total"] == 1
    assert response["items"] == [item]


def test_get_authorization_returns_404_when_missing(admin_user):
    from app.api.v1.endpoints.meal_authorization import get_authorization

    db = FakeSession(queries=[FakeQuery(first_result=None)])

    with pytest.raises(HTTPException, match="Autorización no encontrada"):
        get_authorization(auth_id=1, db=db, _=admin_user)


def test_update_authorization_updates_fields(admin_user):
    from app.api.v1.endpoints.meal_authorization import update_authorization
    from app.schemas.meal_authorization import MealAuthorizationUpdate

    authorization = SimpleNamespace(id=1, allowed=True, delivery_place="A")
    db = FakeSession(queries=[FakeQuery(first_result=authorization)])

    response = update_authorization(
        auth_id=1,
        data=MealAuthorizationUpdate(allowed=False, delivery_place="B"),
        db=db,
        _=admin_user,
    )

    assert response.allowed is False
    assert response.delivery_place == "B"
    assert db.committed is True


def test_toggle_authorization_flips_valid_flag(admin_user):
    from app.api.v1.endpoints.meal_authorization import toggle_authorization

    authorization = SimpleNamespace(id=1, valid=True)
    db = FakeSession(queries=[FakeQuery(first_result=authorization)])

    response = toggle_authorization(auth_id=1, db=db, _=admin_user)

    assert response.valid is False
    assert db.committed is True
