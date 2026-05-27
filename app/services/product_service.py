from sqlalchemy.orm import Session

from app.models import AuditLog, Notification, Product, ProductCategory, ProductSale, ProductSize, Role, Size, User
from app.schemas.product import ProductCreate, ProductUpdate


SIZED_PRODUCT_TYPES = {"ROUPAS", "APIS"}
ALERT_STOCK_LEVELS = {"ATENCAO", "CRITICO", "URGENTE"}


class ProductService:
    @staticmethod
    def create_product(db: Session, product: ProductCreate, user_id: str) -> Product:
        """Create a product and register audit/notification events."""
        ProductService._validate_product_type(db, product.type)

        db_product = Product(
            name=product.name,
            description=product.description,
            type=product.type,
            current_quantity=product.current_quantity,
            minimum_quantity=product.minimum_quantity,
            sold_quantity=0,
            sale_price=product.sale_price,
            purchase_price=product.purchase_price,
            created_by=user_id,
            updated_by=user_id,
        )

        db.add(db_product)
        db.flush()

        if product.product_sizes is not None:
            ProductService._sync_product_sizes(db, db_product, product.product_sizes)

        db_product.update_stock_level()

        ProductService._create_audit_log(
            db,
            user_id,
            "PRODUCT",
            db_product.id,
            "CREATE",
            None,
            ProductService._snapshot(db_product),
        )

        db.commit()
        db.refresh(db_product)
        ProductService._check_and_create_notification(db, db_product)
        return db_product

    @staticmethod
    def sell_product(
        db: Session,
        product_id: str,
        quantity: int,
        user_id: str,
        size_id: str | None = None,
    ) -> Product | None:
        db_product = db.query(Product).filter(Product.id == product_id).first()
        if not db_product:
            return None
        if quantity <= 0:
            raise ValueError("Informe uma quantidade maior que zero.")
        if quantity > int(db_product.current_quantity or 0):
            raise ValueError("Quantidade vendida maior que o estoque atual.")

        old_values = ProductService._snapshot(db_product)

        if ProductService._product_uses_sizes(db, db_product.type):
            if not size_id:
                raise ValueError("Selecione o tamanho vendido.")

            product_size = (
                db.query(ProductSize)
                .filter(
                    ProductSize.product_id == db_product.id,
                    ProductSize.size_id == size_id,
                )
                .first()
            )
            if not product_size:
                raise ValueError("Tamanho não encontrado para este produto.")
            if quantity > int(product_size.quantity_by_size or 0):
                raise ValueError("Quantidade vendida maior que o estoque desse tamanho.")

            product_size.quantity_by_size -= quantity
            product_size.sold_quantity = int(product_size.sold_quantity or 0) + quantity
            db_product.current_quantity = sum(
                int(item.quantity_by_size or 0)
                for item in db_product.product_sizes
            )
        else:
            db_product.current_quantity = int(db_product.current_quantity or 0) - quantity

        db_product.sold_quantity = int(db_product.sold_quantity or 0) + quantity
        db_product.updated_by = user_id
        db_product.update_stock_level()

        db.add(
            ProductSale(
                product_id=db_product.id,
                size_id=size_id,
                quantity=quantity,
                unit_price=db_product.sale_price,
                total_price=float(db_product.sale_price or 0) * quantity,
                created_by=user_id,
            )
        )

        ProductService._create_audit_log(
            db,
            user_id,
            "PRODUCT",
            product_id,
            "SELL",
            old_values,
            ProductService._snapshot(db_product),
        )

        db.commit()
        db.refresh(db_product)
        ProductService._check_and_create_notification(db, db_product)
        return db_product

    @staticmethod
    def update_product(
        db: Session,
        product_id: str,
        product_update: ProductUpdate,
        user_id: str,
    ) -> Product | None:
        """Update a product, including optional size quantities."""
        db_product = db.query(Product).filter(Product.id == product_id).first()
        if not db_product:
            return None

        old_values = ProductService._snapshot(db_product)

        update_data = product_update.model_dump(exclude_unset=True)
        if "type" in update_data:
            ProductService._validate_product_type(db, update_data["type"])

        for field in [
            "name",
            "description",
            "type",
            "current_quantity",
            "minimum_quantity",
            "sale_price",
            "purchase_price",
        ]:
            if field in update_data:
                setattr(db_product, field, update_data[field])

        if "product_sizes" in update_data:
            ProductService._sync_product_sizes(db, db_product, product_update.product_sizes or [])
        elif not ProductService._product_uses_sizes(db, db_product.type):
            db.query(ProductSize).filter(ProductSize.product_id == db_product.id).delete()

        db_product.update_stock_level()
        db_product.updated_by = user_id

        ProductService._create_audit_log(
            db,
            user_id,
            "PRODUCT",
            product_id,
            "UPDATE",
            old_values,
            ProductService._snapshot(db_product),
        )

        db.commit()
        db.refresh(db_product)
        ProductService._check_and_create_notification(db, db_product)
        return db_product

    @staticmethod
    def get_product(db: Session, product_id: str) -> Product | None:
        return db.query(Product).filter(Product.id == product_id).first()

    @staticmethod
    def list_products(db: Session, skip: int = 0, limit: int = 100):
        return db.query(Product).offset(skip).limit(limit).all()

    @staticmethod
    def delete_product(db: Session, product_id: str, user_id: str) -> bool:
        db_product = db.query(Product).filter(Product.id == product_id).first()
        if not db_product:
            return False

        ProductService._create_audit_log(
            db,
            user_id,
            "PRODUCT",
            product_id,
            "DELETE",
            ProductService._snapshot(db_product),
            None,
        )

        db.query(Notification).filter(Notification.related_entity_id == product_id).delete()
        db.delete(db_product)
        db.commit()
        return True

    @staticmethod
    def _sync_product_sizes(db: Session, product: Product, product_sizes) -> None:
        previous_sold = {
            item.size_id: int(item.sold_quantity or 0)
            for item in db.query(ProductSize).filter(ProductSize.product_id == product.id).all()
        }
        db.query(ProductSize).filter(ProductSize.product_id == product.id).delete()

        if not ProductService._product_uses_sizes(db, product.type):
            product.current_quantity = int(product.current_quantity or 0)
            return

        total_quantity = 0
        for item in product_sizes:
            size = db.query(Size).filter(Size.id == item.size_id).first()
            if not size:
                raise ValueError("Tamanho informado nao existe.")
            if size.size_type != product.type:
                raise ValueError("Tamanho informado nao pertence ao tipo do produto.")

            quantity = int(item.quantity_by_size or 0)
            if quantity <= 0:
                continue

            db.add(
                ProductSize(
                    product_id=product.id,
                    size_id=item.size_id,
                    quantity_by_size=quantity,
                    sold_quantity=previous_sold.get(item.size_id, 0),
                )
            )
            total_quantity += quantity

        product.current_quantity = total_quantity

    @staticmethod
    def _create_audit_log(
        db: Session,
        user_id: str,
        entity_type: str,
        entity_id: str,
        action: str,
        old_values: dict | None = None,
        new_values: dict | None = None,
    ) -> None:
        db.add(
            AuditLog(
                user_id=user_id,
                entity_type=entity_type,
                entity_id=entity_id,
                action=action,
                old_values=old_values,
                new_values=new_values,
            )
        )

    @staticmethod
    def _snapshot(product: Product) -> dict:
        return {
            "name": product.name,
            "type": product.type,
            "size_summary": product.size_summary,
            "current_quantity": product.current_quantity,
            "minimum_quantity": product.minimum_quantity,
            "sold_quantity": int(product.sold_quantity or 0),
            "sale_price": float(product.sale_price or 0),
            "purchase_price": float(product.purchase_price or 0),
            "stock_level": product.stock_level,
        }

    @staticmethod
    def _validate_product_type(db: Session, product_type: str) -> ProductCategory:
        category = db.query(ProductCategory).filter(ProductCategory.code == product_type).first()
        if not category:
            raise ValueError("Categoria de produto nao encontrada.")
        return category

    @staticmethod
    def _product_uses_sizes(db: Session, product_type: str) -> bool:
        category = db.query(ProductCategory).filter(ProductCategory.code == product_type).first()
        if category:
            return bool(category.uses_sizes)
        return product_type in SIZED_PRODUCT_TYPES

    @staticmethod
    def _check_and_create_notification(db: Session, product: Product) -> None:
        admin_roles = db.query(Role).filter(Role.name.in_(["ADMIN", "MANAGER"])).all()
        admin_role_ids = [role.id for role in admin_roles]
        admins = db.query(User).filter(User.role_id.in_(admin_role_ids)).all()

        if product.stock_level not in ALERT_STOCK_LEVELS:
            db.query(Notification).filter(
                Notification.type == "ESTOQUE_BAIXO",
                Notification.related_entity_id == product.id,
                Notification.is_read == False,  # noqa: E712
            ).update({"is_read": True})
            db.commit()
            return

        priority_map = {
            "ATENCAO": "NORMAL",
            "CRITICO": "ALTA",
            "URGENTE": "URGENTE",
        }

        for admin in admins:
            existing = (
                db.query(Notification)
                .filter(
                    Notification.user_id == admin.id,
                    Notification.type == "ESTOQUE_BAIXO",
                    Notification.related_entity_id == product.id,
                    Notification.is_read == False,  # noqa: E712
                )
                .first()
            )

            title = f"Estoque em alerta: {product.name}"
            message = (
                f"{product.name} está com {product.current_quantity} unidades "
                f"(mínimo: {product.minimum_quantity}). Nível: {product.stock_level}."
            )

            if existing:
                existing.title = title
                existing.message = message
                existing.priority = priority_map.get(product.stock_level, "NORMAL")
            else:
                db.add(
                    Notification(
                        user_id=admin.id,
                        type="ESTOQUE_BAIXO",
                        title=title,
                        message=message,
                        priority=priority_map.get(product.stock_level, "NORMAL"),
                        related_entity_id=product.id,
                        related_entity_type="PRODUCT",
                    )
                )

        db.commit()
