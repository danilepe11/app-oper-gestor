from fastapi import APIRouter
from app.api.v1.endpoints import (
    validation,
    import_excel,
    auth,
    person,
    meal_authorization,
    meal_log,
    logs,
)

api_router = APIRouter()

api_router.include_router(import_excel.router, prefix="/import-excel", tags=["Import Excel"])
api_router.include_router(validation.router, prefix="/validation", tags=["Validation"])
api_router.include_router(auth.router, prefix="/auth", tags=["Authentication"])
api_router.include_router(person.router, prefix="/persons", tags=["Persons"])
api_router.include_router(meal_authorization.router, prefix="/meal-authorizations", tags=["Meal Authorizations"])
api_router.include_router(meal_log.router, prefix="/meal-logs", tags=["Meal Logs"])
api_router.include_router(logs.router, prefix="/logs", tags=["Logs"])