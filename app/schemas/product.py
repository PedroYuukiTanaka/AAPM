from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
from decimal import Decimal


class ProductSizeInfo(BaseModel):
    size_id: str
    size_name: Optional[str] = None
    quantity_by_size: int
    sold_quantity: int = 0

    class Config:
        from_attributes = True


class ProductBase(BaseModel):
    name: str
    description: Optional[str] = None
    type: str  # 'ROUPAS', 'APIS', 'UTILITARIOS'
    current_quantity: int = Field(default=0, ge=0)
    minimum_quantity: int = Field(ge=0)
    sale_price: Decimal = Field(..., decimal_places=2)
    purchase_price: Decimal = Field(..., decimal_places=2)


class ProductCreate(ProductBase):
    product_sizes: Optional[List[ProductSizeInfo]] = None


class ProductUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    type: Optional[str] = None
    current_quantity: Optional[int] = Field(None, ge=0)
    minimum_quantity: Optional[int] = Field(None, ge=0)
    sale_price: Optional[Decimal] = Field(None, decimal_places=2)
    purchase_price: Optional[Decimal] = Field(None, decimal_places=2)
    product_sizes: Optional[List[ProductSizeInfo]] = None


class ProductSaleRequest(BaseModel):
    quantity: int = Field(..., gt=0)
    size_id: Optional[str] = None


class ProductResponse(ProductBase):
    id: str
    stock_level: str  # 'NORMAL', 'ATENCAO', 'CRITICO', 'URGENTE'
    sold_quantity: int = 0
    created_by: Optional[str] = None
    updated_by: Optional[str] = None
    created_at: datetime
    updated_at: datetime
    product_sizes: Optional[List[ProductSizeInfo]] = None

    class Config:
        from_attributes = True


class ProductListResponse(BaseModel):
    id: str
    name: str
    type: str
    size_summary: Optional[str] = "-"
    current_quantity: int
    minimum_quantity: int
    sold_quantity: int = 0
    sale_price: Decimal
    purchase_price: Decimal
    stock_level: str
    updated_at: datetime

    class Config:
        from_attributes = True
