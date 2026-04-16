import logging

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.core.security import get_current_admin
from app.database.models.admin_user import AdminUser
from app.database.models.person import Person
from app.database.session import get_db
from app.schemas.person import (
    PersonCreate,
    PersonListResponse,
    PersonResponse,
    PersonStatusUpdate,
    PersonUpdate,
)

logger = logging.getLogger(__name__)
router = APIRouter()


@router.post("/", response_model=PersonResponse, status_code=status.HTTP_201_CREATED)
def create_person(
    data: PersonCreate,
    db: Session = Depends(get_db),
    _: AdminUser = Depends(get_current_admin),
):
    existing_person = db.query(Person).filter(Person.id == data.id).first()
    if existing_person:
        raise HTTPException(status_code=400, detail="La persona ya existe")

    person = Person(**data.model_dump())
    db.add(person)

    try:
        db.commit()
        db.refresh(person)
    except Exception:
        db.rollback()
        logger.exception("Error al crear la persona")
        raise HTTPException(status_code=500, detail="Error interno al crear la persona")

    return person


@router.get("/", response_model=PersonListResponse)
def list_persons(
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=1000),
    db: Session = Depends(get_db),
    _: AdminUser = Depends(get_current_admin),
):
    query = db.query(Person).filter(Person.is_active.is_(True))

    total = query.count()
    persons = (
        query.order_by(Person.id)
        .offset((page - 1) * size)
        .limit(size)
        .all()
    )

    return {
        "total": total,
        "page": page,
        "size": size,
        "items": persons,
    }


@router.get("/{document}", response_model=PersonResponse)
def get_person(
    document: int,
    db: Session = Depends(get_db),
    _: AdminUser = Depends(get_current_admin),
):
    person = db.query(Person).filter(Person.id == document).first()
    if not person:
        raise HTTPException(status_code=404, detail="Persona no encontrada")

    return person


@router.patch("/{document}", response_model=PersonResponse)
def update_person(
    document: int,
    data: PersonUpdate,
    db: Session = Depends(get_db),
    _: AdminUser = Depends(get_current_admin),
):
    person = db.query(Person).filter(Person.id == document).first()
    if not person:
        raise HTTPException(status_code=404, detail="Persona no encontrada")

    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(person, field, value)

    try:
        db.commit()
        db.refresh(person)
    except Exception:
        db.rollback()
        logger.exception("Error al actualizar la persona")
        raise HTTPException(status_code=500, detail="Error interno al actualizar la persona")

    return person


@router.patch("/{person_id}/status")
def change_person_status(
    person_id: int,
    data: PersonStatusUpdate,
    db: Session = Depends(get_db),
    _: AdminUser = Depends(get_current_admin),
):
    person = db.query(Person).filter(Person.id == person_id).first()
    if not person:
        raise HTTPException(status_code=404, detail="Persona no encontrada")

    person.is_active = data.is_active

    try:
        db.commit()
        db.refresh(person)
    except Exception:
        db.rollback()
        logger.exception("Error al actualizar el estado de la persona")
        raise HTTPException(status_code=500, detail="Error interno al actualizar el estado")

    return {
        "message": "Estado actualizado correctamente",
        "person_id": person.id,
        "is_active": person.is_active,
    }