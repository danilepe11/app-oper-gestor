from datetime import date

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.security import get_current_admin
from app.database.models.admin_user import AdminUser
from app.database.models.meal_log import MealLog
from app.database.session import get_db

router = APIRouter()


@router.get("/count")
def count_logs(
    target_date: date = Query(..., alias="date"),
    db: Session = Depends(get_db),
    _: AdminUser = Depends(get_current_admin),
):
    total = db.query(MealLog).filter(MealLog.date == target_date).count()

    return {
        "success": True,
        "total": total,
    }