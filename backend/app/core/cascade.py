"""
SOTA Model Cascade Engine
Implements early-exit inference for STT (Tiny -> Base -> Turbo)
"""

import logging
import time
from typing import Dict, Any, List, Optional
from app.services.stt_service import STTService

logger = logging.getLogger(__name__)

class STTCascade:
    """
    Expert-level Model Cascade for Speech-to-Text.
    Optimizes for the 'Clear Audio' common case to save 70%+ compute.
    """
    def __init__(self):
        self._tiers = [
            {"size": "tiny", "exit_threshold": -0.5, "name": "Tier 1: Draft"},
            {"size": "base", "exit_threshold": -0.8, "name": "Tier 2: Balanced"},
            {"size": "large-v3-turbo", "exit_threshold": None, "name": "Tier 3: SOTA Fallback"}
        ]
        self._services = {} # Lazy-loaded STTServices

    def _get_service(self, size: str) -> STTService:
        if size not in self._services:
            self._services[size] = STTService(model_size=size)
        return self._services[size]

    async def transcribe_cascade(
        self,
        audio_path: str,
        language: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Executes the model cascade: Tiny -> Base -> Turbo.
        Exits early if the confidence (avg_logprob) exceeds the tier threshold.
        """
        start_time = time.time()
        final_result = None
        current_tier_idx = 0

        for tier in self._tiers:
            size = tier["size"]
            threshold = tier["exit_threshold"]
            
            logger.info(f"💎 Cascade: Attempting {tier['name']} ({size})...")
            service = self._get_service(size)
            
            # Note: transcribe is async
            result = await service.transcribe(audio_path, language=language)
            
            # Confidence metric: avg_logprob from segments
            # We take the worst-performing segment as the lower bound for safety
            segments = result.get("segments", [])
            if not segments:
                # No speech detected, exit
                return result

            # Expert: use a weighted average or min logprob
            min_logprob = min([s["confidence"] for s in segments])
            
            logger.debug(f"📊 Tier {size} min_logprob: {min_logprob:.2f}")

            if threshold is None or min_logprob > threshold:
                logger.info(f"✅ Cascade: Early Exit at {tier['name']} (Confidence {min_logprob:.2f} > {threshold})")
                final_result = result
                final_result["cascade_exit_tier"] = size
                break
            
            logger.warning(f"⚠️ Cascade: {tier['name']} confidence too low ({min_logprob:.2f}). Promoting...")
            current_tier_idx += 1

        final_result["total_cascade_time"] = time.time() - start_time
        return final_result

_cascade = None

def get_stt_cascade() -> STTCascade:
    global _cascade
    if _cascade is None:
        _cascade = STTCascade()
    return _cascade
