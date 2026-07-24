from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
import logging
import database
import models
import schemas
import auth

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/users", tags=["用户管理"])

def get_admin_user(current_user: models.User = Depends(auth.get_current_active_user)):
    if not current_user.is_admin:
        raise HTTPException(status_code=403, detail="只有管理员才能执行此操作")
    return current_user

@router.get("", response_model=List[schemas.UserResponse])
def get_users(db: Session = Depends(database.get_db), admin_user: models.User = Depends(get_admin_user)):
    users = db.query(models.User).all()
    return users

@router.post("", response_model=schemas.UserResponse)
def create_user(user: schemas.UserCreate, db: Session = Depends(database.get_db), admin_user: models.User = Depends(get_admin_user)):
    db_user = db.query(models.User).filter(models.User.username == user.username).first()
    if db_user:
        logger.warning(f"添加用户失败: 用户名 {user.username} 已存在")
        raise HTTPException(status_code=400, detail="用户名已存在")
    
    hashed_password = auth.get_password_hash(user.password)
    db_user = models.User(
        username=user.username,
        email=user.email,
        hashed_password=hashed_password,
        is_active=True,
        is_admin=False
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    
    logger.info(f"添加用户成功: {db_user.username}")
    return db_user

@router.get("/{user_id}", response_model=schemas.UserResponse)
def get_user(user_id: int, db: Session = Depends(database.get_db), admin_user: models.User = Depends(get_admin_user)):
    user = db.query(models.User).filter(models.User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="用户不存在")
    return user

@router.post("/{user_id}/update", response_model=schemas.UserResponse)
def update_user(user_id: int, user: schemas.UserUpdate, db: Session = Depends(database.get_db), admin_user: models.User = Depends(get_admin_user)):
    db_user = db.query(models.User).filter(models.User.id == user_id).first()
    if not db_user:
        logger.warning(f"更新用户失败: 用户ID {user_id} 不存在")
        raise HTTPException(status_code=404, detail="用户不存在")
    
    old_username = db_user.username
    
    if user.username:
        existing = db.query(models.User).filter(models.User.username == user.username, models.User.id != user_id).first()
        if existing:
            logger.warning(f"更新用户失败: 用户名 {user.username} 已被使用")
            raise HTTPException(status_code=400, detail="用户名已被使用")
        db_user.username = user.username
    
    if user.email is not None:
        db_user.email = user.email
    
    if user.password:
        db_user.hashed_password = auth.get_password_hash(user.password)
    
    if user.is_active is not None:
        db_user.is_active = user.is_active
    
    if user.is_admin is not None:
        db_user.is_admin = user.is_admin
    
    db.commit()
    db.refresh(db_user)
    
    logger.info(f"更新用户成功: {old_username} -> {db_user.username}")
    return db_user

@router.post("/{user_id}/delete")
def delete_user(user_id: int, db: Session = Depends(database.get_db), admin_user: models.User = Depends(get_admin_user)):
    user = db.query(models.User).filter(models.User.id == user_id).first()
    if not user:
        logger.warning(f"删除用户失败: 用户ID {user_id} 不存在")
        raise HTTPException(status_code=404, detail="用户不存在")
    
    if user.username == "admin":
        logger.warning(f"删除用户失败: 不能删除管理员账户")
        raise HTTPException(status_code=400, detail="不能删除管理员账户")
    
    db.delete(user)
    db.commit()
    
    logger.info(f"删除用户成功: {user.username}")
    return {"message": "用户删除成功"}
