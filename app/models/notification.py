from sqlalchemy import Column, String, Boolean, DateTime, ForeignKey
from sqlalchemy.orm import relationship
import uuid
from app.database import Base
from datetime import datetime

class Notification(Base):
    __tablename__ = "notifications"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String(36), ForeignKey("users.id"), nullable=False)
    type = Column(String(50), nullable=False)  # 'ESTOQUE_BAIXO', 'ARMARIO_VENCENDO', 'ALERTA'
    title = Column(String(255), nullable=False)
    message = Column(String(1000), nullable=False)
    is_read = Column(Boolean, default=False)
    priority = Column(String(20), default='NORMAL')  # BAIXA, NORMAL, ALTA, URGENTE
    related_entity_id = Column(String(36))  # ID do produto ou armário relacionado
    related_entity_type = Column(String(50))  # 'PRODUCT', 'ARMARIO'
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relacionamentos
    user = relationship("User", back_populates="notifications")

    def __repr__(self):
        return f"<Notification(id={self.id}, user_id={self.user_id}, type={self.type}, priority={self.priority})>"
