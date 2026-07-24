from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlalchemy.orm import Session
import database
import models
import schemas
import auth
import os

router = APIRouter(
    prefix="/settings",
    tags=["settings"],
    responses={404: {"description": "Not found"}},
)

@router.get("/", response_model=schemas.SystemSettingsResponse)
def get_settings(db: Session = Depends(database.get_db)):
    settings = db.query(models.SystemSettings).first()
    if not settings:
        settings = models.SystemSettings()
        db.add(settings)
        db.commit()
        db.refresh(settings)
    return settings

@router.post("/", response_model=schemas.SystemSettingsResponse)
def update_settings(
    settings_update: schemas.SystemSettingsUpdate,
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(auth.get_current_active_user)
):
    if not current_user.is_admin:
        raise HTTPException(status_code=403, detail="无权限修改系统设置")
    
    settings = db.query(models.SystemSettings).first()
    if not settings:
        settings = models.SystemSettings()
        db.add(settings)
    
    if settings_update.system_name is not None:
        settings.system_name = settings_update.system_name
    if settings_update.system_icon is not None:
        settings.system_icon = settings_update.system_icon
    if settings_update.session_timeout_minutes is not None:
        settings.session_timeout_minutes = settings_update.session_timeout_minutes
    if settings_update.timezone is not None:
        settings.timezone = settings_update.timezone
    if settings_update.date_format is not None:
        settings.date_format = settings_update.date_format
    if settings_update.time_format is not None:
        settings.time_format = settings_update.time_format
    
    db.commit()
    db.refresh(settings)
    return settings

@router.post("/upload-icon")
def upload_icon(
    file: UploadFile = File(...),
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(auth.get_current_active_user)
):
    if not current_user.is_admin:
        raise HTTPException(status_code=403, detail="无权限上传图标")
    
    allowed_extensions = {"png", "jpg", "jpeg", "svg", "ico", "webp"}
    file_extension = file.filename.split(".")[-1].lower() if "." in file.filename else ""
    
    if file_extension not in allowed_extensions:
        raise HTTPException(status_code=400, detail="不支持的文件格式，仅支持 png, jpg, jpeg, svg, ico, webp")
    
    if len(file.file.read()) > 2 * 1024 * 1024:
        raise HTTPException(status_code=400, detail="文件大小超过限制（最大2MB）")
    
    file.file.seek(0)
    
    import base64
    file_content = file.file.read()
    icon_base64 = base64.b64encode(file_content).decode("utf-8")
    icon_data_url = f"data:image/{file_extension};base64,{icon_base64}"
    
    settings = db.query(models.SystemSettings).first()
    if not settings:
        settings = models.SystemSettings()
        db.add(settings)
    
    settings.system_icon = icon_data_url
    db.commit()
    db.refresh(settings)
    
    return {"system_icon": settings.system_icon}