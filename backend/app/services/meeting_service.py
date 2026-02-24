"""
SOTA Meeting Intelligence Service
Action-Item-Driven Summarization with Source Verification
100% Free, Local-First
"""

import logging
from typing import Dict, Any, List, Optional
from app.services.diarization_service import get_diarization_service
from app.services.agent_service import get_agent_service

logger = logging.getLogger(__name__)

class MeetingService:
    def __init__(self):
        self.diarization = get_diarization_service()
        self.agent = get_agent_service()

    async def process_meeting(self, audio_path: str, num_speakers: int = None) -> Dict[str, Any]:
        """
        Full meeting intelligence pipeline.
        """
        import asyncio
        # 1. Diarization & Transcription
        # Use asyncio.to_thread because process_audio is a heavy CPU-bound task
        diarization_result = await asyncio.to_thread(
            self.diarization.process_audio, 
            audio_path, 
            num_speakers=num_speakers
        )
        segments = diarization_result["segments"]
        full_text = " ".join([s["text"] for s in segments])
        
        # 2. Action-Item-Driven Summarization via Agent (HyperLLM-V1 style)
        prompt = f"""Analyze this meeting transcript and provide:
1. A concise summary.
2. Action items with assignees and estimated deadlines.
3. Key decisions made.
4. Source verification: Quote the transcript for each action item.

Transcript:
{full_text}
"""
        
        analysis_text = ""
        async for chunk in self.agent.chat(prompt):
            analysis_text += chunk
            
        return {
            "metadata": diarization_result.get("metadata", {}),
            "analysis": analysis_text,
            "segments": segments,
            "speaker_stats": diarization_result.get("speaker_stats", {})
        }

_meeting_service = None

def get_meeting_service() -> MeetingService:
    global _meeting_service
    if _meeting_service is None:
        _meeting_service = MeetingService()
    return _meeting_service
