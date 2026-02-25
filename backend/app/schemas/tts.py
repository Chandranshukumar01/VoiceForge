"""
Text-to-Speech Schemas
"""

from typing import List, Optional
from pydantic import BaseModel, Field


class SynthesisRequest(BaseModel):
    """Request for text-to-speech synthesis"""
    text: str = Field(..., min_length=1, max_length=5000, description="Text to synthesize")
    language: str = Field(default="en-US", description="Language code")
    voice: Optional[str] = Field(None, description="Voice name (e.g., en-US-Wavenet-D)")
    
    # Audio configuration
    audio_encoding: str = Field(default="MP3", description="Output format: MP3, LINEAR16, OGG_OPUS")
    sample_rate: int = Field(default=24000, description="Sample rate in Hz")
    
    # Voice tuning
    speaking_rate: float = Field(default=1.0, ge=0.25, le=4.0, description="Speaking rate")
    pitch: float = Field(default=0.0, ge=-20.0, le=20.0, description="Voice pitch in semitones")
    volume_gain_db: float = Field(default=0.0, ge=-96.0, le=16.0, description="Volume gain in dB")
    
    # SSML & SOTA features
    use_ssml: bool = Field(default=False, description="Treat text as SSML")
    use_ssd: bool = Field(default=False, description="Use Speech Speculative Decoding (3.2x speedup)")
    singing_style: bool = Field(default=False, description="Apply spectral singing style (SVS-Lite)")


class SynthesisResponse(BaseModel):
    """Response from text-to-speech synthesis"""
    audio_content: str = Field(..., description="Base64 encoded audio")
    audio_size: int = Field(..., description="Audio size in bytes")
    duration_estimate: float = Field(..., description="Estimated duration in seconds")
    voice_used: str
    language: str
    encoding: str
    sample_rate: int
    processing_time: float = Field(..., description="Processing time in seconds")


class VoiceInfo(BaseModel):
    """Information about a TTS voice"""
    name: str = Field(..., description="Voice name (e.g., en-US-Wavenet-D)")
    language_code: Optional[str] = Field(None, description="Language code")
    language: Optional[str] = Field(None, description="Language")
    language_name: Optional[str] = Field(None, description="Language display name")
    ssml_gender: Optional[str] = Field(None, description="MALE, FEMALE, or NEUTRAL")
    gender: Optional[str] = None
    natural_sample_rate: Optional[int] = Field(None, description="Native sample rate in Hz")
    voice_type: Optional[str] = Field(None, description="Standard, WaveNet, or Neural2")
    provider: Optional[str] = None
    
    # Display helpers
    display_name: Optional[str] = None
    flag: Optional[str] = None


class VoiceListResponse(BaseModel):
    """Response with list of available voices"""
    voices: List[VoiceInfo]
    total: int
    language_filter: Optional[str] = None


class VoicePreviewRequest(BaseModel):
    """Request for voice preview"""
    voice: str = Field(..., description="Voice name to preview")
    text: Optional[str] = Field(
        default="Hello! This is a preview of my voice.",
        max_length=200
    )
