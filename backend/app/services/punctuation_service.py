"""
Punctuation & Capitalization Recovery Service
Improves readability of Whisper transcripts
"""

import logging
import re

logger = logging.getLogger(__name__)

class PunctuationService:
    def __init__(self):
        self._model = None
        logger.info("✍️ Punctuation Service initialized")

    async def restore(self, text: str) -> str:
        """
        SOTA Punctuation Recovery using transformers.
        Falls back to heuristics if model fails to load.
        """
        if not text: return ""

        try:
            if self._model is None:
                from deepmultilingualpunctuation import PunctuationModel
                logger.info("🔥 Loading DeepMultilingualPunctuation transformer...")
                self._model = PunctuationModel()
                logger.info("✅ Punctuation model loaded")
            
            # Use the model
            text = self._model.restore_punctuation(text)
        except Exception as e:
            logger.warning(f"⚠️ ML Punctuation failed, using regex fallback: {e}")
            # 1. Capitalize sentences
            text = re.sub(r'(^|[.!?]\s+)([a-z])', lambda m: m.group(1) + m.group(2).upper(), text)

            # 2. Fix proper nouns (simple list)
            proper_nouns = ["I", "VoiceForge", "Python", "Lumina", "AI", "Ollama", "Whisper", "Kokoro"]
            for word in proper_nouns:
                text = re.sub(rf'\b{word.lower()}\b', word, text, flags=re.IGNORECASE)

            # 3. Ensure trailing punctuation
            if text and text[-1] not in ".!?":
                text += "."

        # 4. Remove duplicate spaces
        text = re.sub(r'\s+', ' ', text).strip()

        return text

_punctuation_service = None

def get_punctuation_service() -> PunctuationService:
    global _punctuation_service
    if _punctuation_service is None:
        _punctuation_service = PunctuationService()
    return _punctuation_service
