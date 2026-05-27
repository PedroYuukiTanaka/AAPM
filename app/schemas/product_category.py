from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class ProductCategoryBase(BaseModel):
    name: str = Field(..., min_length=2, max_length=120)
    uses_sizes: bool = False


class ProductCategoryCreate(ProductCategoryBase):
    code: Optional[str] = Field(default=None, max_length=50)


class ProductCategoryUpdate(BaseModel):
    name: Optional[str] = Field(default=None, min_length=2, max_length=120)
    uses_sizes: Optional[bool] = None


class ProductCategoryResponse(ProductCategoryBase):
    id: str
    code: str
    is_default: bool = False
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True
