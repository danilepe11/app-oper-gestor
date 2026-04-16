from datetime import date as date_type

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.security import get_current_admin
from app.database.models.admin_user import AdminUser
from app.database.models.meal_authorization import MealAuthorization
from app.database.models.person import Person
from app.database.session import get_db
from app.schemas.meal_authorization import (
    MealAuthorizationCreate,
    MealAuthorizationPaginated,
    MealAuthorizationResponse,
    MealAuthorizationUpdate,
)

router = APIRouter()


@router.post("/", response_model=MealAuthorizationResponse, status_code=status.HTTP_201_CREATED)
def create_authorization(
    data: MealAuthorizationCreate,
    db: Session = Depends(get_db),
    _: AdminUser = Depends(get_current_admin),
):
    person = db.query(Person).filter(
        Person.id == data.person_id,
        Person.is_active.is_(True),
    ).first()

    if not person:
        raise HTTPException(status_code=400, detail="Persona no válida o inactiva")

    existing_authorization = db.query(MealAuthorization).filter(
        MealAuthorization.person_id == data.person_id,
        MealAuthorization.date == data.date,
    ).first()

    if existing_authorization:
        raise HTTPException(
            status_code=400,
            detail="Ya existe una autorización para esa persona en esa fecha",
        )

    authorization = MealAuthorization(
        person_id=data.person_id,
        date=data.date,
        weekday=data.date.weekday(),
        allowed=data.allowed,
        delivery_place=data.delivery_place,
        valid=True,
    )

    db.add(authorization)

    try:
        db.commit()
        db.refresh(authorization)
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=400, detail="Autorización duplicada")
    except Exception:
        db.rollback()
        raise HTTPException(status_code=500, detail="Error interno al crear la autorización")

    return authorization


@router.get("/", response_model=MealAuthorizationPaginated)
def list_authorizations(
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=1000),
    date: date_type | None = None,
    person_id: int | None = None,
    allowed: bool | None = None,
    db: Session = Depends(get_db),
    _: AdminUser = Depends(get_current_admin),
):
    query = db.query(MealAuthorization)

    if date is not None:
        query = query.filter(MealAuthorization.date == date)

    if person_id is not None:
        query = query.filter(MealAuthorization.person_id == person_id)

    if allowed is not None:
        query = query.filter(MealAuthorization.allowed == allowed)

    total = query.count()
    items = (
        query.order_by(MealAuthorization.date.desc())
        .offset((page - 1) * size)
        .limit(size)
        .all()
    )

    return {
        "total": total,
        "page": page,
        "size": size,
        "items": items,
    }


@router.get("/{auth_id}", response_model=MealAuthorizationResponse)
def get_authorization(
    auth_id: int,
    db: Session = Depends(get_db),
    _: AdminUser = Depends(get_current_admin),
):
    authorization = db.query(MealAuthorization).filter(MealAuthorization.id == auth_id).first()

    if not authorization:
        raise HTTPException(status_code=404, detail="Autorización no encontrada")

    return authorization


@router.patch("/{auth_id}", response_model=MealAuthorizationResponse)
def update_authorization(
    auth_id: int,
    data: MealAuthorizationUpdate,
    db: Session = Depends(get_db),
    _: AdminUser = Depends(get_current_admin),
):
    authorization = db.query(MealAuthorization).filter(MealAuthorization.id == auth_id).first()

    if not authorization:
        raise HTTPException(status_code=404, detail="Autorización no encontrada")

    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(authorization, field, value)

    try:
        db.commit()
        db.refresh(authorization)
    except Exception:
        db.rollback()
        raise HTTPException(status_code=500, detail="Error interno al actualizar la autorización")

    return authorization


@router.patch("/{auth_id}/toggle", response_model=MealAuthorizationResponse)
def toggle_authorization(
    auth_id: int,
    db: Session = Depends(get_db),
    _: AdminUser = Depends(get_current_admin),
):
    authorization = db.query(MealAuthorization).filter(MealAuthorization.id == auth_id).first()

    if not authorization:
        raise HTTPException(status_code=404, detail="Autorización no encontrada")

    authorization.valid = not authorization.valid

    try:
        db.commit()
        db.refresh(authorization)
    except Exception:
        db.rollback()
        raise HTTPException(status_code=500, detail="Error interno al cambiar el estado")

    return authorization