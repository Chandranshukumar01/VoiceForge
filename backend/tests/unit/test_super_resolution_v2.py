import pytest
import numpy as np
import asyncio
import sys
from unittest.mock import MagicMock
import numpy as np

# Globally mock librosa to ensure it's a predictable mock in the tests
mock_librosa = MagicMock()
def mock_resample(audio, orig_sr=16000, target_sr=48000, **kwargs):
    ratio = target_sr / orig_sr
    num = int(len(audio) * ratio)
    return np.zeros(num).astype(np.float32)
mock_librosa.resample = mock_resample
sys.modules["librosa"] = mock_librosa

# Ensure scipy is also present if checked
try:
    import scipy
except ImportError:
    sys.modules["scipy"] = MagicMock()

from app.services.super_resolution import get_super_resolution_service, SuperResolutionService

@pytest.fixture
def sr_service():
    return get_super_resolution_service()

@pytest.mark.asyncio
async def test_upscaling_dimensions(sr_service):
    """Test that audio is correctly resampled to the target rate length."""
    input_sr = 16000
    target_sr = 48000
    duration_sec = 1
    
    # 1 second of audio at 16kHz
    audio_16k = np.random.rand(input_sr * duration_sec).astype(np.float32)
    
    upscaled = await sr_service.upscale_audio(audio_16k, input_sr, target_sr)
    
    # Should be 3x longer
    assert len(upscaled) == target_sr * duration_sec
    assert isinstance(upscaled, np.ndarray)

@pytest.mark.asyncio
async def test_idempotent_scaling(sr_service):
    """Test that upscaling to the same rate is idempotent."""
    audio = np.random.rand(16000).astype(np.float32)
    upscaled = await sr_service.upscale_audio(audio, 16000, 16000)
    
    assert np.array_equal(audio, upscaled)

def test_supported_rates(sr_service):
    """Test supported rate reporting."""
    rates = sr_service.get_supported_rates()
    assert 48000 in rates["output"]
    assert 8000 in rates["input"]
