"""
Speech-to-Text Service
Facade for Speech-to-Text services (Google Cloud or Local Whisper)
"""

import os
import time
import logging
from typing import Optional, List, Tuple, Any, Union
from pathlib import Path

from ..core.config import get_settings, LANGUAGE_METADATA
from ..schemas.stt import (
    TranscriptionResponse,
    TranscriptionSegment,
    TranscriptionWord,
    LanguageInfo,
)

# Import services
from google.cloud import speech_v1 as speech
from google.cloud.speech_v1 import types
from .whisper_stt_service import get_whisper_stt_service

logger = logging.getLogger(__name__)
settings = get_settings()


class STTService:
    """
    Speech-to-Text service facade
    """
    
    def __init__(self):
        """Initialize the STT client"""
        self.use_local = settings.use_local_services
        
        if not self.use_local:
            # Set Google credentials
            os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = settings.google_application_credentials
            self._client = None
    
    @property
    def client(self) -> speech.SpeechClient:
        """Lazy-load the Google Speech client"""
        if self._client is None:
            self._client = speech.SpeechClient()
        return self._client
    
    @property
    def whisper_service(self):
        """Lazy-load local Whisper service"""
        return get_whisper_stt_service(settings.whisper_model)
    
    def get_supported_languages(self) -> List[LanguageInfo]:
        """Get list of supported languages"""
        languages = []
        
        # Whisper supports many more languages, but we'll stick to our curated list for now
        # You could expand this list for Whisper if desired
        lang_list = settings.supported_languages_list
        
        for code in lang_list:
            meta = LANGUAGE_METADATA.get(code, {})
            languages.append(LanguageInfo(
                code=code,
                name=meta.get("name", code),
                native_name=meta.get("native", code),
                flag=meta.get("flag", "🌐"),
                stt_supported=True,
                tts_supported=True,
            ))
        return languages
    
    def transcribe_file(
        self,
        audio_path: str,
        language: str = "en-US",
        enable_automatic_punctuation: bool = True,
        enable_word_time_offsets: bool = True,
        enable_speaker_diarization: bool = False,
        diarization_speaker_count: Optional[int] = None,
        sample_rate: Optional[int] = None,
        encoding: Optional[str] = None,
    ) -> TranscriptionResponse:
        """Transcribe an audio file using selected backend"""
        if self.use_local:
            return self._transcribe_with_whisper(
                audio_path, language, enable_word_time_offsets
            )
        else:
            return self._transcribe_with_google(
                audio_path, language, enable_automatic_punctuation, 
                enable_word_time_offsets, enable_speaker_diarization, 
                diarization_speaker_count, sample_rate, encoding
            )

    def _transcribe_with_whisper(
        self,
        audio_path: str,
        language: str,
        enable_word_timestamps: bool
    ) -> TranscriptionResponse:
        """Internal method for Whisper transcription"""
        result = self.whisper_service.transcribe_file(
            audio_path, language, enable_word_timestamps
        )
        
        # Convert dict result to TranscriptionResponse
        return TranscriptionResponse(
            text=result["text"],
            segments=[TranscriptionSegment(**s) for s in result["segments"]],
            words=[TranscriptionWord(**w) for w in result["words"]] if result["words"] else None,
            language=result["language"],
            confidence=result["confidence"],
            duration=result["duration"],
            word_count=result["word_count"],
            processing_time=result["processing_time"],
        )

    def _transcribe_with_google(
        self,
        audio_path: str,
        language: str,
        enable_automatic_punctuation: bool,
        enable_word_time_offsets: bool,
        enable_speaker_diarization: bool,
        diarization_speaker_count: Optional[int],
        sample_rate: Optional[int],
        encoding: Optional[str],
    ) -> TranscriptionResponse:
        """Internal method for Google Cloud transcription"""
        start_time = time.time()
        
        # Read audio file
        audio_path = Path(audio_path)
        if not audio_path.exists():
            raise FileNotFoundError(f"Audio file not found: {audio_path}")
        
        with open(audio_path, "rb") as audio_file:
            content = audio_file.read()
        
        # Detect encoding from file extension
        ext = audio_path.suffix.lower()
        if encoding is None:
            encoding = self._get_encoding_from_extension(ext)
        
        # Create audio object
        audio = types.RecognitionAudio(content=content)
        
        # Build recognition config
        config_params = {
            "encoding": encoding,
            "language_code": language,
            "enable_automatic_punctuation": enable_automatic_punctuation,
            "enable_word_time_offsets": enable_word_time_offsets,
        }
        
        # Add sample rate if specified
        if sample_rate:
            config_params["sample_rate_hertz"] = sample_rate
        
        # Add speaker diarization if requested
        if enable_speaker_diarization:
            diarization_config = types.SpeakerDiarizationConfig(
                enable_speaker_diarization=True,
                min_speaker_count=2,
                max_speaker_count=diarization_speaker_count or 6,
            )
            config_params["diarization_config"] = diarization_config
        
        config = types.RecognitionConfig(**config_params)
        
        # Perform transcription
        logger.info(f"Starting Google transcription for {audio_path.name} in {language}")
        
        try:
            response = self.client.recognize(config=config, audio=audio)
        except Exception as e:
            logger.error(f"Transcription failed: {e}")
            raise
        
        # Process results
        full_text = ""
        segments = []
        words = []
        total_confidence = 0.0
        result_count = 0
        
        for result in response.results:
            if not result.alternatives:
                continue
                
            alternative = result.alternatives[0]
            full_text += alternative.transcript + " "
            total_confidence += alternative.confidence
            result_count += 1
            
            # Extract word-level timestamps
            if enable_word_time_offsets and hasattr(alternative, 'words'):
                for word_info in alternative.words:
                    word = TranscriptionWord(
                        word=word_info.word,
                        start_time=word_info.start_time.total_seconds(),
                        end_time=word_info.end_time.total_seconds(),
                        confidence=alternative.confidence,
                    )
                    words.append(word)
            
            # Create segment
            if words:
                segment = TranscriptionSegment(
                    text=alternative.transcript,
                    start_time=words[0].start_time if words else 0.0,
                    end_time=words[-1].end_time if words else 0.0,
                    speaker=None,  # Speaker diarization would populate this
                    confidence=alternative.confidence,
                    words=[w.model_dump() for w in words] if words else None,
                )
                segments.append(segment)
        
        # Calculate metrics
        full_text = full_text.strip()
        word_count = len(full_text.split()) if full_text else 0
        avg_confidence = total_confidence / result_count if result_count > 0 else 0.0
        duration = words[-1].end_time if words else 0.0
        processing_time = time.time() - start_time
        
        return TranscriptionResponse(
            text=full_text,
            segments=[s.model_dump() for s in segments],
            words=[w.model_dump() for w in words],
            language=language,
            detected_language=None,
            confidence=avg_confidence,
            duration=duration,
            word_count=word_count,
            processing_time=processing_time,
        )
    
    def transcribe_bytes(
        self,
        audio_content: bytes,
        language: str = "en-US",
        encoding: str = "LINEAR16",
        sample_rate: int = 16000,
        enable_automatic_punctuation: bool = True,
    ) -> TranscriptionResponse:
        """Transcribe bytes using selected backend"""
        if self.use_local:
            result = self.whisper_service.transcribe_bytes(
                audio_content, language, True
            )
            return TranscriptionResponse(
                text=result["text"],
                segments=[TranscriptionSegment(**s) for s in result["segments"]],
                words=[TranscriptionWord(**w) for w in result["words"]],
                language=result["language"],
                confidence=result["confidence"],
                duration=result["duration"],
                word_count=result["word_count"],
                processing_time=result["processing_time"],
            )
        else:
            # Re-implement simple Google bytes transcription here if preserving it
            start_time = time.time()
            audio = types.RecognitionAudio(content=audio_content)
            config = types.RecognitionConfig(
                encoding=getattr(types.RecognitionConfig.AudioEncoding, encoding),
                sample_rate_hertz=sample_rate,
                language_code=language,
                enable_automatic_punctuation=enable_automatic_punctuation,
                enable_word_time_offsets=True,
            )
            response = self.client.recognize(config=config, audio=audio)
            
            full_text = ""
            confidence = 0.0
            for result in response.results:
                if result.alternatives:
                    alt = result.alternatives[0]
                    full_text += alt.transcript + " "
                    confidence = max(confidence, alt.confidence)
            
            full_text = full_text.strip()
            processing_time = time.time() - start_time
            
            return TranscriptionResponse(
                text=full_text,
                segments=[],
                words=None,
                language=language,
                detected_language=None,
                confidence=confidence,
                duration=0.0,
                word_count=len(full_text.split()) if full_text else 0,
                processing_time=processing_time,
            )
    
    def _get_encoding_from_extension(self, ext: str) -> types.RecognitionConfig.AudioEncoding:
        """Map file extension to Google Cloud audio encoding"""
        encoding_map = {
            ".wav": types.RecognitionConfig.AudioEncoding.LINEAR16,
            ".flac": types.RecognitionConfig.AudioEncoding.FLAC,
            ".mp3": types.RecognitionConfig.AudioEncoding.MP3,
            ".ogg": types.RecognitionConfig.AudioEncoding.OGG_OPUS,
            ".webm": types.RecognitionConfig.AudioEncoding.WEBM_OPUS,
        }
        return encoding_map.get(ext, types.RecognitionConfig.AudioEncoding.ENCODING_UNSPECIFIED)


# Singleton instance
_stt_service: Optional[STTService] = None


def get_stt_service() -> STTService:
    """Get singleton STT service instance"""
    global _stt_service
    if _stt_service is None:
        _stt_service = STTService()
    return _stt_service
