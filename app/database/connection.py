from sqlalchemy import create_engine
from sqlalchemy.engine import make_url
from sqlalchemy.orm import sessionmaker

from app.core.config import settings
from app.database.base import Base

# Read database URL
DATABASE_URL = settings.DATABASE_URL

# Normalize PostgreSQL URL
if DATABASE_URL.startswith("postgres://"):
    DATABASE_URL = DATABASE_URL.replace(
        "postgres://",
        "postgresql://",
        1
    )

url = make_url(DATABASE_URL)

# Force Psycopg 2 driver
if url.drivername in (
    "postgresql",
    "postgresql+psycopg",
    "postgresql+psycopg2"
):
    url = url.set(drivername="postgresql+psycopg2")

print("Database driver:", url.drivername)

# Create engine
engine = create_engine(
    url,
    echo=settings.DEBUG,
    pool_pre_ping=True
)

SessionLocal = sessionmaker(
    bind=engine,
    autocommit=False,
    autoflush=False
)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def create_database_tables():
    import app.database.models

    Base.metadata.create_all(bind=engine)
    print("Tables created")