
import os

# Set env vars BEFORE importing app settings
os.environ["DATABASE_URL"] = "sqlite:///./test.db"
os.environ["SECRET_KEY"] = "testsecretkey"
os.environ["ALGORITHM"] = "HS256"

import pytest
from typing import Generator
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.pool import StaticPool

import sys
print(f"DEBUG: sys.path: {sys.path}")

# Mock problematic imports to avoid dependency issues
import unittest.mock as mock
sys.modules['pydub'] = mock.MagicMock()
sys.modules['pydub.AudioSegment'] = mock.MagicMock()
sys.modules['pydub.utils'] = mock.MagicMock()
sys.modules['pyaudioop'] = mock.MagicMock()
sys.modules['cv2'] = mock.MagicMock()
sys.modules['mediapipe'] = mock.MagicMock()
sys.modules['torch'] = mock.MagicMock()
sys.modules['torchvision'] = mock.MagicMock()
sys.modules['transformers'] = mock.MagicMock()
sys.modules['whisper'] = mock.MagicMock()
sys.modules['faster_whisper'] = mock.MagicMock()
sys.modules['edge_tts'] = mock.MagicMock()
sys.modules['sentence_transformers'] = mock.MagicMock()
sys.modules['ollama'] = mock.MagicMock()
sys.modules['coqui_tts'] = mock.MagicMock()
sys.modules['kokoro'] = mock.MagicMock()
sys.modules['pyannote_audio'] = mock.MagicMock()
sys.modules['demucs'] = mock.MagicMock()
sys.modules['noisereduce'] = mock.MagicMock()
sys.modules['speechbrain'] = mock.MagicMock()
sys.modules['presidio_analyzer'] = mock.MagicMock()
sys.modules['presidio_anonymizer'] = mock.MagicMock()
from app.main import app
from app.db.session import Base, get_db
from app.core.config import get_settings

# Ensure settings are loaded with env vars overrides
get_settings.cache_clear()

# Use in-memory SQLite for testing
SQLALCHEMY_DATABASE_URL = "sqlite:///./test.db"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)

TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

@pytest.fixture(scope="session")
def db_engine():
    Base.metadata.create_all(bind=engine)
    yield engine
    Base.metadata.drop_all(bind=engine)

@pytest.fixture(scope="function")
def db(db_engine) -> Generator[Session, None, None]:
    connection = db_engine.connect()
    transaction = connection.begin()
    session = TestingSessionLocal(bind=connection)
    yield session
    session.close()
    transaction.rollback()
    connection.close()

@pytest.fixture(scope="function")
def client(db) -> Generator[TestClient, None, None]:
    def override_get_db():
        try:
            yield db
        finally:
            pass
            
    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()
