from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional, List

# 用户相关模型
class UserBase(BaseModel):
    username: str
    email: Optional[str] = None

class UserCreate(UserBase):
    password: str

class UserUpdate(BaseModel):
    username: Optional[str] = None
    email: Optional[str] = None
    password: Optional[str] = None
    is_active: Optional[bool] = None
    is_admin: Optional[bool] = None

class PasswordChange(BaseModel):
    old_password: str
    new_password: str

class UserLogin(BaseModel):
    username: str
    password: str

class UserResponse(UserBase):
    id: int
    is_active: bool
    is_admin: bool
    created_at: datetime
    
    class Config:
        from_attributes = True

class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    username: Optional[str] = None

# 设备相关模型
class DeviceBase(BaseModel):
    name: str
    ip: str
    manufacturer_id: int
    username: str
    password: str
    protocol: str = "ssh"

class DeviceCreate(DeviceBase):
    pass

class DeviceUpdate(BaseModel):
    name: Optional[str] = None
    ip: Optional[str] = None
    manufacturer_id: Optional[int] = None
    username: Optional[str] = None
    password: Optional[str] = None
    protocol: Optional[str] = None

class DeviceResponse(DeviceBase):
    id: int
    created_at: datetime
    updated_at: datetime
    manufacturer: Optional[dict] = None  # 关联厂商信息
    
    class Config:
        from_attributes = True

# 配置备份相关模型
class ConfigBackupBase(BaseModel):
    device_id: int
    backup_name: str
    backup_content: str

class ConfigBackupCreate(ConfigBackupBase):
    pass

class ConfigBackupResponse(ConfigBackupBase):
    id: int
    backup_time: datetime
    created_at: datetime
    
    class Config:
        from_attributes = True

# 操作历史相关模型
class OperationHistoryBase(BaseModel):
    device_id: int
    operation_type: str
    operation_name: str
    status: str
    error_message: Optional[str] = None

class OperationHistoryCreate(OperationHistoryBase):
    pass

class OperationHistoryResponse(OperationHistoryBase):
    id: int
    execution_time: datetime
    created_at: datetime
    device_name: str  # 额外字段，用于返回设备名称
    device_ip: str  # 额外字段，用于返回设备IP
    device_manufacturer: str  # 额外字段，用于返回设备厂商
    commands: Optional[str] = None  # 额外字段，用于返回下发命令
    
    class Config:
        from_attributes = True

# 配置备份请求模型
class BackupRequest(BaseModel):
    device_id: int
    backup_time: str  # 立即备份或定时备份时间
    scheduled_time: Optional[str] = None  # 定时备份时间

# 配置下发请求模型
class ConfigDeployRequest(BaseModel):
    device_id: int
    commands: List[str]
    execution_time: str  # 立即下发或定时下发时间

# 配置对比请求模型
class ConfigCompareRequest(BaseModel):
    version1: int  # 第一个备份版本ID
    version2: int  # 第二个备份版本ID

# 配置对比结果模型
class ConfigCompareResult(BaseModel):
    type: str  # added, removed, modified
    content: str  # 行内容

# 批量删除请求模型
class BatchDeleteRequest(BaseModel):
    history_ids: List[int]

# 批量备份请求模型
class BatchBackupRequest(BaseModel):
    device_ids: List[int]
    backup_time: str  # 立即备份或定时备份时间
    scheduled_time: Optional[str] = None  # 定时备份时间

# 批量下发请求模型
class BatchDeployRequest(BaseModel):
    device_ids: List[int]
    commands: List[str]
    execution_time: str  # 立即下发或定时下发时间

# 厂商相关模型
class ManufacturerBase(BaseModel):
    name: str
    device_type: str = "generic"
    enter_config_command: str
    save_config_command: str
    backup_command: str = "show running-config"

class ManufacturerCreate(ManufacturerBase):
    pass

class ManufacturerUpdate(BaseModel):
    name: Optional[str] = None
    device_type: Optional[str] = None
    enter_config_command: Optional[str] = None
    save_config_command: Optional[str] = None
    backup_command: Optional[str] = None

class ManufacturerResponse(ManufacturerBase):
    id: int
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True

class SystemSettingsBase(BaseModel):
    system_name: str = "ConfigVault"
    system_icon: Optional[str] = None
    session_timeout_minutes: int = 30
    timezone: str = "Asia/Shanghai"
    date_format: str = "YYYY-MM-DD"
    time_format: str = "HH:mm:ss"

class SystemSettingsUpdate(BaseModel):
    system_name: Optional[str] = None
    system_icon: Optional[str] = None
    session_timeout_minutes: Optional[int] = None
    timezone: Optional[str] = None
    date_format: Optional[str] = None
    time_format: Optional[str] = None

class SystemSettingsResponse(SystemSettingsBase):
    id: int
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True