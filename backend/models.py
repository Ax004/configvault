from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, Boolean
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from database import Base

class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, nullable=False, unique=True, index=True)
    email = Column(String, unique=True, index=True, nullable=True)
    hashed_password = Column(String, nullable=False)
    is_active = Column(Boolean, default=True)
    is_admin = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), default=func.now(), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), default=func.now(), server_default=func.now(), onupdate=func.now())

class Device(Base):
    __tablename__ = "devices"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    ip = Column(String, nullable=False, unique=True, index=True)
    manufacturer_id = Column(Integer, ForeignKey("manufacturers.id", ondelete="CASCADE"), nullable=False, index=True)
    username = Column(String, nullable=False)
    password = Column(String, nullable=False)
    protocol = Column(String, nullable=False, default="ssh")
    created_at = Column(DateTime(timezone=True), default=func.now(), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), default=func.now(), server_default=func.now(), onupdate=func.now())
    
    manufacturer = relationship("Manufacturer", back_populates="devices")

class ConfigBackup(Base):
    __tablename__ = "config_backups"
    
    id = Column(Integer, primary_key=True, index=True)
    device_id = Column(Integer, ForeignKey("devices.id", ondelete="CASCADE"), nullable=False, index=True)
    backup_name = Column(String, nullable=False)
    backup_content = Column(Text, nullable=False)
    backup_time = Column(DateTime(timezone=True), default=func.now(), server_default=func.now())
    created_at = Column(DateTime(timezone=True), default=func.now(), server_default=func.now())

class OperationHistory(Base):
    __tablename__ = "operation_history"
    
    id = Column(Integer, primary_key=True, index=True)
    device_id = Column(Integer, ForeignKey("devices.id", ondelete="CASCADE"), nullable=False, index=True)
    operation_type = Column(String, nullable=False)  # 备份/下发
    operation_name = Column(String, nullable=False)
    execution_time = Column(DateTime(timezone=True), default=func.now(), server_default=func.now())
    status = Column(String, nullable=False)  # 成功/失败
    error_message = Column(Text, nullable=True)
    commands = Column(Text, nullable=True)  # 存储下发的命令
    created_at = Column(DateTime(timezone=True), default=func.now(), server_default=func.now())

class Manufacturer(Base):
    __tablename__ = "manufacturers"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False, unique=True)
    device_type = Column(String, nullable=False, default="generic")  # 设备类型
    enter_config_command = Column(String, nullable=False)  # 进入配置模式命令
    save_config_command = Column(String, nullable=False)  # 保存配置命令
    backup_command = Column(String, nullable=False, default="show running-config")  # 备份配置命令
    created_at = Column(DateTime(timezone=True), default=func.now(), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), default=func.now(), server_default=func.now(), onupdate=func.now())
    
    devices = relationship("Device", back_populates="manufacturer")

class SystemSettings(Base):
    __tablename__ = "system_settings"
    
    id = Column(Integer, primary_key=True, index=True)
    system_name = Column(String, nullable=False, default="ConfigVault")
    system_icon = Column(String, nullable=True)
    session_timeout_minutes = Column(Integer, nullable=False, default=30)
    timezone = Column(String, nullable=False, default="Asia/Shanghai")
    date_format = Column(String, nullable=False, default="YYYY-MM-DD")
    time_format = Column(String, nullable=False, default="HH:mm:ss")
    created_at = Column(DateTime(timezone=True), default=func.now(), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), default=func.now(), server_default=func.now(), onupdate=func.now())