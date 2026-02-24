import logging
from typing import Dict, Any, List, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
import httpx
from collections import defaultdict

from app.core.auth import get_current_user
from app.models.user import User
from app.core.config import get_settings

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/notify", tags=["Notifications"])
settings = get_settings()

# In-memory store for device tokens: user_id -> set of tokens
# In production, this would be a DB table (e.g., DeviceToken)
_device_tokens: Dict[str, set] = defaultdict(set)

class RegisterTokenRequest(BaseModel):
    token: str
    device_type: str = "android" # android, ios, web

class NotificationPayload(BaseModel):
    title: str
    body: str
    data: Optional[Dict[str, str]] = None
    target_user_id: Optional[str] = None # If None, sends to current user

@router.post("/register", status_code=status.HTTP_200_OK)
async def register_device_token(
    request: RegisterTokenRequest,
    current_user: User = Depends(get_current_user)
):
    """Register an FCM device token for push notifications"""
    user_id = str(current_user.id)
    _device_tokens[user_id].add(request.token)
    logger.info(f"Registered device token for user {user_id}")
    return {"status": "success", "message": "Token registered"}

@router.post("", status_code=status.HTTP_200_OK)
async def send_notification(
    payload: NotificationPayload,
    current_user: User = Depends(get_current_user)
):
    """Send a push notification to a user's registered devices via FCM"""
    target_user_id = payload.target_user_id or str(current_user.id)
    
    tokens = _device_tokens.get(target_user_id, set())
    if not tokens:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No registered devices for this user"
        )
        
    fcm_server_key = getattr(settings, "FCM_SERVER_KEY", "mock_key")
    success_count = 0
    
    # Send to FCM (Mocking the external call if FCM key is missing/mock)
    async with httpx.AsyncClient() as client:
        for token in tokens:
            try:
                # Using FCM HTTP v1 API structure conceptualized
                if fcm_server_key == "mock_key" or not fcm_server_key:
                    logger.info(f"Mock FCM: Sent '{payload.title}' to {token}")
                    success_count += 1
                    continue
                    
                response = await client.post(
                    "https://fcm.googleapis.com/v1/projects/voiceforge/messages:send",
                    headers={
                        "Authorization": f"Bearer {fcm_server_key}",
                        "Content-Type": "application/json"
                    },
                    json={
                        "message": {
                            "token": token,
                            "notification": {
                                "title": payload.title,
                                "body": payload.body
                            },
                            "data": payload.data or {}
                        }
                    },
                    timeout=5.0
                )
                
                if response.status_code == 200:
                    success_count += 1
                else:
                    logger.warning(f"FCM error: {response.text}")
            except Exception as e:
                logger.error(f"FCM send failed: {e}")
                
    return {
        "status": "success", 
        "sent_count": success_count, 
        "total_tokens": len(tokens)
    }
