from sqlalchemy.orm import Session

from app.models import AuditLog, ProductCategory, Size
from app.schemas.size import SizeCreate, SizeUpdate


class SizeService:
    @staticmethod
    def create_size(db: Session, size: SizeCreate, user_id: str | None = None) -> Size:
        SizeService._validate_size_category(db, size.size_type)

        existing = (
            db.query(Size)
            .filter(Size.name == size.name, Size.size_type == size.size_type)
            .first()
        )
        if existing:
            raise ValueError("Ja existe um tamanho com este nome para esta categoria.")

        db_size = Size(name=size.name, size_type=size.size_type)
        db.add(db_size)
        db.flush()
        SizeService._audit(db, user_id, db_size.id, "CREATE", None, SizeService._snapshot(db_size))
        db.commit()
        db.refresh(db_size)
        return db_size

    @staticmethod
    def get_size(db: Session, size_id: str) -> Size | None:
        return db.query(Size).filter(Size.id == size_id).first()

    @staticmethod
    def list_sizes(db: Session, size_type: str | None = None):
        query = db.query(Size)
        if size_type:
            query = query.filter(Size.size_type == size_type)
        return query.order_by(Size.size_type.asc(), Size.name.asc()).all()

    @staticmethod
    def update_size(
        db: Session,
        size_id: str,
        size_update: SizeUpdate,
        user_id: str | None = None,
    ) -> Size | None:
        db_size = db.query(Size).filter(Size.id == size_id).first()
        if not db_size:
            return None

        old_values = SizeService._snapshot(db_size)
        if size_update.name:
            db_size.name = size_update.name
        if size_update.size_type:
            SizeService._validate_size_category(db, size_update.size_type)
            db_size.size_type = size_update.size_type

        duplicate = (
            db.query(Size)
            .filter(
                Size.id != size_id,
                Size.name == db_size.name,
                Size.size_type == db_size.size_type,
            )
            .first()
        )
        if duplicate:
            raise ValueError("Ja existe um tamanho com este nome para esta categoria.")

        SizeService._audit(db, user_id, size_id, "UPDATE", old_values, SizeService._snapshot(db_size))
        db.commit()
        db.refresh(db_size)
        return db_size

    @staticmethod
    def delete_size(db: Session, size_id: str, user_id: str | None = None) -> bool:
        db_size = db.query(Size).filter(Size.id == size_id).first()
        if not db_size:
            return False

        SizeService._audit(db, user_id, size_id, "DELETE", SizeService._snapshot(db_size), None)
        db.delete(db_size)
        db.commit()
        return True

    @staticmethod
    def _snapshot(size: Size) -> dict:
        return {"name": size.name, "size_type": size.size_type}

    @staticmethod
    def _validate_size_category(db: Session, size_type: str) -> None:
        category = db.query(ProductCategory).filter(ProductCategory.code == size_type).first()
        if not category:
            raise ValueError("Categoria de produto nao encontrada.")
        if not category.uses_sizes:
            raise ValueError("Esta categoria nao usa tamanhos.")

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
                entity_type="SIZE",
                entity_id=entity_id,
                action=action,
                old_values=old_values,
                new_values=new_values,
            )
        )
