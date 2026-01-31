"""
Voice Cloning Service (Coqui XTTS)
High-quality multi-lingual text-to-speech with voice cloning capabilities.
"""

import os
import logging
import torch
import gc
from typing import List, Optional, Dict, Any
from pathlib import Path
import tempfile

logger = logging.getLogger(__name__)

class CloneService:
    """
    Service for Voice Cloning using Coqui XTTS v2.
    """
    
    def __init__(self):
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        self.tts = None
        self.model_name = "tts_models/multilingual/multi-dataset/xtts_v2"
        self.loaded = False

    def load_model(self):
        """Lazy load the heavy XTTS model"""
        if self.loaded:
            return

        try:
            logger.info(f"Loading XTTS model ({self.device})... This may take a while.")
            from TTS.api import TTS
            
            # Load model
            self.tts = TTS(self.model_name).to(self.device)
            self.loaded = True
            logger.info("✅ XTTS Model loaded successfully")
            
        except ImportError as e:
            logger.error("TTS library not installed. Please install 'TTS'.")
            raise ImportError("Voice Cloning requires 'TTS' library.")
        except Exception as e:
            logger.error(f"Failed to load XTTS model: {e}")
            raise e

    def unload_model(self):
        """Unload model to free VRAM"""
        if self.tts:
            del self.tts
            self.tts = None
            self.loaded = False
            gc.collect()
            torch.cuda.empty_cache()
            logger.info("🗑️ XTTS Model unloaded")

    def clone_voice(
        self,
        text: str,
        speaker_wav_paths: List[str],
        language: str = "en",
        output_path: Optional[str] = None
    ) -> str:
        """
        Synthesize speech in the style of the reference audio.
        """
        if not self.loaded:
            self.load_model()
            
        if not output_path:
            with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as f:
                output_path = f.name
                
        try:
            # XTTS synthesis
            # Note: speaker_wav can be a list of files for better cloning
            self.tts.tts_to_file(
                text=text,
                speaker_wav=speaker_wav_paths,
                language=language,
                file_path=output_path,
                split_sentences=True
            )
            
            logger.info(f"Cloned speech generated: {output_path}")
            return output_path
            
        except Exception as e:
            logger.error(f"Cloning failed: {e}")
            raise e

    def get_supported_languages(self) -> List[str]:
        # XTTS v2 supported languages
        return ["en", "es", "fr", "de", "it", "pt", "pl", "tr", "ru", "nl", "cs", "ar", "zh-cn", "ja", "hu", "ko"]

# Singleton
_clone_service = None

def get_clone_service():
    global _clone_service
    if _clone_service is None:
        _clone_service = CloneService()
    return _clone_service
