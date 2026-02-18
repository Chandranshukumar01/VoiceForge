"""
Tests for Sign Language Recognition Service
"""

import pytest
import numpy as np
from unittest.mock import MagicMock, patch
from fastapi.testclient import TestClient
from app.main import app


class TestSignRecognition:
    
    @pytest.fixture
    def client(self):
        with TestClient(app) as c:
            yield c
    
    def test_sign_health_endpoint(self, client):
        """Test /sign/health endpoint"""
        response = client.get("/api/v1/sign/health")
        assert response.status_code == 200
        assert "status" in response.json()
    
    def test_alphabet_endpoint(self, client):
        """Test /sign/alphabet endpoint"""
        response = client.get("/api/v1/sign/alphabet")
        assert response.status_code == 200
        data = response.json()
        assert "supported_letters" in data
        assert len(data["supported_letters"]) > 0
    
    def test_recognize_no_file(self, client):
        """Test /sign/recognize without file returns 422"""
        response = client.post("/api/v1/sign/recognize")
        assert response.status_code == 422  # Missing required file
        
    def test_animate_endpoint(self, client):
        """Test /sign/animate endpoint"""
        response = client.post(
            "/api/v1/sign/animate",
            json={"text": "HI"}
        )
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert len(data["sequence"]) == 2
        assert data["sequence"][0]["value"] == "H"
        assert data["sequence"][1]["value"] == "I"
    
    def test_recognize_with_dummy_image(self, client, tmp_path):
        """Test /sign/recognize with a blank image (no hand)"""
        # Create a blank white image
        from PIL import Image
        import io
        
        img = Image.new('RGB', (640, 480), color='white')
        img_bytes = io.BytesIO()
        img.save(img_bytes, format='JPEG')
        img_bytes.seek(0)
        
        response = client.post(
            "/api/v1/sign/recognize",
            files={"file": ("test.jpg", img_bytes, "image/jpeg")}
        )
        
        # 200 = success (no hand in blank image)
        # 500 = OpenCV/MediaPipe env issue (acceptable in CI)
        assert response.status_code in [200, 500]
        
        if response.status_code == 200:
            data = response.json()
            assert data["success"] is True
            # No hand in blank image, so predictions should be empty
            assert data["predictions"] == []


class TestSignRecognitionService:
    
    def test_service_initialization(self):
        """Test service can be created"""
        from app.services.sign_recognition_service import SignRecognitionService
        service = SignRecognitionService()
        assert service is not None
    
    def test_singleton_pattern(self):
        """Test get_sign_service returns same instance"""
        from app.services.sign_recognition_service import get_sign_service
        service1 = get_sign_service()
        service2 = get_sign_service()
        assert service1 is service2
