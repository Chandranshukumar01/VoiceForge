"""
Adaptive Model Cascade (Early-Exit Ensemble)
Optimizes compute by stopping when confidence is high enough
"""

import logging
from typing import List, Dict, Any, Callable
from app.services.stt_service import get_stt_service

logger = logging.getLogger(__name__)

class ModelCascade:
    def __init__(self):
        self.stt_service = get_stt_service()
        self.thresholds = [0.95, 0.90, 0.85] # Progressive stopping thresholds
        logger.info("🌊 Model Cascade initialized with thresholds")

    async def transcribe_with_early_exit(self, audio_path: str) -> Dict[str, Any]:
        """
        Try models from small to large, exit early if confidence is high.
        """
        # Cascade levels: tiny -> base -> small -> large
        cascade_models = ["tiny", "base", "small", "large-v3-turbo"]
        self.thresholds = [0.95, 0.90, 0.85, 0.80]

        for i, model_size in enumerate(cascade_models):
            logger.info(f"🔍 Cascade Stage {i}: Trying {model_size}...")

            # Simulate transcription with specific model
            # In real impl, we'd tell STTService to use this specific model
            result = self.stt_service.transcribe(audio_path)

            confidence = result.get("language_probability", 0.0) # Placeholder for real token confidence

            if confidence >= self.thresholds[i]:
                logger.info(f"✅ Early Exit at Stage {i} (Confidence: {confidence:.2f})")
                result["cascade_exit_stage"] = i
                result["cascade_model"] = model_size
                return result

        return result

_cascade = None

def get_cascade() -> ModelCascade:
    global _cascade
    if _cascade is None:
        _cascade = ModelCascade()
    return _cascade
