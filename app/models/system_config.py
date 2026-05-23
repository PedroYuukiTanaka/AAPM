from sqlalchemy import Column, String, JSON, DateTime, ForeignKey
from sqlalchemy.orm import relationship
import uuid
from app.database import Base
from datetime import datetime

class SystemConfig(Base):
    __tablename__ = "system_configs"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    config_key = Column(String(100), unique=True, nullable=False)
    config_value = Column(JSON)
    description = Column(String(255))
    updated_by = Column(String(36), ForeignKey("users.id"))
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relacionamentos
    user = relationship("User")

    def __repr__(self):
        return f"<SystemConfig(id={self.id}, config_key={self.config_key})>"
