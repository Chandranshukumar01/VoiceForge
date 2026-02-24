import pytest
import time
from fastapi.testclient import TestClient
from unittest.mock import MagicMock
from app.main import app
from app.core.auth import get_current_user
from app.api.routes.presence import _user_presence

client = TestClient(app)

@pytest.fixture(autouse=True)
def clean_presence():
    _user_presence.clear()
    yield
    _user_presence.clear()

def test_heartbeat_success():
    user_id = "123e4567-e89b-12d3-a456-426614174000"
    mock_user = MagicMock(id=user_id)
    app.dependency_overrides[get_current_user] = lambda: mock_user
    
    response = client.post("/api/v1/presence/heartbeat")
    
    assert response.status_code == 200
    assert response.json()["status"] == "success"
    assert user_id in _user_presence

def test_get_online_users():
    _user_presence["user1"] = time.time() # active
    _user_presence["user2"] = time.time() - 120 # expired (2 mins ago)
    
    response = client.get("/api/v1/presence/online")
    
    assert response.status_code == 200
    assert "user1" in response.json()
    assert "user2" not in response.json()
    assert len(response.json()) == 1

def test_online_count():
    _user_presence["user1"] = time.time()
    _user_presence["user2"] = time.time()
    
    response = client.get("/api/v1/presence/count")
    
    assert response.status_code == 200
    assert response.json()["online_count"] == 2
