from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime, timedelta
import json
import logging
import threading
import database
import models
import schemas
import auth
import network_utils

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/backups", tags=["配置备份"], dependencies=[Depends(auth.get_current_active_user)])

@router.post("")
def create_backup(backup_request: schemas.BackupRequest, db: Session = Depends(database.get_db)):
    db_device = db.query(models.Device).filter(models.Device.id == backup_request.device_id).first()
    if not db_device:
        logger.warning(f"备份失败: 设备ID {backup_request.device_id} 不存在")
        raise HTTPException(status_code=404, detail="设备不存在")
    
    backup_name = f"{db_device.name}_{datetime.now().strftime('%Y%m%d%H%M%S')}"
    operation_type = "备份"
    operation_description = "立即备份"
    
    if backup_request.backup_time == "scheduled":
        operation_description = f"定时任务: {backup_request.scheduled_time}"
    
    manufacturer = db.query(models.Manufacturer).filter(models.Manufacturer.id == db_device.manufacturer_id).first()
    if not manufacturer:
        logger.warning(f"备份失败: 设备ID {backup_request.device_id} - 未找到厂商")
        raise HTTPException(status_code=400, detail="设备关联的厂商不存在")
    
    logger.info(f"========== 开始备份 ==========")
    logger.info(f"设备: {db_device.name}({db_device.ip}) - 厂商: {manufacturer.name}")
    
    history = models.OperationHistory(
        device_id=backup_request.device_id,
        operation_type=operation_type,
        operation_name=f"{backup_name} ({operation_description})",
        status="进行中"
    )
    db.add(history)
    db.commit()
    db.refresh(history)
    
    if backup_request.backup_time == "now":
        device_info = {
            "ip": db_device.ip,
            "username": db_device.username,
            "password": database.decrypt_password(db_device.password),
            "protocol": db_device.protocol
        }
        
        try:
            backup_content, error_message = network_utils.backup_device_config(device_info, manufacturer)
            
            if not backup_content:
                logger.warning(f"备份失败: {db_device.name}({db_device.ip}) - {error_message or '备份失败'}")
                history.status = "失败"
                history.error_message = error_message or "备份配置失败"
                db.commit()
                raise HTTPException(status_code=500, detail=error_message or "备份配置失败")
            
            backup = models.ConfigBackup(
                device_id=backup_request.device_id,
                backup_name=backup_name,
                backup_content=backup_content
            )
            db.add(backup)
            history.status = "成功"
            db.commit()
            
            logger.info(f"========== 备份完成 ==========")
            logger.info(f"设备: {db_device.name}({db_device.ip}) - 备份ID: {backup.id}")
            return {"message": "备份成功", "backup_id": backup.id, "history_id": history.id}
        except Exception as e:
            logger.error(f"备份异常: {db_device.name}({db_device.ip}) - {str(e)}")
            history.status = "失败"
            history.error_message = str(e)
            db.commit()
            raise HTTPException(status_code=500, detail=str(e))
    else:
        history.status = "待执行"
        history.error_message = "定时任务已创建"
        db.commit()
        logger.info(f"定时备份任务已创建: {db_device.name}({db_device.ip})")
        return {"message": "定时备份任务已创建", "history_id": history.id}

@router.get("")
def get_backups(device_id: int = None, db: Session = Depends(database.get_db)):
    if device_id:
        backups = db.query(models.ConfigBackup).filter(models.ConfigBackup.device_id == device_id).all()
    else:
        backups = db.query(models.ConfigBackup).all()
    
    response = []
    for backup in backups:
        local_backup_time = backup.backup_time + timedelta(hours=8)
        local_created_at = backup.created_at + timedelta(hours=8)
        
        backup_dict = {
            "id": backup.id,
            "device_id": backup.device_id,
            "backup_name": backup.backup_name,
            "backup_content": backup.backup_content,
            "backup_time": local_backup_time,
            "created_at": local_created_at
        }
        response.append(schemas.ConfigBackupResponse(**backup_dict))
    
    return response

@router.get("/{backup_id}")
def get_backup(backup_id: int, db: Session = Depends(database.get_db)):
    backup = db.query(models.ConfigBackup).filter(models.ConfigBackup.id == backup_id).first()
    if not backup:
        raise HTTPException(status_code=404, detail="备份不存在")
    
    local_backup_time = backup.backup_time + timedelta(hours=8)
    local_created_at = backup.created_at + timedelta(hours=8)
    
    backup_dict = {
        "id": backup.id,
        "device_id": backup.device_id,
        "backup_name": backup.backup_name,
        "backup_content": backup.backup_content,
        "backup_time": local_backup_time,
        "created_at": local_created_at
    }
    
    return schemas.ConfigBackupResponse(**backup_dict)

@router.post("/{backup_id}/delete")
def delete_backup(backup_id: int, db: Session = Depends(database.get_db)):
    backup = db.query(models.ConfigBackup).filter(models.ConfigBackup.id == backup_id).first()
    if not backup:
        logger.warning(f"删除备份失败: 备份ID {backup_id} 不存在")
        raise HTTPException(status_code=404, detail="备份不存在")
    
    db_device = db.query(models.Device).filter(models.Device.id == backup.device_id).first()
    device_name = db_device.name if db_device else "未知设备"
    
    db.delete(backup)
    db.commit()
    
    logger.info(f"删除备份成功: {device_name} - 备份名称: {backup.backup_name}")
    return {"message": "备份删除成功"}

