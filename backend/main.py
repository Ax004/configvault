from fastapi import FastAPI, Depends, HTTPException, UploadFile, File, Request, Body, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from datetime import datetime, timezone, timedelta
import database
import models
import schemas
import network_utils
import auth
import json
import logging
from routers import users, devices, manufacturers, backups, deploys, history, settings
from middleware import ErrorHandlingMiddleware
from typing import List
import threading
import time


# 创建FastAPI应用
app = FastAPI(
    title="网络设备配置备份系统",
    description="用于管理网络设备配置的备份和下发"
)

# 配置CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 在生产环境中应该设置具体的前端域名
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 添加错误处理中间件
app.add_middleware(ErrorHandlingMiddleware)

# 定时任务调度器
class Scheduler:
    def __init__(self):
        self.running = False
        self.thread = None
        self.logger = logging.getLogger(__name__)
    
    def start(self):
        if not self.running:
            self.running = True
            self.thread = threading.Thread(target=self._run, daemon=True)
            self.thread.start()
    
    def stop(self):
        self.running = False
        if self.thread:
            self.thread.join()
    
    def _run(self):
        while self.running:
            try:
                self._check_scheduled_tasks()
            except Exception as e:
                self.logger.error(f"调度器错误: {e}")
            time.sleep(60)  # 每分钟检查一次
    
    def _check_scheduled_tasks(self):
        """检查并执行定时备份任务"""
        db = database.SessionLocal()
        try:
            # 查询所有待执行的备份任务（包括单个和批量）
            tasks = db.query(models.OperationHistory).filter(
                models.OperationHistory.status == "待执行",
                models.OperationHistory.operation_name.like("%定时任务: %")
            ).all()
            
            for task in tasks:
                # 解析操作名称，提取定时时间
                operation_name = task.operation_name
                if "定时任务: " in operation_name:
                    # 提取定时时间
                    time_str = operation_name.split("定时任务: ")[1]
                    # 移除末尾的括号
                    if time_str.endswith(')'):
                        time_str = time_str[:-1]
                    try:
                        # 解析时间字符串
                        scheduled_time = datetime.fromisoformat(time_str)
                        # 检查是否到达执行时间
                        if datetime.now() >= scheduled_time:
                            if task.operation_type == "批量备份":
                                self._execute_batch_backup_task(db, task)
                            else:
                                self._execute_backup_task(db, task)
                    except Exception as e:
                        print(f"解析定时时间失败: {e}")
        finally:
            db.close()
    
    def _execute_backup_task(self, db, task):
        """执行备份任务"""
        try:
            # 获取设备信息
            device = db.query(models.Device).filter(models.Device.id == task.device_id).first()
            if not device:
                task.status = "失败"
                task.error_message = "设备不存在"
                db.commit()
                return
            
            # 从操作名称中提取备份名称部分
            operation_name = task.operation_name
            backup_name = operation_name.split(' (')[0]
            
            # 查询厂商信息
            manufacturer = db.query(models.Manufacturer).filter(models.Manufacturer.id == device.manufacturer_id).first()
            if not manufacturer:
                task.status = "失败"
                task.error_message = "未找到厂商信息"
                db.commit()
                return
            
            # 备份设备配置，解密密码
            device_info = {
                "ip": device.ip,
                "username": device.username,
                "password": database.decrypt_password(device.password),
                "protocol": device.protocol,
                "brand": manufacturer.name
            }
            
            backup_content, error_message = network_utils.backup_device_config(device_info, manufacturer)
            
            if not backup_content:
                # 更新操作历史（失败）
                task.status = "失败"
                task.error_message = error_message or "备份配置失败"
                db.commit()
                return
            
            # 创建备份记录
            backup = models.ConfigBackup(
                device_id=task.device_id,
                backup_name=backup_name,
                backup_content=backup_content
            )
            db.add(backup)
            
            # 更新操作历史（成功）
            task.status = "成功"
            task.error_message = "定时备份任务执行成功"
            db.commit()
            
            self.logger.info(f"定时备份任务执行成功: {task.id}")
        except Exception as e:
            # 更新操作历史（失败）
            task.status = "失败"
            task.error_message = str(e)
            db.commit()
            self.logger.error(f"定时备份任务执行失败: {e}")
    
    def _execute_batch_backup_task(self, db, task):
        """执行批量备份任务"""
        try:
            # 从 commands 字段获取设备ID列表
            device_ids = []
            if task.commands:
                try:
                    commands_data = json.loads(task.commands)
                    device_ids = commands_data.get('device_ids', [])
                except Exception as e:
                    print(f"解析设备ID列表失败: {e}")
            
            if not device_ids:
                task.status = "失败"
                task.error_message = "未找到设备ID列表"
                db.commit()
                return
            
            task.status = "进行中"
            db.commit()
            
            success_count = 0
            failed_devices = []
            backup_results = []
            
            for device_id in device_ids:
                device = db.query(models.Device).filter(models.Device.id == device_id).first()
                if not device:
                    failed_devices.append({"device_id": device_id, "device_name": "未知设备", "error": "设备不存在"})
                    backup_results.append({"device_id": device_id, "device_name": "未知设备", "status": "失败", "error": "设备不存在"})
                    continue
                
                manufacturer = db.query(models.Manufacturer).filter(models.Manufacturer.id == device.manufacturer_id).first()
                if not manufacturer:
                    failed_devices.append({"device_id": device_id, "device_name": device.name, "error": f"未找到厂商"})
                    backup_results.append({"device_id": device_id, "device_name": device.name, "status": "失败", "error": "未找到厂商"})
                    continue
                
                try:
                    device_info = {
                        "ip": device.ip,
                        "username": device.username,
                        "password": database.decrypt_password(device.password),
                        "protocol": device.protocol,
                        "brand": manufacturer.name
                    }
                    
                    self.logger.info(f"正在备份: {device.name}({device.ip}) - 厂商: {manufacturer.name}")
                    backup_content, error_message = network_utils.backup_device_config(device_info, manufacturer)
                    
                    if not backup_content:
                        failed_devices.append({"device_id": device_id, "device_name": device.name, "error": error_message or "备份失败"})
                        backup_results.append({"device_id": device_id, "device_name": device.name, "status": "失败", "error": error_message or "备份失败"})
                        self.logger.warning(f"备份失败: {device.name}({device.ip}) - {error_message or '备份失败'}")
                        continue
                    
                    backup_name = f"{device.name}_{datetime.now().strftime('%Y%m%d%H%M%S')}"
                    backup = models.ConfigBackup(
                        device_id=device_id,
                        backup_name=backup_name,
                        backup_content=backup_content
                    )
                    db.add(backup)
                    success_count += 1
                    backup_results.append({"device_id": device_id, "device_name": device.name, "status": "成功", "backup_id": backup.id})
                    self.logger.info(f"备份成功: {device.name}({device.ip}) - 备份ID: {backup.id}")
                except Exception as e:
                    failed_devices.append({"device_id": device_id, "device_name": device.name, "error": str(e)})
                    backup_results.append({"device_id": device_id, "device_name": device.name, "status": "失败", "error": str(e)})
                    self.logger.error(f"备份异常: {device.name}({device.ip}) - {str(e)}")
            
            task.status = "成功" if success_count > 0 else "失败"
            task.operation_name = f"批量备份设备 ({success_count}成功/{len(failed_devices)}失败)"
            task.commands = json.dumps({"device_ids": device_ids, "results": backup_results}, ensure_ascii=False)
            if failed_devices:
                task.error_message = f"{len(failed_devices)}台设备备份失败"
            db.commit()
            
            self.logger.info(f"========== 批量定时备份完成 ==========")
            self.logger.info(f"成功: {success_count} 台，失败: {len(failed_devices)} 台")
        except Exception as e:
            task.status = "失败"
            task.error_message = str(e)
            db.commit()
            self.logger.error(f"批量定时备份任务执行失败: {e}")

