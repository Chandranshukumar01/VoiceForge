import pytest
import asyncio
from unittest.mock import patch, MagicMock
from app.services.translation.engine import TranslationEngine
from app.services.translation.models import TranslationRequest

@pytest.fixture
def mock_argos():
    from unittest.mock import patch, MagicMock
    import sys
    
    # Create the mock packages to replace argostranslate globally
    mock_argos_root = MagicMock()
    mock_package = MagicMock()
    mock_translate = MagicMock()
    
    mock_translation = MagicMock()
    
    def fake_translate(text):
        if "Hello" in text: return "Hola"
        if "Hola" in text: return "Hello\n" # So quality is > 0 but not perfect to test
        return "Hola"
        
    mock_translation.translate.side_effect = fake_translate
    
    def get_lang(code):
        lang = MagicMock()
        lang.code = code
        lang.name = code
        lang.get_translation = lambda other: mock_translation if (other.code == 'es' and code == 'en') or (other.code == 'en' and code == 'es') else None
        return lang

    en_lang = get_lang("en")
    es_lang = get_lang("es")

    mock_translate.get_installed_languages.return_value = [en_lang, es_lang]
    
    # Configure package manager payload
    pkg1 = MagicMock()
    pkg1.from_code = "en"
    pkg1.to_code = "es"
    pkg1.download.return_value = "path/to/pkg"
    mock_package.get_available_packages.return_value = [pkg1]
    
    # Setup load mock for argostranslate.package
    mock_package.install_from_path = MagicMock()
    
    mock_argos_root.package = mock_package
    mock_argos_root.translate = mock_translate
    
    modules = {
        'argostranslate': mock_argos_root,
        'argostranslate.package': mock_package,
        'argostranslate.translate': mock_translate,
    }
    
    with patch.dict('sys.modules', modules):
        yield {
            "installed": mock_translate.get_installed_languages,
            "avail": mock_package.get_available_packages,
            "translation": mock_translation,
        }

@pytest.mark.asyncio
async def test_translation_engine_load_model(mock_argos):
    engine = TranslationEngine()
    model = engine.load_model("en", "es")
    
    assert model is not None
    assert engine.supported_pairs == {"en-es"}

@pytest.mark.asyncio
async def test_translation_engine_translate(mock_argos):
    engine = TranslationEngine()
    req = TranslationRequest(text="Hello", source_lang="en", target_lang="es")
    result = await engine.translate(req)
    
    assert result.translated_text == "Hola"
    assert result.confidence > 0.0

@pytest.mark.asyncio
async def test_translation_engine_unsupported(mock_argos):
    engine = TranslationEngine()
    # Mock finding nothing when we ask for ru target
    mock_argos["avail"].return_value = []
    
    with pytest.raises(Exception):
        req = TranslationRequest(text="Hello", source_lang="en", target_lang="ru")
        await engine.translate(req)
