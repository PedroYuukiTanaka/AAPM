from pydantic import BaseModel
from typing import Optional, Dict, Any
from datetime import datetime


class SystemConfigBase(BaseModel):
    config_key: str
    config_value: Dict[str, Any]
    description: Optional[str] = None


class SystemConfigCreate(SystemConfigBase):
    pass


class SystemConfigUpdate(BaseModel):
    config_value: Optional[Dict[str, Any]] = None
    description: Optional[str] = None


class SystemConfigResponse(SystemConfigBase):
    id: str
    updated_at: datetime

    class Config:
        from_attributes = True
