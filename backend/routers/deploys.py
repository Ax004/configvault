from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlalchemy.orm import Session
from typing import Optional, List
from datetime import datetime
import difflib
import json
import logging
import threading
import database
import models
import schemas
import auth
import network_utils

logger = logging.getLogger(__name__)

def get_admin_user(current_user: models.User = Depends(auth.get_current_active_user)):
    if not current_user.is_admin:
        raise HTTPException(status_code=403, detail="只有管理员才能执行此操作")
    return current_user

router = APIRouter(prefix="", tags=["配置下发"], dependencies=[Depends(get_admin_user)])

@router.post("/deploy")
def deploy_config(deploy_request: schemas.ConfigDeployRequest, db: Session = Depends(database.get_db)):
    db_device = db.query(models.Device).filter(models.Device.id == deploy_request.device_id).first()
    if not db_device:
        logger.warning(f"下发配置失败: 设备ID {deploy_request.device_id} 不存在")
        raise HTTPException(status_code=404, detail="设备不存在")
    
    if not deploy_request.commands:
        raise HTTPException(status_code=400, detail="配置内容不能为空")
    
    deploy_name = f"{db_device.name}_{datetime.now().strftime('%Y%m%d%H%M%S')}"
    
    manufacturer = db.query(models.Manufacturer).filter(models.Manufacturer.id == db_device.manufacturer_id).first()
    if not manufacturer:
        logger.warning(f"下发配置失败: {db_device.name}({db_device.ip}) - 未找到厂商")
        raise HTTPException(status_code=400, detail="设备关联的厂商不存在")
    
    logger.info(f"========== 开始下发配置 ==========")
    logger.info(f"设备: {db_device.name}({db_device.ip}) - 厂商: {manufacturer.name}")
    
    history = models.OperationHistory(
        device_id=deploy_request.device_id,
        operation_type="下发",
        operation_name=deploy_name,
        status="进行中"
    )
    db.add(history)
    db.commit()
    db.refresh(history)
    
    try:
        device_info = {
            "ip": db_device.ip,
            "username": db_device.username,
            "password": database.decrypt_password(db_device.password),
            "protocol": db_device.protocol
        }
        success, error_message = network_utils.deploy_config(device_info, deploy_request.commands, manufacturer)
        
        if not success:
            logger.warning(f"下发配置失败: {db_device.name}({db_device.ip}) - {error_message or '下发失败'}")
            history.status = "失败"
            history.error_message = error_message or "配置下发失败"
            db.commit()
            raise HTTPException(status_code=500, detail=error_message or "配置下发失败")
        
        history.status = "成功"
        # 存储原始命令内容和执行结果
        history.commands = json.dumps({
            "commands": deploy_request.commands,
            "result": {"device_name": db_device.name, "status": "成功", "output": success}
        }, ensure_ascii=False)
        db.commit()
        
        logger.info(f"========== 下发配置完成 ==========")
        logger.info(f"设备: {db_device.name}({db_device.ip}) - 状态: 成功")
        return {"message": "配置下发成功", "history_id": history.id}
    except Exception as e:
        logger.error(f"下发配置异常: {db_device.name}({db_device.ip}) - {str(e)}")
        history.status = "失败"
        history.error_message = str(e)
        db.commit()
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/deploy/batch")
def batch_deploy(batch_deploy_request: schemas.BatchDeployRequest, db: Session = Depends(database.get_db)):
    if not batch_deploy_request.device_ids or len(batch_deploy_request.device_ids) == 0:
        raise HTTPException(status_code=400, detail="设备ID列表不能为空")
    
    if not batch_deploy_request.commands:
        raise HTTPException(status_code=400, detail="配置内容不能为空")
    
    logger.info(f"========== 开始批量下发配置 ==========")
    logger.info(f"设备数量: {len(batch_deploy_request.device_ids)}")
    logger.info(f"配置命令: {batch_deploy_request.commands[:100]}...")
    
    history = models.OperationHistory(
        device_id=0,
        operation_type="批量下发",
        operation_name=f"批量下发配置 ({len(batch_deploy_request.device_ids)}台)",
        status="进行中"
    )
    db.add(history)
    db.commit()
    db.refresh(history)
    
    history_id = history.id
    
    def async_batch_deploy(history_id: int, device_ids: List[int], commands: list):
        db = database.SessionLocal()
        try:
            history = db.query(models.OperationHistory).filter(models.OperationHistory.id == history_id).first()
            if not history:
                return
            
            success_count = 0
            failed_devices = []
            deploy_results = []
            
            for device_id in device_ids:
                db_device = db.query(models.Device).filter(models.Device.id == device_id).first()
                if not db_device:
                    logger.warning(f"下发失败: 设备ID={device_id} - 设备不存在")
                    failed_devices.append({"device_id": device_id, "device_name": "未知设备", "error": "设备不存在"})
                    deploy_results.append({"device_id": device_id, "device_name": "未知设备", "status": "失败", "error": "设备不存在"})
                    continue
                
                manufacturer = db.query(models.Manufacturer).filter(models.Manufacturer.id == db_device.manufacturer_id).first()
                if not manufacturer:
                    logger.warning(f"下发失败: {db_device.name}({db_device.ip}) - 未找到厂商")
                    failed_devices.append({"device_id": device_id, "device_name": db_device.name, "error": "未找到厂商"})
                    deploy_results.append({"device_id": device_id, "device_name": db_device.name, "status": "失败", "error": "未找到厂商"})
                    continue
                
                try:
                    device_info = {
                        "ip": db_device.ip,
                        "username": db_device.username,
                        "password": database.decrypt_password(db_device.password),
                        "protocol": db_device.protocol
                    }
                    logger.info(f"正在下发配置: {db_device.name}({db_device.ip}) - 厂商: {manufacturer.name}")
                    success, error_message = network_utils.deploy_config(device_info, commands, manufacturer)
                    
                    if not success:
                        logger.warning(f"下发失败: {db_device.name}({db_device.ip}) - {error_message or '下发失败'}")
                        failed_devices.append({"device_id": device_id, "device_name": db_device.name, "error": error_message or "下发失败"})
                        deploy_results.append({"device_id": device_id, "device_name": db_device.name, "status": "失败", "error": error_message or "下发失败"})
                        continue
                    
                    success_count += 1
                    logger.info(f"下发成功: {db_device.name}({db_device.ip})")
                    deploy_results.append({"device_id": device_id, "device_name": db_device.name, "status": "成功", "commands": success})
                except Exception as e:
                    logger.error(f"下发异常: {db_device.name}({db_device.ip}) - {str(e)}")
                    failed_devices.append({"device_id": device_id, "device_name": db_device.name, "error": str(e)})
                    deploy_results.append({"device_id": device_id, "device_name": db_device.name, "status": "失败", "error": str(e)})
            
            history.operation_name = f"批量下发配置 ({success_count}成功/{len(failed_devices)}失败)"
            history.status = "成功" if success_count > 0 else "失败"
            history.commands = json.dumps({
                "commands": commands,
                "results": deploy_results
            }, ensure_ascii=False)
            
            if failed_devices:
                history.error_message = f"{len(failed_devices)}台设备下发失败"
            
            db.commit()
            
            logger.info(f"========== 批量下发配置完成 ==========")
            logger.info(f"成功: {success_count} 台，失败: {len(failed_devices)} 台")
        except Exception as e:
            logger.error(f"批量下发线程异常: {str(e)}")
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
    
    # 启动后台线程执行下发
    thread = threading.Thread(
        target=async_batch_deploy, 
        args=(history_id, batch_deploy_request.device_ids, batch_deploy_request.commands), 
        daemon=True
    )
    thread.start()
    
    # 立即返回，不等待下发完成
    return {"message": "批量下发任务已创建，请在'操作历史'中查看进度", "history_id": history_id}

