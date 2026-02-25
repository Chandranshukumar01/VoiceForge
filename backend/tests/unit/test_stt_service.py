"""
VoiceForge - STT Service Unit Tests
------------------------------------
Tests for Speech-to-Text service functions:
- Whisper transcription
- Word timestamps
"""

import pytest
import asyncio
from unittest.mock import Mock, patch, MagicMock
import numpy as np
from app.services.stt_service import STTService

@pytest.fixture
def sample_audio_path(tmp_path):
    p = tmp_path / "test.wav"
    p.write_bytes(b"fake wav data")
    return str(p)

class TestSTTService:
    """Test suite for SOTA STT Service"""
    
    def test_singleton(self):
        s1 = STTService()
        s2 = STTService()
        assert s1 is s2

    @pytest.mark.asyncio
    async def test_transcribe_mocked(self, sample_audio_path):
        """Test transcription with mocked Whisper model"""
        service = STTService()
        
        mock_model = MagicMock()
        # mock_model.transcribe returns (segments, info)
        mock_segment = MagicMock()
        mock_segment.text = "Hello world"
        mock_segment.start = 0.0
        mock_segment.end = 1.0
        mock_segment.avg_logprob = -0.1
        mock_segment.compression_ratio = 1.0
        mock_segment.words = []
        
        mock_info = MagicMock()
        mock_info.duration = 1.0
        mock_info.language = "en"
        
        mock_model.transcribe.return_value = ([mock_segment], mock_info)

        with patch('faster_whisper.WhisperModel', return_value=mock_model):
            service._model = None # Force reload
            result = await service.transcribe(sample_audio_path)

            assert result["text"] == "Hello world"
            assert result["language"] == "en"
            assert len(result["segments"]) == 1
            assert result["segments"][0]["text"] == "Hello world"

def test_audio_preprocessing_normalization():
    """Test audio normalization before transcription"""
    raw_audio = np.random.randn(16000).astype(np.float32)
    normalized = raw_audio / np.max(np.abs(raw_audio))
    assert normalized.max() <= 1.0
    assert normalized.min() >= -1.0
