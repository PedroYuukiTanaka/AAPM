from datetime import date, datetime, timedelta

from sqlalchemy import and_
from sqlalchemy.orm import Session

from app.models import Armario, ArmarioRent, AuditLog, Notification, Role, User
from app.schemas.armario import ArmarioCreate, ArmarioUpdate
from app.services.email_service import EmailService


class ArmarioService:
    @staticmethod
    def create_armario(
        db: Session,
        armario: ArmarioCreate,
        actor_user_id: str | None = None,
    ) -> Armario:
        existing = (
            db.query(Armario)
            .filter(Armario.armario_number == armario.armario_number)
            .first()
        )
        if existing:
            raise ValueError("Ja existe um armario com esta numeracao.")

        db_armario = Armario(
            armario_number=armario.armario_number,
            status="DISPONIVEL",
        )
        db.add(db_armario)
        db.flush()
        ArmarioService._audit(
            db,
            actor_user_id,
            db_armario.id,
            "CREATE",
            None,
            ArmarioService._snapshot(db_armario),
        )
        db.commit()
        db.refresh(db_armario)
        return db_armario

    @staticmethod
    def get_armario(db: Session, armario_id: str) -> Armario | None:
        return db.query(Armario).filter(Armario.id == armario_id).first()

    @staticmethod
    def list_armarios(db: Session, skip: int = 0, limit: int = 100):
        return db.query(Armario).order_by(Armario.armario_number.asc()).offset(skip).limit(limit).all()

    @staticmethod
    def update_armario(
        db: Session,
        armario_id: str,
        armario_update: ArmarioUpdate,
        actor_user_id: str | None = None,
    ) -> Armario | None:
        db_armario = db.query(Armario).filter(Armario.id == armario_id).first()
        if not db_armario:
            return None

        old_values = ArmarioService._snapshot(db_armario)
        update_data = armario_update.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(db_armario, field, value)

        ArmarioService._audit(
            db,
            actor_user_id,
            armario_id,
            "UPDATE",
            old_values,
            ArmarioService._snapshot(db_armario),
        )
        db.commit()
        db.refresh(db_armario)
        return db_armario

    @staticmethod
    def delete_armario(db: Session, armario_id: str, actor_user_id: str | None = None) -> bool:
        db_armario = db.query(Armario).filter(Armario.id == armario_id).first()
        if not db_armario:
            return False

        ArmarioService._audit(
            db,
            actor_user_id,
            armario_id,
            "DELETE",
            ArmarioService._snapshot(db_armario),
            None,
        )
        db.delete(db_armario)
        db.commit()
        return True

    @staticmethod
    def rent_armario(
        db: Session,
        armario_id: str,
        actor_user_id: str,
        armario_data: ArmarioCreate,
    ) -> Armario | None:
        db_armario = db.query(Armario).filter(Armario.id == armario_id).first()
        if not db_armario:
            return None
        if db_armario.status == "EM_USO":
            raise ValueError("Este armario ja esta em uso.")

        old_values = ArmarioService._snapshot(db_armario)
        db_armario.status = "EM_USO"
        db_armario.user_id = armario_data.user_id
        db_armario.occupant_name = armario_data.occupant_name
        db_armario.occupant_email = str(armario_data.occupant_email) if armario_data.occupant_email else None
        db_armario.phone = armario_data.phone
        db_armario.room = armario_data.room
        db_armario.description = armario_data.description
        db_armario.rental_price = armario_data.rental_price or 0
        db_armario.acquisition_date = armario_data.acquisition_date or date.today()
        db_armario.expiration_date = armario_data.expiration_date

        armario_rent = ArmarioRent(
            armario_id=armario_id,
            user_id=actor_user_id,
            occupant_name=armario_data.occupant_name,
            occupant_email=str(armario_data.occupant_email) if armario_data.occupant_email else None,
            phone=armario_data.phone,
            room=armario_data.room,
            description=armario_data.description,
            rental_price=armario_data.rental_price or 0,
            start_date=db_armario.acquisition_date,
            end_date=db_armario.expiration_date,
            status="ATIVO",
        )

        db.add(armario_rent)
        ArmarioService._audit(
            db,
            actor_user_id,
            armario_id,
            "RENT",
            old_values,
            ArmarioService._snapshot(db_armario),
        )
        db.commit()
        db.refresh(db_armario)
        ArmarioService.check_expiring_armarios(db)
        return db_armario

    @staticmethod
    def release_armario(
        db: Session,
        armario_id: str,
        actor_user_id: str | None = None,
    ) -> Armario | None:
        db_armario = db.query(Armario).filter(Armario.id == armario_id).first()
        if not db_armario:
            return None

        old_values = ArmarioService._snapshot(db_armario)
        active_rent = (
            db.query(ArmarioRent)
            .filter(
                and_(
                    ArmarioRent.armario_id == armario_id,
                    ArmarioRent.status == "ATIVO",
                )
            )
            .first()
        )

        if active_rent:
            active_rent.status = "CONCLUIDO"
            active_rent.end_date = date.today()

        db_armario.status = "DISPONIVEL"
        db_armario.user_id = None
        db_armario.occupant_name = None
        db_armario.occupant_email = None
        db_armario.phone = None
        db_armario.room = None
        db_armario.description = None
        db_armario.rental_price = 0
        db_armario.acquisition_date = None
        db_armario.expiration_date = None

        ArmarioService._audit(
            db,
            actor_user_id,
            armario_id,
            "RELEASE",
            old_values,
            ArmarioService._snapshot(db_armario),
        )
        db.commit()
        db.refresh(db_armario)
        return db_armario

    @staticmethod
    def check_expiring_armarios(db: Session) -> int:
        today = date.today()
        managers = ArmarioService._manager_users(db)
        created = 0

        for days_before in (5, 1):
            target_date = today + timedelta(days=days_before)
            expiring = (
                db.query(Armario)
                .filter(
                    and_(
                        Armario.expiration_date == target_date,
                        Armario.status == "EM_USO",
                    )
                )
                .all()
            )

            for armario in expiring:
                active_rent = (
                    db.query(ArmarioRent)
                    .filter(
                        ArmarioRent.armario_id == armario.id,
                        ArmarioRent.status == "ATIVO",
                    )
                    .order_by(ArmarioRent.created_at.desc())
                    .first()
                )

                notified_field = "notified_5_days_at" if days_before == 5 else "notified_1_day_at"
                if active_rent and getattr(active_rent, notified_field):
                    continue

                due_text = "amanhã" if days_before == 1 else f"em {days_before} dias"
                notification_type = f"ARMARIO_VENCENDO_{days_before}_DIAS"
                priority = "ALTA" if days_before == 1 else "NORMAL"
                title = f"Armário {armario.armario_number} vence {due_text}"
                occupant = armario.occupant_name or "Locatário não informado"
                message = (
                    f"O armário {armario.armario_number} de {occupant} vence em "
                    f"{target_date.strftime('%d/%m/%Y')}."
                )

                EmailService.send_locker_expiration_email(armario, days_before)

                if armario.user_id:
                    created += ArmarioService._add_notification_if_missing(
                        db,
                        armario.user_id,
                        notification_type,
                        f"Seu armário vence {due_text}",
                        message,
                        priority,
                        armario.id,
                    )

                for manager in managers:
                    created += ArmarioService._add_notification_if_missing(
                        db,
                        manager.id,
                        notification_type,
                        title,
                        message + " Realize a cobrança ou renovação.",
                        priority,
                        armario.id,
                    )

                if active_rent:
                    now = datetime.utcnow()
                    setattr(active_rent, notified_field, now)
                    if days_before == 1:
                        active_rent.notified_at = now

        db.commit()
        return created

    @staticmethod
    def set_armario_count(db: Session, target_count: int, actor_user_id: str) -> dict:
        if target_count < 1:
            raise ValueError("A quantidade de armarios deve ser maior que zero.")

        current_count = db.query(Armario).count()
        current_numbers = {row.armario_number for row in db.query(Armario.armario_number).all()}

        if target_count > current_count:
            for number in range(1, target_count + 1):
                if number not in current_numbers:
                    db.add(Armario(armario_number=number, status="DISPONIVEL"))
            action = "COUNT_INCREASE"
        elif target_count < current_count:
            removable = (
                db.query(Armario)
                .filter(
                    Armario.armario_number > target_count,
                    Armario.status == "DISPONIVEL",
                )
                .order_by(Armario.armario_number.desc())
                .all()
            )
            occupied_above_target = (
                db.query(Armario)
                .filter(
                    Armario.armario_number > target_count,
                    Armario.status == "EM_USO",
                )
                .count()
            )
            if occupied_above_target:
                raise ValueError("Nao e possivel reduzir: existem armarios em uso acima da nova quantidade.")
            for armario in removable:
                db.delete(armario)
            action = "COUNT_DECREASE"
        else:
            action = "COUNT_KEEP"

        ArmarioService._audit(
            db,
            actor_user_id,
            "armario_count",
            action,
            {"count": current_count},
            {"count": target_count},
        )
        db.commit()
        return {
            "total": db.query(Armario).count(),
            "available": db.query(Armario).filter(Armario.status == "DISPONIVEL").count(),
            "occupied": db.query(Armario).filter(Armario.status == "EM_USO").count(),
        }

    @staticmethod
    def _manager_users(db: Session):
        roles = db.query(Role).filter(Role.name.in_(["ADMIN", "MANAGER"])).all()
        return db.query(User).filter(User.role_id.in_([role.id for role in roles])).all()

    @staticmethod
    def _add_notification_if_missing(
        db: Session,
        user_id: str,
        type_: str,
        title: str,
        message: str,
        priority: str,
        entity_id: str,
    ) -> int:
        existing = (
            db.query(Notification)
            .filter(
                Notification.user_id == user_id,
                Notification.type == type_,
                Notification.related_entity_id == entity_id,
                Notification.is_read == False,  # noqa: E712
            )
            .first()
        )
        if existing:
            existing.title = title
            existing.message = message
            existing.priority = priority
            return 0

        db.add(
            Notification(
                user_id=user_id,
                type=type_,
                title=title,
                message=message,
                priority=priority,
                related_entity_id=entity_id,
                related_entity_type="ARMARIO",
            )
        )
        return 1

    @staticmethod
    def _snapshot(armario: Armario) -> dict:
        return {
            "armario_number": armario.armario_number,
            "status": armario.status,
            "occupant_name": armario.occupant_name,
            "occupant_email": armario.occupant_email,
            "phone": armario.phone,
            "room": armario.room,
            "description": armario.description,
            "rental_price": float(armario.rental_price or 0),
            "acquisition_date": str(armario.acquisition_date) if armario.acquisition_date else None,
            "expiration_date": str(armario.expiration_date) if armario.expiration_date else None,
        }

    @staticmethod
    def _audit(
        db: Session,
        user_id: str | None,
        entity_id: str,
        action: str,
        old_values: dict | None,
        new_values: dict | None,
    ) -> None:
        if not user_id:
            return
        db.add(
            AuditLog(
                user_id=user_id,
                entity_type="ARMARIO",
                entity_id=entity_id,
                action=action,
                old_values=old_values,
                new_values=new_values,
            )
        )
