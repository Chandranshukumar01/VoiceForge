"""
SOTA Speaker Diarization Service
Powered by Pyannote 3.1 + WhisperX for word-level alignment
100% Free, Local-First
"""

import os
import gc
import logging
import torch
from typing import Optional, Dict, Any, List
from app.core.config import get_settings

logger = logging.getLogger(__name__)

class DiarizationService:
    def __init__(self):
        self.settings = get_settings()
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        self.hf_token = os.getenv("HF_TOKEN")
        self._whisper_model = None
        self._alignment_models = {} # lang -> (model, metadata)
        self._diarize_pipeline = None
        
        if not self.hf_token:
            logger.warning("⚠️ HF_TOKEN missing - Diarization will fail")

    def _load_whisper_model(self):
        if self._whisper_model is None:
            import whisperx
            logger.info(f"🔥 Loading WhisperX Large-v3 on {self.device}...")
            self._whisper_model = whisperx.load_model("large-v3", self.device, compute_type="float16" if self.device == "cuda" else "int8")

    def _load_align_model(self, language_code: str):
        if language_code not in self._alignment_models:
            import whisperx
            logger.info(f"🔥 Loading WhisperX alignment model for {language_code}...")
            self._alignment_models[language_code] = whisperx.load_align_model(language_code=language_code, device=self.device)
        return self._alignment_models[language_code]

    def _load_diarize_pipeline(self):
        if self._diarize_pipeline is None:
            import whisperx
            logger.info(f"🔥 Loading Pyannote 3.1 Diarization Pipeline...")
            self._diarize_pipeline = whisperx.DiarizationPipeline(use_auth_token=self.hf_token, device=self.device)

    def process_audio(self, audio_path: str, num_speakers: int = None) -> Dict[str, Any]:
        """
        Diarize audio using Pyannote 3.1 and align with WhisperX
        Uses cached models for high performance.
        """
        import whisperx
        
        # 1. Transcribe with WhisperX
        self._load_whisper_model()
        audio = whisperx.load_audio(audio_path)
        logger.info("⚡ WhisperX transcription (cached)...")
        result = self._whisper_model.transcribe(audio, batch_size=16)
        
        # 2. Align with WhisperX
        lang = result["language"]
        model_a, metadata = self._load_align_model(lang)
        logger.info(f"⚡ WhisperX alignment for {lang} (cached)...")
        result = whisperx.align(result["segments"], model_a, metadata, audio, self.device, return_char_alignments=False)
        
        # 3. Diarize with Pyannote 3.1
        self._load_diarize_pipeline()
        logger.info("⚡ Pyannote 3.1 diarization (cached)...")
        diarize_segments = self._diarize_pipeline(audio, min_speakers=num_speakers, max_speakers=num_speakers)
        
        # 4. Assign speakers to aligned segments
        logger.info("⚡ Merging speakers...")
        result = whisperx.assign_word_speakers(diarize_segments, result)
        
        # Manual cleanup of audio from RAM
        del audio
        if self.device == "cuda":
            import torch
            torch.cuda.empty_cache()
            import gc
            gc.collect()
        
        return {
            "segments": result["segments"],
            "language": result["language"],
            "word_segments": result.get("word_segments", [])
        }

_diarization_service = None

def get_diarization_service():
    global _diarization_service
    if not _diarization_service:
        _diarization_service = DiarizationService()
    return _diarization_service
