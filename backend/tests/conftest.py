"""
Test configuration for Python 3.12 - Uses REAL packages instead of mocking.
This works because nltk, textblob, sumy, slowapi are all properly installed.
"""
import sys
import types
from unittest.mock import MagicMock

# Only mock AI/ML heavy libraries that aren't needed for core tests
# DO NOT mock nltk, textblob, sumy, slowapi - they're installed and working!

def create_module(name):
    """Create a MagicMock module compliant with Python 3.12 and torch._dynamo"""
    import importlib.machinery
    mock_mod = MagicMock()
    mock_mod.__name__ = name
    mock_mod.__path__ = []
    # FIX: Provide a valid ModuleSpec to satisfy torch._dynamo and importlib
    mock_mod.__spec__ = importlib.machinery.ModuleSpec(name, None, origin=None)
    mock_mod.__loader__ = None
    mock_mod.__file__ = f"<mocked_{name}>"
    
    # Allow arbitrary attribute access to return more mocks (for 'from ... import ...')
    # MagicMock does this by default, but we ensure it doesn't break the module attributes
    return mock_mod

# Mock only heavy AI/ML libraries (not needed for unit tests)
# NOTE: torch, torchvision are now installed for real - don't mock them!
MOCK_MODULES = [
    'transformers', 'transformers.configuration_utils', 'transformers.models',
    'whisper', 'faster_whisper', 'whisperx',
    'cv2', 'mediapipe',
    'scipy', 'scipy.stats', 'sklearn', 'sklearn.metrics',
    'pydub', 'pydub.AudioSegment',
    'soundfile',
    'presidio_analyzer', 'presidio_anonymizer',
    'edge_tts',
    'kokoro', 'ollama', 'coqui_tts',
    'pyannote_audio', 'demucs', 'noisereduce', 'speechbrain',
    'opentelemetry', 'opentelemetry.trace', 'opentelemetry.sdk', 
    'opentelemetry.sdk.trace', 'opentelemetry.sdk.resources', 'opentelemetry.sdk.trace.export',
    'opentelemetry.instrumentation', 'opentelemetry.instrumentation.fastapi',
    'opentelemetry.instrumentation.sqlalchemy', 'opentelemetry.instrumentation.redis',
    'opentelemetry.instrumentation.requests', 'opentelemetry.exporter',
    'opentelemetry.exporter.otlp', 'opentelemetry.exporter.otlp.proto',
    'opentelemetry.exporter.otlp.proto.grpc', 'opentelemetry.exporter.otlp.proto.grpc.trace_exporter',
    'sentence_transformers', 'sentence_transformers.SentenceTransformer',
]

for mod_name in MOCK_MODULES:
    if mod_name not in sys.modules:
        mod = create_module(mod_name)
        
        # Enhanced pydub mock to prevent FileNotFoundError in tests
        if mod_name == 'pydub':
            def export_side_effect(out_path, *a, **k):
                import os
                # Ensure directory exists
                parent = os.path.dirname(os.path.abspath(out_path))
                if parent:
                    os.makedirs(parent, exist_ok=True)
                with open(out_path, 'wb') as f:
                    f.write(b"mock audio content")
                return out_path

            def mock_segment(*args, **kwargs):
                s = MagicMock()
                s.export.side_effect = export_side_effect
                s.__getitem__ = MagicMock(return_value=s)
                s.__add__ = MagicMock(return_value=s)
                s.__iadd__ = MagicMock(return_value=s)
                s.__len__ = MagicMock(return_value=1000)
                return s
            
            # Create a shared segment mock that all factory methods return
            _shared_seg = mock_segment()
            
            mod.AudioSegment = MagicMock()
            mod.AudioSegment.from_file.return_value = _shared_seg
            mod.AudioSegment.empty.return_value = _shared_seg
            mod.AudioSegment.from_wav.return_value = _shared_seg
            mod.AudioSegment.from_mp3.return_value = _shared_seg

        if mod_name == 'sentence_transformers':
            mock_encoder = MagicMock()
            # Ensure encode returns something with .tolist()
            mock_encoder.encode.return_value = MagicMock(tolist=lambda: [0.1]*384)
            mod.SentenceTransformer.return_value = mock_encoder

        sys.modules[mod_name] = mod

# Special handling for torch.nn - needs Module class (torch is installed, but still mock for tests)
# sys.modules['torch.nn'] = create_module('torch.nn')
# sys.modules['torch.nn'].Module = type('Module', (), {})

# Add torch.nn.functional (torch is installed)
# sys.modules['torch.nn.functional'] = create_module('torch.nn.functional')

# Add torch.Tensor and torch.no_grad (torch is installed)
# sys.modules['torch'].Tensor = type('Tensor', (), {})
# sys.modules['torch'].no_grad = lambda: MagicMock()

# Set environment variables
import os
os.environ["DATABASE_URL"] = "sqlite:///./test.db"
os.environ["SECRET_KEY"] = "testsecretkey"
os.environ["ALGORITHM"] = "HS256"

# Import app modules
import pytest
from typing import Generator
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.pool import StaticPool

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
