from pydantic import BaseModel, EmailStr


class AdminLogin(BaseModel):
    username: str
    password: str


class AdminResponse(BaseModel):
    id: int
    username: str
    is_active: bool

    class Config:
        from_attributes = True
