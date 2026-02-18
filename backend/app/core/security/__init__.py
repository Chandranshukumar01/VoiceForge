"""
Security package for VoiceForge.
"""

from .manager import SecurityManager, get_security_manager
from .encryption import EncryptionManager
from .input_sanitizer import InputSanitizer

# Re-export auth utilities so that `from app.core.security import get_password_hash` works
from ..auth import get_password_hash, verify_password

__all__ = [
    "SecurityManager",
    "get_security_manager",
    "EncryptionManager",
    "InputSanitizer",
    "get_password_hash",
    "verify_password",
]
