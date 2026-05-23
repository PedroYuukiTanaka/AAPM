from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class NotificationBase(BaseModel):
    type: str  # 'ESTOQUE_BAIXO', 'ARMARIO_VENCENDO', 'ALERTA'
    title: str
    message: str
    priority: str = 'NORMAL'  # 'BAIXA', 'NORMAL', 'ALTA', 'URGENTE'
    related_entity_id: Optional[str] = None
    related_entity_type: Optional[str] = None  # 'PRODUCT', 'ARMARIO'


class NotificationCreate(NotificationBase):
    user_id: str


class NotificationUpdate(BaseModel):
    is_read: Optional[bool] = None


class NotificationResponse(NotificationBase):
    id: str
    user_id: str
    is_read: bool
    created_at: datetime

    class Config:
        from_attributes = True
