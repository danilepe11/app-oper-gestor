import logging
import os
import shutil
import uuid

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status
from sqlalchemy.orm import Session

from app.core.security import get_current_admin
from app.database.models.admin_user import AdminUser
from app.database.session import get_db
from app.services.excel_importer import import_excel_service

logger = logging.getLogger(__name__)
router = APIRouter()

UPLOAD_DIR = "uploads/excel_files"
os.makedirs(UPLOAD_DIR, exist_ok=True)


@router.post("/", status_code=status.HTTP_200_OK)
def import_excel(
    file: UploadFile = File(...),
    current_admin: AdminUser = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    if not file.filename or not file.filename.lower().endswith((".xlsx", ".xls")):
        raise HTTPException(status_code=400, detail="Formato de archivo no permitido")

    unique_filename = f"{uuid.uuid4()}_{file.filename}"
    file_path = os.path.join(UPLOAD_DIR, unique_filename)

    try:
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        import_excel_service(file_path, db)

    except HTTPException:
        db.rollback()
        raise
    except Exception:
        db.rollback()
        logger.exception("Error al importar el archivo Excel")
        raise HTTPException(status_code=500, detail="Error interno al importar Excel")
    finally:
        if os.path.exists(file_path):
            os.remove(file_path)

    return {
        "success": True,
        "message": "Excel importado correctamente",
        "imported_by": current_admin.username,
    }