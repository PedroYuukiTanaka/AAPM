from pydantic import BaseModel, EmailStr, Field
from typing import Optional
from datetime import datetime, date
from decimal import Decimal


class ArmarioRentBase(BaseModel):
    armario_id: str
    user_id: str
    occupant_name: Optional[str] = None
    occupant_email: Optional[EmailStr] = None
    phone: Optional[str] = None
    room: Optional[str] = None
    description: Optional[str] = None
    rental_price: Optional[Decimal] = None
    start_date: date
    end_date: Optional[date] = None


class ArmarioRentCreate(ArmarioRentBase):
    pass


class ArmarioRentUpdate(BaseModel):
    end_date: Optional[date] = None
    status: Optional[str] = None


class ArmarioRentResponse(ArmarioRentBase):
    id: str
    status: str
    notified_at: Optional[datetime] = None
    notified_5_days_at: Optional[datetime] = None
    notified_1_day_at: Optional[datetime] = None
    created_at: datetime

    class Config:
        from_attributes = True
