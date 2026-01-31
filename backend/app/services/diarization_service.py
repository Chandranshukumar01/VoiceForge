"""
Speaker Diarization Service - Clean Implementation
Uses faster-whisper + pyannote.audio directly (no whisperx)

This avoids the KeyError bugs in whisperx alignment while providing
the same functionality.
"""

import os
import gc
import logging
import torch
from typing import Optional, Dict, Any, List
from dotenv import load_dotenv

from app.core.config import get_settings

logger = logging.getLogger(__name__)

# Load environment variables from .env file
load_dotenv()

# Workaround for PyTorch 2.6+ weights_only security restriction
os.environ["TORCH_FORCE_WEIGHTS_ONLY_LOAD"] = "0"


class DiarizationService:
    """
    Speaker Diarization Service using faster-whisper + pyannote.audio.
    
    This implementation avoids whisperx entirely to prevent alignment bugs.
    
    Flow:
    1. Transcribe with faster-whisper (word-level timestamps)
    2. Diarize with pyannote.audio (speaker segments)
    3. Merge speakers with transcript segments
    
    Requires:
    - faster-whisper (already installed)
    - pyannote.audio
    - Valid Hugging Face Token (HF_TOKEN) in .env
    """
    
    def __init__(self):
        self.settings = get_settings()
        
        # Auto-detect GPU (prefer CUDA for speed)
        if torch.cuda.is_available():
            self.device = "cuda"
            self.compute_type = "float16"
            logger.info(f"🚀 Diarization using GPU: {torch.cuda.get_device_name(0)}")
        else:
            self.device = "cpu"
            self.compute_type = "int8"
            logger.info("⚠️ Diarization using CPU (slower)")
        
        # Load HF token
        self.hf_token = os.getenv("HF_TOKEN")
        if not self.hf_token:
            logger.warning("⚠️ HF_TOKEN not found. Speaker diarization will fail.")

        # FFmpeg Setup for Windows
        self._setup_ffmpeg()
    
    def _setup_ffmpeg(self):
        """Auto-configure FFmpeg from imageio-ffmpeg if not in PATH"""
        try:
            import imageio_ffmpeg
            import shutil
            
            ffmpeg_src = imageio_ffmpeg.get_ffmpeg_exe()
            backend_dir = os.getcwd()
            ffmpeg_dest = os.path.join(backend_dir, "ffmpeg.exe")
            
            if not os.path.exists(ffmpeg_dest):
                shutil.copy(ffmpeg_src, ffmpeg_dest)
                logger.info(f"🔧 Configured FFmpeg: {ffmpeg_dest}")
            
            if backend_dir not in os.environ.get("PATH", ""):
                os.environ["PATH"] = backend_dir + os.pathsep + os.environ.get("PATH", "")
                
        except Exception as e:
            logger.warning(f"⚠️ Could not auto-configure FFmpeg: {e}")
    
    def check_requirements(self):
        """Validate requirements before processing"""
        if not self.hf_token:
            raise ValueError(
                "HF_TOKEN is missing. Add HF_TOKEN=your_token to .env file. "
                "Get one at: https://huggingface.co/settings/tokens"
            )
    
    def _get_diarization_pipeline(self):
        """Load pyannote diarization pipeline with PyTorch 2.6+ fix"""
        from pyannote.audio import Pipeline
        
        # Monkey-patch torch.load for PyTorch 2.6+ compatibility
        original_load = torch.load
        def safe_load(*args, **kwargs):
            kwargs.pop('weights_only', None)
            return original_load(*args, **kwargs, weights_only=False)
        
        torch.load = safe_load
        try:
            pipeline = Pipeline.from_pretrained(
                "pyannote/speaker-diarization-3.1",
                use_auth_token=self.hf_token
            )
            if self.device == "cuda":
                pipeline.to(torch.device("cuda"))
            return pipeline
        finally:
            torch.load = original_load
    
    def _transcribe_with_timestamps(self, audio_path: str, language: Optional[str] = None) -> Dict:
        """Transcribe audio using faster-whisper with word timestamps"""
        from faster_whisper import WhisperModel
        
        # CTranslate2 (faster-whisper) doesn't support float16 on all GPUs
        # Use int8 for whisper, but pyannote still benefits from CUDA
        whisper_compute = "int8" if self.device == "cuda" else "int8"
        model = WhisperModel(
            "small",
            device=self.device,
            compute_type=whisper_compute
        )
        
        segments_raw, info = model.transcribe(
            audio_path,
            language=language,
            word_timestamps=True,
            vad_filter=True
        )
        
        segments = []
        for segment in segments_raw:
            segments.append({
                "start": segment.start,
                "end": segment.end,
                "text": segment.text.strip(),
                "words": [
                    {"start": w.start, "end": w.end, "word": w.word}
                    for w in (segment.words or [])
                ]
            })
        
        # Cleanup
        del model
        gc.collect()
        
        return {
            "segments": segments,
            "language": info.language
        }
    
    def _preprocess_audio(self, audio_path: str) -> str:
        """
        Apply noise reduction to audio file.
        Returns path to cleaned audio file.
        """
        try:
            import noisereduce as nr
            import librosa
            import soundfile as sf
            import tempfile
            
            logger.info("🔧 Preprocessing audio (noise reduction)...")
            
            # Load audio
            audio, sr = librosa.load(audio_path, sr=16000, mono=True)
            
            # Apply spectral gating noise reduction
            reduced_noise = nr.reduce_noise(
                y=audio, 
                sr=sr, 
                stationary=True,
                prop_decrease=0.75
            )
            
            # Save to temp file
            temp_file = tempfile.NamedTemporaryFile(suffix=".wav", delete=False)
            sf.write(temp_file.name, reduced_noise, sr)
            
            logger.info(f"  → Noise reduction complete, saved to {temp_file.name}")
            return temp_file.name
            
        except ImportError as e:
            logger.warning(f"⚠️ Audio preprocessing unavailable (install noisereduce, librosa, soundfile): {e}")
            return audio_path
        except Exception as e:
            logger.warning(f"⚠️ Audio preprocessing failed: {e}")
            return audio_path
    
    def _merge_speakers(self, transcript: Dict, diarization) -> List[Dict]:
        """
        Merge speaker labels from diarization with transcript segments.
        
        Uses midpoint matching with nearest-speaker fallback to minimize UNKNOWN labels.
        """
        segments = transcript["segments"]
        result = []
        
        # Build list of speaker turns for efficient lookup
        speaker_turns = [
            (turn.start, turn.end, spk) 
            for turn, _, spk in diarization.itertracks(yield_label=True)
        ]
        
        for seg in segments:
            mid_time = (seg["start"] + seg["end"]) / 2
            speaker = None
            
            # Step 1: Try exact midpoint match
            for start, end, spk in speaker_turns:
                if start <= mid_time <= end:
                    speaker = spk
                    break
            
            # Step 2: If no match, find nearest speaker (fallback)
            if speaker is None and speaker_turns:
                min_distance = float('inf')
                for start, end, spk in speaker_turns:
                    # Distance to nearest edge of speaker segment
                    if mid_time < start:
                        dist = start - mid_time
                    elif mid_time > end:
                        dist = mid_time - end
                    else:
                        dist = 0  # Should have been caught above
                    
                    if dist < min_distance:
                        min_distance = dist
                        speaker = spk
            
            # Final fallback (shouldn't happen)
            if speaker is None:
                speaker = "UNKNOWN"
            
            result.append({
                "start": seg["start"],
                "end": seg["end"],
                "text": seg["text"],
                "speaker": speaker
            })
        
        return result
    
    def process_audio(
        self, 
        audio_path: str, 
        num_speakers: Optional[int] = None,
        min_speakers: Optional[int] = None,
        max_speakers: Optional[int] = None,
        language: Optional[str] = None,
        preprocess: bool = False,
    ) -> Dict[str, Any]:
        """
        Full diarization pipeline: [Preprocess] → Transcribe → Diarize → Merge
        
        Args:
            audio_path: Path to audio file
            num_speakers: Exact number of speakers (optional)
            min_speakers: Minimum speakers (optional)
            max_speakers: Maximum speakers (optional)
            language: Force language code (optional, auto-detected if None)
            preprocess: Apply noise reduction before processing (default: False)
        
        Returns:
            Dict with segments, speaker_stats, language, status
        """
        self.check_requirements()
        
        logger.info(f"🎤 Starting diarization on {self.device}...")
        
        # Optional preprocessing for noise reduction
        processed_path = audio_path
        if preprocess:
            processed_path = self._preprocess_audio(audio_path)
        
        try:
            # Step 1: Transcribe with faster-whisper
            logger.info("Step 1/3: Transcribing audio...")
            transcript = self._transcribe_with_timestamps(processed_path, language)
            detected_lang = transcript["language"]
            logger.info(f"  → Language: {detected_lang}, Segments: {len(transcript['segments'])}")
            
            # Step 2: Diarize with pyannote
            logger.info("Step 2/3: Identifying speakers...")
            pipeline = self._get_diarization_pipeline()
            
            diarization = pipeline(
                processed_path,
                num_speakers=num_speakers,
                min_speakers=min_speakers,
                max_speakers=max_speakers
            )
            
            # Cleanup pipeline
            del pipeline
            gc.collect()
            
            # Step 3: Merge results
            logger.info("Step 3/3: Merging speakers with transcript...")
            segments = self._merge_speakers(transcript, diarization)
            
            # Calculate speaker stats
            speaker_stats = {}
            for seg in segments:
                spk = seg["speaker"]
                dur = seg["end"] - seg["start"]
                speaker_stats[spk] = speaker_stats.get(spk, 0) + dur
            
            logger.info(f"✅ Diarization complete: {len(segments)} segments, {len(speaker_stats)} speakers")
            
            return {
                "segments": segments,
                "speaker_stats": speaker_stats,
                "language": detected_lang,
                "status": "success"
            }
            
        except Exception as e:
            logger.exception("Diarization failed")
            raise e
        finally:
            gc.collect()
            if self.device == "cuda":
                torch.cuda.empty_cache()


# Singleton
_diarization_service = None

def get_diarization_service():
    global _diarization_service
    if not _diarization_service:
        _diarization_service = DiarizationService()
    return _diarization_service
