from sqlalchemy import Column, String, Integer, Numeric, DateTime, ForeignKey, func
from sqlalchemy.orm import relationship
import uuid
from app.database import Base
from datetime import datetime
from math import ceil

class Product(Base):
    __tablename__ = "products"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    name = Column(String(255), nullable=False)
    description = Column(String(500))
    type = Column(String(50), nullable=False)  # 'ROUPAS', 'APIS', 'UTILITARIOS'
    current_quantity = Column(Integer, default=0)
    minimum_quantity = Column(Integer, nullable=False)
    sold_quantity = Column(Integer, default=0)
    sale_price = Column(Numeric(10, 2), nullable=False)
    purchase_price = Column(Numeric(10, 2), nullable=False)
    stock_level = Column(String(20), default='NORMAL')  # NORMAL, ATENCAO, CRITICO, URGENTE
    created_by = Column(String(36), ForeignKey("users.id"))
    updated_by = Column(String(36), ForeignKey("users.id"))
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relacionamentos
    creator = relationship("User", foreign_keys=[created_by], back_populates="products_created")
    updater = relationship("User", foreign_keys=[updated_by], back_populates="products_updated")
    product_sizes = relationship("ProductSize", back_populates="product", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Product(id={self.id}, name={self.name}, current_quantity={self.current_quantity})>"

    @property
    def size_summary(self) -> str:
        if not self.product_sizes:
            return "-"
        summary = ", ".join(
            f"{item.size_name} ({item.quantity_by_size})"
            for item in self.product_sizes
            if item.quantity_by_size > 0
        )
        return summary or "-"

    def update_stock_level(self):
        """Calcula automaticamente o nível de estoque baseado na quantidade"""
        if self.current_quantity == 0:
            self.stock_level = 'URGENTE'
        elif self.current_quantity < self.minimum_quantity:
            self.stock_level = 'URGENTE'
        elif self.current_quantity == self.minimum_quantity:
            self.stock_level = 'CRITICO'
        else:
            # Se for maior que o mínimo, verifica se está próximo (dentro de 20% acima do mínimo)
            threshold = max(1, ceil(self.minimum_quantity * 0.2)) if self.minimum_quantity else 0
            if self.current_quantity <= self.minimum_quantity + threshold:
                self.stock_level = 'ATENCAO'
            else:
                self.stock_level = 'NORMAL'
