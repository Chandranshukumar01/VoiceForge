"""
Batch Processing API Routes
Endpoints for submitting and managing batch transcription jobs
"""

from fastapi import APIRouter, HTTPException, UploadFile, File, Form, Depends, BackgroundTasks
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
import logging
import shutil
import os
import tempfile
from pathlib import Path

from app.services.batch_service import get_batch_service

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/batch", tags=["batch"])


# Request/Response Models
class BatchJobResponse(BaseModel):
    """Batch job response model."""
    job_id: str
    status: str
    progress: float
    created_at: str
    total_files: int
    completed_files: int
    failed_files: int
    has_zip: bool
    files: Optional[Dict[str, Any]] = None


# Endpoints
@router.post("/transcribe", response_model=BatchJobResponse)
async def create_batch_job(
    background_tasks: BackgroundTasks,
    files: List[UploadFile] = File(..., description="Audio files to transcribe"),
    language: Optional[str] = Form(None, description="Language code (e.g., 'en', 'hi')"),
    output_format: str = Form("txt", description="Output format (txt, srt)"),
):
    """
    Submit a batch of audio files for transcription.
    
    1. Uploads multiple files
    2. Creates a batch job
    3. Starts processing in background
    
    Args:
        files: List of audio files
        language: Optional language code
        output_format: Output format (txt or srt)
    
    Returns:
        Created job details
    """
    if not files:
        raise HTTPException(status_code=400, detail="No files provided")
    
    if len(files) > 50:
        raise HTTPException(status_code=400, detail="Maximum 50 files per batch")
    
    try:
        service = get_batch_service()
        
        # Create temp files for processing
        file_paths = {}
        original_names = []
        
        for file in files:
            suffix = Path(file.filename).suffix or ".wav"
            # Create a named temp file that persists until manually deleted
            tmp = tempfile.NamedTemporaryFile(suffix=suffix, delete=False)
            content = await file.read()
            tmp.write(content)
            tmp.close()
            
            file_paths[file.filename] = tmp.name
            original_names.append(file.filename)
        
        # Create job
        job = service.create_job(
            filenames=original_names,
            options={
                "language": language,
                "output_format": output_format,
            }
        )
        
        # Connect to Celery worker for processing
        from app.workers.tasks import process_audio_file
        
        # NOTE: For MVP batch service, we are currently keeping the simplified background_tasks approach
        # because the 'process_audio_file' task defined in tasks.py is for individual files,
        # whereas 'process_job' handles the whole batch logic (zipping etc).
        # To fully migrate, we would need to refactor batch_service to span multiple tasks.
        #
        # For now, let's keep the background_task for the orchestrator, and have the orchestrator
        # call the celery tasks for individual files? 
        # Actually, `service.process_job` currently runs synchronously in a background thread.
        # We will leave as is for 3.1 step 1, but we CAN use Celery for the individual transcriptions.
        
        # Start processing in background (Orchestrator runs in thread, calls expensive operations)
        background_tasks.add_task(
             service.process_job,
             job_id=job.job_id,
             file_paths=file_paths,
        )
        
        return job.to_dict()
        
    except Exception as e:
        # Cleanup any created temp files on error
        for path in file_paths.values():
            try:
                os.unlink(path)
            except:
                pass
        logger.error(f"Batch job creation failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/jobs", response_model=List[BatchJobResponse])
async def list_jobs(limit: int = 10):
    """
    List recent batch jobs.
    
    Args:
        limit: Max number of jobs to return
    
    Returns:
        List of jobs
    """
    service = get_batch_service()
    jobs = service.list_jobs(limit)
    return [job.to_dict() for job in jobs]


@router.get("/{job_id}", response_model=BatchJobResponse)
async def get_job_status(job_id: str):
    """
    Get status of a specific batch job.
    
    Args:
        job_id: Job ID
    
    Returns:
        Job details and progress
    """
    service = get_batch_service()
    job = service.get_job(job_id)
    
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    
    return job.to_dict()


@router.get("/{job_id}/download")
async def download_results(job_id: str):
    """
    Download batch job results as ZIP.
    
    Args:
        job_id: Job ID
    
    Returns:
        ZIP file download
    """
    service = get_batch_service()
    zip_path = service.get_zip_path(job_id)
    
    if not zip_path:
        raise HTTPException(status_code=404, detail="Results not available (job may be processing or failed)")
    
    return FileResponse(
        path=zip_path,
        filename=f"batch_{job_id}_results.zip",
        media_type="application/zip",
    )


@router.delete("/{job_id}")
async def delete_job(job_id: str):
    """
    Delete a batch job and cleanup files.
    
    Args:
        job_id: Job ID
    """
    service = get_batch_service()
    
    # Try to cancel first if running
    service.cancel_job(job_id)
    
    # Delete data
    success = service.delete_job(job_id)
    
    if not success:
        raise HTTPException(status_code=404, detail="Job not found")
    
    return {"status": "deleted", "job_id": job_id}
