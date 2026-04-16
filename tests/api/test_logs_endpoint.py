from datetime import date

from tests.helpers.fakes import FakeQuery, FakeSession


def test_count_logs_returns_total(admin_user):
    from app.api.v1.endpoints.logs import count_logs

    db = FakeSession(queries=[FakeQuery(count_result=8)])

    response = count_logs(target_date=date(2026, 4, 7), db=db, _=admin_user)

    assert response == {
        "success": True,
        "total": 8,
    }