@router.post("/batch")
def batch_backup(batch_backup_request: schemas.BatchBackupRequest, db: Session = Depends(database.get_db)):
    if not batch_backup_request.device_ids or len(batch_backup_request.device_ids) == 0:
        raise HTTPException(status_code=400, detail="设备ID列表不能为空")
    
    logger.info(f"========== 开始批量备份 ==========")
    logger.info(f"设备数量: {len(batch_backup_request.device_ids)}")
    
    operation_description = "立即备份"
    status_value = "进行中"
    
    if batch_backup_request.backup_time == "scheduled":
        operation_description = f"定时任务: {batch_backup_request.scheduled_time}"
        status_value = "待执行"
    
    history = models.OperationHistory(
        device_id=0,
        operation_type="批量备份",
        operation_name=f"批量备份设备 ({len(batch_backup_request.device_ids)}台) ({operation_description})",
        status=status_value,
        commands=json.dumps({"device_ids": batch_backup_request.device_ids}, ensure_ascii=False)
    )
    db.add(history)
    db.commit()
    db.refresh(history)
    
    history_id = history.id
    
    if batch_backup_request.backup_time == "scheduled":
        history.error_message = "定时任务已创建"
        db.commit()
        logger.info(f"批量定时备份任务已创建: {len(batch_backup_request.device_ids)}台设备")
        return {"message": "批量定时备份任务已创建", "history_id": history_id}
    
    # 如果是立即备份，用后台线程异步执行
    def async_batch_backup(history_id: int, device_ids: List[int]):
        db = database.SessionLocal()
        try:
            history = db.query(models.OperationHistory).filter(models.OperationHistory.id == history_id).first()
            if not history:
                return
            
            success_count = 0
            failed_devices = []
            backup_results = []
            
            for device_id in device_ids:
                db_device = db.query(models.Device).filter(models.Device.id == device_id).first()
                if not db_device:
                    logger.warning(f"备份失败: 设备ID={device_id} - 设备不存在")
                    failed_devices.append({"device_id": device_id, "device_name": "未知设备", "error": "设备不存在"})
                    backup_results.append({"device_id": device_id, "device_name": "未知设备", "status": "失败", "error": "设备不存在"})
                    continue
                
                backup_name = f"{db_device.name}_{datetime.now().strftime('%Y%m%d%H%M%S')}"
                manufacturer = db.query(models.Manufacturer).filter(models.Manufacturer.id == db_device.manufacturer_id).first()
                
                if not manufacturer:
                    logger.warning(f"备份失败: {db_device.name}({db_device.ip}) - 未找到厂商")
                    failed_devices.append({"device_id": device_id, "device_name": db_device.name, "error": "未找到厂商"})
                    backup_results.append({"device_id": device_id, "device_name": db_device.name, "status": "失败", "error": "未找到厂商"})
                    continue
                
                try:
                    device_info = {
                        "ip": db_device.ip,
                        "username": db_device.username,
                        "password": database.decrypt_password(db_device.password),
                        "protocol": db_device.protocol
                    }
                    logger.info(f"正在备份: {db_device.name}({db_device.ip}) - 厂商: {manufacturer.name}")
                    backup_content, error_message = network_utils.backup_device_config(device_info, manufacturer)
                    
                    if not backup_content:
                        logger.warning(f"备份失败: {db_device.name}({db_device.ip}) - {error_message or '备份失败'}")
                        failed_devices.append({"device_id": device_id, "device_name": db_device.name, "error": error_message or "备份失败"})
                        backup_results.append({"device_id": device_id, "device_name": db_device.name, "status": "失败", "error": error_message or "备份失败"})
                        continue
                    
                    backup = models.ConfigBackup(
                        device_id=device_id,
                        backup_name=backup_name,
                        backup_content=backup_content
                    )
                    db.add(backup)
                    success_count += 1
                    logger.info(f"备份成功: {db_device.name}({db_device.ip}) - 备份ID: {backup.id}")
                    backup_results.append({"device_id": device_id, "device_name": db_device.name, "status": "成功", "backup_id": backup.id})
                except Exception as e:
                    logger.error(f"备份异常: {db_device.name}({db_device.ip}) - {str(e)}")
                    failed_devices.append({"device_id": device_id, "device_name": db_device.name, "error": str(e)})
                    backup_results.append({"device_id": device_id, "device_name": db_device.name, "status": "失败", "error": str(e)})
            
            history.operation_name = f"批量备份设备 ({success_count}成功/{len(failed_devices)}失败)"
            history.status = "成功" if success_count > 0 else "失败"
            history.commands = json.dumps({"device_ids": device_ids, "results": backup_results}, ensure_ascii=False)
            
            if failed_devices:
                history.error_message = f"{len(failed_devices)}台设备备份失败"
            
            db.commit()
            
            logger.info(f"========== 批量备份完成 ==========")
            logger.info(f"成功: {success_count} 台，失败: {len(failed_devices)} 台")
        except Exception as e:
            logger.error(f"批量备份线程异常: {str(e)}")
            try:
                history = db.query(models.OperationHistory).filter(models.OperationHistory.id == history_id).first()
                if history:
                    history.status = "失败"
                    history.error_message = str(e)
                    db.commit()
            except:
                pass
        finally:
            db.close()
    
    # 启动后台线程执行备份
    thread = threading.Thread(target=async_batch_backup, args=(history_id, batch_backup_request.device_ids), daemon=True)
    thread.start()
    
    # 立即返回，不等待备份完成
    return {"message": "批量备份任务已创建，请在'操作历史'中查看进度", "history_id": history_id}
