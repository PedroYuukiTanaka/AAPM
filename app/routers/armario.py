from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import Armario, User
from app.schemas.armario import ArmarioCreate, ArmarioUpdate, ArmarioResponse, ArmarioListResponse
from app.services.armario_service import ArmarioService
from app.utils.dependencies import get_current_user
from typing import List
from pydantic import BaseModel, Field

router = APIRouter(prefix="/armarios", tags=["armarios"])


class ArmarioCountUpdate(BaseModel):
    total: int = Field(..., ge=1, le=500)


@router.post("/", response_model=ArmarioResponse, status_code=status.HTTP_201_CREATED)
def create_armario(
    armario: ArmarioCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Cria novo armário (apenas Admin/Manager)"""
    if current_user.role.name not in ["ADMIN", "MANAGER"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Insufficient permissions"
        )
    
    try:
        db_armario = ArmarioService.create_armario(db, armario, current_user.id)
        return db_armario
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.get("/", response_model=List[ArmarioListResponse])
def list_armarios(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    status_filter: str = Query(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Lista todos os armários"""
    query = db.query(Armario)
    
    if status_filter:
        query = query.filter(Armario.status == status_filter)
    
    ArmarioService.check_expiring_armarios(db)
    armarios = query.order_by(Armario.armario_number.asc()).offset(skip).limit(limit).all()
    return armarios


@router.get("/config/count")
def get_armario_count(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if current_user.role.name not in ["ADMIN", "MANAGER"]:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Insufficient permissions")
    total = db.query(Armario).count()
    occupied = db.query(Armario).filter(Armario.status == "EM_USO").count()
    return {
        "total": total,
        "available": total - occupied,
        "occupied": occupied,
    }


@router.put("/config/count")
def update_armario_count(
    payload: ArmarioCountUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if current_user.role.name not in ["ADMIN", "MANAGER"]:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Insufficient permissions")
    try:
        return ArmarioService.set_armario_count(db, payload.total, current_user.id)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc))


@router.get("/{armario_id}", response_model=ArmarioResponse)
def get_armario(
    armario_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Obtém detalhes de um armário"""
    armario = ArmarioService.get_armario(db, armario_id)
    
    if not armario:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Armario not found"
        )
    
    return armario


@router.put("/{armario_id}", response_model=ArmarioResponse)
def update_armario(
    armario_id: str,
    armario_update: ArmarioUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Atualiza armário (apenas Admin/Manager)"""
    if current_user.role.name not in ["ADMIN", "MANAGER"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Insufficient permissions"
        )
    
    armario = ArmarioService.update_armario(db, armario_id, armario_update, current_user.id)
    
    if not armario:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Armario not found"
        )
    
    return armario


@router.delete("/{armario_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_armario(
    armario_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Deleta armário (apenas Admin)"""
    if current_user.role.name not in ["ADMIN", "MANAGER"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Insufficient permissions"
        )
    
    success = ArmarioService.delete_armario(db, armario_id, current_user.id)
    
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Armario not found"
        )


@router.post("/{armario_id}/rent", response_model=ArmarioResponse)
def rent_armario(
    armario_id: str,
    armario_data: ArmarioCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Aluga um armário (apenas Admin/Manager)"""
    if current_user.role.name not in ["ADMIN", "MANAGER"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Insufficient permissions"
        )
    
    try:
        armario = ArmarioService.rent_armario(db, armario_id, current_user.id, armario_data)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc))
    
    if not armario:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Armario not found"
        )
    
    return armario


@router.post("/{armario_id}/release", response_model=ArmarioResponse)
def release_armario(
    armario_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Libera um armário (apenas Admin/Manager)"""
    if current_user.role.name not in ["ADMIN", "MANAGER"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Insufficient permissions"
        )
    
    armario = ArmarioService.release_armario(db, armario_id, current_user.id)
    
    if not armario:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Armario not found"
        )
    
    return armario
