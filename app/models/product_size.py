from sqlalchemy import Column, String, Integer, DateTime, ForeignKey, UniqueConstraint
from sqlalchemy.orm import relationship
import uuid
from app.database import Base
from datetime import datetime

class ProductSize(Base):
    __tablename__ = "product_sizes"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    product_id = Column(String(36), ForeignKey("products.id", ondelete="CASCADE"), nullable=False)
    size_id = Column(String(36), ForeignKey("sizes.id", ondelete="CASCADE"), nullable=False)
    quantity_by_size = Column(Integer, default=0)
    sold_quantity = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relacionamentos
    product = relationship("Product", back_populates="product_sizes")
    size = relationship("Size", back_populates="product_sizes")

    # Constraint única
    __table_args__ = (UniqueConstraint('product_id', 'size_id', name='uq_product_size'),)

    def __repr__(self):
        return f"<ProductSize(product_id={self.product_id}, size_id={self.size_id}, quantity={self.quantity_by_size})>"

    @property
    def size_name(self) -> str:
        return self.size.name if self.size else ""
