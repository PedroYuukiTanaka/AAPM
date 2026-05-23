from sqlalchemy import Column, String, Integer, Numeric, Date, DateTime, ForeignKey
from sqlalchemy.orm import relationship
import uuid
from app.database import Base
from datetime import datetime

class Armario(Base):
    __tablename__ = "armarios"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    armario_number = Column(Integer, unique=True, nullable=False)
    status = Column(String(20), default='DISPONIVEL')  # DISPONIVEL, EM_USO
    user_id = Column(String(36), ForeignKey("users.id", ondelete="SET NULL"))
    occupant_name = Column(String(255))
    occupant_email = Column(String(255))
    phone = Column(String(20))
    room = Column(String(100))
    description = Column(String(500))
    rental_price = Column(Numeric(10, 2), default=0)
    acquisition_date = Column(Date)
    expiration_date = Column(Date)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relacionamentos
    user = relationship("User", back_populates="armarios")
    armario_rents = relationship("ArmarioRent", back_populates="armario", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Armario(id={self.id}, armario_number={self.armario_number}, status={self.status})>"
