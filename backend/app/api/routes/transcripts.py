from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Response, Query, UploadFile, File, Form
from sqlalchemy.orm import Session
from datetime import datetime
from uuid import UUID

from ...db.session import get_db
from ...models import Transcript
from ...schemas.transcript import TranscriptResponse, TranscriptUpdate
from ...services.nlp_service import get_nlp_service, NLPService
from ...services.export_service import ExportService
from ...services.meeting_service import get_meeting_service

router = APIRouter(prefix="/transcripts", tags=["Transcripts"])

@router.get("", response_model=List[TranscriptResponse])
async def list_transcripts(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
):
    """Retrieve all available transcripts for the user"""
    return db.query(Transcript).order_by(Transcript.created_at.desc()).offset(skip).limit(limit).all()

@router.get("/{transcript_id}", response_model=TranscriptResponse)
async def get_transcript(transcript_id: UUID, db: Session = Depends(get_db)):
    """Get detailed information about a specific transcript"""
    transcript = db.query(Transcript).filter(Transcript.id == transcript_id).first()
    if not transcript:
        raise HTTPException(status_code=404, detail="Transcript not found")

    return {
        "id": transcript.id,
        "user_id": transcript.user_id,
        "processed_text": transcript.text_content,
        "segments": transcript.speaker_segments,
        "sentiment": transcript.emotion_analysis,
        "summary": transcript.meta_info.get("summary") if transcript.meta_info else None,
        "keywords": transcript.meta_info.get("keywords") if transcript.meta_info else None,
        "language": transcript.meta_info.get("language") if transcript.meta_info else None,
        "duration": transcript.meta_info.get("duration") if transcript.meta_info else None,
        "created_at": transcript.created_at
    }

@router.post("/{transcript_id}/analyze")
async def run_nlp_analysis(
    transcript_id: UUID,
    db: Session = Depends(get_db),
    nlp: NLPService = Depends(get_nlp_service),
):
    """Trigger deep NLP analysis (sentiment, summary, action items) on a transcript"""
    transcript = db.query(Transcript).filter(Transcript.id == transcript_id).first()
    if not transcript or not transcript.text_content:
        raise HTTPException(status_code=404, detail="Valid transcript not found")
        
    analysis = nlp.analyze_transcript(transcript.text_content)
    
    transcript.emotion_analysis = analysis["sentiment"]
    if not transcript.meta_info: transcript.meta_info = {}
    transcript.meta_info.update({
        "keywords": analysis["keywords"],
        "summary": analysis["summary"],
        "action_items": analysis["action_items"]
    })
    
    db.commit()
    return {"status": "success", "analysis": analysis}

@router.get("/{transcript_id}/export")
async def export_format(
    transcript_id: UUID,
    format: str = Query(..., pattern="^(txt|srt|vtt|pdf)$"),
    db: Session = Depends(get_db),
):
    """Export the transcript in various formats (PDF, SRT, etc.)"""
    transcript = db.query(Transcript).filter(Transcript.id == transcript_id).first()
    if not transcript:
        raise HTTPException(status_code=404, detail="Transcript not found")
    
    export_data = {
        "id": str(transcript.id),
        "text": transcript.text_content,
        "created_at": str(transcript.created_at),
        "duration": transcript.meta_info.get("duration", 0) if transcript.meta_info else 0,
        "segments": transcript.speaker_segments,
        "words": [],
        "sentiment": transcript.emotion_analysis,
    }
    
    format_map = {
        "txt": (ExportService.to_txt, "text/plain"),
        "srt": (ExportService.to_srt, "text/plain"),
        "vtt": (ExportService.to_vtt, "text/vtt"),
        "pdf": (ExportService.to_pdf, "application/pdf")
    }

    func, mime = format_map[format]
    content = func(export_data)
        
    return Response(
        content=content,
        media_type=mime,
        headers={"Content-Disposition": f'attachment; filename="transcript_{transcript_id}.{format}"'}
    )

@router.post("/meeting")
async def process_meeting_upload(
    file: UploadFile = File(...),
    num_speakers: Optional[int] = Form(None),
    db: Session = Depends(get_db),
    meeting_service = Depends(get_meeting_service)
):
    """Advanced Meeting Intelligence: Diarization + Transcription + Summarization"""
    import tempfile, os, shutil
    
    with tempfile.NamedTemporaryFile(suffix=os.path.splitext(file.filename)[1] or ".wav", delete=False) as tmp:
        shutil.copyfileobj(file.file, tmp)
        tmp_path = tmp.name
        
    try:
        result = await meeting_service.process_meeting(tmp_path, num_speakers=num_speakers)
        
        transcript = Transcript(
            audio_path="processed_in_memory",
            text_content=" ".join([s["text"] for s in result["segments"]]),
            speaker_segments=result["segments"],
            emotion_analysis=None, # will be updated by analysis if needed
            meta_info={
                "analysis": result["analysis"],
                "duration": result.get("metadata", {}).get("duration_seconds", 0)
            }
        )
        db.add(transcript)
        db.commit()
        return result
    finally:
        if os.path.exists(tmp_path): os.unlink(tmp_path)
