from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from app.core.config import get_settings

settings = get_settings()

# Production-grade connection pooling configuration
engine = create_engine(
    settings.database_url,
    pool_size=10,              # Base pool size
    max_overflow=20,         # Additional connections when pool exhausted
    pool_pre_ping=True,      # Verify connections before use (handles stale connections)
    pool_recycle=3600,       # Recycle connections after 1 hour
    pool_timeout=30,         # Wait up to 30s for available connection
    echo=settings.debug      # Log SQL only in debug mode
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
