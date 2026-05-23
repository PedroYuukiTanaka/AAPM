from pydantic import BaseModel
from typing import Optional, Dict, Any
from datetime import datetime


class RoleBase(BaseModel):
    name: str
    description: Optional[str] = None
    permissions: Optional[Dict[str, Any]] = None


class RoleCreate(RoleBase):
    pass


class RoleUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    permissions: Optional[Dict[str, Any]] = None


class RoleResponse(RoleBase):
    id: str
    created_at: datetime

    class Config:
        from_attributes = True
