from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
import logging
import database
import models
import schemas
import auth

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/manufacturers", tags=["厂商管理"], dependencies=[Depends(auth.get_current_active_user)])

@router.get("")
def get_manufacturers(db: Session = Depends(database.get_db)):
    manufacturers = db.query(models.Manufacturer).all()
    return manufacturers

@router.post("")
def create_manufacturer(manufacturer: schemas.ManufacturerCreate, db: Session = Depends(database.get_db)):
    existing = db.query(models.Manufacturer).filter(models.Manufacturer.name == manufacturer.name).first()
    if existing:
        logger.warning(f"添加厂商失败: {manufacturer.name} 已存在")
        raise HTTPException(status_code=400, detail="厂商已存在")
    
    db_manufacturer = models.Manufacturer(**manufacturer.model_dump())
    db.add(db_manufacturer)
    db.commit()
    db.refresh(db_manufacturer)
    
    logger.info(f"添加厂商成功: {db_manufacturer.name}")
    return db_manufacturer

@router.get("/{manufacturer_id}")
def get_manufacturer(manufacturer_id: int, db: Session = Depends(database.get_db)):
    manufacturer = db.query(models.Manufacturer).filter(models.Manufacturer.id == manufacturer_id).first()
    if not manufacturer:
        raise HTTPException(status_code=404, detail="厂商不存在")
    return manufacturer

@router.post("/{manufacturer_id}/update")
def update_manufacturer(manufacturer_id: int, manufacturer: schemas.ManufacturerUpdate, db: Session = Depends(database.get_db)):
    db_manufacturer = db.query(models.Manufacturer).filter(models.Manufacturer.id == manufacturer_id).first()
    if not db_manufacturer:
        logger.warning(f"更新厂商失败: 厂商ID {manufacturer_id} 不存在")
        raise HTTPException(status_code=404, detail="厂商不存在")
    
    old_name = db_manufacturer.name
    
    if manufacturer.name and manufacturer.name != db_manufacturer.name:
        existing = db.query(models.Manufacturer).filter(models.Manufacturer.name == manufacturer.name).first()
        if existing:
            logger.warning(f"更新厂商失败: 厂商名称 {manufacturer.name} 已被使用")
            raise HTTPException(status_code=400, detail="厂商名称已被使用")
    
    update_data = manufacturer.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_manufacturer, field, value)
    
    db.commit()
    db.refresh(db_manufacturer)
    
    logger.info(f"更新厂商成功: {old_name} -> {db_manufacturer.name}")
    return db_manufacturer

@router.post("/{manufacturer_id}/delete")
def delete_manufacturer(manufacturer_id: int, db: Session = Depends(database.get_db)):
    manufacturer = db.query(models.Manufacturer).filter(models.Manufacturer.id == manufacturer_id).first()
    if not manufacturer:
        logger.warning(f"删除厂商失败: 厂商ID {manufacturer_id} 不存在")
        raise HTTPException(status_code=404, detail="厂商不存在")
    
    devices = db.query(models.Device).filter(models.Device.manufacturer_id == manufacturer.id).all()
    if devices:
        logger.warning(f"删除厂商失败: {manufacturer.name} 已被 {len(devices)} 个设备使用")
        raise HTTPException(status_code=400, detail="该厂商已被设备使用，无法删除")
    
    db.delete(manufacturer)
    db.commit()
    
    logger.info(f"删除厂商成功: {manufacturer.name}")
    return {"message": "厂商删除成功"}
