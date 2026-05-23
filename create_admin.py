"""Cria o usuario admin inicial."""

from app.database import Session as SessionLocal
from app.models import Role, User
from app.utils.auth import get_password_hash


def create_admin_user() -> None:
    db = SessionLocal()

    try:
        existing_admin = db.query(User).join(Role).filter(Role.name == "ADMIN").first()
        if existing_admin:
            print(f"Admin ja existe: {existing_admin.email}")
            return

        admin_role = db.query(Role).filter(Role.name == "ADMIN").first()
        if not admin_role:
            print("Erro: Role ADMIN nao encontrada. Rode python seed.py primeiro.")
            return

        admin_user = User(
            email="admin@aapm.com",
            password_hash=get_password_hash("admin123"),
            full_name="Administrador AAPM",
            phone="11999999999",
            role_id=admin_role.id,
            is_active=True,
        )

        db.add(admin_user)
        db.commit()

        print("Usuario admin criado com sucesso.")
        print("Email: admin@aapm.com")
        print("Senha: admin123")
    except Exception as exc:
        print(f"Erro ao criar admin: {exc}")
        db.rollback()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    create_admin_user()
