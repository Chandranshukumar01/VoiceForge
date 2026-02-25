# VoiceForge Security Guide

## Security Principles

1. **100% Local-First** - No data leaves your infrastructure
2. **Defense in Depth** - Multiple security layers
3. **Zero Trust** - Verify everything, trust nothing
4. **Audit Everything** - Complete logging and monitoring

## Security Features

### Input Protection

- **Prompt Guard v2 (SOTA):** Triple-layer defense including Regex filtering, ML-based detection (PromptGuard-86M), and LLM verification.
- **Collective Privacy:** DP-RAG system uses differential privacy noise and PII sanitization to prevent data leakage during collective learning.
- **HTML Sanitization:** Prevents XSS attacks
- **Rate Limiting:** 100 req/min authenticated, 10 req/min anonymous
- **File Validation:** Only audio formats allowed

### Data Protection

- **Encryption at Rest:** Fernet AES for sensitive data
- **Secure Model Loading:** SafeTensors (no pickle vulnerabilities)
- **Database Security:** PostgreSQL with SSL, parameterized queries

### Authentication

```python
# API Key authentication
from fastapi import Security, HTTPException
from fastapi.security import APIKeyHeader

api_key_header = APIKeyHeader(name="X-API-Key")

async def verify_api_key(api_key: str = Security(api_key_header)):
    if api_key != settings.API_KEY:
        raise HTTPException(status_code=401, detail="Invalid API Key")
    return api_key
```

## Security Checklist

- [ ] Change default passwords
- [ ] Enable HTTPS (Let's Encrypt)
- [ ] Configure CORS properly
- [ ] Set up fail2ban for SSH
- [ ] Enable database SSL
- [ ] Rotate API keys regularly
- [ ] Review audit logs weekly

## Reporting Vulnerabilities

Email: security@voiceforge.local  
PGP Key: [link to key]
