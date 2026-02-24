import pytest
from datetime import datetime, timezone, timedelta
from uuid import uuid4
from fastapi.testclient import TestClient
from unittest.mock import MagicMock
from app.main import app
from app.core.auth import get_current_user
from app.db.session import get_db

client = TestClient(app)

# Helper for a dummy user
mock_user = MagicMock(id="123e4567-e89b-12d3-a456-426614174000")

@pytest.fixture
def mock_auth():
    app.dependency_overrides[get_current_user] = lambda: mock_user
    yield
    app.dependency_overrides = {}

def test_sync_push_new_record(mock_auth):
    record_id = uuid4()
    client_time = datetime.now(timezone.utc)
    
    # Mock DB for new record
    mock_db = MagicMock()
    mock_db.query.return_value.filter.return_value.first.return_value = None
    app.dependency_overrides[get_db] = lambda: mock_db
    
    response = client.post(
        "/api/v1/sync/push",
        json={
            "records": [
                {
                    "id": str(record_id),
                    "type": "transcript",
                    "data": {"text_content": "New offline transcript"},
                    "client_updated_at": client_time.isoformat()
                }
            ]
        }
    )
    
    assert response.status_code == 200
    assert response.json()["results"]["success"] == 1
    mock_db.add.assert_called_once()
    mock_db.commit.assert_called_once()

def test_sync_push_lww_conflict(mock_auth):
    record_id = uuid4()
    server_time = datetime.now(timezone.utc)
    client_time_old = server_time - timedelta(minutes=10)
    
    # Mock existing record with a newer server timestamp
    existing_record = MagicMock()
    existing_record.updated_at = server_time
    
    mock_db = MagicMock()
    mock_db.query.return_value.filter.return_value.first.return_value = existing_record
    app.dependency_overrides[get_db] = lambda: mock_db
    
    response = client.post(
        "/api/v1/sync/push",
        json={
            "records": [
                {
                    "id": str(record_id),
                    "type": "transcript",
                    "data": {"text_content": "Old client edit"},
                    "client_updated_at": client_time_old.isoformat()
                }
            ]
        }
    )
    
    assert response.status_code == 200
    assert response.json()["results"]["conflicts_ignored"] == 1
    assert response.json()["results"]["success"] == 0

def test_sync_pull(mock_auth):
    mock_db = MagicMock()
    mock_record = MagicMock(id=uuid4(), text_content="Test pull", embedding=[], updated_at=datetime.now(timezone.utc))
    
    # Ensure chained filters return the same query object
    mock_query = mock_db.query.return_value
    mock_filter = mock_query.filter.return_value
    mock_filter.filter.return_value = mock_filter # handle second filter
    mock_filter.all.return_value = [mock_record]
    
    app.dependency_overrides[get_db] = lambda: mock_db
    
    response = client.post(
        "/api/v1/sync/pull",
        json={"last_sync_at": (datetime.now(timezone.utc) - timedelta(days=1)).isoformat()}
    )
    
    assert response.status_code == 200
    assert len(response.json()["records"]) == 1
    assert response.json()["records"][0]["data"]["text_content"] == "Test pull"
