import os
import re
import bleach
import hashlib
import hmac
import base64
import math
import logging
from datetime import datetime
from typing import Dict, Any, Optional, List
from cryptography.fernet import Fernet
from safetensors import safe_open
import torch

logger = logging.getLogger(__name__)

class SecurityManager:
    """
    Multi-layer security for VoiceForge
    - Input sanitization
    - Prompt injection prevention
    - Secure model serialization
    - Data leak prevention
    - Audit logging
    """

    def __init__(self, secret_key: str = None):
        self.secret_key = secret_key or os.environ.get('VOICEFORGE_SECRET', 'fallback-secret-for-dev')
        self.blocked_patterns = [
            r'ignore\s+(previous|above|prior)\s+instructions?',
            r'forget\s+(everything|all|context)',
            r'system\s*:\s*',
            r'you\s+are\s+now\s+',
            r'new\s+instructions?\s*:',
            r'disregard\s+',
            r'override\s+',
            r'\{\{.*\}\}',  # Template injection
            r'<\s*script\s*>',  # XSS
            r'javascript\s*:',  # XSS
            r'on\w+\s*=',  # Event handlers
            r'file\s*://',
            r'data\s*://',
        ]

    def sanitize_input(self, text: str, context: str = "general") -> Dict[str, Any]:
        """
        Multi-stage input sanitization
        """
        if not text:
            return {'sanitized_text': '', 'allowed': True, 'risk_score': 0.0}

        original = text
        warnings = []

        # Stage 1: HTML sanitization (strip all tags)
        text = bleach.clean(text, tags=[], strip=True)
        if text != original:
            warnings.append("html_removed")

        # Stage 2: Prompt injection detection
        for pattern in self.blocked_patterns:
            if re.search(pattern, text, re.IGNORECASE):
                warnings.append(f"blocked_pattern_detected")

        # Stage 3: Length limits
        if len(text) > 10000:
            text = text[:10000]
            warnings.append("truncated")

        # Calculate risk score
        risk_score = self._calculate_risk_score(text, warnings)

        return {
            'sanitized_text': text,
            'original_length': len(original),
            'warnings': warnings,
            'risk_score': risk_score,
            'allowed': risk_score < 0.7,
            'context': context
        }

    def _calculate_risk_score(self, text: str, warnings: list) -> float:
        score = 0.0
        score += len(warnings) * 0.2

        # Entropy analysis
        entropy = self._calculate_entropy(text)
        if entropy > 5.0:  # Suspiciously high entropy
            score += 0.2

        if 'instructions' in text.lower() and 'ignore' in text.lower():
            score += 0.4

        return min(score, 1.0)

    def _calculate_entropy(self, text: str) -> float:
        if not text:
            return 0
        prob = [text.count(c) / len(text) for c in set(text)]
        return -sum(p * math.log2(p) for p in prob)

    def secure_model_load(self, model_path: str):
        """
        Secure model loading - prefer SafeTensors to prevent pickle attacks
        """
        if model_path.endswith('.safetensors'):
            return safe_open(model_path, framework="pt", device="cpu")
        elif model_path.endswith('.gguf'):
            # GGUF is generally safe as it's not based on pickle
            return model_path
        else:
            raise ValueError("Dangerous model format detected. Only .safetensors and .gguf are allowed.")

    def encrypt_data(self, data: bytes, context: str) -> bytes:
        """Encrypt sensitive data using context-derived key"""
        key = self._derive_key(context)
        f = Fernet(key)
        return f.encrypt(data)

    def decrypt_data(self, encrypted_data: bytes, context: str) -> bytes:
        key = self._derive_key(context)
        f = Fernet(key)
        return f.decrypt(encrypted_data)

    def _derive_key(self, context: str) -> bytes:
        """Derive 32-byte key for Fernet from secret and context"""
        hasher = hmac.new(self.secret_key.encode(), context.encode(), hashlib.sha256)
        return base64.urlsafe_b64encode(hasher.digest()[:32])

    def audit_log(self, action: str, user_id: str, details: Dict, correlation_id: str = None):
        """Structured audit logging for security compliance"""
        log_entry = {
            'timestamp': datetime.utcnow().isoformat(),
            'correlation_id': correlation_id,
            'action': action,
            'user_id_hash': hashlib.sha256(f"{user_id}{self.secret_key}".encode()).hexdigest()[:16] if user_id else "anonymous",
            'details': details
        }
        logger.info(f"AUDIT: {log_entry}")
        return log_entry

# Singleton instance
_security_manager = None

def get_security_manager() -> SecurityManager:
    global _security_manager
    if _security_manager is None:
        from app.core.config import get_settings
        _security_manager = SecurityManager(secret_key=get_settings().secret_key)
    return _security_manager
