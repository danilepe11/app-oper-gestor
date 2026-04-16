from fastapi import HTTPException
from fastapi.exceptions import RequestValidationError
from starlette.requests import Request


def build_request():
    return Request(
        {
            "type": "http",
            "method": "GET",
            "path": "/",
            "headers": [],
        }
    )


def test_http_exception_handler_returns_expected_payload():
    from app.core.exceptions import http_exception_handler

    response = http_exception_handler(build_request(), HTTPException(status_code=404, detail="No encontrado"))

    assert response.status_code == 404
    assert b'"code":"HTTP_ERROR"' in response.body


def test_validation_exception_handler_returns_expected_payload():
    from app.core.exceptions import validation_exception_handler

    exc = RequestValidationError([{"loc": ("body", "field"), "msg": "required", "type": "missing"}])
    response = validation_exception_handler(build_request(), exc)

    assert response.status_code == 422
    assert b'"code":"VALIDATION_ERROR"' in response.body


def test_generic_exception_handler_returns_expected_payload():
    from app.core.exceptions import generic_exception_handler

    response = generic_exception_handler(build_request(), RuntimeError("boom"))

    assert response.status_code == 500
    assert b'"code":"INTERNAL_SERVER_ERROR"' in response.body
