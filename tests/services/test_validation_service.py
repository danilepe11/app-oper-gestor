from datetime import date
from types import SimpleNamespace

from tests.helpers.fakes import FakeQuery, FakeSession


def test_validate_person_returns_not_registered_when_person_does_not_exist():
    from app.services.validation_service import validate_person

    db = FakeSession(queries=[FakeQuery(first_result=None)])

    result = validate_person(document=123, current_date=date(2026, 4, 7), db=db)

    assert result == {
        "success": False,
        "message": "Persona no registrada",
    }


def test_validate_person_returns_not_authorized_when_no_valid_authorization(active_person):
    from app.services.validation_service import validate_person

    db = FakeSession(
        queries=[
            FakeQuery(first_result=active_person),
            FakeQuery(first_result=None),
        ]
    )

    result = validate_person(document=123456, current_date=date(2026, 4, 7), db=db)

    assert result == {
        "success": False,
        "message": "No autorizado para almorzar hoy",
    }


def test_validate_person_returns_already_used_when_meal_log_exists(active_person):
    from app.services.validation_service import validate_person

    authorization = SimpleNamespace(person_id=active_person.id, allowed=True, valid=True)
    previous_log = SimpleNamespace(person_id=active_person.id)

    db = FakeSession(
        queries=[
            FakeQuery(first_result=active_person),
            FakeQuery(first_result=authorization),
            FakeQuery(first_result=previous_log),
        ]
    )

    result = validate_person(document=123456, current_date=date(2026, 4, 7), db=db)

    assert result == {
        "success": False,
        "message": "Ya consumió almuerzo hoy",
    }


def test_validate_person_registers_log_when_validation_is_successful(active_person):
    from app.services.validation_service import validate_person

    authorization = SimpleNamespace(person_id=active_person.id, allowed=True, valid=True)

    db = FakeSession(
        queries=[
            FakeQuery(first_result=active_person),
            FakeQuery(first_result=authorization),
            FakeQuery(first_result=None),
        ]
    )

    result = validate_person(document=123456, current_date=date(2026, 4, 7), db=db)

    assert result == {
        "success": True,
        "message": "Permitido para almorzar hoy",
    }
    assert len(db.added) == 1
    assert db.committed is True


def test_validate_person_rolls_back_when_log_registration_fails(active_person):
    from app.services.validation_service import validate_person

    authorization = SimpleNamespace(person_id=active_person.id, allowed=True, valid=True)

    class FailingSession(FakeSession):
        def commit(self):
            raise RuntimeError("db error")

    db = FailingSession(
        queries=[
            FakeQuery(first_result=active_person),
            FakeQuery(first_result=authorization),
            FakeQuery(first_result=None),
        ]
    )

    result = validate_person(document=123456, current_date=date(2026, 4, 7), db=db)

    assert result == {
        "success": False,
        "message": "Error interno al registrar consumo",
    }
    assert db.rolled_back is True
