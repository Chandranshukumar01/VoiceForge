import pytest
from fastapi.testclient import TestClient
from unittest.mock import patch, MagicMock
from app.main import app
from app.api.routes.notify import _device_tokens
from app.core.auth import get_current_user

client = TestClient(app)

@pytest.fixture(autouse=True)
def clean_device_tokens():
    _device_tokens.clear()
    app.dependency_overrides = {}
    yield
    _device_tokens.clear()
    app.dependency_overrides = {}

def test_register_device_token():
    # Mock authentication using dependency_overrides
    mock_user = MagicMock(id="123e4567-e89b-12d3-a456-426614174000")
    app.dependency_overrides[get_current_user] = lambda: mock_user
    
    response = client.post(
        "/api/v1/notify/register",
        json={"token": "test_fcm_token", "device_type": "android"}
    )
    
    assert response.status_code == 200
    assert response.json()["status"] == "success"
    assert "test_fcm_token" in _device_tokens["123e4567-e89b-12d3-a456-426614174000"]

def test_send_notification_success():
    user_id = "123e4567-e89b-12d3-a456-426614174000"
    _device_tokens[user_id].add("test_fcm_token")
    
    mock_user = MagicMock(id=user_id)
    app.dependency_overrides[get_current_user] = lambda: mock_user
    
    response = client.post(
        "/api/v1/notify",
        json={"title": "Test Title", "body": "Test Body"}
    )
    
    assert response.status_code == 200
    assert response.json()["sent_count"] == 1
    assert response.json()["total_tokens"] == 1

def test_send_notification_no_tokens():
    user_id = "123e4567-e89b-12d3-a456-426614174000"
    # No tokens registered
    
    mock_user = MagicMock(id=user_id)
    app.dependency_overrides[get_current_user] = lambda: mock_user
    
    response = client.post(
        "/api/v1/notify",
        json={"title": "Test Title", "body": "Test Body"}
    )
    
    assert response.status_code == 404
    assert "No registered devices" in response.json()["detail"]
