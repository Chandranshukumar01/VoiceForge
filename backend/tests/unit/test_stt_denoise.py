import os
import sys
import pytest
from unittest.mock import patch, MagicMock

# Globally mock scipy before any other imports that might depend on it
sys.modules['scipy'] = MagicMock()
sys.modules['scipy.signal'] = MagicMock()
sys.modules['scipy.io'] = MagicMock()
sys.modules['librosa'] = MagicMock()
sys.modules['noisereduce'] = MagicMock()
sys.modules['soundfile'] = MagicMock(__spec__=MagicMock())

from app.services.stt_service import STTService

@pytest.fixture
def stt_service():
    with patch("app.core.tier_config.get_current_config") as mock_config:
        mock_config.return_value.stt_enabled = True
        return STTService()

@pytest.mark.asyncio
async def test_stt_denoise_invoked(stt_service):
    mock_nr = MagicMock()
    mock_librosa = MagicMock()
    mock_sf = MagicMock()
    
    with patch.dict("sys.modules", {
        "librosa": mock_librosa,
        "noisereduce": mock_nr,
        "soundfile": mock_sf
    }):
        # Setup mocks
        mock_librosa.load.return_value = (MagicMock(), 16000)
        mock_nr.reduce_noise.return_value = MagicMock()
        
        mock_model_instance = MagicMock()
        
        class FakeSegment:
            def __init__(self):
                self.text = "Cleaned text"
                self.start = 0.0
                self.end = 1.0
                self.avg_logprob = -0.5
                self.compression_ratio = 1.0
                self.words = []
        
        class FakeInfo:
            def __init__(self):
                self.duration = 1.0
                self.language = "en"
                self.language_probability = 1.0
                
        mock_model_instance.transcribe.return_value = ([FakeSegment()], FakeInfo())
        
        # Bypass model loading
        stt_service._model = mock_model_instance
        stt_service._initialized = True
        
        with patch("app.services.stt_service.os.remove") as mock_remove:
            result = await stt_service.transcribe("fake_audio.wav", denoise=True)
            
            sys.modules['librosa'].load.assert_called_once()
            sys.modules['noisereduce'].reduce_noise.assert_called_once()
            sys.modules['soundfile'].write.assert_called_once()
            mock_model_instance.transcribe.assert_called_once()
            mock_remove.assert_called()
            assert mock_remove.call_count >= 1
            
            assert "Cleaned text" in result["text"]

@pytest.mark.asyncio
async def test_stt_denoise_disabled(stt_service):
    with patch("librosa.load") as mock_librosa:
        mock_model_instance = MagicMock()
        
        class FakeSegment:
            def __init__(self):
                self.text = "Raw text"
                self.start = 0.0
                self.end = 1.0
                self.avg_logprob = -0.5
                self.compression_ratio = 1.0
                self.words = []
        
        class FakeInfo:
            def __init__(self):
                self.duration = 1.0
                self.language = "en"
                self.language_probability = 1.0
                
        mock_model_instance.transcribe.return_value = ([FakeSegment()], FakeInfo())
        stt_service._model = mock_model_instance
        stt_service._initialized = True
        
        result = await stt_service.transcribe("fake_raw.wav", denoise=False)
        
        sys.modules['librosa'].load.assert_not_called()
        mock_model_instance.transcribe.assert_called_once()
        assert "Raw text" in result["text"]
