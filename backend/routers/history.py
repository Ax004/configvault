from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime, timedelta
import logging
import database
import models
import schemas
import auth

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/history", tags=["操作历史"], dependencies=[Depends(auth.get_current_active_user)])

@router.get("")
def get_history(
    device_id: int = None,
    operation_type: str = None,
    status: str = None,
    limit: int = 100,
    offset: int = 0,
    db: Session = Depends(database.get_db)
):
    query = db.query(models.OperationHistory)
    
    if device_id:
        query = query.filter(models.OperationHistory.device_id == device_id)
    if operation_type:
        query = query.filter(models.OperationHistory.operation_type == operation_type)
    if status:
        query = query.filter(models.OperationHistory.status == status)
    
    total = query.count()
    histories = query.order_by(models.OperationHistory.created_at.desc()).offset(offset).limit(limit).all()
    
    response = []
    for history in histories:
        local_time = (history.created_at + timedelta(hours=8)) if history.created_at else datetime.now()
        
        device_name = "批量操作"
        device_ip = ""
        device_manufacturer = "批量操作"
        if history.device_id and history.device_id > 0:
            device = db.query(models.Device).filter(models.Device.id == history.device_id).first()
            if device:
                device_name = device.name
                device_ip = device.ip
                manufacturer = db.query(models.Manufacturer).filter(models.Manufacturer.id == device.manufacturer_id).first()
                device_manufacturer = manufacturer.name if manufacturer else "未知厂商"
        
        history_dict = {
            "id": history.id,
            "device_id": history.device_id,
            "device_name": device_name,
            "device_ip": device_ip,
            "device_manufacturer": device_manufacturer,
            "operation_type": history.operation_type,
            "operation_name": history.operation_name,
            "status": history.status,
            "error_message": history.error_message,
            "commands": history.commands,
            "execution_time": local_time,
            "created_at": local_time
        }
        response.append(schemas.OperationHistoryResponse(**history_dict))
    
    return {
        "items": response,
        "total": total,
        "limit": limit,
        "offset": offset
    }

@router.get("/{history_id}")
def get_history_detail(history_id: int, db: Session = Depends(database.get_db)):
    history = db.query(models.OperationHistory).filter(models.OperationHistory.id == history_id).first()
    if not history:
        raise HTTPException(status_code=404, detail="历史记录不存在")
    
    device_name = "批量操作"
    device_ip = ""
    device_manufacturer = "批量操作"
    if history.device_id and history.device_id > 0:
        device = db.query(models.Device).filter(models.Device.id == history.device_id).first()
        if device:
            device_name = device.name
            device_ip = device.ip
            manufacturer = db.query(models.Manufacturer).filter(models.Manufacturer.id == device.manufacturer_id).first()
            device_manufacturer = manufacturer.name if manufacturer else "未知厂商"
    
    local_time = (history.created_at + timedelta(hours=8)) if history.created_at else datetime.now()
    
    history_dict = {
        "id": history.id,
        "device_id": history.device_id,
        "device_name": device_name,
        "device_ip": device_ip,
        "device_manufacturer": device_manufacturer,
        "operation_type": history.operation_type,
        "operation_name": history.operation_name,
        "status": history.status,
        "error_message": history.error_message,
        "commands": history.commands,
        "execution_time": local_time,
        "created_at": local_time
    }
    
    return schemas.OperationHistoryResponse(**history_dict)

@router.post("/{history_id}/delete")
def delete_history(history_id: int, db: Session = Depends(database.get_db)):
    history = db.query(models.OperationHistory).filter(models.OperationHistory.id == history_id).first()
    if not history:
        logger.warning(f"删除操作历史失败: 历史ID {history_id} 不存在")
        raise HTTPException(status_code=404, detail="历史记录不存在")
    
    operation_name = history.operation_name
    
    db.delete(history)
    db.commit()
    
    logger.info(f"删除操作历史成功: {operation_name}")
    return {"message": "历史记录删除成功"}

@router.post("/batch")
async def batch_delete_history(request: schemas.BatchDeleteRequest, db: Session = Depends(database.get_db)):
    histories = db.query(models.OperationHistory).filter(models.OperationHistory.id.in_(request.history_ids)).all()
    if not histories:
        logger.warning(f"批量删除操作历史失败: 未找到要删除的历史")
        raise HTTPException(status_code=404, detail="未找到要删除的操作历史")
    
    for history in histories:
        db.delete(history)
    db.commit()
    
    logger.info(f"批量删除操作历史成功: {len(histories)} 条")
    return {"message": f"成功删除 {len(histories)} 条操作历史"}
