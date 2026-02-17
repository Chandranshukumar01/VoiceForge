# VoiceForge Security Guide

Security hardening and best practices for VoiceForge v1.0.

---

## Table of Contents

1. [Security Overview](#security-overview)
2. [Authentication](#authentication)
3. [Authorization](#authorization)
4. [Data Protection](#data-protection)
5. [Input Validation](#input-validation)
6. [Model Security](#model-security)
7. [Audit & Monitoring](#audit--monitoring)
8. [Compliance](#compliance)

---

## Security Overview

VoiceForge implements defense-in-depth security with multiple layers of protection.

### Security Layers

```
┌─────────────────────────────────────────┐
│         Security Architecture             │
├─────────────────────────────────────────┤
│                                         │
│  ┌─────────────────────────────────┐   │
│  │     1. Input Sanitization        │   │
│  │     - SQL injection prevention   │   │
│  │     - XSS filtering              │   │
│  │     - File type validation       │   │
│  └─────────────────────────────────┘   │
│                                         │
│  ┌─────────────────────────────────┐   │
│  │     2. Authentication            │   │
│  │     - Argon2 password hashing    │   │
│  │     - JWT tokens                 │   │
│  │     - API keys                   │   │
│  └─────────────────────────────────┘   │
│                                         │
│  ┌─────────────────────────────────┐   │
│  │     3. Authorization             │   │
│  │     - Role-based access (RBAC)   │   │
│  │     - Resource ownership         │   │
│  └─────────────────────────────────┘   │
│                                         │
│  ┌─────────────────────────────────┐   │
│  │     4. Data Protection           │   │
│  │     - PII redaction              │   │
│  │     - At-rest encryption         │   │
│  │     - Secure file storage        │   │
│  └─────────────────────────────────┘   │
│                                         │
│  ┌─────────────────────────────────┐   │
│  │     5. Model Security            │   │
│  │     - Safe model loading         │   │
│  │     - Voice biometrics           │   │
│  │     - Deepfake detection         │   │
│  └─────────────────────────────────┘   │
│                                         │
└─────────────────────────────────────────┘
```

---

## Authentication

### Password Security

**Argon2id** is used for password hashing with the following parameters:

```python
from argon2 import PasswordHasher

ph = PasswordHasher(
    time_cost=3,          # Iterations
    memory_cost=65536,    # 64MB
    parallelism=4,       # Parallel threads
    hash_len=32,         # Output length
    salt_len=16          # Salt length
)

# Hash password
hash = ph.hash(password)

# Verify
ph.verify(hash, password)
```

**Security Properties:**
- Resistant to GPU cracking attacks
- Memory-hard function (increases ASIC resistance)
- Winner of Password Hashing Competition 2015

### JWT Token Security

```python
from datetime import datetime, timedelta
from jose import jwt

# Token configuration
JWT_SECRET_KEY = os.environ.get("JWT_SECRET_KEY")  # Separate from app secret
JWT_ALGORITHM = "HS256"
JWT_ACCESS_TOKEN_EXPIRE_MINUTES = 60

# Create token
def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    to_encode = data.copy()
    expire = datetime.utcnow() + (expires_delta or timedelta(minutes=15))
    to_encode.update({"exp": expire, "iat": datetime.utcnow(), "type": "access"})
    return jwt.encode(to_encode, JWT_SECRET_KEY, algorithm=JWT_ALGORITHM)

# Verify token
def verify_token(token: str) -> dict:
    try:
        payload = jwt.decode(token, JWT_SECRET_KEY, algorithms=[JWT_ALGORITHM])
        return payload
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token expired")
    except jwt.JWTError:
        raise HTTPException(status_code=401, detail="Invalid token")
```

**Best Practices:**
- Short expiration times (60 minutes)
- Separate secret key from main app secret
- Include token type claim
- Validate `iat` (issued at) timestamp

### API Key Security

```python
import secrets
import hashlib

class APIKeyManager:
    def generate_key(self, user_id: int) -> str:
        """Generate a secure API key."""
        # Generate random token
        token = secrets.token_urlsafe(32)
        
        # Store hash only
        hash = hashlib.sha256(token.encode()).hexdigest()
        
        # Save to database
        db.execute(
            "INSERT INTO api_keys (user_id, hash, prefix) VALUES (?, ?, ?)",
            (user_id, hash, token[:8])
        )
        
        # Return full key (shown only once)
        return f"vf_{token}"
    
    def verify_key(self, key: str) -> Optional[int]:
        """Verify API key and return user_id."""
        if not key.startswith("vf_"):
            return None
        
        token = key[3:]  # Remove prefix
        hash = hashlib.sha256(token.encode()).hexdigest()
        
        result = db.execute(
            "SELECT user_id FROM api_keys WHERE hash = ? AND active = 1",
            (hash,)
        ).fetchone()
        
        return result[0] if result else None
```

**Key Features:**
- Prefix for easy identification (`vf_`)
- Only hash stored in database
- Prefix visible for key management
- Keys can be revoked individually

---

## Authorization

### Role-Based Access Control (RBAC)

```python
from enum import Enum
from functools import wraps

class Role(Enum):
    USER = "user"
    ADMIN = "admin"
    ENTERPRISE = "enterprise"

class Permission(Enum):
    TRANSCRIBE = "transcribe"
    BATCH_PROCESS = "batch_process"
    VOICE_CLONE = "voice_clone"
    MANAGE_USERS = "manage_users"

# Role-Permission mapping
ROLE_PERMISSIONS = {
    Role.USER: [Permission.TRANSCRIBE],
    Role.ADMIN: [Permission.TRANSCRIBE, Permission.MANAGE_USERS],
    Role.ENTERPRISE: [
        Permission.TRANSCRIBE,
        Permission.BATCH_PROCESS,
        Permission.VOICE_CLONE
    ]
}

def require_permission(permission: Permission):
    """Decorator to require specific permission."""
    def decorator(func):
        @wraps(func)
        async def wrapper(*args, current_user: User = Depends(get_current_user), **kwargs):
            user_permissions = ROLE_PERMISSIONS.get(current_user.role, [])
            if permission not in user_permissions:
                raise HTTPException(
                    status_code=403,
                    detail=f"Permission '{permission.value}' required"
                )
            return await func(*args, current_user=current_user, **kwargs)
        return wrapper
    return decorator

# Usage
@app.post("/api/v1/stt/batch")
@require_permission(Permission.BATCH_PROCESS)
async def batch_upload(...):
    pass
```

### Resource Ownership

```python
from fastapi import HTTPException, Depends

async def get_transcription_owner(
    transcription_id: int,
    current_user: User = Depends(get_current_user)
) -> Transcription:
    """Verify user owns the transcription resource."""
    transcription = db.query(Transcription).get(transcription_id)
    
    if not transcription:
        raise HTTPException(status_code=404, detail="Not found")
    
    if transcription.user_id != current_user.id and current_user.role != Role.ADMIN:
        raise HTTPException(status_code=403, detail="Not authorized")
    
    return transcription

# Usage
@app.get("/api/v1/transcripts/{id}")
async def get_transcript(
    transcript: Transcription = Depends(get_transcription_owner)
):
    return transcript
```

---

## Data Protection

### PII Redaction

```python
from presidio_analyzer import AnalyzerEngine
from presidio_anonymizer import AnonymizerEngine

class PIIRedactor:
    def __init__(self):
        self.analyzer = AnalyzerEngine()
        self.anonymizer = AnonymizerEngine()
    
    def redact(self, text: str) -> str:
        """Redact PII from text."""
        # Analyze
        results = self.analyzer.analyze(text=text, language="en")
        
        # Anonymize
        anonymized = self.anonymizer.anonymize(
            text=text,
            analyzer_results=results,
            operators={
                "DEFAULT": OperatorConfig("replace", {"new_value": "[REDACTED]"})
            }
        )
        
        return anonymized.text

# Usage in transcription
@app.post("/api/v1/stt/upload")
async def upload_audio(
    enable_pii_redaction: bool = False,
    ...
):
    result = await transcribe(audio_file)
    
    if enable_pii_redaction:
        result["text"] = pii_redactor.redact(result["text"])
        for segment in result["segments"]:
            segment["text"] = pii_redactor.redact(segment["text"])
    
    return result
```

**PII Entities Detected:**
- Person names
- Email addresses
- Phone numbers
- Credit card numbers
- Social security numbers
- Addresses
- Dates of birth

### At-Rest Encryption

```python
from cryptography.fernet import Fernet
import os

class EncryptionManager:
    def __init__(self):
        # Load from environment or generate
        self.key = os.environ.get("ENCRYPTION_KEY")
        if not self.key:
            raise ValueError("ENCRYPTION_KEY not set")
        self.cipher = Fernet(self.key)
    
    def encrypt(self, data: bytes) -> bytes:
        """Encrypt data at rest."""
        return self.cipher.encrypt(data)
    
    def decrypt(self, encrypted: bytes) -> bytes:
        """Decrypt data."""
        return self.cipher.decrypt(encrypted)

# Encrypt sensitive fields
@app.post("/api/v1/auth/register")
async def register(user_data: UserCreate):
    # Encrypt sensitive data before storage
    encrypted_data = {
        "email": user_data.email,
        "password_hash": hash_password(user_data.password),
        "encrypted_ssn": encryption_manager.encrypt(user_data.ssn.encode())
    }
    
    user = User(**encrypted_data)
    db.add(user)
    db.commit()
```

### Secure File Storage

```python
import hashlib
import shutil
from pathlib import Path

class SecureFileStorage:
    def __init__(self, upload_dir: Path, max_size: int = 500 * 1024 * 1024):
        self.upload_dir = upload_dir
        self.max_size = max_size
        
        # Allowed MIME types
        self.allowed_types = {
            "audio/mpeg": ".mp3",
            "audio/wav": ".wav",
            "audio/x-m4a": ".m4a",
            "audio/ogg": ".ogg",
            "audio/flac": ".flac",
        }
    
    def save_file(self, file: UploadFile, user_id: int) -> Path:
        """Securely save uploaded file."""
        # Validate file type
        if file.content_type not in self.allowed_types:
            raise HTTPException(400, "Invalid file type")
        
        # Check file size
        file.file.seek(0, 2)  # Seek to end
        size = file.file.tell()
        file.file.seek(0)  # Reset
        
        if size > self.max_size:
            raise HTTPException(400, f"File too large (max {self.max_size} bytes)")
        
        # Generate secure filename
        file_hash = hashlib.sha256(file.file.read()).hexdigest()[:16]
        file.file.seek(0)
        
        ext = self.allowed_types[file.content_type]
        filename = f"{user_id}_{file_hash}{ext}"
        
        # Save to user-specific directory
        user_dir = self.upload_dir / str(user_id)
        user_dir.mkdir(parents=True, exist_ok=True)
        
        filepath = user_dir / filename
        
        with open(filepath, "wb") as f:
            shutil.copyfileobj(file.file, f)
        
        # Set secure permissions
        filepath.chmod(0o600)
        
        return filepath
    
    def delete_file(self, filepath: Path) -> None:
        """Securely delete file (overwrite before delete)."""
        if filepath.exists():
            # Overwrite with random data
            size = filepath.stat().st_size
            with open(filepath, "wb") as f:
                f.write(os.urandom(size))
            
            # Delete
            filepath.unlink()
```

---

## Input Validation

### SQL Injection Prevention

```python
from sqlalchemy import text

# ❌ BAD: String interpolation
def get_user_bad(user_id: str):
    query = f"SELECT * FROM users WHERE id = {user_id}"
    return db.execute(query)

# ✅ GOOD: Parameterized queries
def get_user_good(user_id: int):
    return db.query(User).filter(User.id == user_id).first()

# ✅ GOOD: Using SQLAlchemy ORM
@app.get("/api/v1/users/{user_id}")
async def get_user(user_id: int, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(404, "User not found")
    return user
```

### XSS Prevention

```python
from markupsafe import escape
from bleach import clean

class XSSProtection:
    ALLOWED_TAGS = []
    ALLOWED_ATTRIBUTES = {}
    
    @staticmethod
    def sanitize(text: str) -> str:
        """Sanitize user input to prevent XSS."""
        # Remove HTML tags
        clean_text = clean(text, tags=[], strip=True)
        
        # Escape special characters
        return escape(clean_text)

# Usage in API responses
@app.get("/api/v1/transcripts/{id}")
async def get_transcript(id: int):
    transcript = db.query(Transcription).get(id)
    
    # Sanitize before returning
    return {
        "id": transcript.id,
        "text": XSSProtection.sanitize(transcript.text),
        "created_at": transcript.created_at
    }
```

### File Upload Validation

```python
import magic
from fastapi import UploadFile, HTTPException

class FileValidator:
    MAX_FILE_SIZE = 500 * 1024 * 1024  # 500MB
    ALLOWED_TYPES = {
        "audio/mpeg": ".mp3",
        "audio/wav": ".wav",
        "audio/x-m4a": ".m4a",
        "audio/ogg": ".ogg",
        "audio/flac": ".flac",
    }
    
    @classmethod
    def validate(cls, file: UploadFile) -> None:
        """Validate uploaded file."""
        # Check file size
        file.file.seek(0, 2)
        size = file.file.tell()
        file.file.seek(0)
        
        if size > cls.MAX_FILE_SIZE:
            raise HTTPException(400, f"File too large. Max: {cls.MAX_FILE_SIZE} bytes")
        
        # Check MIME type
        if file.content_type not in cls.ALLOWED_TYPES:
            raise HTTPException(400, f"Invalid file type: {file.content_type}")
        
        # Verify actual file content (magic bytes)
        content = file.file.read(1024)
        file.file.seek(0)
        
        detected = magic.from_buffer(content, mime=True)
        if detected != file.content_type:
            raise HTTPException(400, f"File content doesn't match extension")
        
        # Check for embedded scripts (basic)
        if b"<script" in content.lower() or b"javascript:" in content.lower():
            raise HTTPException(400, "Potentially malicious file content detected")
```

---

## Model Security

### Safe Model Loading

```python
import torch
from pathlib import Path

class SafeModelLoader:
    def load_checkpoint(self, path: Path, weights_only: bool = True):
        """Safely load PyTorch model checkpoint."""
        if not path.exists():
            raise FileNotFoundError(f"Model file not found: {path}")
        
        # Verify file extension
        if path.suffix not in [".pt", ".pth", ".bin", ".safetensors"]:
            raise ValueError(f"Invalid model file extension: {path.suffix}")
        
        # Check file size (prevent DoS)
        max_size = 10 * 1024 * 1024 * 1024  # 10GB
        if path.stat().st_size > max_size:
            raise ValueError("Model file too large")
        
        # Load with safety
        try:
            if weights_only:
                # PyTorch 2.0+ safe loading
                checkpoint = torch.load(
                    path,
                    map_location="cpu",
                    weights_only=True  # Prevents code execution
                )
            else:
                # For older models, validate structure
                checkpoint = torch.load(path, map_location="cpu")
                self._validate_checkpoint_structure(checkpoint)
            
            return checkpoint
            
        except Exception as e:
            raise RuntimeError(f"Failed to load model: {e}")
    
    def _validate_checkpoint_structure(self, checkpoint: dict) -> None:
        """Validate checkpoint doesn't contain suspicious keys."""
        dangerous_keys = ["__builtins__", "eval", "exec", "compile"]
        
        for key in checkpoint.keys():
            if any(dangerous in key.lower() for dangerous in dangerous_keys):
                raise ValueError(f"Suspicious key in checkpoint: {key}")
```

### Voice Biometric Security

```python
from speechbrain.pretrained import EncoderClassifier
import numpy as np

class VoiceBiometricService:
    def __init__(self):
        self.model = EncoderClassifier.from_hparams(
            source="speechbrain/ecapa-voxceleb"
        )
        self.threshold = 0.75  # Similarity threshold
        self.max_attempts = 3  # Anti-hammering
    
    def enroll(self, voice_samples: List[Path]) -> Voiceprint:
        """Create voiceprint from samples."""
        embeddings = []
        
        for sample in voice_samples:
            # Extract embedding
            signal = self.load_audio(sample)
            embedding = self.model.encode_batch(signal)
            embeddings.append(embedding.squeeze().numpy())
        
        # Average multiple samples
        voiceprint = np.mean(embeddings, axis=0)
        
        return Voiceprint(
            embedding=voiceprint,
            threshold=self.threshold,
            created_at=datetime.utcnow()
        )
    
    def verify(self, voice_sample: Path, voiceprint: Voiceprint) -> bool:
        """Verify voice against enrolled voiceprint."""
        signal = self.load_audio(voice_sample)
        embedding = self.model.encode_batch(signal).squeeze().numpy()
        
        # Cosine similarity
        similarity = np.dot(embedding, voiceprint.embedding) / (
            np.linalg.norm(embedding) * np.linalg.norm(voiceprint.embedding)
        )
        
        return similarity > voiceprint.threshold
    
    def anti_spoofing_check(self, audio: Path) -> bool:
        """Check for replay attacks or synthetic audio."""
        # Using AASIST model
        aasist_score = self.aasist_model.predict(audio)
        
        # Using RawNet3 model
        rawnet_score = self.rawnet_model.predict(audio)
        
        # Ensemble decision
        is_genuine = (aasist_score < 0.5) and (rawnet_score < 0.5)
        
        return is_genuine
```

---

## Audit & Monitoring

### Security Logging

```python
import logging
from datetime import datetime
from typing import Dict, Any

class SecurityLogger:
    def __init__(self):
        self.logger = logging.getLogger("security")
        handler = logging.FileHandler("logs/security.log")
        formatter = logging.Formatter(
            '%(asctime)s - %(levelname)s - %(message)s'
        )
        handler.setFormatter(formatter)
        self.logger.addHandler(handler)
        self.logger.setLevel(logging.INFO)
    
    def log_auth_attempt(self, user_id: int, success: bool, ip: str, 
                        user_agent: str, failure_reason: str = None):
        """Log authentication attempt."""
        event = {
            "event_type": "auth_attempt",
            "user_id": user_id,
            "success": success,
            "ip_address": ip,
            "user_agent": user_agent,
            "timestamp": datetime.utcnow().isoformat(),
        }
        
        if not success:
            event["failure_reason"] = failure_reason
        
        self.logger.info(event)
    
    def log_access_denied(self, user_id: int, resource: str, 
                          reason: str, ip: str):
        """Log access denied event."""
        event = {
            "event_type": "access_denied",
            "user_id": user_id,
            "resource": resource,
            "reason": reason,
            "ip_address": ip,
            "timestamp": datetime.utcnow().isoformat(),
        }
        self.logger.warning(event)
    
    def log_suspicious_activity(self, user_id: int, activity: str, 
                               details: Dict[str, Any]):
        """Log potentially malicious activity."""
        event = {
            "event_type": "suspicious_activity",
            "user_id": user_id,
            "activity": activity,
            "details": details,
            "timestamp": datetime.utcnow().isoformat(),
        }
        self.logger.error(event)

# Usage
@app.post("/api/v1/auth/login")
async def login(credentials: LoginRequest, request: Request):
    user = authenticate_user(credentials)
    
    if not user:
        security_logger.log_auth_attempt(
            user_id=None,
            success=False,
            ip=request.client.host,
            user_agent=request.headers.get("user-agent"),
            failure_reason="invalid_credentials"
        )
        raise HTTPException(401, "Invalid credentials")
    
    security_logger.log_auth_attempt(
        user_id=user.id,
        success=True,
        ip=request.client.host,
        user_agent=request.headers.get("user-agent")
    )
    
    return create_token(user)
```

### Rate Limiting

```python
from fastapi import HTTPException
from redis import Redis
import time

class RateLimiter:
    def __init__(self, redis_client: Redis):
        self.redis = redis_client
    
    def is_allowed(self, key: str, max_requests: int, 
                  window_seconds: int) -> bool:
        """Check if request is within rate limit."""
        now = time.time()
        window_start = now - window_seconds
        
        # Remove old entries
        self.redis.zremrangebyscore(key, 0, window_start)
        
        # Count current requests
        current = self.redis.zcard(key)
        
        if current >= max_requests:
            return False
        
        # Add current request
        self.redis.zadd(key, {str(now): now})
        self.redis.expire(key, window_seconds)
        
        return True
    
    def get_remaining(self, key: str, max_requests: int, 
                      window_seconds: int) -> dict:
        """Get rate limit status."""
        now = time.time()
        window_start = now - window_seconds
        
        self.redis.zremrangebyscore(key, 0, window_start)
        current = self.redis.zcard(key)
        
        return {
            "limit": max_requests,
            "remaining": max(0, max_requests - current),
            "reset": int(now + window_seconds)
        }

# Usage as dependency
async def rate_limit(
    request: Request,
    redis: Redis = Depends(get_redis)
) -> None:
    limiter = RateLimiter(redis)
    
    # Use IP + endpoint as key
    key = f"rate_limit:{request.client.host}:{request.url.path}"
    
    # Different limits for different endpoints
    limits = {
        "/api/v1/auth/login": (5, 60),      # 5 per minute
        "/api/v1/stt/upload": (10, 60),     # 10 per minute
        "/api/v1/tts/synthesize": (30, 60),  # 30 per minute
    }
    
    max_req, window = limits.get(request.url.path, (100, 60))
    
    if not limiter.is_allowed(key, max_req, window):
        remaining = limiter.get_remaining(key, max_req, window)
        raise HTTPException(
            status_code=429,
            detail="Rate limit exceeded",
            headers={
                "X-RateLimit-Limit": str(max_req),
                "X-RateLimit-Remaining": str(remaining["remaining"]),
                "X-RateLimit-Reset": str(remaining["reset"])
            }
        )
```

---

## Compliance

### GDPR Compliance

**Data Minimization:**
- Only collect necessary data
- Automatic data retention limits
- User data export capability
- Right to erasure (deletion)

```python
# Data retention policy
@app.delete("/api/v1/users/me")
async def delete_account(current_user: User = Depends(get_current_user)):
    """Delete user account and all associated data (GDPR Article 17)."""
    
    # Delete all transcriptions
    db.query(Transcription).filter(
        Transcription.user_id == current_user.id
    ).delete()
    
    # Delete uploaded files
    user_upload_dir = upload_dir / str(current_user.id)
    if user_upload_dir.exists():
        shutil.rmtree(user_upload_dir)
    
    # Delete user record
    db.delete(current_user)
    db.commit()
    
    return {"message": "Account deleted successfully"}

# Data export (GDPR Article 20)
@app.get("/api/v1/users/me/export")
async def export_data(current_user: User = Depends(get_current_user)):
    """Export all user data in machine-readable format."""
    
    data = {
        "user_info": {
            "email": current_user.email,
            "name": current_user.name,
            "created_at": current_user.created_at.isoformat()
        },
        "transcripts": [
            {
                "id": t.id,
                "text": t.text,
                "created_at": t.created_at.isoformat()
            }
            for t in current_user.transcriptions
        ],
        "usage_stats": {
            "total_transcriptions": len(current_user.transcriptions),
            "total_minutes": sum(t.duration for t in current_user.transcriptions)
        }
    }
    
    return data
```

### HIPAA Considerations

If processing medical data:

1. **Encryption in transit:** TLS 1.3
2. **Encryption at rest:** AES-256
3. **Access controls:** Role-based + audit logs
4. **Data retention:** Configurable policies
5. **Breach notification:** Automated alerts

```python
# Additional HIPAA controls
class HIPAASecurity:
    def validate_phi_protection(self, data: dict) -> bool:
        """Validate PHI (Protected Health Information) protection."""
        required_fields = ["encryption", "access_log", "retention_policy"]
        return all(field in data for field in required_fields)
    
    def audit_phi_access(self, user_id: int, phi_record_id: int, 
                        action: str):
        """Log all PHI access (HIPAA requirement)."""
        audit_log = {
            "timestamp": datetime.utcnow(),
            "user_id": user_id,
            "phi_record_id": phi_record_id,
            "action": action,
            "ip_address": request.client.host
        }
        # Store in tamper-evident log
        self.store_audit_log(audit_log)
```

---

## Security Checklist

### Before Deployment

- [ ] JWT secret keys rotated
- [ ] Database encrypted at rest
- [ ] File upload limits configured
- [ ] Rate limiting enabled
- [ ] CORS properly configured
- [ ] Security headers set
- [ ] Audit logging enabled
- [ ] PII redaction tested
- [ ] API keys hashed in DB
- [ ] Model loading secured
- [ ] Dependencies scanned (safety check)
- [ ] SSL/TLS configured

### Regular Maintenance

- [ ] Dependency updates (monthly)
- [ ] Security patches (ASAP)
- [ ] Log review (weekly)
- [ ] Access audit (quarterly)
- [ ] Penetration testing (annually)
- [ ] Incident response drill (annually)

---

## Security Contacts

- **Security Issues:** security@voiceforge.io
- **Bug Bounty:** Available on HackerOne
- **PGP Key:** [Download Public Key](https://voiceforge.io/security/pgp.asc)

---

*Last Updated: February 2026 | Security Guide v1.0*
