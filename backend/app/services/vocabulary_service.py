"""
Custom Vocabulary Management Service
Improves STT accuracy for specialized domains
"""

import logging
from typing import List, Dict, Any
from app.core.config import get_settings

logger = logging.getLogger(__name__)

import json
import os
from pathlib import Path

class VocabularyService:
    def __init__(self):
        self.settings = get_settings()
        self.db_path = Path(self.settings.upload_dir) / "vocab_persistence.json"
        self.vocab_db = self._load_db()
        logger.info(f"📚 Vocabulary Service initialized, loaded {len(self.vocab_db)} user profiles")

    def _load_db(self) -> Dict[str, List[str]]:
        if os.path.exists(self.db_path):
            try:
                with open(self.db_path, "r", encoding="utf-8") as f:
                    return json.load(f)
            except Exception as e:
                logger.error(f"Failed to load vocab DB: {e}")
        return {}

    def _save_db(self):
        try:
            os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
            with open(self.db_path, "w", encoding="utf-8") as f:
                json.dump(self.vocab_db, f, indent=4)
        except Exception as e:
            logger.error(f"Failed to save vocab DB: {e}")

    def add_words(self, user_id: str, words: List[str]):
        if user_id not in self.vocab_db:
            self.vocab_db[user_id] = []
        
        # Add only unique words
        new_words = [w for w in words if w not in self.vocab_db[user_id]]
        if new_words:
            self.vocab_db[user_id].extend(new_words)
            self._save_db()
        
        return {"count": len(self.vocab_db[user_id])}

    def get_prompt(self, user_id: str) -> str:
        """Get comma-separated words for Whisper initial_prompt"""
        return ", ".join(self.vocab_db.get(str(user_id), []))

_vocab_service = None

def get_vocab_service() -> VocabularyService:
    global _vocab_service
    if _vocab_service is None:
        _vocab_service = VocabularyService()
    return _vocab_service
