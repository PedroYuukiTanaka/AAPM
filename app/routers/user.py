from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import AuditLog, Role, User
from app.schemas.role import RoleResponse
from app.schemas.user import UserCreate, UserResponse, UserUpdate
from app.services.auth_service import AuthService
from app.utils.auth import get_password_hash
from app.utils.dependencies import get_current_user


router = APIRouter(prefix="/users", tags=["users"])


def _require_manager(current_user: User) -> None:
    if current_user.role.name not in ["ADMIN", "MANAGER"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Insufficient permissions",
        )


def _audit_user(
    db: Session,
    actor_id: str,
    entity_id: str,
    action: str,
    old_values: dict | None,
    new_values: dict | None,
) -> None:
    db.add(
        AuditLog(
            user_id=actor_id,
            entity_type="USER",
            entity_id=entity_id,
            action=action,
            old_values=old_values,
            new_values=new_values,
        )
    )


def _snapshot(user: User) -> dict:
    return {
        "email": user.email,
        "full_name": user.full_name,
        "phone": user.phone,
        "role_id": user.role_id,
        "role": user.role.name if user.role else None,
        "is_active": user.is_active,
    }


@router.get("/roles", response_model=List[RoleResponse])
def list_roles(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    _require_manager(current_user)
    return db.query(Role).order_by(Role.name.asc()).all()


@router.get("/", response_model=List[UserResponse])
def list_users(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    _require_manager(current_user)
    return db.query(User).order_by(User.full_name.asc()).all()


@router.post("/", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def create_user(
    user: UserCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    _require_manager(current_user)
    db_user = AuthService.create_user(db, user, role_id=user.role_id)
    _audit_user(db, current_user.id, db_user.id, "CREATE", None, _snapshot(db_user))
    db.commit()
    db.refresh(db_user)
    return db_user


@router.put("/{user_id}", response_model=UserResponse)
def update_user(
    user_id: str,
    payload: UserUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    _require_manager(current_user)
    db_user = db.query(User).filter(User.id == user_id).first()
    if not db_user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

    old_values = _snapshot(db_user)
    data = payload.model_dump(exclude_unset=True)

    if "email" in data:
        duplicate = db.query(User).filter(User.email == data["email"], User.id != user_id).first()
        if duplicate:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Email already registered")
        db_user.email = data["email"]
    if "full_name" in data:
        db_user.full_name = data["full_name"]
    if "phone" in data:
        db_user.phone = data["phone"]
    if "role_id" in data:
        role = db.query(Role).filter(Role.id == data["role_id"]).first()
        if not role:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Role not found")
        db_user.role_id = data["role_id"]
    if "is_active" in data:
        db_user.is_active = data["is_active"]

    _audit_user(db, current_user.id, db_user.id, "UPDATE", old_values, _snapshot(db_user))
    db.commit()
    db.refresh(db_user)
    return db_user


@router.put("/{user_id}/password", response_model=UserResponse)
def update_user_password(
    user_id: str,
    payload: dict,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    _require_manager(current_user)
    password = payload.get("password")
    if not password or len(password) < 6:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Password must have at least 6 characters",
        )

    db_user = db.query(User).filter(User.id == user_id).first()
    if not db_user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

    db_user.password_hash = get_password_hash(password)
    _audit_user(db, current_user.id, db_user.id, "PASSWORD_UPDATE", None, {"email": db_user.email})
    db.commit()
    db.refresh(db_user)
    return db_user


@router.delete("/{user_id}", response_model=UserResponse)
def deactivate_user(
    user_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    _require_manager(current_user)
    if user_id == current_user.id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="You cannot deactivate your own account",
        )

    db_user = db.query(User).filter(User.id == user_id).first()
    if not db_user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

    old_values = _snapshot(db_user)
    db_user.is_active = False
    _audit_user(db, current_user.id, db_user.id, "DEACTIVATE", old_values, _snapshot(db_user))
    db.commit()
    db.refresh(db_user)
    return db_user
