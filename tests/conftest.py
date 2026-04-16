from types import SimpleNamespace

import pytest


@pytest.fixture
def admin_user():
    return SimpleNamespace(id=1, username="admin", role="admin", is_active=True)


@pytest.fixture
def active_person():
    return SimpleNamespace(id=123456, full_name="Carlos Lozano", is_active=True)


@pytest.fixture
def fake_upload_file():
    from io import BytesIO
    return SimpleNamespace(filename="archivo.xlsx", file=BytesIO(b"contenido"))
