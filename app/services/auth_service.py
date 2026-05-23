from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models import Role, User
from app.schemas.user import UserCreate
from app.utils.auth import get_password_hash


class AuthService:
    @staticmethod
    def create_user(
        db: Session,
        user: UserCreate,
        role_id: str | None = None,
        force_default_role: bool = False,
    ) -> User:
        existing_user = db.query(User).filter(User.email == user.email).first()
        if existing_user:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email already registered",
            )

        selected_role_id = None if force_default_role else (role_id or user.role_id)
        if selected_role_id:
            role = db.query(Role).filter(Role.id == selected_role_id).first()
            if not role:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Role not found",
                )
            selected_role_id = role.id
        else:
            role = db.query(Role).filter(Role.name == "USER").first()
            if not role:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Default USER role not found. Run seed.py first.",
                )
            selected_role_id = role.id

        db_user = User(
            email=user.email,
            password_hash=get_password_hash(user.password),
            full_name=user.full_name,
            phone=user.phone,
            role_id=selected_role_id,
        )
        db.add(db_user)
        db.commit()
        db.refresh(db_user)
        return db_user

    @staticmethod
    def authenticate_user(db: Session, email: str, password: str) -> User | None:
        from app.utils.auth import verify_password

        user = db.query(User).filter(User.email == email).first()
        if not user or not verify_password(password, user.password_hash):
            return None
        return user

    @staticmethod
    def get_user_by_id(db: Session, user_id: str) -> User | None:
        return db.query(User).filter(User.id == user_id).first()

    @staticmethod
    def get_user_by_email(db: Session, email: str) -> User | None:
        return db.query(User).filter(User.email == email).first()
