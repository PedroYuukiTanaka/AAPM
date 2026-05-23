from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class SizeBase(BaseModel):
    name: str
    size_type: str  # 'ROUPAS' or 'APIS'


class SizeCreate(SizeBase):
    pass


class SizeUpdate(BaseModel):
    name: Optional[str] = None
    size_type: Optional[str] = None


class SizeResponse(SizeBase):
    id: str
    created_at: datetime

    class Config:
        from_attributes = True
