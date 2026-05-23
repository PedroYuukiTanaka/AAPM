from sqlalchemy import Column, String, JSON, DateTime, ForeignKey
from sqlalchemy.orm import relationship
import uuid
from app.database import Base
from datetime import datetime

class AuditLog(Base):
    __tablename__ = "audit_logs"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String(36), ForeignKey("users.id"), nullable=False)
    entity_type = Column(String(100), nullable=False)  # 'PRODUCT', 'ARMARIO', 'USER', 'SIZE'
    entity_id = Column(String(36), nullable=False)
    action = Column(String(50), nullable=False)  # 'CREATE', 'UPDATE', 'DELETE'
    old_values = Column(JSON)  # Valores antigos
    new_values = Column(JSON)  # Valores novos
    ip_address = Column(String(45))
    user_agent = Column(String(500))
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relacionamentos
    user = relationship("User", back_populates="audit_logs")

    def __repr__(self):
        return f"<AuditLog(id={self.id}, entity_type={self.entity_type}, action={self.action})>"
