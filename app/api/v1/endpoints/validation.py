from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.security import get_current_admin, get_current_tablet_token
from app.database.session import get_db
from app.schemas.validation import ValidationRequest, ValidationResponse
from app.services.validation_service import validate_person

router = APIRouter()


@router.get("/protected")
def protected_route(current_admin=Depends(get_current_admin)):
    return {
        "message": "Acceso permitido",
        "user": current_admin.username,
    }


@router.post("/check", response_model=ValidationResponse)
def check_validation_tablet(
    data: ValidationRequest,
    db: Session = Depends(get_db),
    _: str = Depends(get_current_tablet_token),
):
    result = validate_person(
        document=data.document,
        current_date=data.date,
        db=db,
    )
    return ValidationResponse(**result)


@router.post("/admin-check", response_model=ValidationResponse)
def check_validation_admin(
    data: ValidationRequest,
    db: Session = Depends(get_db),
    current_admin=Depends(get_current_admin),
):
    result = validate_person(
        document=data.document,
        current_date=data.date,
        db=db,
    )
    return ValidationResponse(**result)