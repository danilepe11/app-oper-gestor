from fastapi import FastAPI
from fastapi.testclient import TestClient


def test_root_endpoint_returns_expected_message(monkeypatch):
    import importlib
    import sys
    from types import ModuleType

    fake_router_module = ModuleType("app.api.v1.router")
    fake_router_module.api_router = FastAPI().router

    monkeypatch.setitem(sys.modules, "app.api.v1.router", fake_router_module)

    import app.main
    importlib.reload(app.main)

    client = TestClient(app.main.app)
    response = client.get("/")

    assert response.status_code == 200
    assert response.json() == {
        "success": True,
        "message": "API control almuerzos funcionando correctamente",
    }
