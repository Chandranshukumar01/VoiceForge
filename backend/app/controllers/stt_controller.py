from fastapi import UploadFile, HTTPException
from sqlalchemy.orm import Session
import os
import uuid
import shutil
from app.services.stt_service import get_stt_service
from app.repositories.transcript_repository import transcript_repo
from app.core.config import get_settings
from app.workers.huey_tasks import process_transcription_task

settings = get_settings()

class STTController:
    async def process_upload(self, db: Session, file: UploadFile, user_id: str = None):
        # Save file
        file_id = str(uuid.uuid4())
        file_ext = os.path.splitext(file.filename)[1]

        if not os.path.exists(settings.upload_dir):
            os.makedirs(settings.upload_dir, exist_ok=True)

        file_path = os.path.join(settings.upload_dir, f"{file_id}{file_ext}")

        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        # Trigger background task
        task = process_transcription_task(file_path, user_id=user_id)

        return {
            "status": "processing",
            "task_id": task.id,
            "file_id": file_id,
            "message": "Transcription started in background"
        }

    async def get_results(self, db: Session, transcript_id: str):
        result = transcript_repo.get(db, transcript_id)
        if not result:
            raise HTTPException(status_code=404, detail="Transcript not found")
        return result

    async def process_diarization(self, db: Session, file: UploadFile, num_speakers: int = None, language: str = None):
        # Save file
        file_id = str(uuid.uuid4())
        file_ext = os.path.splitext(file.filename)[1]

        if not os.path.exists(settings.upload_dir):
            os.makedirs(settings.upload_dir, exist_ok=True)

        file_path = os.path.join(settings.upload_dir, f"{file_id}{file_ext}")

        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        # For diarization, we might want a specific worker task
        from app.workers.huey_tasks import process_diarization_task
        task = process_diarization_task(file_path, num_speakers=num_speakers, language=language)

        return {
            "status": "processing",
            "task_id": task.id,
            "message": "Diarization started in background"
        }

stt_controller = STTController()
