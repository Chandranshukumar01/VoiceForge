import pytest
from unittest.mock import MagicMock, patch
from app.services.nlp_service import get_nlp_service
from app.services.stt_service import get_stt_service
from app.services.cache_service import get_cache_service

def test_nlp_modernization():
    nlp = get_nlp_service()
    text = "The quick brown fox jumps over the lazy dog. VoiceForge is an amazing tool for advanced agentic coding."
    
    # Mock models to avoid massive downloads during test
    with patch.object(nlp, '_load_sentiment'), \
         patch.object(nlp, '_load_keywords'), \
         patch.object(nlp, '_load_summary'):
        
        nlp._sentiment_pipe = lambda t: [{"label": "POSITIVE", "score": 0.99}]
        nlp._kw_model = MagicMock()
        nlp._kw_model.extract_keywords.return_value = [("VoiceForge", 0.9), ("agentic coding", 0.8)]
        nlp._summary_pipe = lambda t, **kwargs: [{"summary_text": "VoiceForge is a tool for coding."}]
        
        analysis = nlp.analyze_transcript(text)
        
        assert analysis["sentiment"]["label"] == "POSITIVE"
        assert analysis["keywords"][0]["text"] == "VoiceForge"
        assert "VoiceForge" in analysis["summary"]

def test_stt_hallucination_filters():
    stt = get_stt_service()
    
    # Mock Whisper segments
    mock_segment_low_conf = MagicMock(text="Low confidence hallucination", avg_logprob=-1.5, compression_ratio=1.5, start=0, end=1, words=[])
    mock_segment_high_comp = MagicMock(text="Repeated pattern repeated pattern", avg_logprob=-0.1, compression_ratio=3.0, start=1, end=2, words=[])
    mock_segment_valid = MagicMock(text="A valid sentence", avg_logprob=-0.1, compression_ratio=1.2, start=2, end=3, words=[])
    mock_segment_repeat1 = MagicMock(text="Repeat me", avg_logprob=-0.1, compression_ratio=1.2, start=3, end=4, words=[])
    mock_segment_repeat2 = MagicMock(text="Repeat me", avg_logprob=-0.1, compression_ratio=1.2, start=4, end=5, words=[])
    mock_segment_repeat3 = MagicMock(text="Repeat me", avg_logprob=-0.1, compression_ratio=1.2, start=5, end=6, words=[])
    
    with patch.object(stt, '_load_model'):
        stt._model = MagicMock()
        stt._model.transcribe.return_value = (
            [mock_segment_low_conf, mock_segment_high_comp, mock_segment_valid, mock_segment_repeat1, mock_segment_repeat2, mock_segment_repeat3],
            MagicMock(language="en", duration=6.0)
        )
        
        import asyncio
        loop = asyncio.new_event_loop()
        result = loop.run_until_complete(stt.transcribe("dummy_path", denoise=False))
        loop.close()
        
        # Should drop low-conf (1st), high-comp (2nd), and 3rd repeat (6th)
        # Remaining: valid (3rd), repeat1 (4th), repeat2 (5th)
        assert len(result["segments"]) == 3
        assert "valid" in result["segments"][0]["text"]
        assert "Repeat me" in result["segments"][1]["text"]
        assert "Repeat me" in result["segments"][2]["text"]

def test_cache_guard():
    # Verify that cache service doesn't crash even if redis mock fails
    with patch("redis.from_url", side_effect=ImportError("Mocked missing redis")), \
         patch.dict("sys.modules", {"diskcache": MagicMock()}):
        cache = get_cache_service()
        assert cache.redis is None
        assert cache.disk_cache is not None
