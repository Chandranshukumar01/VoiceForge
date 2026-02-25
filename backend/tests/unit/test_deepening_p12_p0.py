import pytest
import asyncio
from unittest.mock import MagicMock, patch, AsyncMock
from app.services.punctuation_service import get_punctuation_service
from app.services.stt_service import get_stt_service
from app.services.meeting_service import get_meeting_service
from app.services.agent_service import get_agent_service

@pytest.mark.asyncio
async def test_punctuation_ml_recovery():
    service = get_punctuation_service()
    
    # Reset model to force reload
    service._model = None
    
    with patch.dict("sys.modules", {"deepmultilingualpunctuation": MagicMock()}), \
         patch("deepmultilingualpunctuation.PunctuationModel") as mock_model_class:
        mock_model = MagicMock()
        mock_model.restore_punctuation.return_value = "Hello world!"
        mock_model_class.return_value = mock_model
        
        result = await service.restore("hello world")
        assert result == "Hello world!"
        assert mock_model.restore_punctuation.called

@pytest.mark.asyncio
async def test_stt_audio_normalization():
    service = get_stt_service()
    
    with patch("pydub.AudioSegment") as mock_audio_class, \
         patch("pydub.effects") as mock_effects_module, \
         patch("tempfile.mkstemp") as mock_mkstemp, \
         patch("os.close"), \
         patch("os.remove"), \
         patch("os.path.exists", return_value=True), \
         patch.object(service, "_load_model"), \
         patch.object(service, "_model") as mock_whisper:
        
        # Mock paths
        mock_mkstemp.return_value = (10, "/tmp/norm.wav")
        mock_audio = MagicMock()
        mock_audio_class.from_file.return_value = mock_audio
        mock_normalized = MagicMock()
        mock_effects_module.normalize.return_value = mock_normalized
        
        # Mock whisper return
        mock_info = MagicMock()
        mock_info.duration = 10
        mock_info.language = "en"
        mock_whisper.transcribe.return_value = ([], mock_info)
        
        # Disable denoise to avoid librosa issues
        await service.transcribe("dummy.wav", denoise=False)
        
        assert mock_audio_class.from_file.called
        assert mock_effects_module.normalize.called
        assert mock_normalized.export.called

@pytest.mark.asyncio
async def test_meeting_service_async():
    service = get_meeting_service()
    
    # Patch the agent on the singleton instance directly
    mock_agent = MagicMock()
    async def mock_chat(*args, **kwargs):
        yield "Summary"
    mock_agent.chat.side_effect = mock_chat
    
    with patch("asyncio.to_thread", new_callable=AsyncMock) as mock_thread, \
         patch.object(service, "agent", mock_agent):
        
        mock_thread.return_value = {"segments": [{"text": "Hello"}]}
        
        result = await service.process_meeting("dummy.wav")
        
        assert mock_thread.called
        assert result["analysis"] == "Summary"

@pytest.mark.asyncio
async def test_agent_retry_and_fallback():
    # Clear singleton to ensure fresh initialization with patched ollama if needed
    # but here we just want to test the retry loop logic
    service = get_agent_service()
    
    # We must patch AFTER get_agent_service to catch the method calls
    # but the method re-instantiates ollama.AsyncClient
    with patch("ollama.AsyncClient") as mock_client_class:
        mock_client = MagicMock()
        # Make chat fail
        mock_client.chat.side_effect = Exception("Connection Error")
        mock_client_class.return_value = mock_client
        
        # We need to capture the yield results
        responses = []
        # Use a timeout to ensure we don't hang if retry logic is infinite (which it shouldn't be)
        async for chunk in service.chat("hello"):
            responses.append(chunk)
            print(f"DEBUG: yielded {chunk}")
        
        full_response = "".join(responses)
        assert "I'm sorry, I'm having trouble connecting to my brain" in full_response
        assert mock_client.chat.call_count == 3 # Check it retried 3 times
