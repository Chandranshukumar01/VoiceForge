import logging
from app.core.huey_config import huey
from app.services.stt_service import get_stt_service
from app.services.nlp_service import get_nlp_service
from app.db.session import SessionLocal
from app.models.transcript import Transcript
# We'll need to update AudioFile if we use it, but for now let's focus on the new Transcript model
# from app.models.audio_file import AudioFile

logger = logging.getLogger(__name__)

@huey.task()
def process_transcription_task(audio_path: str, user_id: str = None, language: str = None):
    """
    Background task to transcribe audio using Huey
    """
    db = SessionLocal()
    try:
        logger.info(f"🎤 Starting background transcription for {audio_path}")

        # Initialize Service
        stt_service = get_stt_service()

        # Transcribe
        result = stt_service.transcribe(audio_path, language=language)

        # Create Transcript in DB
        transcript = Transcript(
            user_id=user_id,
            audio_path=audio_path,
            text_content=result.get("text", ""),
            speaker_segments=result.get("segments", []),
            metadata={
                "language": result.get("language"),
                "duration": result.get("duration"),
                "confidence": result.get("confidence")
            }
        )

        # Trigger NLP analysis after transcription
        nlp_service = get_nlp_service()
        analysis = nlp_service.analyze_transcript(transcript.text_content)
        transcript.emotion_analysis = analysis.get("sentiment")
        transcript.metadata["summary"] = analysis.get("summary")
        transcript.metadata["keywords"] = analysis.get("keywords")

        db.add(transcript)
        db.commit()
        logger.info(f"✅ Transcription complete for {audio_path}")

    except Exception as e:
        logger.error(f"❌ Background transcription failed: {e}")
        db.rollback()
    finally:
        db.close()

@huey.periodic_task(huey.crontab(minute='0', hour='*/6'))
def cleanup_temp_files():
    """Cleanup temp files every 6 hours"""
    import os
    import time
    from app.core.config import get_settings

    settings = get_settings()
    upload_dir = settings.upload_dir

    now = time.time()
    for f in os.listdir(upload_dir):
        f_path = os.path.join(upload_dir, f)
        # If older than 24 hours
        if os.stat(f_path).st_mtime < now - 24 * 3600:
            if os.path.isfile(f_path):
                os.remove(f_path)
                logger.info(f"🗑️ Deleted old temp file: {f}")
