from sqlalchemy.orm import Session
from datetime import date as date_type

from app.database.models.person import Person
from app.database.models.meal_authorization import MealAuthorization
from app.database.models.meal_log import MealLog


def validate_person(document: str, current_date: date_type, db: Session):

    # Buscar persona activa 
    person = db.query(Person).filter(
        Person.id == document,
        Person.is_active == True
    ).first()

    if not person:
        return {
            "success": False,
            "message": "Persona no registrada"
        }

    # Verificar autorización 
    auth = db.query(MealAuthorization).filter(
        MealAuthorization.person_id == person.id,
        MealAuthorization.date == current_date,
        MealAuthorization.allowed == True,
        MealAuthorization.valid == True
    ).first()

    if not auth:
        return {
            "success": False,
            "message": "No autorizado para almorzar hoy"
        }

    # Verificar si ya consumió almuerzo
    already_used = db.query(MealLog).filter(
        MealLog.person_id == person.id,
        MealLog.date == current_date
    ).first()

    if already_used:
        return {
            "success": False,
            "message": "Ya consumió almuerzo hoy"
        }

    # Registrar consumo
    new_log = MealLog(
        person_id=person.id,
        date=current_date,
    )

    try:
        db.add(new_log)
        db.commit()
    except Exception:
        db.rollback()
        return {
            "success": False,
            "message": "Error interno al registrar consumo"
        }

    return {
        "success": True,
        "message": "Permitido para almorzar hoy"
    }
