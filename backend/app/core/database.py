import logging
from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker
from app.core.config import settings

logger = logging.getLogger(__name__)

DATABASE_URL = settings.SQLALCHEMY_DATABASE_URI

try:
    engine = create_engine(
        DATABASE_URL,
        pool_pre_ping=True,
        pool_size=10,
        max_overflow=20,
    )
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
except Exception as e:
    logger.warning(f"Failed to initialize database engine: {e}")
    engine = None
    SessionLocal = None

Base = declarative_base()


def get_db():
    """FastAPI dependency for obtaining database sessions."""
    if SessionLocal is None:
        raise RuntimeError("Database engine is not configured or reachable.")
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
