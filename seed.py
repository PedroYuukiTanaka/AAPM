"""Seed inicial do Sistema AAPM."""

from app.database import Base, Session as SessionLocal, engine
from app.models import Armario, Role, Size


ROLES = [
    {
        "name": "ADMIN",
        "description": "Administrador do sistema com acesso total",
        "permissions": {
            "dashboard": True,
            "products": True,
            "armarios": True,
            "sizes": True,
            "reports": True,
            "notifications": True,
            "users": True,
            "audit": True,
        },
    },
    {
        "name": "MANAGER",
        "description": "Gerente AAPM com acesso administrativo total",
        "permissions": {
            "dashboard": True,
            "products": True,
            "armarios": True,
            "sizes": True,
            "reports": True,
            "notifications": True,
            "users": True,
            "audit": True,
        },
    },
    {
        "name": "USER",
        "description": "Usuario padrao com acesso restrito",
        "permissions": {
            "dashboard": True,
            "products": False,
            "armarios": False,
            "sizes": False,
            "reports": False,
            "notifications": True,
            "users": False,
            "audit": False,
        },
    },
]


SIZES = [
    {"name": "PP", "size_type": "ROUPAS"},
    {"name": "P", "size_type": "ROUPAS"},
    {"name": "M", "size_type": "ROUPAS"},
    {"name": "G", "size_type": "ROUPAS"},
    {"name": "GG", "size_type": "ROUPAS"},
    {"name": "Pequeno", "size_type": "APIS"},
    {"name": "Medio", "size_type": "APIS"},
    {"name": "Grande", "size_type": "APIS"},
    {"name": "Padrao", "size_type": "APIS"},
]


def seed_database() -> None:
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()

    try:
        print("Atualizando roles...")
        for role_data in ROLES:
            role = db.query(Role).filter(Role.name == role_data["name"]).first()
            if role:
                role.description = role_data["description"]
                role.permissions = role_data["permissions"]
            else:
                db.add(Role(**role_data))
        db.commit()

        print("Garantindo tamanhos iniciais...")
        for size_data in SIZES:
            exists = (
                db.query(Size)
                .filter(Size.name == size_data["name"], Size.size_type == size_data["size_type"])
                .first()
            )
            if not exists:
                db.add(Size(**size_data))
        db.commit()

        print("Garantindo armarios fisicos...")
        existing_numbers = {row.armario_number for row in db.query(Armario).all()}
        for number in range(1, 41):
            if number not in existing_numbers:
                db.add(Armario(armario_number=number, status="DISPONIVEL"))
        db.commit()

        print("Seed concluido.")
    except Exception as exc:
        print(f"Erro ao fazer seed: {exc}")
        db.rollback()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    seed_database()
