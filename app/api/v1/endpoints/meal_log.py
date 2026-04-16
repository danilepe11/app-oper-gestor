from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.core.security import get_current_admin
from app.database.models.meal_log import MealLog
from app.database.models.admin_user import AdminUser
from app.schemas.meal_log import MealLogListResponse, MealLogResponse
from datetime import date as date_type

router = APIRouter()


# Obtener todos los registros (solo admin), filtro con tipos inconsistentes corregidos
@router.get("/", response_model=MealLogListResponse)
def get_all_logs(
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=1000),
    date: date_type | None = None,
    person_id: int | None = None,
    db: Session = Depends(get_db),
    _: AdminUser = Depends(get_current_admin),
):
    query = db.query(MealLog)

    if date:
        query = query.filter(MealLog.date == date)

    if person_id:
        query = query.filter(MealLog.person_id == person_id)

    total = query.count()

    logs = (
        query
        .order_by(MealLog.date.desc())
        .offset((page - 1) * size)
        .limit(size)
        .all()
    )

    return {
        "total": total,
        "page": page,
        "size": size,
        "items": logs
    }