from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.schemas.auth import LoginRequest, TokenResponse
from app.services.auth_service import authenticate_admin

router = APIRouter()


@router.post("/login", response_model=TokenResponse)
def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db),
):
    token = authenticate_admin(
        db=db,
        username=form_data.username,
        password=form_data.password,
    )

    if not token:
        raise HTTPException(status_code=401, detail="Credenciales inválidas")

    return TokenResponse(access_token=token)


@router.post("/login-json", response_model=TokenResponse)
def login_json(
    data: LoginRequest,
    db: Session = Depends(get_db),
):
    token = authenticate_admin(
        db=db,
        username=data.username,
        password=data.password,
    )

    if not token:
        raise HTTPException(status_code=401, detail="Credenciales inválidas")

    return TokenResponse(access_token=token)