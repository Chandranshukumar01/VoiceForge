"""
SOTA Audio Studio Service
100% Free, Local-First
"""

import os
import asyncio
import logging
from typing import List, Optional, Dict, Any
from pydub import AudioSegment
from app.core.config import get_settings

logger = logging.getLogger(__name__)

class AudioService:
    def __init__(self):
        self.settings = get_settings()
        self._demucs_model = None
        logger.info("✂️ Audio Studio Service initialized")

    def trim_audio(self, input_path: str, start_ms: int, end_ms: int, output_path: str):
        audio = AudioSegment.from_file(input_path)
        trimmed = audio[start_ms:end_ms]
        trimmed.export(output_path, format=os.path.splitext(output_path)[1][1:])
        return output_path

    def merge_audio(self, paths: List[str], output_path: str):
        combined = AudioSegment.empty()
        for p in paths:
            combined += AudioSegment.from_file(p)
        combined.export(output_path, format=os.path.splitext(output_path)[1][1:])
        return output_path

    def convert_format(self, input_path: str, target_format: str):
        audio = AudioSegment.from_file(input_path)
        output_path = input_path.replace(os.path.splitext(input_path)[1], f".{target_format}")
        audio.export(output_path, format=target_format)
        return output_path

    async def separate_sources(self, input_path: str, output_dir: str) -> Dict[str, str]:
        """
        Separate audio into vocals, drums, bass, and other using SOTA Demucs.
        Runs in thread pool to avoid blocking the event loop.
        """
        import demucs.separate
        import shlex

        logger.info(f"🔥 Starting Demucs source separation for {input_path}")

        cmd = f"--out {output_dir} -n htdemucs_ft {shlex.quote(input_path)}"

        # Run blocking demucs operation in thread pool
        try:
            await asyncio.wait_for(
                asyncio.to_thread(demucs.separate.main, shlex.split(cmd)),
                timeout=300  # 5 minute timeout
            )
        except asyncio.TimeoutError:
            logger.error(f"❌ Demucs source separation timed out after 5 minutes")
            raise RuntimeError("Audio source separation timed out")
        except Exception as e:
            logger.error(f"❌ Demucs source separation failed: {e}")
            raise RuntimeError(f"Audio source separation failed: {e}")

        filename = os.path.splitext(os.path.basename(input_path))[0]
        base_path = os.path.join(output_dir, "htdemucs_ft", filename)

        stems = ["vocals", "drums", "bass", "other"]
        result = {}
        for stem in stems:
            stem_path = os.path.join(base_path, f"{stem}.wav")
            if os.path.exists(stem_path):
                result[stem] = stem_path

        return result
_audio_service = None

def get_audio_service() -> AudioService:
    global _audio_service
    if _audio_service is None:
        _audio_service = AudioService()
    return _audio_service
