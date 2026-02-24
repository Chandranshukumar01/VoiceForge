"""
SOTA Voice Cloning Service
Primary: Fish Speech (FishAudio S1) — #1 TTS-Arena2 2026
Fallback: XTTS v2 — proven multilingual quality
100% Free, Local-First, Portfolio-safe
"""

import os
import logging
import torch
import shutil
import tempfile
from pathlib import Path
from typing import List, Optional, Dict, Any
from app.core.config import get_settings

logger = logging.getLogger(__name__)


class CloneService:
    """
    Dual-engine voice cloning:
      1. Fish Speech (primary) — top-ranked open-source cloning, 3-10s reference
      2. XTTS v2 (fallback) — multilingual, well-tested
    User decides which engine to use; Fish Speech is the default.
    """

    def __init__(self):
        self.settings = get_settings()
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        self._fish_model = None
        self._xtts_model = None
        self._active_engine = "fish_speech"  # default primary
        logger.info(f"🗣️ Clone Service initialized on {self.device}")

    # ── Fish Speech (Primary) ──────────────────────────────────────────

    def _load_fish_speech(self):
        """Lazy load Fish Speech for voice cloning"""
        if self._fish_model is None:
            try:
                import fish_speech
                from fish_speech.models import FishSpeechTTS
                logger.info(f"🐟 Loading Fish Speech on {self.device}...")
                self._fish_model = FishSpeechTTS.from_pretrained(
                    "fishaudio/fish-speech-1.5",
                    device=self.device
                )
                logger.info("✅ Fish Speech loaded (Primary engine)")
            except ImportError:
                logger.warning("⚠️ fish_speech not installed – falling back to XTTS v2")
                self._fish_model = False
            except Exception as e:
                logger.error(f"Failed to load Fish Speech: {e}")
                self._fish_model = False

    def _clone_with_fish(self, text: str, speaker_wav_paths: List[str],
                         language: str, output_path: str) -> str:
        """Clone using Fish Speech"""
        self._load_fish_speech()
        if not self._fish_model:
            raise RuntimeError("Fish Speech model not available")

        logger.info(f"🐟 Cloning with Fish Speech (Lang: {language})...")
        # Fish Speech uses reference audio for zero-shot cloning
        self._fish_model.synthesize(
            text=text,
            reference_audio=speaker_wav_paths[0],  # Primary reference
            output_path=output_path,
            language=language,
        )
        logger.info(f"✅ Fish Speech clone saved to {output_path}")
        return output_path

    # ── XTTS v2 (Fallback) ─────────────────────────────────────────────

    def _load_xtts(self):
        """Lazy load high-quality XTTS v2 model"""
        if self._xtts_model is None:
            try:
                from TTS.api import TTS
                logger.info(f"🔥 Loading XTTS v2 on {self.device}...")
                self._xtts_model = TTS("tts_models/multilingual/multi-dataset/xtts_v2").to(self.device)
                logger.info("✅ XTTS v2 loaded (Fallback engine)")
            except Exception as e:
                logger.error(f"Failed to load XTTS: {e}")
                self._xtts_model = False

    def _clone_with_xtts(self, text: str, speaker_wav_paths: List[str],
                         language: str, output_path: str) -> str:
        """Clone using XTTS v2"""
        self._load_xtts()
        if not self._xtts_model:
            raise RuntimeError("Voice cloning model (XTTS v2) not available")

        logger.info(f"🎤 Cloning with XTTS v2 (Lang: {language})...")
        self._xtts_model.tts_to_file(
            text=text,
            speaker_wav=speaker_wav_paths,
            language=language,
            file_path=output_path
        )
        logger.info(f"✅ XTTS v2 clone saved to {output_path}")
        return output_path

    # ── Public API ──────────────────────────────────────────────────────

    def set_engine(self, engine: str):
        """Switch between 'fish_speech' and 'xtts_v2'"""
        if engine not in ("fish_speech", "xtts_v2"):
            raise ValueError(f"Unknown engine: {engine}. Use 'fish_speech' or 'xtts_v2'")
        self._active_engine = engine
        logger.info(f"🔄 Clone engine switched to: {engine}")

    def get_engine(self) -> str:
        return self._active_engine

    def clone_voice(self, text: str, speaker_wav_paths: List[str],
                    language: str, output_path: str,
                    engine: Optional[str] = None) -> str:
        """
        Clone voice using the selected engine.
        Falls back to XTTS v2 if Fish Speech fails.
        """
        use_engine = engine or self._active_engine

        if use_engine == "fish_speech":
            try:
                return self._clone_with_fish(text, speaker_wav_paths, language, output_path)
            except Exception as e:
                logger.warning(f"⚠️ Fish Speech failed ({e}), falling back to XTTS v2")
                return self._clone_with_xtts(text, speaker_wav_paths, language, output_path)
        else:
            return self._clone_with_xtts(text, speaker_wav_paths, language, output_path)

    async def quality_check(self, output_path: str, reference_path: str) -> Dict[str, Any]:
        """
        Perform a SOTA quality check by comparing the cloned audio
        with the original reference using ECAPA-TDNN embeddings.
        """
        from app.services.security_service import get_security_service
        security = get_security_service()

        import torchaudio
        try:
            from speechbrain.pretrained import EncoderClassifier
        except ImportError:
            EncoderClassifier = None

        security._load_biometrics()
        if not security._biometric_model and not EncoderClassifier:
            return {"error": "Quality check model not available"}

        signal, fs = torchaudio.load(reference_path)
        if fs != 16000:
            resampler = torchaudio.transforms.Resample(fs, 16000)
            signal = resampler(signal)

        emb = security._biometric_model.encode_batch(signal.to(self.device))
        result = await security.verify_speaker(output_path, emb[0][0].tolist())

        return {
            "similarity_score": result["confidence"],
            "is_high_quality": result["verified"],
            "threshold": result["threshold"],
            "engine_used": self._active_engine,
            "verdict": "High fidelity" if result["verified"] else "Low similarity"
        }

    def get_supported_languages(self):
        return ["en", "es", "fr", "de", "it", "pt", "pl", "tr", "ru",
                "nl", "cs", "ar", "zh-cn", "ja", "hu", "ko"]

    def get_engines_status(self) -> Dict[str, Any]:
        """Report which engines are available"""
        return {
            "active_engine": self._active_engine,
            "fish_speech": {
                "loaded": self._fish_model is not None and self._fish_model is not False,
                "available": self._fish_model is not False,
            },
            "xtts_v2": {
                "loaded": self._xtts_model is not None and self._xtts_model is not False,
                "available": self._xtts_model is not False,
            }
        }


_clone_service = None

def get_clone_service() -> CloneService:
    global _clone_service
    if _clone_service is None:
        _clone_service = CloneService()
    return _clone_service
