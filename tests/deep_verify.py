import sys
import os
import asyncio
from unittest.mock import MagicMock, patch, AsyncMock

# Add backend to path
sys.path.append(os.path.join(os.getcwd(), 'backend'))

# Mocking heavy libraries before import
sys.modules['faster_whisper'] = MagicMock()
sys.modules['kokoro'] = MagicMock()
sys.modules['edge_tts'] = MagicMock()
sys.modules['whisperx'] = MagicMock()
sys.modules['demucs'] = MagicMock()
sys.modules['demucs.api'] = MagicMock()
sys.modules['ollama'] = MagicMock()
sys.modules['tenseal'] = MagicMock()
sys.modules['cv2'] = MagicMock()
sys.modules['mediapipe'] = MagicMock()
sys.modules['sentence_transformers'] = MagicMock()

async def verify_stt_flow():
    print("Verifying STT Flow...")
    from app.services.stt_service import get_stt_service
    service = get_stt_service()

    # Mocking transcribe result
    mock_segments = [MagicMock(text=" Hello world", start=0.0, end=1.0, words=[], avg_logprob=-0.1)]
    mock_info = MagicMock(language="en", duration=1.0, language_probability=0.99)
    service._load_model = MagicMock()
    service._model = MagicMock()
    service._model.transcribe.return_value = (mock_segments, mock_info)

    result = service.transcribe("dummy.wav")
    assert result["text"] == "Hello world"
    assert result["language"] == "en"
    print("✅ STT Flow Verified")

async def verify_tts_flow():
    print("Verifying TTS Flow...")
    from app.services.tts_service import get_tts_service
    service = get_tts_service()

    # Mocking Kokoro result
    import numpy as np
    mock_audio = np.zeros(1000)
    service._load_kokoro = MagicMock()
    service._pipeline = MagicMock(return_value=[(None, None, mock_audio)])

    result = await service.synthesize("Hello")
    assert "audio_content" in result
    assert result["voice_used"] == "af_bella"
    print("✅ TTS Flow Verified")

async def verify_nlp_flow():
    print("Verifying NLP Flow...")
    from app.services.nlp_service import get_nlp_service
    service = get_nlp_service()

    text = "I will finish this task by tomorrow. We need to buy more servers."
    result = service.analyze_transcript(text)

    assert "sentiment" in result
    assert "summary" in result
    assert len(result["action_items"]) >= 1
    print("✅ NLP Flow Verified")

async def verify_s2s_flow():
    print("Verifying S2S Flow...")
    from app.services.speech_bridge_service import get_bridge_service
    service = get_bridge_service()

    # Mock components
    service.stt_service.transcribe = MagicMock(return_value={"text": "Hello"})
    service.translation_service.translate_with_pivot = MagicMock(return_value={"translated_text": "Hola"})
    service.tts_service.synthesize = AsyncMock(return_value={"audio_content": "mock_b64", "voice_used": "af_bella"})

    result = await service.process_speech_to_speech(b"dummy_audio", "en", "es")
    assert result["source_text"] == "Hello"
    assert result["translated_text"] == "Hola"
    print("✅ S2S Flow Verified")

async def main():
    try:
        await verify_stt_flow()
        await verify_tts_flow()
        await verify_nlp_flow()
        await verify_s2s_flow()
        print("\n🚀 ALL CORE FLOWS VERIFIED SUCCESSFULLY")
    except Exception as e:
        print(f"\n❌ VERIFICATION FAILED: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    asyncio.run(main())
