import pytest
from unittest.mock import patch, MagicMock
from app.services.translation.engine import TranslationEngine
from app.services.translation.models import TranslationRequest

@pytest.fixture
def translation_engine():
    return TranslationEngine()

@pytest.mark.asyncio
async def test_translation_qe_high_score(translation_engine):
    request = TranslationRequest(text="Hello world", source_lang="en", target_lang="es")
    
    mock_fwd_model = MagicMock()
    mock_fwd_model.translate.return_value = "Hola mundo"
    
    mock_rev_model = MagicMock()
    mock_rev_model.translate.return_value = "Hello world"
    
    def mock_load_model(src, tgt):
        if src == "en" and tgt == "es":
            return mock_fwd_model
        if src == "es" and tgt == "en":
            return mock_rev_model
        return None

    with patch.object(translation_engine, "load_model", side_effect=mock_load_model):
        result = await translation_engine.translate(request)
        
        assert result.translated_text == "Hola mundo"
        assert result.retried is False
        assert result.quality_score > 0.9
        assert result.confidence == result.quality_score

@pytest.mark.asyncio
async def test_translation_qe_retry_low_score(translation_engine):
    request = TranslationRequest(text="Hello world", source_lang="en", target_lang="es")
    
    mock_fwd_model = MagicMock()
    # first call -> poor translation, second call (retry) -> better translation
    mock_fwd_model.translate.side_effect = ["Something else", "Hola mundo"]
    
    mock_rev_model = MagicMock()
    # first reverse -> poor reverse text, second reverse (after retry) -> better reverse text
    mock_rev_model.translate.side_effect = ["Goodbye star", "Hello world."]
    
    def mock_load_model(src, tgt):
        if src == "en" and tgt == "es":
            return mock_fwd_model
        if src == "es" and tgt == "en":
            return mock_rev_model
        return None

    with patch.object(translation_engine, "load_model", side_effect=mock_load_model):
        result = await translation_engine.translate(request)
        
        assert result.retried is True
        assert result.translated_text == "Hola mundo"
        assert result.quality_score > 0.6
