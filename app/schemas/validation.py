from pydantic import BaseModel
from datetime import date as date_type

class ValidationRequest(BaseModel):
    document: int
    date: date_type


# Queda pendiente validar estructura schema en endpoint
class ValidationResponse(BaseModel):
    success: bool
    message: str
    person_id: int | None = None
    full_name: str | None = None
    allowed: bool | None = None
    delivery_place: str | None = None
    date: date_type | None = None
    already_checked: bool | None = None
    reason: str | None = None
