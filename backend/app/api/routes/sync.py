import logging
from typing import List, Dict, Any, Optional
from datetime import datetime
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.core.auth import get_current_user
from app.models.user import User
from app.models.transcript import Transcript

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/sync", tags=["Sync"])

class SyncRecord(BaseModel):
    id: UUID
    type: str # e.g., "transcript"
    data: Dict[str, Any]
    client_updated_at: datetime

class SyncPushRequest(BaseModel):
    records: List[SyncRecord]

class SyncPullRequest(BaseModel):
    last_sync_at: Optional[datetime] = None
    types: Optional[List[str]] = None

@router.post("/push", status_code=status.HTTP_200_OK)
async def sync_push(
    request: SyncPushRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Push offline-created or modified records to the server.
    Uses Last-Write-Wins (LWW) conflict resolution logic.
    """
    results = {"success": 0, "conflicts_ignored": 0, "errors": 0}
    user_id = str(current_user.id)
    
    for record in request.records:
        try:
            if record.type == "transcript":
                # Check for existing record
                existing = db.query(Transcript).filter(
                    Transcript.id == record.id,
                    Transcript.user_id == user_id
                ).first()
                
                if existing:
                    # LWW check: only update if client's timestamp is newer than server's
                    if record.client_updated_at > existing.updated_at:
                        existing.text_content = record.data.get("text_content", existing.text_content)
                        existing.embedding = record.data.get("embedding", existing.embedding)
                        existing.updated_at = record.client_updated_at
                        results["success"] += 1
                    else:
                        results["conflicts_ignored"] += 1
                else:
                    # New record
                    new_transcript = Transcript(
                        id=record.id,
                        user_id=user_id,
                        text_content=record.data.get("text_content", ""),
                        embedding=record.data.get("embedding", []),
                        updated_at=record.client_updated_at,
                        created_at=record.client_updated_at # Assume created then
                    )
                    db.add(new_transcript)
                    results["success"] += 1
            else:
                logger.warning(f"Unsupported sync type: {record.type}")
                results["errors"] += 1
        except Exception as e:
            logger.error(f"Sync push error for record {record.id}: {e}")
            results["errors"] += 1
            
    db.commit()
    return {"status": "success", "results": results}

@router.post("/pull", status_code=status.HTTP_200_OK)
async def sync_pull(
    request: SyncPullRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Pull records modified since last_sync_at.
    """
    user_id = str(current_user.id)
    records = []
    
    # Query Transcripts
    query = db.query(Transcript).filter(Transcript.user_id == user_id)
    if request.last_sync_at:
        query = query.filter(Transcript.updated_at > request.last_sync_at)
        
    transcripts = query.all()
    for t in transcripts:
        records.append({
            "id": t.id,
            "type": "transcript",
            "data": {
                "text_content": t.text_content,
                "embedding": t.embedding
            },
            "updated_at": t.updated_at
        })
        
    return {
        "status": "success",
        "records": records,
        "sync_timestamp": datetime.utcnow()
    }
