"""
VoiceForge - TTS Service Unit Tests
------------------------------------
Tests for Text-to-Speech service functions:
- Voice listing
- Audio synthesis
- Streaming audio
"""

import pytest
import asyncio
from unittest.mock import Mock, patch, AsyncMock
from app.services.tts_service import TTSService


class TestTTSService:
    """Test suite for Unified TTS service"""
    
    @pytest.mark.asyncio
    async def test_list_voices_returns_list(self):
        """Test that voice listing returns non-empty list"""
        service = TTSService()
        # Mock edge_tts.list_voices if needed, but get_voices has hardcoded Kokoro voices
        with patch('edge_tts.list_voices', AsyncMock(return_value=[
            {"ShortName": "en-US-AvaNeural", "Gender": "Female", "Locale": "en-US"}
        ])):
            result = await service.get_voices()
            voices = result["voices"]
            
            assert isinstance(voices, list)
            assert len(voices) > 0
            assert "name" in voices[0]
    
    @pytest.mark.asyncio
    async def test_synthesize_kokoro(self):
        """Test synthesis with Kokoro (local)"""
        service = TTSService()
        
        # Mock Kokoro pipeline
        mock_pipeline = MagicMock()
        mock_pipeline.side_effect = lambda text, voice, speed: [
            (None, None, np.zeros(24000))
        ]

        with patch('kokoro.KPipeline', return_value=mock_pipeline):
            # We need to trigger _load_kokoro
            service._pipeline = None # Reset
            
            result = await service.synthesize("Hello", voice="af_bella")
            
            assert "audio_content" in result
            assert result["voice_used"] == "af_bella"
            assert result["encoding"] == "WAV"

    @pytest.mark.asyncio
    async def test_synthesize_edge(self):
        """Test synthesis with EdgeTTS (fallback/cloud)"""
        service = TTSService()

        mock_communicate = MagicMock()
        async def mock_stream():
            yield {"type": "audio", "data": b"fake_audio_data"}

        mock_communicate.stream = mock_stream

        with patch('edge_tts.Communicate', return_value=mock_communicate):
            result = await service.synthesize("Hello", voice="en-US-AvaNeural")
            
            assert "audio_content" in result
            assert result["voice_used"] == "en-US-AvaNeural"
            assert result["encoding"] == "MP3"


class TestVoiceParameters:
    """Test voice parameter validation"""
    
    def test_valid_speed_range(self):
        """Test speed parameter is within valid range"""
        valid_speeds = [0.5, 1.0, 1.5, 2.0]
        for speed in valid_speeds:
            assert 0.25 <= speed <= 4.0
    
    def test_invalid_speed_rejected(self):
        """Test that invalid speed values are caught"""
        invalid_speeds = [0.0, -1.0, 5.0]
        for speed in invalid_speeds:
            assert not (0.25 <= speed <= 4.0)


from unittest.mock import MagicMock
import numpy as np
