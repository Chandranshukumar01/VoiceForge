"""
Audio Editing Service
Handles audio manipulation: Trimming, Merging, and Conversion using Pydub/FFmpeg
"""

import os
import logging
from typing import List, Optional
from pydub import AudioSegment
import tempfile

logger = logging.getLogger(__name__)

class AudioService:
    """
    Service for audio manipulation tasks.
    Requires ffmpeg to be installed/available in path.
    """
    
    def __init__(self):
        pass

    def load_audio(self, file_path: str) -> AudioSegment:
        """Load audio file into Pydub AudioSegment"""
        try:
            return AudioSegment.from_file(file_path)
        except Exception as e:
            logger.error(f"Failed to load audio {file_path}: {e}")
            raise ValueError(f"Could not load audio file: {str(e)}")

    def trim_audio(self, input_path: str, start_ms: int, end_ms: int, output_path: Optional[str] = None) -> str:
        """
        Trim audio from start_ms to end_ms.
        """
        if start_ms < 0 or end_ms <= start_ms:
            raise ValueError("Invalid start/end timestamps")
            
        audio = self.load_audio(input_path)
        
        # Check duration
        if start_ms >= len(audio):
            raise ValueError("Start time exceeds audio duration")
            
        # Slice
        trimmed = audio[start_ms:end_ms]
        
        if not output_path:
            base, ext = os.path.splitext(input_path)
            output_path = f"{base}_trimmed{ext}"
            
        trimmed.export(output_path, format=os.path.splitext(output_path)[1][1:])
        logger.info(f"Trimmed audio saved to {output_path}")
        return output_path

    def merge_audio(self, file_paths: List[str], output_path: str, crossfade_ms: int = 0) -> str:
        """
        Merge multiple audio files into one.
        """
        if not file_paths:
            raise ValueError("No files to merge")
            
        combined = AudioSegment.empty()
        
        for path in file_paths:
            segment = self.load_audio(path)
            if crossfade_ms > 0 and len(combined) > 0:
                combined = combined.append(segment, crossfade=crossfade_ms)
            else:
                combined += segment
                
        # Create dir if needed
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        
        # Export
        fmt = os.path.splitext(output_path)[1][1:] or "mp3"
        combined.export(output_path, format=fmt)
        logger.info(f"Merged {len(file_paths)} files to {output_path}")
        return output_path

    def convert_format(self, input_path: str, target_format: str) -> str:
        """
        Convert audio format (e.g. wav -> mp3)
        """
        audio = self.load_audio(input_path)
        
        base = os.path.splitext(input_path)[0]
        output_path = f"{base}.{target_format}"
        
        audio.export(output_path, format=target_format)
        logger.info(f"Converted to {target_format}: {output_path}")
        return output_path


# Singleton
_audio_service = None

def get_audio_service() -> AudioService:
    global _audio_service
    if _audio_service is None:
        _audio_service = AudioService()
    return _audio_service
