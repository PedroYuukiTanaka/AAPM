from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import User
from app.schemas.size import SizeCreate, SizeUpdate, SizeResponse
from app.services.size_service import SizeService
from app.utils.dependencies import get_current_user
from typing import List

router = APIRouter(prefix="/sizes", tags=["sizes"])


@router.post("/", response_model=SizeResponse, status_code=status.HTTP_201_CREATED)
def create_size(
    size: SizeCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Cria novo tamanho (Admin/Manager)"""
    if current_user.role.name not in ["ADMIN", "MANAGER"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Insufficient permissions"
        )
    
    try:
        db_size = SizeService.create_size(db, size, current_user.id)
        return db_size
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.get("/", response_model=List[SizeResponse])
def list_sizes(
    size_type: str = Query(None),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Lista tamanhos"""
    sizes = SizeService.list_sizes(db, size_type)
    return sizes[skip:skip + limit]


@router.get("/{size_id}", response_model=SizeResponse)
def get_size(
    size_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Obtém detalhes de um tamanho"""
    size = SizeService.get_size(db, size_id)
    
    if not size:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Size not found"
        )
    
    return size


@router.put("/{size_id}", response_model=SizeResponse)
def update_size(
    size_id: str,
    size_update: SizeUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Atualiza tamanho (Admin/Manager)"""
    if current_user.role.name not in ["ADMIN", "MANAGER"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Insufficient permissions"
        )
    
    try:
        size = SizeService.update_size(db, size_id, size_update, current_user.id)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc))
    
    if not size:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Size not found"
        )
    
    return size


@router.delete("/{size_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_size(
    size_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Deleta tamanho (Admin/Manager)"""
    if current_user.role.name not in ["ADMIN", "MANAGER"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Insufficient permissions"
        )
    
    success = SizeService.delete_size(db, size_id, current_user.id)
    
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Size not found"
        )
