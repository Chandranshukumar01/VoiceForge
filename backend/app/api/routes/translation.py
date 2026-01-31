"""
Translation API Routes
Endpoints for text and audio translation services
"""

from fastapi import APIRouter, HTTPException, UploadFile, File, Form
from pydantic import BaseModel, Field
from typing import Optional, List
import logging

from app.services.translation_service import get_translation_service

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/translation", tags=["translation"])


# Request/Response Models
class TranslateTextRequest(BaseModel):
    """Request model for text translation."""
    text: str = Field(..., min_length=1, max_length=5000, description="Text to translate")
    source_lang: str = Field(..., description="Source language code (e.g., 'hi', 'en-US')")
    target_lang: str = Field(..., description="Target language code (e.g., 'en', 'es')")
    use_pivot: bool = Field(default=True, description="Use English as pivot for unsupported pairs")


class TranslateTextResponse(BaseModel):
    """Response model for text translation."""
    translated_text: str
    source_lang: str
    target_lang: str
    source_text: str
    processing_time: float
    word_count: int
    pivot_used: Optional[bool] = False
    intermediate_text: Optional[str] = None
    model_used: Optional[str] = None


class LanguageInfo(BaseModel):
    """Language information model."""
    code: str
    name: str
    flag: str
    native: str


class TranslationPair(BaseModel):
    """Translation pair model."""
    code: str
    source: LanguageInfo
    target: LanguageInfo


class DetectLanguageResponse(BaseModel):
    """Response model for language detection."""
    detected_language: str
    confidence: float
    language_info: Optional[dict] = None
    all_probabilities: Optional[List[dict]] = None


# Endpoints
@router.get("/languages", response_model=List[LanguageInfo])
async def get_supported_languages():
    """
    Get list of all supported languages.
    
    Returns:
        List of supported languages with metadata
    """
    service = get_translation_service()
    return service.get_supported_languages()


@router.get("/pairs")
async def get_supported_pairs():
    """
    Get list of all supported translation pairs.
    
    Returns:
        List of supported source->target language pairs
    """
    service = get_translation_service()
    return {
        "pairs": service.get_supported_pairs(),
        "total": len(service.get_supported_pairs()),
    }


@router.post("/text", response_model=TranslateTextResponse)
async def translate_text(request: TranslateTextRequest):
    """
    Translate text from source to target language.
    
    - Uses Helsinki-NLP MarianMT models (~300MB per language pair)
    - Supports pivot translation through English for unsupported pairs
    - First request for a language pair may take longer (model loading)
    
    Args:
        request: Translation request with text and language codes
    
    Returns:
        Translated text with metadata
    """
    service = get_translation_service()
    
    try:
        if request.use_pivot:
            result = service.translate_with_pivot(
                text=request.text,
                source_lang=request.source_lang,
                target_lang=request.target_lang,
            )
        else:
            result = service.translate_text(
                text=request.text,
                source_lang=request.source_lang,
                target_lang=request.target_lang,
            )
        
        return TranslateTextResponse(**result)
        
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Translation error: {e}")
        raise HTTPException(status_code=500, detail=f"Translation failed: {str(e)}")


@router.post("/detect", response_model=DetectLanguageResponse)
async def detect_language(text: str = Form(..., min_length=10, description="Text to analyze")):
    """
    Detect the language of input text.
    
    Args:
        text: Text to analyze (minimum 10 characters for accuracy)
    
    Returns:
        Detected language with confidence score
    """
    service = get_translation_service()
    result = service.detect_language(text)
    
    if result.get("error"):
        raise HTTPException(status_code=400, detail=result["error"])
    
    return DetectLanguageResponse(**result)


@router.get("/model-info")
async def get_model_info():
    """
    Get information about loaded translation models.
    
    Returns:
        Model loading status and supported pairs
    """
    service = get_translation_service()
    return service.get_model_info()


@router.post("/audio")
async def translate_audio(
    file: UploadFile = File(..., description="Audio file to translate"),
    source_lang: str = Form(..., description="Source language code"),
    target_lang: str = Form(..., description="Target language code"),
    generate_audio: bool = Form(default=True, description="Generate TTS output"),
):
    """
    Full audio translation pipeline: STT → Translate → TTS
    
    1. Transcribe audio using Whisper
    2. Translate text using MarianMT
    3. Optionally generate speech in target language
    
    Args:
        file: Audio file (WAV, MP3, etc.)
        source_lang: Source language code
        target_lang: Target language code
        generate_audio: Whether to generate TTS output
    
    Returns:
        Transcription, translation, and optional audio response
    """
    import tempfile
    import os
    from app.services.whisper_stt_service import get_whisper_stt_service
    from app.services.edge_tts_service import get_edge_tts_service
    
    translation_service = get_translation_service()
    stt_service = get_whisper_stt_service()
    tts_service = get_edge_tts_service()
    
    # Save uploaded file
    suffix = os.path.splitext(file.filename)[1] or ".wav"
    with tempfile.NamedTemporaryFile(suffix=suffix, delete=False) as tmp:
        content = await file.read()
        tmp.write(content)
        tmp_path = tmp.name
    
    try:
        # Step 1: Transcribe
        transcription = stt_service.transcribe_file(tmp_path, language=source_lang)
        source_text = transcription["text"]
        
        if not source_text.strip():
            raise HTTPException(status_code=400, detail="No speech detected in audio")
        
        # Step 2: Translate
        translation = translation_service.translate_with_pivot(
            text=source_text,
            source_lang=source_lang,
            target_lang=target_lang,
        )
        translated_text = translation["translated_text"]
        
        # Step 3: Generate TTS (optional)
        audio_base64 = None
        if generate_audio:
            # Map language code to voice
            voice_map = {
                "en": "en-US-AriaNeural",
                "hi": "hi-IN-SwaraNeural",
                "es": "es-ES-ElviraNeural",
                "fr": "fr-FR-DeniseNeural",
                "de": "de-DE-KatjaNeural",
                "zh": "zh-CN-XiaoxiaoNeural",
                "ja": "ja-JP-NanamiNeural",
                "ko": "ko-KR-SunHiNeural",
                "ar": "ar-SA-ZariyahNeural",
                "ru": "ru-RU-SvetlanaNeural",
            }
            target_code = target_lang.split("-")[0].lower()
            voice = voice_map.get(target_code, "en-US-AriaNeural")
            
            audio_bytes = tts_service.synthesize_sync(translated_text, voice=voice)
            
            import base64
            audio_base64 = base64.b64encode(audio_bytes).decode("utf-8")
        
        return {
            "source_text": source_text,
            "translated_text": translated_text,
            "source_lang": source_lang,
            "target_lang": target_lang,
            "transcription_time": transcription["processing_time"],
            "translation_time": translation["processing_time"],
            "audio_base64": audio_base64,
            "audio_format": "mp3" if audio_base64 else None,
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Audio translation failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        try:
            os.unlink(tmp_path)
        except:
            pass
