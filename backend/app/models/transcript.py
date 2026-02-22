from sqlalchemy import Column, String, Text, DateTime, Float, Integer, JSON
from sqlalchemy.dialects.postgresql import UUID
from app.db.session import Base
from datetime import datetime, timezone
import uuid
import os

# Detect if we are using SQLite (testing)
IS_SQLITE = os.getenv("DATABASE_URL", "").startswith("sqlite")

# Only import ARRAY for PostgreSQL
if not IS_SQLITE:
    from sqlalchemy import ARRAY

class Transcript(Base):
    __tablename__ = "transcripts"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(String, nullable=False)
    text_content = Column(Text, nullable=False)
    embedding = Column(JSON if IS_SQLITE else ARRAY(Float), nullable=False)  # pgvector embedding
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))
