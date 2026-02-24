"""
Custom Vocabulary Management Service
Improves STT accuracy for specialized domains
"""

import logging
from typing import List, Dict, Any

logger = logging.getLogger(__name__)

class VocabularyService:
    def __init__(self):
        self.vocab_db = {} # user_id -> List[str]
        logger.info("📚 Vocabulary Service initialized")

    def add_words(self, user_id: str, words: List[str]):
        if user_id not in self.vocab_db:
            self.vocab_db[user_id] = []
        self.vocab_db[user_id].extend(words)
        return {"count": len(self.vocab_db[user_id])}

    def get_prompt(self, user_id: str) -> str:
        """Get comma-separated words for Whisper initial_prompt"""
        return ", ".join(self.vocab_db.get(user_id, []))

_vocab_service = None

def get_vocab_service() -> VocabularyService:
    global _vocab_service
    if _vocab_service is None:
        _vocab_service = VocabularyService()
    return _vocab_service