@router.post("/compare")
def compare_config(compare_request: schemas.ConfigCompareRequest, db: Session = Depends(database.get_db)):
    backup1 = db.query(models.ConfigBackup).filter(models.ConfigBackup.id == compare_request.version1).first()
    backup2 = db.query(models.ConfigBackup).filter(models.ConfigBackup.id == compare_request.version2).first()
    
    if not backup1:
        raise HTTPException(status_code=404, detail="第一个备份版本不存在")
    if not backup2:
        raise HTTPException(status_code=404, detail="第二个备份版本不存在")
    
    lines1 = backup1.backup_content.splitlines()
    lines2 = backup2.backup_content.splitlines()
    
    matcher = difflib.SequenceMatcher(None, lines1, lines2)
    diff_result = []
    
    for tag, i1, i2, j1, j2 in matcher.get_opcodes():
        if tag == 'equal':
            for idx in range(i2 - i1):
                diff_result.append({
                    "type": "unchanged",
                    "line1": i1 + idx,
                    "line2": j1 + idx,
                    "content": lines1[i1 + idx]
                })
        elif tag == 'replace':
            for idx in range(max(i2 - i1, j2 - j1)):
                if idx < (i2 - i1):
                    diff_result.append({
                        "type": "removed",
                        "line1": i1 + idx,
                        "line2": None,
                        "content": lines1[i1 + idx]
                    })
                if idx < (j2 - j1):
                    diff_result.append({
                        "type": "added",
                        "line1": None,
                        "line2": j1 + idx,
                        "content": lines2[j1 + idx]
                    })
        elif tag == 'delete':
            for idx in range(i2 - i1):
                diff_result.append({
                    "type": "removed",
                    "line1": i1 + idx,
                    "line2": None,
                    "content": lines1[i1 + idx]
                })
        elif tag == 'insert':
            for idx in range(j2 - j1):
                diff_result.append({
                    "type": "added",
                    "line1": None,
                    "line2": j1 + idx,
                    "content": lines2[j1 + idx]
                })
    
    result = {
        "version1": {"content": lines1, "name": backup1.backup_name},
        "version2": {"content": lines2, "name": backup2.backup_name},
        "diff": diff_result
    }
    
    return result
