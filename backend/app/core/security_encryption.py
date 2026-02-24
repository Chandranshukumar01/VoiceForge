"""
Field-level Encryption for SQLAlchemy Models.

Uses Fernet symmetric encryption from the `cryptography` library.
The ENCRYPTION_KEY should be a 32-byte base64-encoded key.
Generate one with: from cryptography.fernet import Fernet; print(Fernet.generate_key())
"""

import os
import base64
import logging
from typing import Optional

from cryptography.fernet import Fernet, InvalidToken
from sqlalchemy import TypeDecorator, String

logger = logging.getLogger(__name__)

# --- Configuration ---
# IMPORTANT: Store this securely! In production, use secrets manager or env vars.
# Default key is for development ONLY - regenerate for production!
_DEFAULT_DEV_KEY = "VOICEFORGE_DEV_KEY_REPLACE_ME_NOW="  # Placeholder - NOT a valid key

def _get_encryption_key() -> bytes:
    """Get the encryption key from environment or generate a consistent dev default."""
    key_str = os.getenv("ENCRYPTION_KEY")
    
    if key_str:
        return key_str.encode()
    
    # Generate a consistent dev key (NOT SECURE - dev only)
    # Using the current project path as a seed for dev consistency
    import hashlib
    project_path = os.getcwd()
    seed = f"voiceforge_dev_seed_{project_path}".encode()
    stable_hash = hashlib.sha256(seed).digest()
    dev_key = base64.urlsafe_b64encode(stable_hash)
    
    logger.critical("🚨 CRITICAL: ENCRYPTION_KEY not set! Using a stable but INSECURE dev key.")
    logger.critical("🚨 Data encrypted with this key will be LOST if you move the project or change the seed.")
    logger.critical("🚨 Set ENCRYPTION_KEY in your .env file for production security!")
    
    return dev_key

# Cache the Fernet instance
_fernet: Optional[Fernet] = None

def get_fernet() -> Fernet:
    """Get or create the Fernet encryption instance."""
    global _fernet
    if _fernet is None:
        key = _get_encryption_key()
        _fernet = Fernet(key)
    return _fernet


# --- SQLAlchemy TypeDecorator ---

class EncryptedString(TypeDecorator):
    """
    SQLAlchemy type that encrypts/decrypts string values transparently.
    
    Usage:
        class User(Base):
            full_name = Column(EncryptedString(255), nullable=True)
    
    The encrypted data is stored as a base64-encoded string in the database.
    """
    impl = String
    cache_ok = True
    
    def __init__(self, length: int = 512, *args, **kwargs):
        # Encrypted strings are longer than plaintext, so pad the length
        super().__init__(length * 2, *args, **kwargs)
    
    def process_bind_param(self, value, dialect):
        """Encrypt the value before storing in DB."""
        if value is None:
            return None
        
        try:
            fernet = get_fernet()
            # Encode string to bytes, encrypt, then decode to string for storage
            encrypted = fernet.encrypt(value.encode('utf-8'))
            return encrypted.decode('utf-8')
        except Exception as e:
            logger.error(f"Encryption failed: {e}")
            # In case of encryption failure, store plaintext (fail-open for dev)
            # In production, you might want to raise instead
            return value
    
    def process_result_value(self, value, dialect):
        """Decrypt the value when reading from DB."""
        if value is None:
            return None
        
        try:
            fernet = get_fernet()
            # Decode from storage string, decrypt, then decode to string
            decrypted = fernet.decrypt(value.encode('utf-8'))
            return decrypted.decode('utf-8')
        except InvalidToken:
            # Value might be plaintext (legacy data or encryption disabled)
            logger.warning("Decryption failed - returning raw value (possible legacy data)")
            return value
        except Exception as e:
            logger.error(f"Decryption failed: {e}")
            return value
