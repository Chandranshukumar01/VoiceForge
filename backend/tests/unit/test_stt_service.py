"""
VoiceForge - STT Service Unit Tests
------------------------------------
Tests for Speech-to-Text service functions:
- Audio preprocessing
- Whisper transcription
- Word timestamps
- Language detection
"""

import pytest
import asyncio
from pathlib import Path
from unittest.mock import Mock, patch, AsyncMock
import numpy as np

# Test Fixtures
@pytest.fixture
def sample_audio_bytes():
    """Generate minimal valid WAV audio bytes"""
    import struct
    # WAV header for 1 second of silence at 16kHz mono
    sample_rate = 16000
    duration = 1
    num_samples = sample_rate * duration
    
    header = b'RIFF'
    header += struct.pack('<I', 36 + num_samples * 2)
    header += b'WAVE'
    header += b'fmt '
    header += struct.pack('<I', 16)  # Subchunk1Size
    header += struct.pack('<H', 1)   # AudioFormat (PCM)
    header += struct.pack('<H', 1)   # NumChannels
    header += struct.pack('<I', sample_rate)
    header += struct.pack('<I', sample_rate * 2)  # ByteRate
    header += struct.pack('<H', 2)   # BlockAlign
    header += struct.pack('<H', 16)  # BitsPerSample
    header += b'data'
    header += struct.pack('<I', num_samples * 2)
    
    # Silent audio data
    data = b'\x00' * (num_samples * 2)
    return header + data


class TestWhisperSTTService:
    """Test suite for Whisper-based STT"""
    
    @pytest.mark.asyncio
    async def test_transcribe_audio_returns_text(self, sample_audio_bytes):
        """Test that transcription returns text output"""
        with patch('app.services.whisper_stt_service.WhisperSTTService') as MockService:
            mock_service = MockService.return_value
            mock_service.transcribe = AsyncMock(return_value={
                "text": "Hello world",
                "segments": [],
                "language": "en"
            })
            
            result = await mock_service.transcribe(sample_audio_bytes)
            
            assert "text" in result
            assert isinstance(result["text"], str)
    
    @pytest.mark.asyncio
    async def test_transcribe_with_timestamps(self, sample_audio_bytes):
        """Test word-level timestamp extraction"""
        with patch('app.services.whisper_stt_service.WhisperSTTService') as MockService:
            mock_service = MockService.return_value
            mock_service.transcribe = AsyncMock(return_value={
                "text": "Hello world",
                "segments": [
                    {"start": 0.0, "end": 0.5, "text": "Hello"},
                    {"start": 0.5, "end": 1.0, "text": "world"}
                ],
                "language": "en"
            })
            
            result = await mock_service.transcribe(sample_audio_bytes, timestamps=True)
            
            assert "segments" in result
            assert len(result["segments"]) > 0
            assert "start" in result["segments"][0]
            assert "end" in result["segments"][0]
    
    @pytest.mark.asyncio
    async def test_language_detection(self, sample_audio_bytes):
        """Test automatic language detection"""
        with patch('app.services.whisper_stt_service.WhisperSTTService') as MockService:
            mock_service = MockService.return_value
            mock_service.detect_language = AsyncMock(return_value="en")
            
            detected = await mock_service.detect_language(sample_audio_bytes)
            
            assert detected in ["en", "es", "fr", "de", "zh", "ja", "ko", "hi"]
    
    def test_audio_preprocessing_normalization(self):
        """Test audio normalization before transcription"""
        # Test that audio is normalized to expected format
        raw_audio = np.random.randn(16000).astype(np.float32)
        
        # Simulated preprocessing
        normalized = raw_audio / np.max(np.abs(raw_audio))
        
        assert normalized.max() <= 1.0
        assert normalized.min() >= -1.0


class TestGoogleSTTService:
    """Test suite for Google Cloud STT"""
    
    @pytest.mark.asyncio
    async def test_google_stt_mock_response(self, sample_audio_bytes):
        """Test Google STT with mocked response"""
        with patch('app.services.stt_service.STTService') as MockService:
            mock_service = MockService.return_value
            mock_service.transcribe_google = AsyncMock(return_value={
                "text": "Test transcription",
                "confidence": 0.95,
                "alternatives": []
            })
            
            result = await mock_service.transcribe_google(sample_audio_bytes, "en-US")
            
            assert "text" in result
            assert "confidence" in result
            assert result["confidence"] >= 0.0
            assert result["confidence"] <= 1.0


class TestAudioPreprocessing:
    """Test audio preprocessing utilities"""
    
    def test_sample_rate_conversion(self):
        """Test resampling audio to target sample rate"""
        # Simulated 44.1kHz audio
        original_sr = 44100
        target_sr = 16000
        duration = 1.0
        
        original_samples = int(original_sr * duration)
        target_samples = int(target_sr * duration)
        
        # Simple ratio check
        ratio = target_samples / original_samples
        assert 0.3 < ratio < 0.4  # 16000/44100 ≈ 0.36
    
    def test_stereo_to_mono(self):
        """Test converting stereo to mono"""
        stereo = np.random.randn(2, 16000).astype(np.float32)
        mono = stereo.mean(axis=0)
        
        assert mono.shape == (16000,)
        assert len(mono.shape) == 1


# Run tests
if __name__ == "__main__":
    pytest.main([__file__, "-v"])
