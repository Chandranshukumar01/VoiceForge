from fastapi import Request, HTTPException
from functools import wraps
import time
from typing import Dict, Optional, List
import hashlib

class RateLimiter:
    """
    Rate limiting per IP/user to prevent API key abuse.
    """
    
    def __init__(self):
        # In-memory store (use Redis in production)
        self._requests: Dict[str, list] = {}
        self.limits = {
            "per_minute": 60,
            "per_hour": 500,
            "per_day": 2000
        }
    
    def _get_client_id(self, request: Request) -> str:
        """Generate unique client identifier"""
        # Combine IP and user agent hash
        ip = request.client.host if request.client else "unknown"
        ua = request.headers.get("user-agent", "")
        return hashlib.md5(f"{ip}:{ua}".encode()).hexdigest()[:16]
    
    def is_allowed(self, request: Request) -> bool:
        """Check if request is within rate limits"""
        client_id = self._get_client_id(request)
        now = time.time()
        
        # Clean old entries
        if client_id in self._requests:
            self._requests[client_id] = [
                t for t in self._requests[client_id]
                if now - t < 86400  # Keep last 24 hours
            ]
        else:
            self._requests[client_id] = []
        
        # Count recent requests
        minute_count = sum(1 for t in self._requests[client_id] if now - t < 60)
        hour_count = sum(1 for t in self._requests[client_id] if now - t < 3600)
        day_count = len(self._requests[client_id])
        
        # Check limits
        if minute_count >= self.limits["per_minute"]:
            return False
        if hour_count >= self.limits["per_hour"]:
            return False
        if day_count >= self.limits["per_day"]:
            return False
        
        # Record this request
        self._requests[client_id].append(now)
        return True
    
    def get_remaining(self, request: Request) -> Dict[str, int]:
        """Get remaining quota for client"""
        client_id = self._get_client_id(request)
        now = time.time()
        
        if client_id not in self._requests:
            return {
                "per_minute": self.limits["per_minute"],
                "per_hour": self.limits["per_hour"],
                "per_day": self.limits["per_day"]
            }
        
        minute_count = sum(1 for t in self._requests[client_id] if now - t < 60)
        hour_count = sum(1 for t in self._requests[client_id] if now - t < 3600)
        day_count = len(self._requests[client_id])
        
        return {
            "per_minute": max(0, self.limits["per_minute"] - minute_count),
            "per_hour": max(0, self.limits["per_hour"] - hour_count),
            "per_day": max(0, self.limits["per_day"] - day_count)
        }

rate_limiter = RateLimiter()

def rate_limit():
    """Decorator for rate limiting endpoints"""
    def decorator(func):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            # Extract request from kwargs or args
            request = kwargs.get('request')
            if not request and args:
                for arg in args:
                    if hasattr(arg, 'client'):
                        request = arg
                        break
            
            if request and not rate_limiter.is_allowed(request):
                raise HTTPException(
                    status_code=429,
                    detail="Rate limit exceeded. Please slow down."
                )
            
            return await func(*args, **kwargs)
        return wrapper
    return decorator
