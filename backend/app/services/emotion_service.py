"""
Emotion Analysis Service
Detects emotion from audio using Wav2Vec2 and text using NLP
"""

import logging
import os
import numpy as np
import torch
import torch.nn.functional as F
from typing import Dict, List, Any, Optional

from app.core.config import get_settings

logger = logging.getLogger(__name__)


class EmotionService:
    """
    Service for Speech Emotion Recognition (SER).
    Uses 'ehcalabres/wav2vec2-lg-xlsr-en-speech-emotion-recognition'
    """
    
    def __init__(self):
        self.model_name = "ehcalabres/wav2vec2-lg-xlsr-en-speech-emotion-recognition"
        self._model = None
        self._processor = None
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        
        # Supported emotions in model's order
        self.emotions = [
            "angry", "calm", "disgust", "fearful", 
            "happy", "neutral", "sad", "surprised"
        ]

    def _load_model(self):
        """Lazy load model to save RAM"""
        if self._model is None:
            try:
                from transformers import Wav2Vec2Processor, Wav2Vec2ForSequenceClassification
                
                logger.info(f"🎭 Loading Emotion Model ({self.device})...")
                self._processor = Wav2Vec2Processor.from_pretrained(self.model_name)
                self._model = Wav2Vec2ForSequenceClassification.from_pretrained(self.model_name)
                self._model.to(self.device)
                logger.info("✅ Emotion Model loaded")
            except Exception as e:
                logger.error(f"Failed to load emotion model: {e}")
                raise

    def analyze_audio(self, audio_path: str) -> Dict[str, Any]:
        """
        Analyze emotion of an entire audio file.
        
        Args:
            audio_path: Path to audio file
            
        Returns:
            Dict with dominant emotion and probability distribution
        """
        import librosa
        
        self._load_model()
        
        try:
            # Load audio using librosa (16kHz required for Wav2Vec2)
            # Duration limit: Analyze first 30s max for MVP to avoid OOM
            # For full file, we should chunk it.
            y, sr = librosa.load(audio_path, sr=16000, duration=60)
            
            inputs = self._processor(y, sampling_rate=16000, return_tensors="pt", padding=True)
            inputs = {k: v.to(self.device) for k, v in inputs.items()}

            with torch.no_grad():
                logits = self._model(**inputs).logits
            
            # Get probabilities
            probs = F.softmax(logits, dim=-1)[0].cpu().numpy()
            
            # Map to emotions
            scores = {
                self.emotions[i]: float(probs[i]) 
                for i in range(len(self.emotions))
            }
            
            # Get dominant
            dominant = max(scores, key=scores.get)
            
            return {
                "dominant_emotion": dominant,
                "confidence": scores[dominant],
                "distribution": scores
            }
            
        except Exception as e:
            logger.error(f"Audio emotion analysis failed: {e}")
            raise e

    def analyze_audio_segment(self, audio_data: np.ndarray, sr: int = 16000) -> Dict[str, Any]:
        """
        Analyze a raw numpy audio segment.
        """
        self._load_model()
        
        try:
            inputs = self._processor(audio_data, sampling_rate=sr, return_tensors="pt", padding=True)
            inputs = {k: v.to(self.device) for k, v in inputs.items()}

            with torch.no_grad():
                logits = self._model(**inputs).logits
            
            probs = F.softmax(logits, dim=-1)[0].cpu().numpy()
            scores = {self.emotions[i]: float(probs[i]) for i in range(len(self.emotions))}
            dominant = max(scores, key=scores.get)
            
            return {
                "emotion": dominant,
                "score": scores[dominant]
            }
        except Exception as e:
            logger.error(f"Segment analysis failed: {e}")
            return {"emotion": "neutral", "score": 0.0}


# Singleton
_emotion_service = None

def get_emotion_service() -> EmotionService:
    global _emotion_service
    if _emotion_service is None:
        _emotion_service = EmotionService()
    return _emotion_service
