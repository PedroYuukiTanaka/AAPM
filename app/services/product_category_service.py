import re
import unicodedata

from sqlalchemy.orm import Session

from app.database import engine
from app.models import AuditLog, Product, ProductCategory, Size
from app.schemas.product_category import ProductCategoryCreate, ProductCategoryUpdate


DEFAULT_PRODUCT_CATEGORIES = [
    {"code": "ROUPAS", "name": "Roupas", "uses_sizes": True},
    {"code": "APIS", "name": "APIs", "uses_sizes": True},
    {"code": "UTILITARIOS", "name": "Utilitários", "uses_sizes": False},
]


class ProductCategoryService:
    @staticmethod
    def ensure_defaults(db: Session) -> None:
        ProductCategory.__table__.create(bind=engine, checkfirst=True)

        for item in DEFAULT_PRODUCT_CATEGORIES:
            category = db.query(ProductCategory).filter(ProductCategory.code == item["code"]).first()
            if category:
                category.name = item["name"]
                category.uses_sizes = item["uses_sizes"]
                category.is_default = True
                continue

            db.add(
                ProductCategory(
                    code=item["code"],
                    name=item["name"],
                    uses_sizes=item["uses_sizes"],
                    is_default=True,
                )
            )
        db.commit()

    @staticmethod
    def create_category(db: Session, category: ProductCategoryCreate, user_id: str | None = None) -> ProductCategory:
        code = ProductCategoryService._normalize_code(category.code or category.name)
        if not code:
            raise ValueError("Informe um nome valido para a categoria.")

        ProductCategoryService._ensure_unique(db, code, category.name)

        db_category = ProductCategory(
            code=code,
            name=category.name.strip(),
            uses_sizes=category.uses_sizes,
            is_default=False,
        )
        db.add(db_category)
        db.flush()
        ProductCategoryService._audit(
            db,
            user_id,
            db_category.id,
            "CREATE",
            None,
            ProductCategoryService._snapshot(db_category),
        )
        db.commit()
        db.refresh(db_category)
        return db_category

    @staticmethod
    def list_categories(db: Session):
        default_order = {"ROUPAS": 0, "APIS": 1, "UTILITARIOS": 2}
        categories = db.query(ProductCategory).all()
        return sorted(categories, key=lambda item: (default_order.get(item.code, 100), item.name.lower()))

    @staticmethod
    def get_by_code(db: Session, code: str) -> ProductCategory | None:
        return db.query(ProductCategory).filter(ProductCategory.code == code).first()

    @staticmethod
    def update_category(
        db: Session,
        category_id: str,
        category_update: ProductCategoryUpdate,
        user_id: str | None = None,
    ) -> ProductCategory | None:
        db_category = db.query(ProductCategory).filter(ProductCategory.id == category_id).first()
        if not db_category:
            return None

        old_values = ProductCategoryService._snapshot(db_category)
        if category_update.name is not None:
            name = category_update.name.strip()
            if not name:
                raise ValueError("Informe um nome valido para a categoria.")
            duplicate = (
                db.query(ProductCategory)
                .filter(ProductCategory.id != category_id, ProductCategory.name == name)
                .first()
            )
            if duplicate:
                raise ValueError("Ja existe uma categoria com este nome.")
            db_category.name = name

        if category_update.uses_sizes is not None:
            if db_category.uses_sizes and not category_update.uses_sizes:
                has_sizes = db.query(Size).filter(Size.size_type == db_category.code).first()
                if has_sizes:
                    raise ValueError("Remova os tamanhos desta categoria antes de desativar tamanhos.")
            db_category.uses_sizes = category_update.uses_sizes

        ProductCategoryService._audit(
            db,
            user_id,
            category_id,
            "UPDATE",
            old_values,
            ProductCategoryService._snapshot(db_category),
        )
        db.commit()
        db.refresh(db_category)
        return db_category

    @staticmethod
    def delete_category(db: Session, category_id: str, user_id: str | None = None) -> bool:
        db_category = db.query(ProductCategory).filter(ProductCategory.id == category_id).first()
        if not db_category:
            return False
        if db_category.is_default:
            raise ValueError("Categorias padrao nao podem ser removidas.")
        if db.query(Product).filter(Product.type == db_category.code).first():
            raise ValueError("Nao e possivel remover uma categoria com produtos vinculados.")
        if db.query(Size).filter(Size.size_type == db_category.code).first():
            raise ValueError("Nao e possivel remover uma categoria com tamanhos vinculados.")

        ProductCategoryService._audit(
            db,
            user_id,
            category_id,
            "DELETE",
            ProductCategoryService._snapshot(db_category),
            None,
        )
        db.delete(db_category)
        db.commit()
        return True

    @staticmethod
    def uses_sizes(db: Session, code: str) -> bool:
        category = ProductCategoryService.get_by_code(db, code)
        return bool(category and category.uses_sizes)

    @staticmethod
    def _normalize_code(value: str) -> str:
        normalized = unicodedata.normalize("NFKD", value.strip())
        ascii_value = normalized.encode("ascii", "ignore").decode("ascii")
        code = re.sub(r"[^A-Za-z0-9]+", "_", ascii_value).strip("_").upper()
        return code[:50]

    @staticmethod
    def _ensure_unique(db: Session, code: str, name: str) -> None:
        existing_code = db.query(ProductCategory).filter(ProductCategory.code == code).first()
        if existing_code:
            raise ValueError("Ja existe uma categoria com este codigo.")

        existing_name = db.query(ProductCategory).filter(ProductCategory.name == name.strip()).first()
        if existing_name:
            raise ValueError("Ja existe uma categoria com este nome.")

    @staticmethod
    def _snapshot(category: ProductCategory) -> dict:
        return {
            "code": category.code,
            "name": category.name,
            "uses_sizes": category.uses_sizes,
            "is_default": category.is_default,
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
                entity_type="PRODUCT_CATEGORY",
                entity_id=entity_id,
                action=action,
                old_values=old_values,
                new_values=new_values,
            )
        )
