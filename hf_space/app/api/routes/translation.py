"""
Translation API Routes
"""

from fastapi import APIRouter, HTTPException, UploadFile, File, Form
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
import logging
import tempfile
import os

from app.services.translation_service import get_translation_service, LANGUAGE_INFO
from app.services.stt_service import get_stt_service
from app.services.tts_service import get_tts_service

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/translation", tags=["Translation"])

class TranslateTextRequest(BaseModel):
    text: str = Field(..., min_length=1, max_length=5000)
    source_lang: str
    target_lang: str
    use_pivot: bool = True

@router.get("/languages")
async def get_languages():
    return get_translation_service().get_supported_languages()

@router.post("/text")
async def translate_text(request: TranslateTextRequest):
    service = get_translation_service()
    try:
        if request.use_pivot:
            return service.translate_with_pivot(request.text, request.source_lang, request.target_lang)
        return service.translate_text(request.text, request.source_lang, request.target_lang)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/audio")
async def translate_audio(
    file: UploadFile = File(...),
    source_lang: str = Form(...),
    target_lang: str = Form(...),
    generate_audio: bool = Form(True),
):
    """Refactored SOTA Audio Translation Pipeline"""
    stt = get_stt_service()
    trans = get_translation_service()
    tts = get_tts_service()
    
    with tempfile.NamedTemporaryFile(suffix=os.path.splitext(file.filename)[1] or ".wav", delete=False) as tmp:
        tmp.write(await file.read())
        tmp_path = tmp.name
    
    try:
        # 1. STT
        stt_res = stt.transcribe(tmp_path, language=source_lang)
        source_text = stt_res["text"]
        
        # 2. Translation
        trans_res = trans.translate_with_pivot(source_text, source_lang, target_lang)
        translated_text = trans_res["translated_text"]
        
        # 3. TTS
        audio_b64 = None
        if generate_audio:
            target_code = target_lang.split("-")[0].lower()
            voice = LANGUAGE_INFO.get(target_code, {}).get("default_voice", "af_bella")
            tts_res = await tts.synthesize(translated_text, voice=voice)
            audio_b64 = tts_res["audio_content"]
            
        return {
            "source_text": source_text,
            "translated_text": translated_text,
            "audio_base64": audio_b64,
            "timings": {
                "stt": stt_res["processing_time"],
                "translation": trans_res["processing_time"]
            }
        }
    finally:
        if os.path.exists(tmp_path): os.unlink(tmp_path)
