import logging
import json
from typing import List, Dict, Any, Optional
from datetime import datetime
from app.services.agent_service import get_agent_service
from app.core.config import get_settings

logger = logging.getLogger(__name__)

class PredictiveUIEngine:
    """
    Agentic Co-Pilot: Predicts user's next actions and phrases
    leveraging conversation context and habit tracking.
    """

    def __init__(self):
        self.agent = get_agent_service()
        self.settings = get_settings()
        # In-memory habit window: user_id -> List of last 50 actions/phrases
        self.habit_window = {}
        self.window_size = 50
        logger.info("🤖 Agentic Co-Pilot (Predictive UI) Initialized")

    def _get_context_summary(self, context_list: List[str]) -> str:
        """Helper to format recent context for the Agent"""
        return "\n".join(context_list[-5:]) if context_list else "No prior context."

    async def predict_next_steps(self, context: List[str], user_id: str) -> List[Dict[str, Any]]:
        """
        Predict what the user might want to do or say next.
        Uses structured JSON output from the Agent.
        """
        recent_context = self._get_context_summary(context)
        user_habits = self.habit_window.get(user_id, [])

        habit_str = ", ".join(user_habits[-10:]) if user_habits else "No specific patterns detected yet."

        prompt = f"""As an Agentic Co-Pilot, analyze the conversation context and user habits.

        Recent Context:
        {recent_context}

        User Habits (Recent):
        {habit_str}

        Predict the top 3 most likely NEXT ACTIONS or PHRASES the user will want.
        Actions should be UI commands (e.g., "Export to PDF", "Translate to Spanish").
        Phrases should be likely speech continuations.

        Respond ONLY with a JSON list of objects:
        [
            {{"text": "phrase/action", "type": "action|phrase", "confidence": 0.0-1.0, "reason": "why suggested"}}
        ]
        """

        try:
            full_response = ""
            async for chunk in self.agent.chat(prompt):
                full_response += chunk

            # Extract JSON if wrapped in markdown
            if "```json" in full_response:
                full_response = full_response.split("```json")[1].split("```")[0].strip()
            elif "```" in full_response:
                full_response = full_response.split("```")[1].strip()

            predictions = json.loads(full_response.strip())

            # Post-process: Add personalization flag
            for pred in predictions:
                pred["personalized"] = pred["text"] in user_habits
                pred["timestamp"] = datetime.now().isoformat()

            return predictions

        except Exception as e:
            logger.error(f"Predictive engine failed: {e}")
            return [
                {"text": "Continue recording", "type": "action", "confidence": 0.5, "personalized": False},
                {"text": "Summarize transcript", "type": "action", "confidence": 0.4, "personalized": False}
            ]

    def record_interaction(self, user_id: str, text: str):
        """Record an interaction to build user habits (Sliding Window)"""
        if user_id not in self.habit_window:
            self.habit_window[user_id] = []

        # Avoid duplicate consecutive entries
        if not self.habit_window[user_id] or self.habit_window[user_id][-1] != text:
            self.habit_window[user_id].append(text)

            # Maintain sliding window
            if len(self.habit_window[user_id]) > self.window_size:
                self.habit_window[user_id].pop(0)

            logger.debug(f"Recorded habit for {user_id}: {text[:30]}...")

# Singleton
_predictive_engine = None

def get_predictive_engine() -> PredictiveUIEngine:
    global _predictive_engine
    if _predictive_engine is None:
        _predictive_engine = PredictiveUIEngine()
    return _predictive_engine
