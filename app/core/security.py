from datetime import datetime, timedelta, UTC
from typing import Optional

from jose import JWTError, jwt
from passlib.context import CryptContext

from fastapi import Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer, HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session

from app.core.config import settings
from app.database.session import get_db
from app.database.models.admin_user import AdminUser


tablet_bearer = HTTPBearer()

def get_current_tablet_token(
    credentials: HTTPAuthorizationCredentials = Depends(tablet_bearer)
):
    token = credentials.credentials
    
    try:
        payload = jwt.decode(
            token,
            settings.TABLET_SECRET_KEY,
            algorithms=[settings.TABLET_ALGORITHM]
        )
        
        document = payload.get("sub")
        
        if document is None:
            raise HTTPException(
                status_code=401, 
                detail="Token inválido: sin documento"
            )
            
        return document
    
    except JWTError:
        raise HTTPException(
            status_code=401, 
            detail="Token inválido o expirado"
        )

# Configuración de hashing
pwd_context = CryptContext(schemes=["argon2"], deprecated="auto")

# OAuth2
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login")


# =========================
# PASSWORD FUNCTIONS
# =========================

def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)


def get_password_hash(password: str) -> str:
    return pwd_context.hash(password)


# =========================
# JWT FUNCTIONS
# =========================

# Se corrije token, puesto que se estaba ignorando la configuración de expiración que contiene settings
def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    to_encode = data.copy()
    
    expire = datetime.now(UTC) + (
        expires_delta or timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    )

    to_encode.update({"exp": expire})

    return jwt.encode(
        to_encode, 
        settings.SECRET_KEY,
        algorithm=settings.ALGORITHM
    )



def get_current_admin(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db)
):
    credentials_exception = HTTPException(
        status_code=401,
        detail="No se pudieron validar las credenciales",
        headers={"WWW-Authenticate": "Bearer"},
    )

    try:
        payload = jwt.decode(
            token,
            settings.SECRET_KEY,
            algorithms=[settings.ALGORITHM]
        )

        username: str = payload.get("sub")

        if username is None:
            raise credentials_exception

    except JWTError:
        raise credentials_exception

    user = db.query(AdminUser).filter(
        AdminUser.username == username
    ).first()

    if user is None or not user.is_active:
        raise credentials_exception

    return user
