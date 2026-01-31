"""
Meeting Minutes Service
Orchestrates Speaker Diarization, STT, and NLP to generate meeting reports
"""

import logging
import os
import shutil
from typing import Dict, Any, List, Optional
from datetime import datetime

from app.services.diarization_service import get_diarization_service
from app.services.nlp_service import get_nlp_service

logger = logging.getLogger(__name__)


class MeetingService:
    """
    Orchestrates the creation of intelligent meeting minutes.
    """
    
    def __init__(self):
        self.diarization_service = get_diarization_service()
        self.nlp_service = get_nlp_service()
    
    def process_meeting(
        self,
        audio_path: str,
        num_speakers: Optional[int] = None,
        language: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Process a meeting recording to generate full minutes.
        
        Pipeline:
        1. Diarization + STT (Who said what)
        2. NLP Analysis (Summary, Action Items, Topics)
        3. Report Generation data
        
        Args:
            audio_path: Path to audio file
            num_speakers: Optional hint for diarization
            language: Optional language code
            
        Returns:
            Dict containing full meeting data
        """
        try:
            logger.info(f"📅 Starting meeting processing for {os.path.basename(audio_path)}")
            
            # Step 1: Diarization & Transcription
            # This is the heavy lifting - getting segments with speakers
            diarization_result = self.diarization_service.process_audio(
                audio_path,
                num_speakers=num_speakers,
                language=language,
                preprocess=True  # Always preprocess meetings for better quality
            )
            
            segments = diarization_result["segments"]
            full_text = " ".join([seg["text"] for seg in segments])
            speaker_stats = diarization_result["speaker_stats"]
            detected_language = diarization_result["language"]
            
            # Step 2: NLP Analysis
            logger.info("🧠 Running NLP analysis on meeting transcript...")
            
            # 2a. Summary
            summary = self.nlp_service.generate_summary(full_text, sentence_count=5)
            
            # 2b. Action Items
            action_items = self.nlp_service.extract_action_items(full_text)
            
            # 2c. Keywords/Topics
            keywords = self.nlp_service.extract_keywords(full_text, max_keywords=15)
            
            # 2d. Sentiment
            sentiment = self.nlp_service.analyze_sentiment(full_text)
            
            # Step 3: Organize Output
            attendees = list(speaker_stats.keys())
            
            # Enhance segments with individual analysis if needed? 
            # (Skipping per-segment sentiment for now to save time, can add later)
            
            result = {
                "metadata": {
                    "filename": os.path.basename(audio_path),
                    "processed_at": datetime.now().isoformat(),
                    "language": detected_language,
                    "duration_seconds": sum(speaker_stats.values()),
                    "attendee_count": len(attendees),
                    "attendees": attendees,
                },
                "summary": summary,
                "action_items": action_items,
                "topics": keywords,
                "sentiment": sentiment,
                "speaker_stats": speaker_stats,
                "transcript_segments": segments,
                "raw_text": full_text,
            }
            
            logger.info("✅ Meeting processing complete!")
            return result
            
        except Exception as e:
            logger.error(f"Meeting processing failed: {e}")
            raise e


# Singleton instance
_meeting_service = None

def get_meeting_service() -> MeetingService:
    """Get or create MeetingService singleton."""
    global _meeting_service
    if _meeting_service is None:
        _meeting_service = MeetingService()
    return _meeting_service
