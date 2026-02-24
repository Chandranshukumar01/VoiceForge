from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from typing import List, Dict, Any
import logging

from app.services.key_manager_service import get_key_storage

router = APIRouter(prefix="/settings", tags=["settings"])
logger = logging.getLogger(__name__)

class APIKeyAddRequest(BaseModel):
    provider: str
    api_key: str

class APIKeySetResponse(BaseModel):
    provider: str
    status: str

class APIKeyInfo(BaseModel):
    provider: str
    is_configured: bool
    masked_key: str = None

@router.post("/api-keys", response_model=APIKeySetResponse)
async def add_api_key(request: APIKeyAddRequest):
    """Securely store an API key for a specified provider"""
    provider = request.provider.lower()
    if not provider or not request.api_key:
        raise HTTPException(status_code=400, detail="Provider and api_key are required")
        
    try:
        storage = get_key_storage()
        storage.store_key(provider, request.api_key)
        return APIKeySetResponse(provider=provider, status="stored")
    except Exception as e:
        logger.error(f"Failed to store API key for {provider}: {e}")
        raise HTTPException(status_code=500, detail="Failed to store API key")

@router.delete("/api-keys/{provider}", response_model=APIKeySetResponse)
async def remove_api_key(provider: str):
    """Remove a previously stored API key"""
    provider = provider.lower()
    try:
        storage = get_key_storage()
        storage.remove_key(provider)
        return APIKeySetResponse(provider=provider, status="removed")
    except Exception as e:
        logger.error(f"Failed to remove API key for {provider}: {e}")
        raise HTTPException(status_code=500, detail="Failed to remove API key")

@router.get("/api-keys", response_model=List[APIKeyInfo])
async def list_configured_keys():
    """List all supported providers and indicate whether a key is configured"""
    try:
        storage = get_key_storage()
        configured = storage.list_configured_providers()
        
        # We know about these providers from our security plan
        all_providers = [
            "groq", "gemini", "mistral", "deepseek", "openrouter", 
            "together", "cohere", "cerebras", "huggingface", 
            "sambanova", "nvidia", "xai"
        ]
        
        results = []
        for p in all_providers:
            is_conf = p in configured
            masked = None
            if is_conf:
                key = storage.get_key(p)
                if key and len(key) > 4:
                    masked = f"...{key[-4:]}"
                elif key:
                    masked = "***"
                    
            results.append(APIKeyInfo(
                provider=p,
                is_configured=is_conf,
                masked_key=masked
            ))
            
        return results
    except Exception as e:
        logger.error(f"Failed to list API keys: {e}")
        raise HTTPException(status_code=500, detail="Failed to list API keys")
