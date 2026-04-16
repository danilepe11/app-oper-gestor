from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.api.v1.router import api_router
from app.core.config import settings
from app.core.exceptions import (
    http_exception_handler,
    validation_exception_handler,
    generic_exception_handler
)

from app.database.base import Base
from app.database.session import engine

from app.database.models import admin_user
from app.database.models import person
from app.database.models import meal_authorization
from app.database.models import meal_log

app = FastAPI(title=settings.APP_NAME, version="1.0.0")

# CORS dinámico desde config
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_origin_regex=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Manejo de excepciones
app.add_exception_handler(StarletteHTTPException, http_exception_handler)
app.add_exception_handler(RequestValidationError, validation_exception_handler)
app.add_exception_handler(Exception, generic_exception_handler)

# Creación de tablas
Base.metadata.create_all(bind=engine)

# Router principal
app.include_router(api_router, prefix="/api/v1")

@app.get("/")
def root():
    return {
        "success": True,
        "message": "API control almuerzos funcionando correctamente"
    }
