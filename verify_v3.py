import sys
import os
import asyncio
import logging

# Add backend to path
sys.path.append(os.path.join(os.getcwd(), 'backend'))

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("VERIFY_V3")

# Mock Missing Google Cloud Dependencies (Not needed for this verification)
from unittest.mock import MagicMock
sys.modules["google"] = MagicMock()
sys.modules["google.cloud"] = MagicMock()
sys.modules["google.cloud.speech"] = MagicMock()
sys.modules["google.cloud.texttospeech"] = MagicMock()
sys.modules["google.cloud.language"] = MagicMock()

async def verify_services():
    print("🚀 Starting V3.0 Integration Verification")
    
    # 1. Verify TTSService Fallback
    print("\n[1/3] Testing TTSService Fallback...")
    try:
        from app.services.tts_service import get_tts_service, TTSService
        tts = get_tts_service()
        
        # Check if Melo is detected (likely False locally)
        from app.services.tts_service import MELO_AVAILABLE
        print(f"   MeloTTS Available: {MELO_AVAILABLE}")
        
        # Mock get_voices call
        voices = await tts.get_voices()
        print(f"   Voices found: {len(voices.voices)}")
        if len(voices.voices) > 0:
            print("   ✅ TTSService initialized and listing voices")
        else:
            print("   ❌ TTSService failed to list voices")
            
    except ImportError as e:
        print(f"   ❌ Import Failed: {e}")
    except Exception as e:
        print(f"   ❌ Execution Failed: {e}")

    # 2. Verify WhisperSTTService Instantiation
    print("\n[2/3] Testing WhisperSTTService Structure...")
    try:
        from app.services.whisper_stt_service import get_whisper_stt_service
        # Don't instantiate fully as it loads models (heavy), just check class existence
        # and methods
        import app.services.whisper_stt_service as whisper_module
        
        if hasattr(whisper_module.WhisperSTTService, 'transcribe_file'):
            print("   ✅ WhisperSTTService has 'transcribe_file'")
            
        # Check logic for model selection without loading
        stt = whisper_module.WhisperSTTService()
        print("   ✅ WhisperSTTService instantiated (Lazy Loading)")
        
        # Verify routing logic (mocking model loading)
        whisper_module.get_whisper_model = lambda name: f"MockModel({name})"
        
        model, name = stt._select_model("en", quality_mode=False)
        print(f"   Routing 'en' (Fast): {name}")
        if name == "distil-large-v3":
            print("   ✅ English/Fast routed to Distil")
        else:
            print(f"   ❌ Routing Error: {name}")
            
        model, name = stt._select_model("fr", quality_mode=False)
        print(f"   Routing 'fr': {name}")
        if name == "large-v3-turbo":
            print("   ✅ Non-English routed to Turbo")
        else:
            print(f"   ❌ Routing Error: {name}")
            
    except Exception as e:
        print(f"   ❌ Whisper Verification Failed: {e}")

    # 3. Verify Dependencies
    print("\n[3/3] Checking Dependencies...")
    try:
        import numpy
        import torch
        print(f"   Numpy Version: {numpy.__version__}")
        print(f"   Torch Version: {torch.__version__}")
        
        if numpy.__version__ == "1.26.4":
             print("   ✅ Numpy version correct")
        else:
             print("   ⚠️ Numpy version mismatch (Expected 1.26.4)")
             
        if torch.__version__ == "2.3.1": # or compatible
             print("   ✅ Torch version correct")
        else:
             print("   ⚠️ Torch version mismatch (Expected 2.3.1)")
             
    except ImportError as e:
        print(f"   ❌ Dependency check failed: {e}")

if __name__ == "__main__":
    asyncio.run(verify_services())
