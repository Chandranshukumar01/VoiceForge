"""
Batch Processing Service
Handles multi-file transcription with job tracking and parallel processing
"""

import asyncio
import logging
import os
import tempfile
import uuid
import zipfile
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field
from enum import Enum

logger = logging.getLogger(__name__)


class JobStatus(str, Enum):
    """Batch job status enum."""
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class FileStatus(str, Enum):
    """Individual file status."""
    QUEUED = "queued"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"


@dataclass
class FileResult:
    """Result for a single file in batch."""
    filename: str
    status: FileStatus = FileStatus.QUEUED
    progress: float = 0.0
    transcript: Optional[str] = None
    language: Optional[str] = None
    duration: Optional[float] = None
    word_count: Optional[int] = None
    processing_time: Optional[float] = None
    error: Optional[str] = None
    output_path: Optional[str] = None


@dataclass
class BatchJob:
    """Batch processing job."""
    job_id: str
    status: JobStatus = JobStatus.PENDING
    created_at: datetime = field(default_factory=datetime.now)
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    files: Dict[str, FileResult] = field(default_factory=dict)
    total_files: int = 0
    completed_files: int = 0
    failed_files: int = 0
    options: Dict[str, Any] = field(default_factory=dict)
    output_zip_path: Optional[str] = None
    
    @property
    def progress(self) -> float:
        """Overall job progress percentage."""
        if self.total_files == 0:
            return 0.0
        return (self.completed_files + self.failed_files) / self.total_files * 100
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for API response."""
        return {
            "job_id": self.job_id,
            "status": self.status.value,
            "progress": round(self.progress, 1),
            "created_at": self.created_at.isoformat(),
            "started_at": self.started_at.isoformat() if self.started_at else None,
            "completed_at": self.completed_at.isoformat() if self.completed_at else None,
            "total_files": self.total_files,
            "completed_files": self.completed_files,
            "failed_files": self.failed_files,
            "files": {
                name: {
                    "filename": f.filename,
                    "status": f.status.value,
                    "progress": f.progress,
                    "transcript": f.transcript[:500] + "..." if f.transcript and len(f.transcript) > 500 else f.transcript,
                    "language": f.language,
                    "duration": f.duration,
                    "word_count": f.word_count,
                    "processing_time": f.processing_time,
                    "error": f.error,
                }
                for name, f in self.files.items()
            },
            "options": self.options,
            "has_zip": self.output_zip_path is not None,
        }


# In-memory job store (use Redis in production)
_batch_jobs: Dict[str, BatchJob] = {}


class BatchProcessingService:
    """
    Service for batch audio transcription.
    Processes multiple files with progress tracking.
    """
    
    def __init__(self, output_dir: Optional[str] = None):
        """Initialize batch service."""
        self.output_dir = output_dir or tempfile.gettempdir()
        self._processing_lock = asyncio.Lock()
    
    def create_job(
        self,
        filenames: List[str],
        options: Optional[Dict[str, Any]] = None,
    ) -> BatchJob:
        """
        Create a new batch job.
        
        Args:
            filenames: List of filenames to process
            options: Processing options (language, output_format, etc.)
        
        Returns:
            Created BatchJob
        """
        job_id = str(uuid.uuid4())[:8]
        
        files = {
            name: FileResult(filename=name)
            for name in filenames
        }
        
        job = BatchJob(
            job_id=job_id,
            files=files,
            total_files=len(filenames),
            options=options or {},
        )
        
        _batch_jobs[job_id] = job
        logger.info(f"Created batch job {job_id} with {len(filenames)} files")
        
        return job
    
    def get_job(self, job_id: str) -> Optional[BatchJob]:
        """Get job by ID."""
        return _batch_jobs.get(job_id)
    
    def list_jobs(self, limit: int = 20) -> List[BatchJob]:
        """List recent jobs."""
        jobs = list(_batch_jobs.values())
        jobs.sort(key=lambda j: j.created_at, reverse=True)
        return jobs[:limit]
    
    async def process_job(
        self,
        job_id: str,
        file_paths: Dict[str, str],
    ) -> BatchJob:
        """
        Process all files in a batch job concurrently.
        
        Args:
            job_id: Job ID
            file_paths: Mapping of filename -> temp file path
        
        Returns:
            Completed BatchJob
        """
        job = self.get_job(job_id)
        if not job:
            raise ValueError(f"Job not found: {job_id}")
        
        job.status = JobStatus.PROCESSING
        job.started_at = datetime.now()
        
        # Options
        language = job.options.get("language")
        output_format = job.options.get("output_format", "txt")
        
        # Parallel processing control
        semaphore = asyncio.Semaphore(3) # Max 3 concurrent files
        
        async def _process_single_file(filename: str, file_path: str):
            file_result = job.files.get(filename)
            if not file_result:
                return None
                
            async with semaphore:
                file_result.status = FileStatus.PROCESSING
                file_result.progress = 0.0
                
                try:
                    import time
                    start_time = time.time()
                    
                    # Transcribe via Huey Worker (offloaded but we wait here for prototype flow)
                    from app.workers.huey_tasks import transcribe_file_path
                    
                    # Dispatch and wait (HUEY is serial but our bridge is async)
                    # For real parallelism we'd need multiple workers, but 
                    # here we're simulating the async orchestration.
                    result_handle = transcribe_file_path(
                        file_path=file_path,
                        language=language,
                        output_format=output_format
                    )
                    
                    # Wait for result
                    task_result = await asyncio.to_thread(result_handle.get, blocking=True, timeout=600)
                    
                    processing_time = time.time() - start_time
                    
                    # Update file result
                    file_result.transcript = task_result.get("text", "")
                    file_result.language = task_result.get("language", "unknown")
                    file_result.duration = task_result.get("duration")
                    file_result.word_count = len(file_result.transcript.split())
                    file_result.processing_time = round(processing_time, 2)
                    file_result.status = FileStatus.COMPLETED
                    file_result.progress = 100.0
                    
                    # Save output file
                    output_filename = Path(filename).stem + f".{output_format}"
                    output_path = os.path.join(self.output_dir, job_id, output_filename)
                    os.makedirs(os.path.dirname(output_path), exist_ok=True)
                    
                    with open(output_path, "w", encoding="utf-8") as f:
                        if output_format == "srt":
                            segments = task_result.get("segments", [])
                            for i, seg in enumerate(segments, 1):
                                start = self._format_srt_time(seg.get("start", 0))
                                end = self._format_srt_time(seg.get("end", 0))
                                text = seg.get("text", "").strip()
                                f.write(f"{i}\n{start} --> {end}\n{text}\n\n")
                        else:
                            f.write(file_result.transcript)
                    
                    file_result.output_path = output_path
                    async with self._processing_lock:
                        job.completed_files += 1
                        logger.info(f"[{job_id}] Completed {filename} ({job.completed_files}/{job.total_files})")
                    return output_path
                    
                except Exception as e:
                    file_result.status = FileStatus.FAILED
                    file_result.error = str(e)
                    file_result.progress = 0.0
                    async with self._processing_lock:
                        job.failed_files += 1
                        logger.error(f"[{job_id}] Failed {filename}: {e}")
                    return None
                
                finally:
                    # Clean up temp file
                    try:
                        if os.path.exists(file_path):
                            os.unlink(file_path)
                    except Exception:
                        pass

        # Dispatch all files
        tasks = [
            _process_single_file(filename, file_path)
            for filename, file_path in file_paths.items()
        ]
        
        results = await asyncio.gather(*tasks)
        output_files = [r for r in results if r]
        
        # Create ZIP of all outputs
        if output_files:
            zip_path = os.path.join(self.output_dir, f"{job_id}_results.zip")
            with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
                for f_path in output_files:
                    zf.write(f_path, os.path.basename(f_path))
            
            job.output_zip_path = zip_path
            logger.info(f"[{job_id}] Created ZIP: {zip_path}")
        
        # Update job status
        job.status = JobStatus.COMPLETED if job.failed_files == 0 else JobStatus.FAILED
        job.completed_at = datetime.now()
        
        return job
    
    def _format_srt_time(self, seconds: float) -> str:
        """Format seconds to SRT time format (HH:MM:SS,mmm)."""
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        secs = int(seconds % 60)
        millis = int((seconds % 1) * 1000)
        return f"{hours:02d}:{minutes:02d}:{secs:02d},{millis:03d}"
    
    def cancel_job(self, job_id: str) -> bool:
        """Cancel a pending/processing job."""
        job = self.get_job(job_id)
        if job and job.status in [JobStatus.PENDING, JobStatus.PROCESSING]:
            job.status = JobStatus.CANCELLED
            return True
        return False
    
    def delete_job(self, job_id: str) -> bool:
        """Delete a job and its output files."""
        job = _batch_jobs.pop(job_id, None)
        if job:
            # Clean up files
            if job.output_zip_path and os.path.exists(job.output_zip_path):
                try:
                    os.unlink(job.output_zip_path)
                except Exception:
                    pass
            
            job_dir = os.path.join(self.output_dir, job_id)
            if os.path.exists(job_dir):
                try:
                    import shutil
                    shutil.rmtree(job_dir)
                except Exception:
                    pass
            
            return True
        return False
    
    def get_zip_path(self, job_id: str) -> Optional[str]:
        """Get path to job's output ZIP file."""
        job = self.get_job(job_id)
        if job and job.output_zip_path and os.path.exists(job.output_zip_path):
            return job.output_zip_path
        return None


# Singleton instance
_batch_service: Optional[BatchProcessingService] = None


def get_batch_service() -> BatchProcessingService:
    """Get or create BatchProcessingService singleton."""
    global _batch_service
    if _batch_service is None:
        _batch_service = BatchProcessingService()
    return _batch_service
