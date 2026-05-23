from sqlalchemy import Column, String, Numeric, Date, DateTime, ForeignKey
from sqlalchemy.orm import relationship
import uuid
from app.database import Base
from datetime import datetime

class ArmarioRent(Base):
    __tablename__ = "armario_rents"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    armario_id = Column(String(36), ForeignKey("armarios.id", ondelete="CASCADE"), nullable=False)
    user_id = Column(String(36), ForeignKey("users.id"), nullable=False)
    occupant_name = Column(String(255))
    occupant_email = Column(String(255))
    phone = Column(String(20))
    room = Column(String(100))
    description = Column(String(500))
    rental_price = Column(Numeric(10, 2), default=0)
    start_date = Column(Date, nullable=False)
    end_date = Column(Date)
    status = Column(String(20), default='ATIVO')  # ATIVO, VENCIDO, CONCLUIDO
    notified_at = Column(DateTime)  # Quando foi notificado sobre vencimento
    notified_5_days_at = Column(DateTime)
    notified_1_day_at = Column(DateTime)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relacionamentos
    armario = relationship("Armario", back_populates="armario_rents")
    user = relationship("User", back_populates="armario_rents")

    def __repr__(self):
        return f"<ArmarioRent(id={self.id}, armario_id={self.armario_id}, user_id={self.user_id}, status={self.status})>"
