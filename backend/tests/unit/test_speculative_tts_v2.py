import pytest
import asyncio
import torch
from unittest.mock import AsyncMock, patch, MagicMock
from app.services.speculative_tts import get_speculative_tts

@pytest.mark.asyncio
async def test_ssd_fallback_logic():
    """Verify that SSD falls back to standard streaming if core decoder is missing."""
    service = get_speculative_tts()
    
    # Mock TTS and Decoder
    mock_tts = MagicMock()
    mock_stream = AsyncMock()
    mock_stream.__aiter__.return_value = [b"chunk1", b"chunk2"]
    mock_tts.synthesize_stream.return_value = mock_stream
    
    with patch.object(service, 'tts', mock_tts), \
         patch.object(service, 'decoder', None):
        
        chunks = []
        async for chunk in service.synthesize_speculative("test text", "test_voice"):
            chunks.append(chunk)
            
        assert len(chunks) == 2
        assert chunks == [b"chunk1", b"chunk2"]
        mock_tts.synthesize_stream.assert_called_once()

@pytest.mark.asyncio
async def test_ssd_timing_metrics():
    """Verify that SSD reports timing statistics."""
    service = get_speculative_tts()
    
    # Mock TTS
    mock_tts = MagicMock()
    mock_stream = AsyncMock()
    mock_stream.__aiter__.return_value = [b"audio_chunk"]
    mock_tts.synthesize_stream.return_value = mock_stream
    
    mock_decoder = MagicMock()
    mock_decoder.device = "cpu"
    
    with patch.object(service, 'tts', mock_tts), \
         patch.object(service, 'decoder', mock_decoder), \
         patch('logging.Logger.info') as mock_log:
        
        # SOTA: Support proper torch.to() behavior for MagicMocks in SSD
        mock_input = MagicMock(spec=torch.Tensor)
        mock_input.to.return_value = mock_input
        mock_input.device = "cpu"
        
        with patch('torch.LongTensor', return_value=mock_input):
            async for _ in service.synthesize_speculative("Hello SSD", "voice_alpha"):
                pass
            
        # Check if the statistics log was called
        log_messages = [call.args[0] for call in mock_log.call_args_list]
        assert any("SSD Statistics" in msg for msg in log_messages)
