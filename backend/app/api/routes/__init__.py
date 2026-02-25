"""
VoiceForge API Routes Package
"""

from .stt import router as stt_router
from .tts import router as tts_router
from .health import router as health_router
from .transcripts import router as transcripts_router
from .singing import router as singing_router

from .translation import router as translation_router
from .batch import router as batch_router
from .analysis import router as analysis_router
from .audio import router as audio_router
from .cloning import router as cloning_router
from .sign import router as sign_router
from .auth import router as auth_router
from .s2s import router as s2s_router
from .sign_bridge import router as sign_bridge_router
from .legal import router as legal_router
from .hardware import router as hardware_router
from .notify import router as notify_router
from .sync import router as sync_router
from .presence import router as presence_router
from .settings import router as settings_router
from .downloads import router as downloads_router

__all__ = [
    "stt_router",
    "tts_router",
    "health_router",
    "transcripts_router",

    "translation_router",
    "batch_router",
    "analysis_router",
    "audio_router",
    "cloning_router",
    "sign_router",
    "auth_router",
    "s2s_router",
    "sign_bridge_router",
    "legal_router",
    "hardware_router",
    "notify_router",
    "sync_router",
    "presence_router",
    "settings_router",
    "downloads_router",
    "singing_router",
]
