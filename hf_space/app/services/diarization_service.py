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
        if not self.hf_token:
            logger.warning("⚠️ HF_TOKEN missing - Diarization will fail")

    def process_audio(self, audio_path: str, num_speakers: int = None) -> Dict[str, Any]:
        """
        Diarize audio using Pyannote 3.1 and align with WhisperX
        """
        import whisperx
        
        # 1. Transcribe with WhisperX
        logger.info("🔥 WhisperX transcription...")
        model = whisperx.load_model("large-v3", self.device, compute_type="float16")
        audio = whisperx.load_audio(audio_path)
        result = model.transcribe(audio, batch_size=16)
        
        # 2. Align with WhisperX
        logger.info("🔥 WhisperX alignment...")
        model_a, metadata = whisperx.load_align_model(language_code=result["language"], device=self.device)
        result = whisperx.align(result["segments"], model_a, metadata, audio, self.device, return_char_alignments=False)
        
        # 3. Diarize with Pyannote 3.1
        logger.info("🔥 Pyannote 3.1 diarization...")
        diarize_model = whisperx.DiarizationPipeline(use_auth_token=self.hf_token, device=self.device)
        diarize_segments = diarize_model(audio, min_speakers=num_speakers, max_speakers=num_speakers)
        
        # 4. Assign speakers to aligned segments
        logger.info("🔥 Merging speakers...")
        result = whisperx.assign_word_speakers(diarize_segments, result)
        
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
