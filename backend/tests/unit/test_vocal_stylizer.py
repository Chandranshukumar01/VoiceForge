import pytest
import numpy as np
import asyncio
from unittest.mock import AsyncMock, MagicMock, patch
from app.services.singing_service import get_singing_service

@pytest.mark.asyncio
async def test_svs_prosody_mapping():
    """Verify that lyrics are correctly tagged with singing prosody."""
    service = get_singing_service()
    
    # Test default mapping
    tagged = service._map_score_to_prosody("Hello world")
    assert "[singing_style]" in tagged
    assert "Hello world" in tagged
    
    # Test pitch trajectory mapping
    pitch_traj = np.array([440, 440, 440])
    tagged_pitch = service._map_score_to_prosody("Aaaaaa", pitch_traj)
    assert "[pitch:440.0Hz]" in tagged_pitch
    assert "[vibrato:medium]" in tagged_pitch

@pytest.mark.asyncio
async def test_synthesize_singing_flow():
    """Verify the end-to-end singing synthesis flow."""
    service = get_singing_service()
    
    # Mock TTS service
    mock_tts = AsyncMock()
    mock_tts.synthesize.return_value = {
        "audio_content": "base64_data",
        "audio_size": 1024,
        "voice_used": "test_voice"
    }
    
    with patch.object(service, 'tts', mock_tts):
        result = await service.synthesize_singing(
            lyrics="Singing in the rain",
            reference_audio_hash="user_voice_123",
            midi_data={"pitch": np.array([220])}
        )
        
        # Verify TTS was called with stylized lyrics
        mock_tts.synthesize.assert_called_once()
        args, kwargs = mock_tts.synthesize.call_args
        assert "[singing_style]" in args[0]
        assert "[pitch:220.0Hz]" in args[0]
        
        # Verify SVS metadata
        assert result["svs_mode"] == "Unified-Lite-2025"
        assert result["prosody_applied"] is True