# 创建调度器实例
scheduler = Scheduler()

# 创建数据库表
@app.on_event("startup")
def startup_event():
    database.Base.metadata.create_all(bind=database.engine)
    
    # 创建默认管理员用户
    db = database.SessionLocal()
    try:
        existing_admin = db.query(models.User).filter(models.User.username == "admin").first()
        if not existing_admin:
            admin_user = models.User(
                username="admin",
                email="admin@example.com",
                hashed_password=auth.get_password_hash("admin@2026"),
                is_active=True,
                is_admin=True
            )
            db.add(admin_user)
            db.commit()
            print("默认管理员用户已创建: admin / admin@2026")
    finally:
        db.close()
    
    # 启动调度器
    scheduler.start()

@app.on_event("shutdown")
def shutdown_event():
    # 停止调度器
    scheduler.stop()

# 用户认证API
@app.post("/token", response_model=schemas.Token)
def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(database.get_db)):
    user = db.query(models.User).filter(models.User.username == form_data.username).first()
    if not user or not auth.verify_password(form_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="用户名或密码不正确",
            headers={"WWW-Authenticate": "Bearer"},
        )
    if not user.is_active:
        raise HTTPException(status_code=400, detail="用户已被禁用")
    
    access_token_expires = timedelta(minutes=auth.get_token_expire_minutes(db))
    access_token = auth.create_access_token(
        data={"sub": user.username}, expires_delta=access_token_expires
    )
    return {"access_token": access_token, "token_type": "bearer"}

