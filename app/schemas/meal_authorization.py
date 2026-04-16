from pydantic import BaseModel, ConfigDict
from datetime import date as date_type
from typing import Optional
from typing import List


class MealAuthorizationBase(BaseModel):
    person_id: int
    date: date_type
    allowed: bool = True
    delivery_place: str


class MealAuthorizationCreate(MealAuthorizationBase):
    pass


class MealAuthorizationUpdate(BaseModel):
    allowed: bool | None = None
    delivery_place: str | None = None


class MealAuthorizationResponse(MealAuthorizationBase):
    id: int
    weekday: int
    valid: bool

    model_config = ConfigDict(from_attributes=True)
    

class MealAuthorizationPaginated(BaseModel):
    total: int
    page: int
    size: int
    items: List[MealAuthorizationResponse]
