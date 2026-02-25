"""
Translation service models.
"""

from dataclasses import dataclass
from typing import Optional


@dataclass
class TranslationRequest:
    """Translation request data"""
    text: str
    source_lang: str
    target_lang: str
    context: Optional[str] = None


@dataclass
class TranslationResult:
    """Translation result data"""
    translated_text: str
    source_lang: str
    target_lang: str
    confidence: float
    quality_score: float = 1.0
    retried: bool = False
