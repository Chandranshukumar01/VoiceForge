"""Translation Service - Compatibility Shim"""

from .translation import (
    TranslationRequest,
    TranslationResult,
    TranslationEngine,
    TranslationService,
    get_translation_service,
    LANGUAGE_INFO,
    SUPPORTED_PAIRS,
)

__all__ = [
    "TranslationRequest",
    "TranslationResult",
    "TranslationEngine",
    "TranslationService",
    "get_translation_service",
    "LANGUAGE_INFO",
    "SUPPORTED_PAIRS",
]
