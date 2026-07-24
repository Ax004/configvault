from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlalchemy.orm import Session
from typing import List
import logging
import database
import models
import schemas
import auth
import traceback

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/devices", tags=["设备管理"], dependencies=[Depends(auth.get_current_active_user)])

@router.get("", response_model=List[schemas.DeviceResponse])
def get_devices(db: Session = Depends(database.get_db)):
    devices = db.query(models.Device).all()
    response = []
    for device in devices:
        manufacturer = db.query(models.Manufacturer).filter(models.Manufacturer.id == device.manufacturer_id).first()
        device_dict = {
            "id": device.id,
            "name": device.name,
            "ip": device.ip,
            "manufacturer_id": device.manufacturer_id,
            "username": device.username,
            "password": device.password,
            "protocol": device.protocol,
            "created_at": device.created_at,
            "updated_at": device.updated_at,
            "manufacturer": {
                "id": manufacturer.id,
                "name": manufacturer.name,
                "device_type": manufacturer.device_type,
                "enter_config_command": manufacturer.enter_config_command,
                "save_config_command": manufacturer.save_config_command,
                "backup_command": manufacturer.backup_command,
                "created_at": manufacturer.created_at,
                "updated_at": manufacturer.updated_at
            } if manufacturer else None
        }
        response.append(device_dict)
    return response

@router.get("/{device_id}", response_model=schemas.DeviceResponse)
def get_device(device_id: int, db: Session = Depends(database.get_db)):
    db_device = db.query(models.Device).filter(models.Device.id == device_id).first()
    if not db_device:
        raise HTTPException(status_code=404, detail="设备不存在")
    
    manufacturer = db.query(models.Manufacturer).filter(models.Manufacturer.id == db_device.manufacturer_id).first()
    return {
        "id": db_device.id,
        "name": db_device.name,
        "ip": db_device.ip,
        "manufacturer_id": db_device.manufacturer_id,
        "username": db_device.username,
        "password": db_device.password,
        "protocol": db_device.protocol,
        "created_at": db_device.created_at,
        "updated_at": db_device.updated_at,
        "manufacturer": {
            "id": manufacturer.id,
            "name": manufacturer.name,
            "device_type": manufacturer.device_type,
            "enter_config_command": manufacturer.enter_config_command,
            "save_config_command": manufacturer.save_config_command,
            "backup_command": manufacturer.backup_command,
            "created_at": manufacturer.created_at,
            "updated_at": manufacturer.updated_at
        } if manufacturer else None
    }

@router.post("", response_model=schemas.DeviceResponse)
def create_device(device: schemas.DeviceCreate, db: Session = Depends(database.get_db)):
    if not device.name:
        raise HTTPException(status_code=400, detail="设备名称不能为空")
    if not device.ip:
        raise HTTPException(status_code=400, detail="IP地址不能为空")
    if not device.manufacturer_id:
        raise HTTPException(status_code=400, detail="厂商不能为空")
    if not device.username:
        raise HTTPException(status_code=400, detail="用户名不能为空")
    if not device.password:
        raise HTTPException(status_code=400, detail="密码不能为空")
    
    db_device = db.query(models.Device).filter(models.Device.ip == device.ip).first()
    if db_device:
        logger.warning(f"添加设备失败: IP {device.ip} 已存在")
        raise HTTPException(status_code=400, detail="设备IP已存在")
    
    existing_manufacturer = db.query(models.Manufacturer).filter(
        models.Manufacturer.id == device.manufacturer_id
    ).first()
    if not existing_manufacturer:
        logger.warning(f"添加设备失败: 厂商ID {device.manufacturer_id} 不存在")
        raise HTTPException(status_code=400, detail="厂商不存在，请先在厂商管理中创建该厂商")
    
    device_data = device.model_dump()
    device_data['password'] = database.encrypt_password(device_data['password'])
    db_device = models.Device(**device_data)
    db.add(db_device)
    db.commit()
    db.refresh(db_device)
    
    logger.info(f"添加设备成功: {db_device.name}({db_device.ip}) - 厂商ID: {db_device.manufacturer_id}")
    
    return {
        "id": db_device.id,
        "name": db_device.name,
        "ip": db_device.ip,
        "manufacturer_id": db_device.manufacturer_id,
        "username": db_device.username,
        "password": db_device.password,
        "protocol": db_device.protocol,
        "created_at": db_device.created_at,
        "updated_at": db_device.updated_at,
        "manufacturer": {
            "id": existing_manufacturer.id,
            "name": existing_manufacturer.name,
            "device_type": existing_manufacturer.device_type,
            "enter_config_command": existing_manufacturer.enter_config_command,
            "save_config_command": existing_manufacturer.save_config_command,
            "backup_command": existing_manufacturer.backup_command,
            "created_at": existing_manufacturer.created_at,
            "updated_at": existing_manufacturer.updated_at
        }
    }

