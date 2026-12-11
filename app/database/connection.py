from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.core.config import settings
from app.database.base import Base

#get database URL  from environment configuaration
DATABASE_URL = settings.DATABASE_URL

#support postgresql URL format
if DATABASE_URL.startswith("postgres://"):
    DATABASE_URL = DATABASE_URL.replace(
        "postgres://",
        "postgresql://",
        1
    )

#create SQLAlchemy engine
engine = create_engine(
    settings.DATABASE_URL,
    echo=settings.DEBUG,
    pool_pre_ping=True
)

#create a local session
SessionLocal = sessionmaker(bind=engine,autocommit=False,autoflush=False)

#database dependency
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def create_database_tables():
    #import all models before creating tables
    import app.database.models
    Base.metadata.create_all(bind=engine)
    print("Tabel created")        