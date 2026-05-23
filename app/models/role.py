from sqlalchemy import Column, String, JSON, DateTime, func
from sqlalchemy.dialects.postgresql import UUID
import uuid
from app.database import Base
from datetime import datetime

class Role(Base):
    __tablename__ = "roles"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    name = Column(String(50), unique=True, nullable=False)  # 'ADMIN', 'MANAGER', 'USER'
    description = Column(String(255))
    permissions = Column(JSON)  # {"products": true, "armarios": true, ...}
    created_at = Column(DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f"<Role(id={self.id}, name={self.name})>"
