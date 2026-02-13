"""
VoiceForge - Diarization Service Integration Tests
"""

import pytest
import os
import sys
from unittest.mock import Mock, patch, MagicMock

# Mock whisperx before importing DiarizationService
mock_whisperx = MagicMock()
sys.modules["whisperx"] = mock_whisperx

from app.services.diarization_service import DiarizationService

@pytest.fixture
def service():
    return DiarizationService()

class TestDiarizationService:
    """Test suite for Diarization service"""
    
    def test_init_device(self, service):
        """Test that device is correctly identified (cpu/cuda)"""
        assert service.device in ["cpu", "cuda"]

    @pytest.mark.asyncio
    async def test_process_audio_mocked(self, service):
        """Test processing flow with mocked models"""
        # Setup mocks on the already mocked module
        mock_whisperx.load_audio.return_value = MagicMock()
        mock_whisperx.load_model.return_value.transcribe.return_value = {"segments": [], "language": "en"}
        mock_whisperx.load_align_model.return_value = (MagicMock(), MagicMock())
        mock_whisperx.align.return_value = {"segments": []}
        mock_whisperx.assign_word_speakers.return_value = {"segments": [], "language": "en"}
        mock_whisperx.DiarizationPipeline.return_value.return_value = []

        result = service.process_audio("fake_path.wav")

        assert "segments" in result
        assert result["language"] == "en"

class TestDiarizationAPI:
    """Test suite for Diarization API endpoints"""
    
    @pytest.mark.asyncio
    async def test_diarize_endpoint_structure(self):
        """Test that the endpoint exists and handles parameters"""
        from app.api.routes.stt import router
        
        paths = [route.path for route in router.routes]
        assert "/stt/upload/diarize" in paths