@router.post("/{device_id}/update", response_model=schemas.DeviceResponse)
def update_device(device_id: int, device: schemas.DeviceUpdate, db: Session = Depends(database.get_db)):
    db_device = db.query(models.Device).filter(models.Device.id == device_id).first()
    if not db_device:
        logger.warning(f"更新设备失败: 设备ID {device_id} 不存在")
        raise HTTPException(status_code=404, detail="设备不存在")
    
    old_ip = db_device.ip
    old_name = db_device.name
    
    update_data = device.model_dump(exclude_unset=True)
    if 'password' in update_data:
        update_data['password'] = database.encrypt_password(update_data['password'])
    for field, value in update_data.items():
        setattr(db_device, field, value)
    
    db.commit()
    db.refresh(db_device)
    
    manufacturer = db.query(models.Manufacturer).filter(models.Manufacturer.id == db_device.manufacturer_id).first()
    
    logger.info(f"更新设备成功: {old_name}({old_ip}) -> {db_device.name}({db_device.ip})")
    return {
        "id": db_device.id,
        "name": db_device.name,
        "ip": db_device.ip,
        "manufacturer_id": db_device.manufacturer_id,
        "username": db_device.username,
        "password": db_device.password,
        "protocol": db_device.protocol,
        "created_at": db_device.created_at,
        "updated_at": db_device.updated_at,
        "manufacturer": {
            "id": manufacturer.id,
            "name": manufacturer.name,
            "device_type": manufacturer.device_type,
            "enter_config_command": manufacturer.enter_config_command,
            "save_config_command": manufacturer.save_config_command,
            "backup_command": manufacturer.backup_command,
            "created_at": manufacturer.created_at,
            "updated_at": manufacturer.updated_at
        } if manufacturer else None
    }

@router.post("/{device_id}/delete")
def delete_device(device_id: int, db: Session = Depends(database.get_db)):
    db_device = db.query(models.Device).filter(models.Device.id == device_id).first()
    if not db_device:
        logger.warning(f"删除设备失败: 设备ID {device_id} 不存在")
        raise HTTPException(status_code=404, detail="设备不存在")
    
    device_name = db_device.name
    device_ip = db_device.ip
    
    db.query(models.OperationHistory).filter(models.OperationHistory.device_id == device_id).delete()
    db.query(models.ConfigBackup).filter(models.ConfigBackup.device_id == device_id).delete()
    
    db.delete(db_device)
    db.commit()
    
    logger.info(f"删除设备成功: {device_name}({device_ip})")
    return {"message": "设备删除成功"}

