import os

import pytest
from fastapi import HTTPException

from tests.helpers.fakes import FakeSession


def test_import_excel_rejects_invalid_extension(admin_user):
    from app.api.v1.endpoints.import_excel import import_excel

    file = type("UploadFile", (), {"filename": "archivo.txt", "file": None})()

    with pytest.raises(HTTPException, match="Formato de archivo no permitido"):
        import_excel(file=file, current_admin=admin_user, db=FakeSession())


def test_import_excel_returns_success_and_removes_temp_file(monkeypatch, admin_user, fake_upload_file, tmp_path):
    from app.api.v1.endpoints import import_excel as endpoint_module

    monkeypatch.setattr(endpoint_module, "UPLOAD_DIR", str(tmp_path))
    monkeypatch.setattr(endpoint_module.uuid, "uuid4", lambda: "abc123")
    called = {"value": False}
    monkeypatch.setattr(endpoint_module, "import_excel_service", lambda path, db: called.update(value=True))

    response = endpoint_module.import_excel(file=fake_upload_file, current_admin=admin_user, db=FakeSession())

    assert response["success"] is True
    assert response["imported_by"] == "admin"
    assert called["value"] is True
    assert not os.path.exists(tmp_path / "abc123_archivo.xlsx")


def test_import_excel_rolls_back_and_raises_internal_error(monkeypatch, admin_user, fake_upload_file, tmp_path):
    from app.api.v1.endpoints import import_excel as endpoint_module

    monkeypatch.setattr(endpoint_module, "UPLOAD_DIR", str(tmp_path))
    monkeypatch.setattr(endpoint_module.uuid, "uuid4", lambda: "abc123")
    monkeypatch.setattr(
        endpoint_module,
        "import_excel_service",
        lambda path, db: (_ for _ in ()).throw(RuntimeError("db error")),
    )

    db = FakeSession()

    with pytest.raises(HTTPException, match="Error interno al importar Excel"):
        endpoint_module.import_excel(file=fake_upload_file, current_admin=admin_user, db=db)

    assert db.rolled_back is True
