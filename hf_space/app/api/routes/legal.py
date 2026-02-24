"""
Legal & Compliance API Router
"""

import logging
from fastapi import APIRouter, Depends, HTTPException, Body
from app.services.legal_service import get_legal_service, LegalService
from app.core.auth import get_current_active_user
from app.models.user import User

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/legal", tags=["Legal & Compliance"])

@router.post("/process")
async def process_legal_document(
    text: str = Body(..., embed=True),
    current_user: User = Depends(get_current_active_user),
    legal_service: LegalService = Depends(get_legal_service)
):
    """
    Process a transcript with legal-grade AI:
    - Redacts PII
    - Extracts legal entities
    - Generates compliance report
    """
    try:
        return await legal_service.process_legal_transcript(text)
    except Exception as e:
        logger.error(f"Error processing legal document: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/compliance-check")
async def get_compliance_status(
    transcript_id: str,
    current_user: User = Depends(get_current_active_user),
    legal_service: LegalService = Depends(get_legal_service)
):
    """Get compliance status for an existing transcript"""
    # In a real app, we'd fetch from DB.
    # For now, this is a placeholder for the portfolio.
    return {"status": "compliant", "checked_at": "2024-05-13T12:00:00Z"}