@router.post("/batch")
def batch_import_devices(file: UploadFile = File(...), db: Session = Depends(database.get_db)):
    """批量导入设备"""
    import pandas as pd
    import io
    
    try:
        # 读取上传的文件
        contents = file.file.read()
        
        # 检查文件大小
        if len(contents) == 0:
            raise HTTPException(status_code=400, detail="上传的文件为空")
        
        # 根据文件扩展名选择读取方法
        try:
            if file.filename.endswith('.csv'):
                # 尝试多种编码
                encodings = ['utf-8', 'gbk', 'utf-8-sig', 'latin1']
                for encoding in encodings:
                    try:
                        df = pd.read_csv(io.BytesIO(contents), encoding=encoding)
                        break
                    except UnicodeDecodeError:
                        continue
                else:
                    # 所有编码都失败
                    raise HTTPException(status_code=400, detail="无法解析CSV文件，请确保文件编码正确")
            else:
                # 尝试读取Excel文件
                try:
                    df = pd.read_excel(io.BytesIO(contents))
                except Exception as e:
                    raise HTTPException(status_code=400, detail=f"无法解析Excel文件: {str(e)}")
        except Exception as e:
            raise HTTPException(status_code=400, detail=f"文件解析失败: {str(e)}")
        
        # 检查必要的列
        required_columns = ['设备名称', 'IP地址', '厂商', '用户名', '密码']
        if not all(col in df.columns for col in required_columns):
            # 兼容旧格式（品牌）
            if '品牌' in df.columns:
                df = df.rename(columns={'品牌': '厂商'})
            else:
                raise HTTPException(status_code=400, detail="文件格式错误，缺少必要的列")
        
        # 导入设备
        success_count = 0
        failed_devices = []
        import_results = []
        
        logger.info(f"========== 开始批量导入设备 ==========")
        logger.info(f"文件: {file.filename}")
        
        for _, row in df.iterrows():
            device_name = row['设备名称']
            device_ip = row['IP地址']
            device_brand = row['厂商']
            
            # 检查IP是否已存在
            existing_device = db.query(models.Device).filter(models.Device.ip == device_ip).first()
            if existing_device:
                logger.warning(f"导入失败: {device_name}({device_ip}) - IP地址已存在")
                failed_devices.append({
                    "name": device_name,
                    "ip": device_ip,
                    "manufacturer": device_brand,
                    "error": "IP地址已存在"
                })
                import_results.append({
                    "name": device_name,
                    "ip": device_ip,
                    "manufacturer": device_brand,
                    "status": "失败",
                    "error": "IP地址已存在"
                })
                continue
            
            # 检查厂商是否存在
            existing_manufacturer = db.query(models.Manufacturer).filter(
                models.Manufacturer.name == device_brand
            ).first()
            if not existing_manufacturer:
                logger.warning(f"导入失败: {device_name}({device_ip}) - 厂商不存在: {device_brand}")
                failed_devices.append({
                    "name": device_name,
                    "ip": device_ip,
                    "manufacturer": device_brand,
                    "error": "厂商不存在，请先在厂商管理中创建该厂商"
                })
                import_results.append({
                    "name": device_name,
                    "ip": device_ip,
                    "manufacturer": device_brand,
                    "status": "失败",
                    "error": "厂商不存在，请先在厂商管理中创建该厂商"
                })
                continue
            
            # 创建新设备
            device = models.Device(
                name=device_name,
                ip=device_ip,
                manufacturer_id=existing_manufacturer.id,
                username=row['用户名'],
                password=database.encrypt_password(str(row['密码'])),
                protocol="ssh"
            )
            db.add(device)
            db.flush()
            success_count += 1
            logger.info(f"导入成功: {device_name}({device_ip}) - 厂商: {device_brand}")
            import_results.append({
                "name": device_name,
                "ip": device_ip,
                "manufacturer": device_brand,
                "status": "成功",
                "device_id": device.id
            })
        
        # 只生成一条操作历史记录，包含所有设备的导入详情
        import json
        history = models.OperationHistory(
            device_id=0,
            operation_type="批量导入",
            operation_name=f"批量导入设备 ({success_count}成功/{len(failed_devices)}失败)",
            status="成功" if success_count > 0 else "失败",
            error_message=None if success_count > 0 else "所有设备导入失败",
            commands=json.dumps(import_results, ensure_ascii=False)
        )
        db.add(history)
        
        db.commit()
        
        logger.info(f"========== 批量导入设备完成 ==========")
        logger.info(f"成功: {success_count} 条，失败: {len(failed_devices)} 条")
        
        return {
            "message": f"批量导入完成，成功 {success_count} 条，失败 {len(failed_devices)} 条",
            "success_count": success_count,
            "failed_count": len(failed_devices),
            "failed_devices": failed_devices
        }
    except Exception as e:
        print(f"导入设备失败: {str(e)}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"导入设备失败: {str(e)}")
