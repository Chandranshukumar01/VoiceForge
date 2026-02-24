"""
Main security manager implementation.
"""

import math
import logging
from datetime import datetime, timezone
from typing import Dict, Any, Optional, List

from .encryption import EncryptionManager
from .input_sanitizer import InputSanitizer

logger = logging.getLogger(__name__)


class SecurityManager:
    """
    Comprehensive security management for VoiceForge
    Handles encryption, input sanitization, and audit logging
    """
    
    def __init__(self, secret_key: str):
        self.secret_key = secret_key
        self.encryption = EncryptionManager(secret_key)
        self.sanitizer = InputSanitizer()
        
        # Security settings
        self.max_request_size = 100 * 1024 * 1024  # 100MB
        self.allowed_extensions = {'.wav', '.mp3', '.m4a', '.flac', '.ogg', '.txt', '.json'}
        self.rate_limits: Dict[str, int] = {}
        
        logger.info("🔒 SecurityManager initialized")
    
    def encrypt_data(self, data: bytes, context: str) -> bytes:
        """Encrypt sensitive data using context-derived key"""
        return self.encryption.encrypt(data, context)
    
    def decrypt_data(self, encrypted_data: bytes, context: str) -> bytes:
        """Decrypt data using context-derived key"""
        return self.encryption.decrypt(encrypted_data, context)
    
    def sanitize_input(self, data: Any) -> Any:
        """Sanitize user input"""
        if isinstance(data, str):
            return self.sanitizer.sanitize_text(data)
        elif isinstance(data, dict):
            return self.sanitizer.sanitize_dict(data)
        elif isinstance(data, list):
            return self.sanitizer.sanitize_list(data)
        return data
    
    def validate_filename(self, filename: str) -> str:
        """Validate and sanitize filename"""
        return self.sanitizer.validate_filename(filename)
    
    def check_rate_limit(self, key: str, max_requests: int = 100, window_seconds: int = 60) -> bool:
        """Check if request is within rate limit"""
        import time
        now = time.time()
        
        if key not in self.rate_limits:
            self.rate_limits[key] = []
        
        # Remove old entries
        self.rate_limits[key] = [
            t for t in self.rate_limits[key]
            if now - t < window_seconds
        ]
        
        if len(self.rate_limits[key]) >= max_requests:
            return False
        
        self.rate_limits[key].append(now)
        return True
    
    def check_entropy(self, data: bytes) -> float:
        """Check Shannon entropy of data (for encrypted detection)"""
        if len(data) == 0:
            return 0.0
        
        from collections import Counter
        counts = Counter(data)
        probs = [c / len(data) for c in counts.values()]
        
        return -sum(p * math.log2(p) for p in probs)
    
    def secure_model_load(self, model_path: str):
        """Secure model loading - prefer SafeTensors to prevent pickle attacks"""
        return self.encryption.secure_model_load(model_path)
    
    def audit_log(self, action: str, user_id: str, details: Dict, correlation_id: str = None):
        """Structured audit logging for security compliance"""
        import hashlib
        import hmac
        
        log_entry = {
            'timestamp': datetime.now(timezone.utc).isoformat(),
            'correlation_id': correlation_id,
            'action': action,
            'user_id_hash': hashlib.sha256(f"{user_id}{self.secret_key}".encode()).hexdigest()[:16] if user_id else "anonymous",
            'details': details
        }
        logger.info(f"AUDIT: {log_entry}")
        return log_entry
    
    def check_security_headers(self, headers: Dict[str, str]) -> Dict[str, Any]:
        """Check for security-related headers"""
        security_headers = {
            'X-Content-Type-Options': 'nosniff',
            'X-Frame-Options': 'DENY',
            'X-XSS-Protection': '1; mode=block',
            'Strict-Transport-Security': 'max-age=31536000; includeSubDomains',
            'Content-Security-Policy': "default-src 'self'",
            'Referrer-Policy': 'strict-origin-when-cross-origin',
        }
        
        missing = []
        for header, expected in security_headers.items():
            if header not in headers:
                missing.append(header)
        
        return {
            'missing_headers': missing,
            'present_count': len(security_headers) - len(missing),
            'total_count': len(security_headers),
        }


# Singleton instance
_security_manager: Optional[SecurityManager] = None


def get_security_manager() -> SecurityManager:
    """Get singleton security manager"""
    global _security_manager
    if _security_manager is None:
        from app.core.config import get_settings
        _security_manager = SecurityManager(secret_key=get_settings().secret_key)
    return _security_manager
