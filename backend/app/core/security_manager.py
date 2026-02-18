"""
Security Manager - Compatibility Shim
This module has been refactored into the security package.
Import from security package for new code.
"""

# Backward compatibility - re-export from new package
from .security import (
    SecurityManager,
    get_security_manager,
    EncryptionManager,
    InputSanitizer,
)

__all__ = [
    "SecurityManager",
    "get_security_manager",
    "EncryptionManager",
    "InputSanitizer",
]
