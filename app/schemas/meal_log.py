from pydantic import BaseModel, ConfigDict
from datetime import date as date_type, datetime
from typing import List


class MealLogResponse(BaseModel):
    id: int
    person_id: int
    date: date_type
    check_time: datetime

    model_config = ConfigDict(from_attributes=True)


class MealLogListResponse(BaseModel):
    total: int
    page: int
    size: int
    items: List[MealLogResponse]