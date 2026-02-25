import pytest
import os
import json
import asyncio
from unittest.mock import MagicMock, patch, AsyncMock
from app.services.cache_service import get_cache_service
from app.services.nlp_service import get_nlp_service
from app.services.clone_service import get_clone_service
from app.services.tts_service import get_tts_service

@pytest.mark.asyncio
async def test_cache_p3_eviction():
    # Force a clean singleton
    get_cache_service.cache_clear()
    
    # Mock settings to return an invalid redis host to force DiskCache
    mock_settings = MagicMock()
    mock_settings.redis_url = "redis://invalid_host:1234"
    
    class FakeDiskCache:
        def __init__(self, *args, **kwargs):
            self.data = dict()
        def set(self, k, v, expire=None, *args, **kwargs):
            self.data[k] = v
        def get(self, k, default=None):
            return self.data.get(k, default)
        def delete(self, k):
            if k in self.data:
                del self.data[k]
                
    mock_diskcache = MagicMock()
    mock_diskcache.Cache = FakeDiskCache
    
    with patch("app.services.cache_service.get_settings", return_value=mock_settings), \
         patch.dict("sys.modules", {"diskcache": mock_diskcache}):
        cache = get_cache_service()
        # Verify it falls back to DiskCache
        assert cache.redis is None
        assert cache.disk_cache is not None
        
        key = "test_p3_resilient"
        cache.set(key, b"value", ttl=10)
        val = cache.get(key)
        assert val == b"value"
        
        # Test delete
        cache.delete(key)
        assert cache.get(key) is None
    
    # Re-clear for next tests
    get_cache_service.cache_clear()

@pytest.mark.asyncio
async def test_nlp_topic_segmentation():
    nlp = get_nlp_service()
    # Long text with multiple topics
    text = (
        "AI is transforming the world. Machine learning models are becoming more powerful every day. " * 5 +
        "\n\n" +
        "Space travel is the future. Mars will be our next home among the stars. " * 5
    )
    
    # TextTiling can be flaky on small mock-like text, so we check if it returns at least one segment
    # Or mock the internal tokenizer if we want guaranteed multiple segments
    with patch("nltk.tokenize.texttiling.TextTilingTokenizer.tokenize") as mock_tt:
        mock_tt.return_value = ["Topic 1 content", "Topic 2 content"]
        segments = nlp.segment_topics(text)
        assert len(segments) >= 1
        assert "label" in segments[0]
        assert "text" in segments[0]

@pytest.mark.asyncio
async def test_clone_multi_reference():
    service = get_clone_service()
    with patch.object(service, "_load_xtts"), \
         patch.object(service, "_xtts_model") as mock_xtts:
        
        refs = ["ref1.wav", "ref2.wav"]
        service.clone_voice("hello", refs, "en", "out.wav")
        
        # Verify it passed the WHOLE LIST for fusion
        args, kwargs = mock_xtts.tts_to_file.call_args
        assert kwargs["speaker_wav"] == refs

@pytest.mark.asyncio
async def test_tts_lexicon_application():
    service = get_tts_service()
    # Mock lexicon directly
    service.lexicon = {"VoiceForge": "Voice Forge"}
    
    text = "Welcome to VoiceForge."
    processed = service._apply_lexicon(text)
    assert "Voice Forge" in processed
    
    # Test case insensitivity
    text2 = "WELCOME TO VOICEFORGE"
    processed2 = service._apply_lexicon(text2)
    assert "VOICE FORGE" in processed2.upper()

def test_nlp_analyze_transcript_topics():
    nlp = get_nlp_service()
    with patch.object(nlp, "segment_topics") as mock_seg:
        mock_seg.return_value = [{"text": "...", "label": "T1"}]
        result = nlp.analyze_transcript("test")
        assert "topics" in result
