import pytest
import pytest_asyncio
from app.services.multimodal_engine import MultimodalEngine

@pytest.fixture
def multimodal_engine():
    return MultimodalEngine()

@pytest.mark.asyncio
async def test_late_fusion_logic(multimodal_engine, monkeypatch):
    """Test that lip reading can override low-confidence STT."""
    
    # Mock STT with low confidence - Synchronous for asyncio.to_thread
    def mock_stt(path, language=None):
        return {"text": "garbled speech", "confidence": 0.2}
    
    # Mock Lip Reading with high confidence - Asynchronous for direct await
    async def mock_lip(path):
        return {"text": "clear message", "confidence": 0.95}

    # Enable lip reading for the test
    multimodal_engine.lip_reading_active = True
    
    monkeypatch.setattr(multimodal_engine.stt, "transcribe", mock_stt)
    monkeypatch.setattr(multimodal_engine, "_process_lip_reading", mock_lip)
    monkeypatch.setattr(multimodal_engine, "_process_sign_language", mock_lip) # Patch both as async
    
    # Run fusion
    result = await multimodal_engine.fuse_multimodal_context("dummy.wav", "dummy.mp4")
    
    assert result["transcript"] == "clear message"
    assert result["correction_source"] == "lip_reading"
    assert result["modalities"]["audio"]["active"] is True
    assert result["modalities"]["lip_reading"]["active"] is True

@pytest.mark.asyncio
async def test_audio_only_fallback(multimodal_engine, monkeypatch):
    """Test that the engine works fine with only audio provided."""
    
    # Mock STT with high confidence - Synchronous for asyncio.to_thread
    def mock_stt_high(path, language=None):
        return {"text": "hello world", "confidence": 0.9}
        
    monkeypatch.setattr(multimodal_engine.stt, "transcribe", mock_stt_high)
    
    result = await multimodal_engine.fuse_multimodal_context("dummy.wav")
    
    assert result["transcript"] == "hello world"
    assert "face_emotion" not in result["modalities"]
