"""
Transcript Schemas
"""

from datetime import datetime
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field
from uuid import UUID

from .stt import TranscriptionSegment, TranscriptionWord


class TranscriptCreate(BaseModel):
    """Schema for creating a transcript"""
    raw_text: str
    processed_text: Optional[str] = None
    segments: Optional[List[Dict[str, Any]]] = None
    words: Optional[List[Dict[str, Any]]] = None
    language: str = "en-US"
    confidence: Optional[float] = None
    duration: Optional[float] = None


class TranscriptUpdate(BaseModel):
    """Schema for updating a transcript"""
    processed_text: Optional[str] = None
    language: Optional[str] = None
    

class TranscriptResponse(BaseModel):
    """Schema for transcript response"""
    id: UUID
    audio_file_id: Optional[UUID] = None
    user_id: Optional[UUID] = None
    raw_text: Optional[str] = None
    processed_text: Optional[str] = None
    segments: Optional[List[Dict[str, Any]]] = None
    words: Optional[List[Dict[str, Any]]] = None
    language: Optional[str] = None
    translation_language: Optional[str] = None
    translated_text: Optional[str] = None
    sentiment: Optional[Dict[str, Any]] = None
    topics: Optional[List[str]] = None
    keywords: Optional[List[Dict[str, Any]]] = None
    summary: Optional[str] = None
    confidence: Optional[float] = None
    duration: Optional[float] = None
    word_count: Optional[int] = None
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    model_config = {
        "from_attributes": True
    }


class TranscriptListResponse(BaseModel):
    """Schema for paginated transcript list"""
    transcripts: List[TranscriptResponse]
    total: int
    page: int
    page_size: int
    has_more: bool


class ExportRequest(BaseModel):
    """Schema for transcript export request"""
    format: str = Field(..., pattern="^(txt|srt|vtt|pdf|json)$")
    include_timestamps: bool = True
    include_speakers: bool = True