@app.get("/users/me", response_model=schemas.UserResponse)
def read_users_me(current_user: models.User = Depends(auth.get_current_active_user)):
    return current_user

@app.put("/users/me", response_model=schemas.UserResponse)
def update_current_user(
    user_update: schemas.UserUpdate,
    current_user: models.User = Depends(auth.get_current_active_user),
    db: Session = Depends(database.get_db)
):
    if user_update.username:
        current_user.username = user_update.username
    if user_update.email is not None:
        current_user.email = user_update.email
    if user_update.password:
        current_user.hashed_password = auth.get_password_hash(user_update.password)
    
    db.commit()
    db.refresh(current_user)
    return current_user

@app.post("/users/me/verify-password")
def verify_password(
    password_data: schemas.PasswordChange,
    current_user: models.User = Depends(auth.get_current_active_user),
    db: Session = Depends(database.get_db)
):
    if not auth.verify_password(password_data.old_password, current_user.hashed_password):
        raise HTTPException(status_code=400, detail="旧密码不正确")
    return {"valid": True}

# 注册路由
app.include_router(users.router)
app.include_router(devices.router)
app.include_router(manufacturers.router)
app.include_router(backups.router)
app.include_router(deploys.router)
app.include_router(history.router)
app.include_router(settings.router)

if __name__ == "__main__":
    import uvicorn
    # 配置uvicorn日志格式，添加时间戳
    log_config = {
        "version": 1,
        "disable_existing_loggers": False,
        "formatters": {
            "default": {
                "()": "uvicorn.logging.DefaultFormatter",
                "fmt": "%(asctime)s %(levelname)s:     %(message)s",
                "datefmt": "%Y-%m-%d %H:%M:%S",
            },
            "access": {
                "()": "uvicorn.logging.AccessFormatter",
                "fmt": "%(asctime)s %(levelname)s:     %(client_addr)s - \"%(request_line)s\" %(status_code)s",
                "datefmt": "%Y-%m-%d %H:%M:%S",
            },
        },
        "handlers": {
            "default": {
                "formatter": "default",
                "class": "logging.StreamHandler",
                "stream": "ext://sys.stderr",
            },
            "access": {
                "formatter": "access",
                "class": "logging.StreamHandler",
                "stream": "ext://sys.stdout",
            },
        },
        "loggers": {
            "uvicorn": {
                "handlers": ["default"],
                "level": "INFO",
            },
            "uvicorn.error": {
                "level": "INFO",
            },
            "uvicorn.access": {
                "handlers": ["access"],
                "level": "INFO",
                "propagate": False,
            },
            "": {
                "handlers": ["default"],
                "level": "INFO",
            },
        },
    }
    uvicorn.run(app, host="0.0.0.0", port=8000, log_config=log_config)