import logging
import time
from typing import List, Dict
from fastapi import APIRouter, Depends, status
from pydantic import BaseModel

from app.core.auth import get_current_user
from app.models.user import User

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/presence", tags=["Presence"])

# user_id -> last_seen_timestamp
_user_presence: Dict[str, float] = {}

class PresenceStatus(BaseModel):
    user_id: str
    status: str = "online"

@router.post("/heartbeat", status_code=status.HTTP_200_OK)
async def heartbeat(
    current_user: User = Depends(get_current_user)
):
    """
    Heartbeat endpoint to signal a user is online.
    Should be called by the client every 30s.
    """
    user_id = str(current_user.id)
    _user_presence[user_id] = time.time()
    return {"status": "success", "timestamp": _user_presence[user_id]}

@router.get("/online", response_model=List[str])
async def get_online_users():
    """
    Get a list of currently online users (pings in the last 60s).
    """
    now = time.time()
    threshold = 60.0
    
    online_users = [
        user_id for user_id, last_seen in _user_presence.items()
        if now - last_seen < threshold
    ]
    
    return online_users

@router.get("/count")
async def get_online_count():
    """
    Get the count of currently online users.
    """
    online_users = await get_online_users()
    return {"online_count": len(online_users)}
