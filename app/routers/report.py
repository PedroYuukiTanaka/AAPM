from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy import func
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import Armario, ArmarioRent, AuditLog, Product, ProductSale, User
from app.utils.dependencies import get_current_user
from typing import List
from datetime import date, datetime, timedelta

router = APIRouter(prefix="/reports", tags=["reports"])


def _last_months(count: int = 6):
    today = datetime.now().date()
    months = []
    for index in range(count - 1, -1, -1):
        month = today.month - index
        year = today.year
        while month <= 0:
            month += 12
            year -= 1
        months.append((year, month, f"{month:02d}/{year}"))
    return months


def _date_buckets(period: str):
    today = datetime.now().date()

    if period == "daily":
        return [
            {
                "start": today - timedelta(days=index),
                "end": today - timedelta(days=index),
                "label": (today - timedelta(days=index)).strftime("%d/%m"),
            }
            for index in range(6, -1, -1)
        ]

    if period == "weekly":
        current_week_start = today - timedelta(days=today.weekday())
        buckets = []
        for index in range(5, -1, -1):
            start = current_week_start - timedelta(weeks=index)
            end = start + timedelta(days=6)
            buckets.append({"start": start, "end": end, "label": f"{start.strftime('%d/%m')} - {end.strftime('%d/%m')}"})
        return buckets

    if period == "annual":
        return [
            {
                "start": date(today.year - index, 1, 1),
                "end": date(today.year - index, 12, 31),
                "label": str(today.year - index),
            }
            for index in range(4, -1, -1)
        ]

    buckets = []
    for year, month, label in _last_months(6):
        next_month = date(year + (1 if month == 12 else 0), 1 if month == 12 else month + 1, 1)
        start = date(year, month, 1)
        buckets.append({"start": start, "end": next_month - timedelta(days=1), "label": label})
    return buckets


