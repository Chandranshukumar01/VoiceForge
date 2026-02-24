"""
Speech-to-Text Schemas
"""

from datetime import datetime
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field


class TranscriptionWord(BaseModel):
    """Individual word with timing information"""
    word: str
    start_time: float = Field(..., description="Start time in seconds")
    end_time: float = Field(..., description="End time in seconds")
    confidence: float = Field(..., ge=0.0, le=1.0, description="Confidence score")


class TranscriptionSegment(BaseModel):
    """Transcript segment with speaker and timing"""
    text: str
    start_time: float = Field(..., description="Start time in seconds")
    end_time: float = Field(..., description="End time in seconds")
    speaker: Optional[str] = Field(None, description="Speaker label (e.g., SPEAKER_1)")
    confidence: float = Field(..., ge=0.0, le=1.0)
    words: Optional[List[TranscriptionWord]] = None


class TranscriptionRequest(BaseModel):
    """Request parameters for transcription"""
    language: str = Field(default="en-US", description="Language code (e.g., en-US)")
    enable_automatic_punctuation: bool = True
    enable_word_time_offsets: bool = True
    enable_speaker_diarization: bool = False
    diarization_speaker_count: Optional[int] = Field(None, ge=2, le=10)
    model: str = Field(default="default", description="STT model to use")
    

class TranscriptionResponse(BaseModel):
    """Response from transcription"""
    id: Optional[int] = None
    audio_file_id: Optional[int] = None
    text: str = Field(..., description="Full transcription text")
    segments: List[TranscriptionSegment] = Field(default_factory=list)
    words: Optional[List[TranscriptionWord]] = None
    language: str
    detected_language: Optional[str] = None
    confidence: float = Field(..., ge=0.0, le=1.0)
    duration: float = Field(..., description="Audio duration in seconds")
    word_count: int
    processing_time: float = Field(..., description="Processing time in seconds")
    
    model_config = {
        "from_attributes": True
    }


class StreamingTranscriptionResponse(BaseModel):
    """Response for streaming transcription updates"""
    is_final: bool = False
    text: str
    confidence: float = Field(default=0.0, ge=0.0, le=1.0)
    stability: float = Field(default=0.0, ge=0.0, le=1.0)


class LanguageInfo(BaseModel):
    """Language information for UI display"""
    code: str = Field(..., description="Language code (e.g., en-US)")
    name: str = Field(..., description="Display name (e.g., English (US))")
    native_name: str = Field(..., description="Native name (e.g., English)")
    flag: str = Field(..., description="Flag emoji")
    stt_supported: bool = True
    tts_supported: bool = True


class LanguageListResponse(BaseModel):
    """Response with list of supported languages"""
    languages: List[LanguageInfo]
    total: int



class TaskStatusResponse(BaseModel):
    """Status of an async transcription task"""
    task_id: str
    status: str = Field(..., description="pending, processing, completed, failed")
    progress: float = Field(default=0.0, ge=0.0, le=100.0, description="Progress percentage")
    result: Optional[TranscriptionResponse] = None
    error: Optional[str] = None
    created_at: datetime
    updated_at: datetime


class AsyncTranscriptionResponse(BaseModel):
    """Response for async transcription submission"""
    task_id: str
    audio_file_id: int
    status: str = "queued"
    message: str = "File uploaded and queued for processing"
