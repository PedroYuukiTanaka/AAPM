import os

from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.database import Session
from app.routers import armario, audit, auth, notification, product, product_category, report, size, user
from app.services.product_category_service import ProductCategoryService


load_dotenv()

app = FastAPI(
    title=os.getenv("APP_NAME", "AAPM - Sistema de Gerenciamento de Estoque e Armários"),
    description="API para gerenciamento de estoque, armários, usuários, configurações e notificações",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(product_category.router)
app.include_router(product.router)
app.include_router(size.router)
app.include_router(armario.router)
app.include_router(notification.router)
app.include_router(report.router)
app.include_router(audit.router)
app.include_router(user.router)


@app.on_event("startup")
def ensure_default_product_categories():
    db = Session()
    try:
        ProductCategoryService.ensure_defaults(db)
    finally:
        db.close()


@app.get("/")
def read_root():
    return {
        "message": "Bem-vindo ao AAPM",
        "version": "1.0.0",
        "docs": "/docs",
        "redoc": "/redoc",
    }


@app.get("/health")
def health_check():
    return {"status": "healthy"}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
    )
