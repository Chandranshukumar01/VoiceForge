"""
Translation service package for multilingual support.
"""

from .models import TranslationRequest, TranslationResult
from .engine import TranslationEngine
from .service import TranslationService, get_translation_service

# Language information for API
LANGUAGE_INFO = {
    "en": {"name": "English", "direction": "ltr", "flag": "🇺🇸"},
    "es": {"name": "Spanish", "direction": "ltr", "flag": "🇪🇸"},
    "fr": {"name": "French", "direction": "ltr", "flag": "🇫🇷"},
    "de": {"name": "German", "direction": "ltr", "flag": "🇩🇪"},
    "it": {"name": "Italian", "direction": "ltr", "flag": "🇮🇹"},
    "pt": {"name": "Portuguese", "direction": "ltr", "flag": "🇵🇹"},
    "ru": {"name": "Russian", "direction": "ltr", "flag": "🇷🇺"},
    "zh": {"name": "Chinese", "direction": "ltr", "flag": "🇨🇳"},
    "ja": {"name": "Japanese", "direction": "ltr", "flag": "🇯🇵"},
    "ko": {"name": "Korean", "direction": "ltr", "flag": "🇰🇷"},
    "ar": {"name": "Arabic", "direction": "rtl", "flag": "🇸🇦"},
    "hi": {"name": "Hindi", "direction": "ltr", "flag": "🇮🇳"},
}

SUPPORTED_PAIRS = [
    "en-es", "es-en", "en-fr", "fr-en", "en-de", "de-en",
    "en-zh", "zh-en", "en-ja", "ja-en", "en-ko", "ko-en"
]

__all__ = [
    "TranslationRequest",
    "TranslationResult",
    "TranslationEngine",
    "TranslationService",
    "get_translation_service",
    "LANGUAGE_INFO",
    "SUPPORTED_PAIRS",
]
