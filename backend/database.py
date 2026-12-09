"""Conexión a MySQL con SQLAlchemy 2.x (consultas siempre parametrizadas)."""
from sqlalchemy import URL, create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

from config import get_settings

_s = get_settings()

# URL.create escapa correctamente caracteres especiales de la contraseña.
engine = create_engine(
    URL.create(
        "mysql+pymysql",
        username=_s.db_user,
        password=_s.db_password,
        host=_s.db_host,
        port=_s.db_port,
        database=_s.db_name,
        query={"charset": "utf8mb4"},
    ),
    pool_pre_ping=True,
)
SessionLocal = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)


class Base(DeclarativeBase):
    pass


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
