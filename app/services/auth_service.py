from sqlalchemy.orm import Session 
from app.database.models.admin_user import AdminUser
from app.core.security import verify_password, create_access_token


def authenticate_admin(db: Session, username: str, password:str):
    admin = (
        db.query(AdminUser)
        .filter(AdminUser.username == username, AdminUser.is_active == True)
        .first()
    )
    
    if not admin:
        return None
    
    if not verify_password(password, admin.password_hash):
        return None
    
    token_data = {
        "sub": admin.username, 
        "role": admin.role,
        "admin_id": admin.id
    }
    
    token = create_access_token(data=token_data)
    return token