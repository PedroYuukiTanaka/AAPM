from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker
from dotenv import load_dotenv
import os

# Carregar as variáveis de ambiente do arquivo .env
load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})

Session = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

# Função de conexão 
def get_db():
    db = Session()
    try:
        yield db
    finally:
        db.close()

# Importar todos os modelos para que eles sejam registrados no Base
from app.models import (  # noqa: E402, F401
    User,
    Role,
    Product,
    ProductCategory,
    ProductSale,
    Size,
    ProductSize,
    Armario,
    ArmarioRent,
    Notification,
    AuditLog,
    SystemConfig,
)
