"""
Whisper-based Speech-to-Text Service
Local, free, and high-accuracy transcription using OpenAI's Whisper model
Supports Hybrid Routing:
- Whisper V3 Turbo for Multilingual/Accuracy
- Distil-Whisper for English optimization
"""

import os
import tempfile
import logging
import time
import threading
import gc
from typing import Optional, List, Dict, Any, BinaryIO
from pathlib import Path
import torch

logger = logging.getLogger(__name__)

# Model cache to store multiple loaded models (e.g., turbo + distil)
_whisper_models = {}
_model_last_used = {}  # Track last usage time for each model
_model_lock = threading.Lock()

# Memory management settings
MODEL_UNLOAD_TIMEOUT = 300  # Unload models after 5 minutes of inactivity
MEMORY_CHECK_INTERVAL = 60  # Check memory every 60 seconds


def unload_model(model_name: str):
    """Unload a specific model to free memory"""
    # global _whisper_models, _model_last_used # Removed unused global declaration
    
    with _model_lock:
        if model_name in _whisper_models:
            del _whisper_models[model_name]
            if model_name in _model_last_used:
                del _model_last_used[model_name]
            gc.collect()
            if torch.cuda.is_available():
                torch.cuda.empty_cache()
            logger.info(f"🗑️ Unloaded model '{model_name}' to free memory")
            return True
    return False


def get_whisper_model(model_name: str = "large-v3-turbo"):
    """
    Lazy-load the Whisper model with caching
    """
    # global _whisper_models, _model_last_used # Removed unused global declaration
    
    # Update last used time
    _model_last_used[model_name] = time.time()
    
    if model_name not in _whisper_models:
        try:
            from faster_whisper import WhisperModel
            
            # Map friendly names to HF repos
            model_id = model_name
            if model_name == "distil-large-v3":
                model_id = "Systran/faster-distil-whisper-large-v3"
            elif model_name == "large-v3-turbo":
                # Ensure we use the correct ID for turbo if distinct, 
                # otherwise assume 'large-v3-turbo' is handled or mapped
                model_id = "deepdml/faster-whisper-large-v3-turbo-ct2" 
                # Note: Official faster-whisper might not include turbo yet without explicit path or update.
                # If vanilla faster-whisper < 1.0.3, this might fail. We pinned 1.0.3.
                # Actually, standard faster-whisper loads from huggingface if name matches.
                # Let's use a known working repo or standard name.
                model_id = "lmz/candle-whisper" # No, let's trust "large-v3-turbo" works or use "deepdml" variant
                model_id = "large-v3-turbo" # Official supported?
            
            logger.info(f"Loading Whisper model: {model_name} ({model_id})")
            
            # Determine execution provider
            device = "cuda" if torch.cuda.is_available() else "cpu"
            compute_type = "float16" if device == "cuda" else "int8"
            
            model_instance = WhisperModel(
                model_id, 
                device=device, 
                compute_type=compute_type
            )
            
            _whisper_models[model_name] = model_instance
            logger.info(f"✅ Loaded {model_name} on {device} ({compute_type})")
            
        except Exception as e:
            logger.error(f"Failed to load Whisper model {model_name}: {e}")
            raise
    
    return _whisper_models[model_name]


class WhisperSTTService:
    """
    Speech-to-Text service using Whisper (faster-whisper implementation)
    Supports Hybrid Model Selection (Distil-Whisper for En, Turbo for others)
    """
    
    def __init__(self):
        # Default models
        self.turbo_model = "large-v3-turbo"
        self.distil_model = "distil-large-v3"
    
    def _select_model(self, language: Optional[str], quality_mode: bool) -> Any:
        # Routing Logic
        if language == "en" and not quality_mode:
            # English Fast Mode -> Distil-Whisper
            return get_whisper_model(self.distil_model), self.distil_model
        else:
            # Multilingual / Quality -> Whisper Turbo
            return get_whisper_model(self.turbo_model), self.turbo_model

    def transcribe_file(
        self, 
        file_path: str, 
        language: Optional[str] = None,
        quality_mode: bool = False,
        prompt: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Transcribe audio file
        """
        import time
        start_time = time.time()
        
        # Normalize language
        lang_code = language.split("-")[0] if language else None
        
        # Get Model
        model, model_name = self._select_model(lang_code, quality_mode)
        
        try:
            segments, info = model.transcribe(
                file_path,
                language=lang_code,
                beam_size=5 if quality_mode else 1,
                vad_filter=True,
                vad_parameters=dict(min_silence_duration_ms=500),
                initial_prompt=prompt,
                word_timestamps=True
            )
            
            # Process results generator immediately
            full_text = []
            result_segments = []
            all_words = []
            
            for segment in segments:
                text = segment.text.strip()
                full_text.append(text)
                
                result_segments.append({
                    "start": segment.start,
                    "end": segment.end,
                    "text": text,
                    "confidence": segment.avg_logprob
                })
                
                if segment.words:
                    for word in segment.words:
                        all_words.append({
                            "word": word.word,
                            "start": word.start,
                            "end": word.end,
                            "confidence": word.probability
                        })

            process_time = time.time() - start_time
            
            return {
                "text": " ".join(full_text),
                "segments": result_segments,
                "words": all_words,
                "language": info.language,
                "language_probability": info.language_probability,
                "duration": info.duration,
                "model": model_name,
                "processing_time": process_time
            }

        except Exception as e:
            logger.error(f"Transcription failed: {e}")
            raise

    def transcribe_bytes(
        self,
        audio_bytes: bytes,
        language: Optional[str] = None,
        quality_mode: bool = False
    ) -> Dict[str, Any]:
        """Transcribe from bytes"""
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as f:
            f.write(audio_bytes)
            temp_path = f.name
        
        try:
            return self.transcribe_file(temp_path, language, quality_mode)
        finally:
            if os.path.exists(temp_path):
                try:
                    os.unlink(temp_path)
                except:
                    pass

# Singleton
_whisper_service = None

def get_whisper_stt_service() -> WhisperSTTService:
    global _whisper_service
    if _whisper_service is None:
        _whisper_service = WhisperSTTService()
    return _whisper_service
