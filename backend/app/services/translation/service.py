"""
Translation service implementation.
"""

import logging
from typing import Optional, List, Dict, Any

from .models import TranslationRequest, TranslationResult
from .engine import TranslationEngine

logger = logging.getLogger(__name__)


class TranslationService:
    """
    Real-time translation service (Whisper + MarianMT)
    """

    def __init__(self):
        self.engine = TranslationEngine()
        self._cache: Dict[str, TranslationResult] = {}

    async def translate(self, text: str, source_lang: str, target_lang: str) -> TranslationResult:
        """Translate text between languages"""

        request = TranslationRequest(
            text=text,
            source_lang=source_lang,
            target_lang=target_lang,
        )

        # Check cache
        cache_key = f"{source_lang}:{target_lang}:{hash(text)}"
        if cache_key in self._cache:
            return self._cache[cache_key]

        # Perform translation
        result = await self.engine.translate(request)

        # Cache result
        self._cache[cache_key] = result

        return result

    def get_supported_languages(self) -> List[Dict[str, str]]:
        """Get list of supported languages with codes and names"""
        from . import LANGUAGE_INFO
        return [{"code": code, **info} for code, info in LANGUAGE_INFO.items()]

    def detect_language(self, text: str) -> Dict[str, Any]:
        """Detect the language of the given text"""
        import langdetect
        detected = langdetect.detect(text)
        langs = langdetect.detect_langs(text)
        return {
            "detected_language": detected,
            "confidence": langs[0].prob if langs else 0.0,
            "all_detected": [{"lang": lang_obj.lang, "prob": lang_obj.prob} for lang_obj in langs],
        }


# Singleton
_service: Optional[TranslationService] = None


def get_translation_service() -> TranslationService:
    """Get singleton translation service"""
    global _service
    if _service is None:
        _service = TranslationService()
    return _service