@router.get("/dashboard-summary")
def get_dashboard_summary(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Obtém resumo do dashboard"""
    if current_user.role.name not in ["ADMIN", "MANAGER"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Insufficient permissions"
        )
    
    # Total de produtos
    total_products = db.query(Product).count()
    
    # Produtos em alerta
    alert_products = db.query(Product).filter(
        Product.stock_level.in_(["ATENCAO", "CRITICO", "URGENTE"])
    ).count()
    
    # Armários
    available_armarios = db.query(Armario).filter(Armario.status == "DISPONIVEL").count()
    total_armarios = db.query(Armario).count()
    
    total_sales = db.query(func.sum(ProductSale.total_price)).scalar() or 0
    
    total_purchases = db.query(Product).with_entities(
        __import__('sqlalchemy', fromlist=['func']).func.sum(
            Product.purchase_price * Product.current_quantity
        )
    ).scalar() or 0

    total_locker_rentals = sum(
        float(row.rental_price or 0)
        for row in db.query(ArmarioRent).all()
    )
    
    # Armários vencendo em 7 dias
    next_week = datetime.now().date() + timedelta(days=7)
    expiring_armarios = db.query(Armario).filter(
        Armario.expiration_date <= next_week,
        Armario.status == "EM_USO"
    ).count()
    
    return {
        "total_products": total_products,
        "alert_products": alert_products,
        "available_armarios": available_armarios,
        "total_armarios": total_armarios,
        "expiring_armarios": expiring_armarios,
        "total_sales": float(total_sales),
        "total_purchases": float(total_purchases),
        "total_locker_rentals": total_locker_rentals,
    }


@router.get("/earnings-line")
def get_earnings_line(
    source: str = Query("all", pattern="^(all|items|lockers)$"),
    period: str = Query("monthly", pattern="^(daily|weekly|monthly|annual)$"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    if current_user.role.name not in ["ADMIN", "MANAGER"]:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Insufficient permissions")

    points = []
    for bucket in _date_buckets(period):
        items_value = 0
        lockers_value = 0

        if source in ["all", "items"]:
            items = [
                sale
                for sale in db.query(ProductSale).all()
                if sale.created_at and bucket["start"] <= sale.created_at.date() <= bucket["end"]
            ]
            items_value = sum(float(sale.total_price or 0) for sale in items)

        if source in ["all", "lockers"]:
            rents = [
                rent
                for rent in db.query(ArmarioRent).all()
                if rent.created_at and bucket["start"] <= rent.created_at.date() <= bucket["end"]
            ]
            lockers_value = sum(float(rent.rental_price or 0) for rent in rents)

        points.append({
            "label": bucket["label"],
            "items": items_value,
            "lockers": lockers_value,
            "total": items_value + lockers_value,
        })

    return {
        "source": source,
        "period": period,
        "points": points,
    }


@router.get("/top-products")
def get_top_products(
    limit: int = Query(100, ge=1, le=500),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if current_user.role.name not in ["ADMIN", "MANAGER"]:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Insufficient permissions")

    products = db.query(Product).all()
    ranked = sorted(
        products,
        key=lambda item: (
            item.sold_quantity or 0,
            float(item.sale_price or 0) * (item.sold_quantity or 0),
        ),
        reverse=True,
    )
    return [
        {
            "id": item.id,
            "name": item.name,
            "type": item.type,
            "size_summary": item.size_summary,
            "sold_quantity": item.sold_quantity or 0,
            "sales_value": float(item.sale_price or 0) * (item.sold_quantity or 0),
        }
        for item in ranked[:limit]
    ]


@router.get("/products-by-stock-level")
def get_products_by_stock_level(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Obtém produtos agrupados por nível de estoque"""
    if current_user.role.name not in ["ADMIN", "MANAGER"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Insufficient permissions"
        )
    
    levels = ["NORMAL", "ATENCAO", "CRITICO", "URGENTE"]
    result = {}
    
    for level in levels:
        products = db.query(Product).filter(Product.stock_level == level).all()
        result[level] = len(products)
    
    return result


@router.get("/products-by-type")
def get_products_by_type(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Obtém quantidade de produtos por tipo"""
    if current_user.role.name not in ["ADMIN", "MANAGER"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Insufficient permissions"
        )
    
    from sqlalchemy import func
    
    results = db.query(
        Product.type,
        func.count(Product.id).label("count")
    ).group_by(Product.type).all()
    
    return {type_name: count for type_name, count in results}


@router.get("/low-stock-products")
def get_low_stock_products(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Lista produtos com estoque baixo"""
    if current_user.role.name not in ["ADMIN", "MANAGER"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Insufficient permissions"
        )
    
    products = db.query(Product).filter(
        Product.stock_level.in_(["ATENCAO", "CRITICO", "URGENTE"])
    ).offset(skip).limit(limit).all()
    
    return products


@router.get("/armario-occupancy")
def get_armario_occupancy(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Obtém taxa de ocupação dos armários"""
    if current_user.role.name not in ["ADMIN", "MANAGER"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Insufficient permissions"
        )
    
    available = db.query(Armario).filter(Armario.status == "DISPONIVEL").count()
    occupied = db.query(Armario).filter(Armario.status == "EM_USO").count()
    total = available + occupied
    
    occupancy_rate = (occupied / total * 100) if total > 0 else 0
    
    return {
        "available": available,
        "occupied": occupied,
        "total": total,
        "occupancy_rate": round(occupancy_rate, 2)
    }


@router.get("/stock")
def get_stock_report(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    if current_user.role.name not in ["ADMIN", "MANAGER"]:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Insufficient permissions")

    products = db.query(Product).order_by(Product.type.asc(), Product.name.asc()).all()
    return [
        {
            "id": item.id,
            "name": item.name,
            "type": item.type,
            "size_summary": item.size_summary,
            "current_quantity": item.current_quantity,
            "minimum_quantity": item.minimum_quantity,
            "sold_quantity": item.sold_quantity,
            "stock_level": item.stock_level,
            "sale_price": float(item.sale_price or 0),
            "purchase_price": float(item.purchase_price or 0),
            "updated_at": item.updated_at,
        }
        for item in products
    ]


@router.get("/financial")
def get_financial_report(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    if current_user.role.name not in ["ADMIN", "MANAGER"]:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Insufficient permissions")

    products = db.query(Product).all()
    total_sales = float(db.query(func.sum(ProductSale.total_price)).scalar() or 0)
    total_purchases = sum(float(item.purchase_price or 0) * (item.current_quantity or 0) for item in products)
    total_locker_rentals = sum(float(item.rental_price or 0) for item in db.query(ArmarioRent).all())
    projected_margin = total_sales - total_purchases
    return {
        "total_sales": total_sales,
        "total_purchases": total_purchases,
        "total_locker_rentals": total_locker_rentals,
        "projected_margin": projected_margin,
        "items": [
            {
                "name": item.name,
                "quantity": item.current_quantity,
                "sold_quantity": item.sold_quantity or 0,
                "sales_value": float(item.sale_price or 0) * (item.sold_quantity or 0),
                "purchase_value": float(item.purchase_price or 0) * (item.current_quantity or 0),
            }
            for item in products
        ],
    }


@router.get("/armario-rents")
def get_armario_rent_history(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    if current_user.role.name not in ["ADMIN", "MANAGER"]:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Insufficient permissions")

    rents = (
        db.query(ArmarioRent)
        .join(Armario)
        .order_by(ArmarioRent.created_at.desc())
        .limit(500)
        .all()
    )
    return [
        {
            "id": rent.id,
            "armario_number": rent.armario.armario_number if rent.armario else None,
            "occupant_name": rent.occupant_name,
            "occupant_email": rent.occupant_email,
            "phone": rent.phone,
            "room": rent.room,
            "description": rent.description,
            "rental_price": float(rent.rental_price or 0),
            "start_date": rent.start_date,
            "end_date": rent.end_date,
            "status": rent.status,
            "created_at": rent.created_at,
        }
        for rent in rents
    ]
