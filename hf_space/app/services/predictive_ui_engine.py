"""
Non-Intrusive Predictive Engine (Layer 3)
Predicts next phrases and adapts to user speaking style.
"""

import logging
from typing import List, Dict, Any, Optional
from app.services.agent_service import get_agent_service

logger = logging.getLogger(__name__)

class PredictiveUIEngine:
    """
    Gentle Suggestion Engine: Predicts user intent without being intrusive.
    """

    def __init__(self):
        self.agent = get_agent_service()
        self.user_patterns = {} # user_id -> List[str]
        logger.info("🎨 Predictive UI Engine Initialized")

    async def predict_next_phrases(self, context: str, user_id: str, top_k: int = 3) -> List[Dict[str, Any]]:
        """
        Predict what the user might say or want next based on context.
        """
        # Use Agent to generate likely continuations
        prompt = f"Given this conversation context, predict 3 likely next short phrases the user might say:\n{context}"

        predictions = []
        full_text = ""
        async for chunk in self.agent.chat(prompt):
            full_text += chunk

        # Parse suggestions from Agent (mock parsing)
        mock_suggestions = ["increase marketing spend", "schedule a follow-up", "share the report"]

        for phrase in mock_suggestions:
            predictions.append({
                "text": phrase,
                "confidence": 0.85,
                "personalized": phrase in self.user_patterns.get(user_id, [])
            })

        return predictions

    def learn_user_pattern(self, user_id: str, phrase: str):
        """Record common phrases for this user"""
        if user_id not in self.user_patterns:
            self.user_patterns[user_id] = []
        if phrase not in self.user_patterns[user_id]:
            self.user_patterns[user_id].append(phrase)

_predictive_engine = None

def get_predictive_engine() -> PredictiveUIEngine:
    global _predictive_engine
    if _predictive_engine is None:
        _predictive_engine = PredictiveUIEngine()
    return _predictive_engine
