from pydantic import BaseModel, EmailStr, Field
from typing import Optional
from datetime import datetime, date
from decimal import Decimal


class ArmarioBase(BaseModel):
    armario_number: int = Field(..., gt=0)
    occupant_name: Optional[str] = None
    occupant_email: Optional[EmailStr] = None
    phone: Optional[str] = None
    room: Optional[str] = None
    description: Optional[str] = None
    rental_price: Optional[Decimal] = Field(default=0, ge=0)
    acquisition_date: Optional[date] = None
    expiration_date: Optional[date] = None


class ArmarioCreate(ArmarioBase):
    user_id: Optional[str] = None


class ArmarioUpdate(BaseModel):
    occupant_name: Optional[str] = None
    occupant_email: Optional[EmailStr] = None
    phone: Optional[str] = None
    room: Optional[str] = None
    description: Optional[str] = None
    rental_price: Optional[Decimal] = Field(default=None, ge=0)
    acquisition_date: Optional[date] = None
    expiration_date: Optional[date] = None
    status: Optional[str] = None


class ArmarioResponse(ArmarioBase):
    id: str
    status: str  # 'DISPONIVEL', 'EM_USO'
    user_id: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class ArmarioDetailResponse(ArmarioResponse):
    user_name: Optional[str] = None
    user_phone: Optional[str] = None
    user_email: Optional[str] = None


class ArmarioListResponse(BaseModel):
    id: str
    armario_number: int
    status: str
    user_id: Optional[str] = None
    occupant_name: Optional[str] = None
    occupant_email: Optional[EmailStr] = None
    phone: Optional[str] = None
    room: Optional[str] = None
    rental_price: Optional[Decimal] = None
    expiration_date: Optional[date] = None

    class Config:
        from_attributes = True
