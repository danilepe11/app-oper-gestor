from pydantic import BaseModel, ConfigDict
from typing import Optional
from typing import List


class PersonBase(BaseModel):
    full_name: str
    role: Optional[str] = None
    
    management_unit: Optional[str] = None
    strategic_unit: Optional[str] = None
    organizational_unit: Optional[str] = None
    
    schedule: Optional[str] = None
    start_time: Optional[str] = None
    macro_start_schedule: Optional[str] = None
    end_time: Optional[str] = None
    macro_end_schedule: Optional[str] = None
    
    cluster: Optional[str] = None
    is_active: Optional[bool] = None


class PersonCreate(PersonBase):
    id: int  # documento

# Corrección en los campos de actualización de personas
class PersonUpdate(BaseModel):
    full_name: Optional[str] = None
    role: Optional[str] = None
    management_unit: Optional[str] = None
    strategic_unit: Optional[str] = None
    organizational_unit: Optional[str] = None
    schedule: Optional[str] = None
    start_time: Optional[str] = None
    macro_start_schedule: Optional[str] = None
    end_time: Optional[str] = None
    macro_end_schedule: Optional[str] = None
    cluster: Optional[str] = None
    is_active: Optional[bool] = None


class PersonResponse(PersonBase):
    id: int

    model_config = ConfigDict(from_attributes=True)
    

class PersonListResponse(BaseModel):
    total: int
    page: int
    size: int
    items: List[PersonResponse]

    model_config = ConfigDict(from_attributes=True)
    
class PersonStatusUpdate(BaseModel):
    is_active: bool