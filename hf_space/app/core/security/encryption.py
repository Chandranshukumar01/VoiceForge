"""
Security encryption and key management.
"""

import base64
import hashlib
import hmac
from typing import Dict, Any, Optional
from cryptography.fernet import Fernet
from safetensors import safe_open
import torch


class EncryptionManager:
    """Handle encryption/decryption operations"""
    
    def __init__(self, secret_key: str):
        self.secret_key = secret_key
        self._cipher_cache: Dict[str, Fernet] = {}
    
    def _derive_key(self, context: str) -> bytes:
        """Derive 32-byte key for Fernet from secret and context"""
        hasher = hmac.new(self.secret_key.encode(), context.encode(), hashlib.sha256)
        return base64.urlsafe_b64encode(hasher.digest()[:32])
    
    def get_cipher(self, context: str) -> Fernet:
        """Get or create Fernet cipher for context"""
        if context not in self._cipher_cache:
            key = self._derive_key(context)
            self._cipher_cache[context] = Fernet(key)
        return self._cipher_cache[context]
    
    def encrypt(self, data: bytes, context: str) -> bytes:
        """Encrypt data with context-derived key"""
        cipher = self.get_cipher(context)
        return cipher.encrypt(data)
    
    def decrypt(self, encrypted_data: bytes, context: str) -> bytes:
        """Decrypt data with context-derived key"""
        cipher = self.get_cipher(context)
        return cipher.decrypt(encrypted_data)
    
    def secure_model_load(self, model_path: str):
        """Secure model loading - prefer SafeTensors to prevent pickle attacks"""
        if model_path.endswith('.safetensors'):
            return safe_open(model_path, framework="pt", device="cpu")
        elif model_path.endswith('.gguf'):
            # GGUF is generally safe as it's not based on pickle
            return model_path
        else:
            raise ValueError("Dangerous model format detected. Only .safetensors and .gguf are allowed.")
