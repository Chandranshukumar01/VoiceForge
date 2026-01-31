"""
Text-to-Speech API Router
"""

import base64
import logging
from typing import Optional
from fastapi import APIRouter, HTTPException, Depends, Response, Request
from fastapi.responses import StreamingResponse
from io import BytesIO

from ...core.limiter import limiter

from ...services.tts_service import get_tts_service, TTSService
from ...schemas.tts import (
    SynthesisRequest,
    SynthesisResponse,
    VoiceInfo,
    VoiceListResponse,
    VoicePreviewRequest,
)
from ...core.config import get_settings

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/tts", tags=["Text-to-Speech"])
settings = get_settings()


@router.get("/voices", response_model=VoiceListResponse)
async def get_voices(
    language: Optional[str] = None,
    tts_service: TTSService = Depends(get_tts_service),
):
    """
    Get list of available TTS voices
    
    Optionally filter by language code (e.g., "en-US", "es", "fr")
    """
    return await tts_service.get_voices(language_code=language)


@router.get("/voices/{language}", response_model=VoiceListResponse)
async def get_voices_by_language(
    language: str,
    tts_service: TTSService = Depends(get_tts_service),
):
    """
    Get voices for a specific language
    """
    if language not in settings.supported_languages_list:
        # Try partial match (e.g., "en" matches "en-US", "en-GB")
        partial_matches = [l for l in settings.supported_languages_list if l.startswith(language)]
        if not partial_matches:
            raise HTTPException(
                status_code=400,
                detail=f"Unsupported language: {language}"
            )
    
    return await tts_service.get_voices(language_code=language)


@router.post("/synthesize", response_model=SynthesisResponse)
@limiter.limit("10/minute")
async def synthesize_speech(
    request: Request,
    request_body: SynthesisRequest,
    tts_service: TTSService = Depends(get_tts_service),
):
    """
    Synthesize text to speech
    
    Returns base64-encoded audio content along with metadata.
    Decode the audio_content field to get the audio bytes.
    """
    # Validate text length
    if len(request_body.text) > 5000:
        raise HTTPException(
            status_code=400,
            detail="Text too long. Maximum 5000 characters."
        )
    
    # Validate language
    lang_base = request_body.language.split("-")[0] if "-" in request_body.language else request_body.language
    supported_bases = [l.split("-")[0] for l in settings.supported_languages_list]
    if lang_base not in supported_bases:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported language: {request_body.language}"
        )
    
    try:
        result = await tts_service.synthesize(request_body)
        return result
    except ValueError as e:
        logger.error(f"Synthesis validation error: {e}")
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.exception(f"Synthesis failed: {e}")
        raise HTTPException(status_code=500, detail=f"Synthesis failed: {str(e)}")


@router.post("/stream")
async def stream_speech(
    request: SynthesisRequest,
    tts_service: TTSService = Depends(get_tts_service),
):
    """
    Stream text-to-speech audio
    
    Returns a chunked audio stream (audio/mpeg) for immediate playback.
    Best for long text to reduce latency (TTFB).
    """
    try:
        return StreamingResponse(
            tts_service.synthesize_stream(request),
            media_type="audio/mpeg"
        )
    except Exception as e:
        logger.exception(f"Streaming synthesis failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/ssml")
async def synthesize_ssml(
    text: str,
    voice: str = "en-US-AriaNeural",
    rate: str = "medium",
    pitch: str = "medium",
    emphasis: Optional[str] = None,
    auto_breaks: bool = True,
    tts_service: TTSService = Depends(get_tts_service),
):
    """
    Synthesize speech with SSML prosody control
    
    Supports advanced speech customization:
    - rate: 'x-slow', 'slow', 'medium', 'fast', 'x-fast'
    - pitch: 'x-low', 'low', 'medium', 'high', 'x-high'
    - emphasis: 'reduced', 'moderate', 'strong'
    - auto_breaks: Add natural pauses at punctuation
    
    Returns audio/mpeg stream.
    """
    try:
        from ...services.edge_tts_service import get_edge_tts_service
        edge_service = get_edge_tts_service()
        
        # Build SSML
        ssml = edge_service.build_ssml(
            text=text,
            voice=voice,
            rate=rate,
            pitch=pitch,
            emphasis=emphasis,
            breaks=auto_breaks
        )
        
        # Synthesize
        audio_bytes = await edge_service.synthesize_ssml(ssml, voice)
        
        return Response(
            content=audio_bytes,
            media_type="audio/mpeg",
            headers={"Content-Disposition": "inline; filename=speech.mp3"}
        )
    except Exception as e:
        logger.exception(f"SSML synthesis failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/synthesize/audio")
async def synthesize_audio_file(
    request: SynthesisRequest,
    tts_service: TTSService = Depends(get_tts_service),
):
    """
    Synthesize text and return audio file directly
    
    Returns the audio file as a downloadable stream.
    """
    try:
        result = await tts_service.synthesize(request)
        
        # Decode base64 audio
        audio_bytes = base64.b64decode(result.audio_content)
        
        # Determine content type
        content_types = {
            "MP3": "audio/mpeg",
            "LINEAR16": "audio/wav",
            "OGG_OPUS": "audio/ogg",
        }
        content_type = content_types.get(result.encoding, "audio/mpeg")
        
        # Return as streaming response
        return StreamingResponse(
            BytesIO(audio_bytes),
            media_type=content_type,
            headers={
                "Content-Disposition": f'attachment; filename="speech.{result.encoding.lower()}"',
                "Content-Length": str(result.audio_size),
            }
        )
    except Exception as e:
        logger.exception(f"Audio synthesis failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/preview")
async def preview_voice(
    request: VoicePreviewRequest,
    tts_service: TTSService = Depends(get_tts_service),
):
    """
    Generate a short preview of a voice
    
    Returns a small audio sample for voice selection UI.
    """
    # Find the voice to get its language
    voices = tts_service.get_voices().voices
    voice_info = next((v for v in voices if v.name == request.voice), None)
    
    if not voice_info:
        raise HTTPException(status_code=404, detail=f"Voice not found: {request.voice}")
    
    # Create synthesis request with preview text
    synth_request = SynthesisRequest(
        text=request.text or "Hello! This is a preview of my voice.",
        language=voice_info.language_code,
        voice=request.voice,
        audio_encoding="MP3",
    )
    
    try:
        result = tts_service.synthesize(synth_request)
        
        # Return audio directly
        audio_bytes = base64.b64decode(result.audio_content)
        return StreamingResponse(
            BytesIO(audio_bytes),
            media_type="audio/mpeg",
        )
    except Exception as e:
        logger.exception(f"Preview failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))
