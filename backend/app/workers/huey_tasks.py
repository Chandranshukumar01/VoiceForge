import logging
import json
import hashlib
from huey import crontab
from app.core.huey_config import huey
from app.services.stt_service import get_stt_service
from app.services.diarization_service import get_diarization_service
from app.services.nlp_service import get_nlp_service
from app.db.session import SessionLocal
from app.models.transcript import Transcript
# We'll need to update AudioFile if we use it, but for now let's focus on the new Transcript model
# from app.models.audio_file import AudioFile

logger = logging.getLogger(__name__)



from app.core.cascade import get_stt_cascade
import asyncio

@huey.task()
def process_transcription_task(audio_path: str, user_id: str = None, language: str = None):
    """
    Background task to transcribe audio using Huey with SOTA Cascade
    """
    db = SessionLocal()
    try:
        logger.info(f"🎤 Starting background transcription for {audio_path}")

        # Initialize Cascade Service
        cascade = get_stt_cascade()

        # Transcribe using SOTA Cascade
        result = asyncio.run(cascade.transcribe_cascade(audio_path, language=language))

        # Create Transcript in DB
        transcript = Transcript(
            user_id=user_id,
            audio_path=audio_path,
            text_content=result.get("text", ""),
            speaker_segments=result.get("segments", []),
            meta_info={
                "language": result.get("language"),
                "duration": result.get("duration"),
                "confidence": result.get("confidence")
            }
        )

        # Trigger NLP analysis after transcription
        nlp_service = get_nlp_service()
        analysis = nlp_service.analyze_transcript(transcript.text_content)
        transcript.emotion_analysis = analysis.get("sentiment")
        transcript.meta_info["summary"] = analysis.get("summary")
        transcript.meta_info["keywords"] = analysis.get("keywords")

        # Expert: Bridge to Edge Cache (Upstash/Global)
        # This allows proxy.ts to provide <30ms Instant Replay
        try:
            from app.services.cache_service import get_cache_service
            cache_service = get_cache_service()
            
            # Generate a unique hash for this response (STT)
            audio_hash = hashlib.md5(audio_path.encode()).hexdigest()
            
            cache_service.set(
                f"stt:{audio_hash}", 
                json.dumps({
                    "text": transcript.text_content,
                    "segments": transcript.speaker_segments,
                    "language": result.get("language")
                }).encode(),
                ttl=86400 # 24h cache for SOTA UX
            )
            logger.info(f"🌐 Edge Cache synchronized for STT:{audio_hash}")
        except Exception as cache_err:
            logger.warning(f"⚠️ Edge synchronization failed: {cache_err}")

        db.add(transcript)
        db.commit()
        logger.info(f"✅ Transcription complete for {audio_path}")

    except Exception as e:
        logger.error(f"❌ Background transcription failed: {e}")
        db.rollback()
    finally:
        db.close()



@huey.task()
def transcribe_file_path(file_path: str, language: str = None, output_format: str = "txt") -> dict:
    """
    Generic task to transcribe a file path directly (for Batch Service)
    """
    try:
        cascade = get_stt_cascade()
        result = asyncio.run(cascade.transcribe_cascade(
            audio_path=file_path,
            language=language
        ))

        return {
            "text": result.get("text"),
            "language": result.get("language"),
            "duration": result.get("duration"),
            "segments": result.get("segments", [])
        }
    except Exception as e:
        logger.error(f"Huey Task failed: {e}")
        raise e



@huey.task()
def process_diarization_task(audio_path: str, user_id: str = None, num_speakers: int = None, language: str = None):
    """
    Background task for transcription + diarization
    """
    db = SessionLocal()
    try:
        logger.info(f"👥 Starting background diarization for {audio_path}")
        diarization_service = get_diarization_service()
        result = diarization_service.process_audio(audio_path, num_speakers=num_speakers)

        transcript = Transcript(
            user_id=user_id,
            audio_path=audio_path,
            text_content=" ".join([s["text"] for s in result["segments"]]),
            speaker_segments=result["segments"],
            meta_info={
                "language": result.get("language"),
                "is_diarized": True
            }
        )

        # Expert: Sync Diarization to Edge Cache
        try:
            from app.services.cache_service import get_cache_service
            cache_service = get_cache_service()
            audio_hash = hashlib.md5(audio_path.encode()).hexdigest()
            cache_service.set(
                f"stt:diarize:{audio_hash}", 
                json.dumps({
                    "text": transcript.text_content,
                    "segments": transcript.speaker_segments,
                    "language": result.get("language")
                }).encode(),
                ttl=86400
            )
        except Exception as cache_err:
            logger.warning(f"⚠️ Diarization Edge sync failed: {cache_err}")
        db.add(transcript)
        db.commit()
        logger.info(f"✅ Diarization complete for {audio_path}")
    except Exception as e:
        logger.error(f"❌ Diarization task failed: {e}")
        db.rollback()
    finally:
        db.close()


@huey.periodic_task(crontab(minute='0', hour='*/6'))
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
