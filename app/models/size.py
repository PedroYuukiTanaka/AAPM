from sqlalchemy import Column, String, DateTime
from sqlalchemy.orm import relationship
import uuid
from app.database import Base
from datetime import datetime

class Size(Base):
    __tablename__ = "sizes"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    name = Column(String(50), nullable=False)  # 'PP', 'P', 'M', 'G', 'GG' ou customizado
    size_type = Column(String(50), nullable=False)  # 'ROUPAS', 'APIS'
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relacionamentos
    product_sizes = relationship("ProductSize", back_populates="size", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Size(id={self.id}, name={self.name}, size_type={self.size_type})>"
