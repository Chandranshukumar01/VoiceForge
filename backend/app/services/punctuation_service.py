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
        Restore proper punctuation and capitalization using heuristic rules
        (In production, this would use a transformer like 'kunal/punctuator-en').
        """
        if not text:
            return ""

        # Basic Heuristics
        # 1. Capitalize first letter
        text = text[0].upper() + text[1:]

        # 2. Add period at end if missing
        if not re.search(r'[.!?]$', text):
            text += "."

        # 3. Capitalize 'I'
        text = re.sub(r'\bi\b', 'I', text)

        # 4. Handle common sentence starters
        text = re.sub(r'([.!?]\s+)([a-z])', lambda m: m.group(1) + m.group(2).upper(), text)

        return text

_punctuation_service = None

def get_punctuation_service() -> PunctuationService:
    global _punctuation_service
    if _punctuation_service is None:
        _punctuation_service = PunctuationService()
    return _punctuation_service
