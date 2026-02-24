"""
VoiceForge Schemas Package
"""

from .stt import (
    TranscriptionRequest,
    TranscriptionResponse,
    TranscriptionSegment,
    TranscriptionWord,
    LanguageInfo,
)
from .tts import (
    SynthesisRequest,
    SynthesisResponse,
    VoiceInfo,
    VoiceListResponse,
)
from .transcript import (
    TranscriptCreate,
    TranscriptUpdate,
    TranscriptResponse,
    TranscriptListResponse,
)

__all__ = [
    "TranscriptionRequest",
    "TranscriptionResponse",
    "TranscriptionSegment",
    "TranscriptionWord",
    "LanguageInfo",
    "SynthesisRequest",
    "SynthesisResponse",
    "VoiceInfo",
    "VoiceListResponse",
    "TranscriptCreate",
    "TranscriptUpdate",
    "TranscriptResponse",
    "TranscriptListResponse",
]
