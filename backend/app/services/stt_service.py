"""
SOTA Unified Speech-to-Text Service
Powered by Whisper Large v3 Turbo & Silero VAD
100% Free, Local-First, RTFx Optimized
"""

import os
import time
import logging
import gc
import threading
from typing import Optional, List, Dict, Any
import torch
import numpy as np
from app.core.config import get_settings
from app.core.adaptive import get_adaptive_manager

from app.core.tier_config import get_current_config, is_feature_enabled

logger = logging.getLogger(__name__)

class STTService:
    _instance = None
    _lock = threading.Lock()

    def __new__(cls):
        with cls._lock:
            if cls._instance is None:
                cls._instance = super(STTService, cls).__new__(cls)
                cls._instance._initialized = False
            return cls._instance

    def __init__(self, model_size: Optional[str] = None):
        if self._initialized:
            return

        self.settings = get_settings()
        self.adaptive = get_adaptive_manager()
        
        # Check tier configuration
        self.tier_config = get_current_config()
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        
        # Use tier-specified model or override
        if model_size:
            self.model_name = f"whisper-{model_size}"
        else:
            self.model_name = self.tier_config.stt_model.name if self.tier_config.stt_enabled else None
        
        self._model = None
        self._vad_model = None
        self._initialized = True
        
        if self.tier_config.stt_enabled:
            logger.info(f"🎤 STT Service initialized ({self.device}) - Model: {self.model_name}")
        else:
            logger.warning("🎤 STT Service disabled in current tier")

    def _load_model(self):
        """Load Whisper model with error handling and fallback strategies"""
        if self._model is not None:
            return
            
        try:
            from faster_whisper import WhisperModel
            
            # Try requested device first
            compute_type = "float16" if self.device == "cuda" else "int8"
            
            try:
                self._model = WhisperModel(
                    self.model_name, 
                    device=self.device, 
                    compute_type=compute_type,
                    download_root=os.path.join(os.path.expanduser("~"), ".cache", "whisper")
                )
                logger.info(f"✅ Whisper {self.model_name} loaded on {self.device}")
            except Exception as device_error:
                # Fallback to CPU if CUDA fails
                if self.device == "cuda":
                    logger.warning(f"⚠️ Failed to load on CUDA: {device_error}. Falling back to CPU...")
                    self.device = "cpu"
                    compute_type = "int8"
                    self._model = WhisperModel(
                        self.model_name, 
                        device="cpu", 
                        compute_type=compute_type,
                        download_root=os.path.join(os.path.expanduser("~"), ".cache", "whisper")
                    )
                    logger.info(f"✅ Whisper {self.model_name} loaded on CPU (fallback)")
                else:
                    raise
                    
        except Exception as e:
            logger.error(f"❌ Failed to load Whisper model: {e}")
            raise RuntimeError(f"STT model initialization failed: {e}")

    async def transcribe(self, audio_path: str, language: str = None, quality_mode: bool = False, isolate_vocals: bool = False) -> Dict[str, Any]:
        start_time = time.time()

        if isolate_vocals:
            from app.services.audio_service import get_audio_service
            audio_service = get_audio_service()
            stems = await audio_service.separate_sources(audio_path, os.path.dirname(audio_path))
            if "vocals" in stems:
                logger.info(f"🎤 Using isolated vocals for transcription: {stems['vocals']}")
                audio_path = stems['vocals']

        self._load_model()
        
        # batch_size=8 for ~3x speedup vs single-item (Section 9.3)
        segments, info = self._model.transcribe(
            audio_path,
            language=language,
            beam_size=5 if quality_mode else 1,
            word_timestamps=True,
            vad_filter=True,
            batch_size=8,
        )
        
        processed_segments = []
        full_text = []
        
        for segment in segments:
            full_text.append(segment.text.strip())
            processed_segments.append({
                "start": segment.start,
                "end": segment.end,
                "text": segment.text.strip(),
                "confidence": segment.avg_logprob,
                "words": [{"word": w.word, "start": w.start, "end": w.end, "probability": w.probability} for w in (segment.words or [])]
            })
            
        duration = info.duration
        proc_time = time.time() - start_time
        
        return {
            "text": " ".join(full_text),
            "segments": processed_segments,
            "language": info.language,
            "duration": duration,
            "processing_time": proc_time,
            "rtfx": duration / proc_time if proc_time > 0 else 0
        }

def get_stt_service() -> STTService:
    return STTService()
