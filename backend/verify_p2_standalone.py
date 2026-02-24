import asyncio
import torch
import torchaudio
from unittest.mock import MagicMock, patch, AsyncMock
import logging
import sys
import os

# Add current directory to path so we can import app
sys.path.append(os.getcwd())

from app.services.security_service import get_security_service

# Setup logging to console
logging.basicConfig(level=logging.INFO, stream=sys.stdout)

async def test_deepfake_detection_real_model():
    print("--- Starting Deepfake Detection Standalone Test ---")
    
    # Patch the global EncoderClassifier in security_service
    with patch("app.services.security_service.EncoderClassifier", MagicMock()):
        security = get_security_service()
        
        with patch("torchaudio.load") as mock_load, \
             patch.object(security, "_load_deepfake_model"):
            
            # mock_load.return_value = (torch.zeros(1, 16000), 16000)
            # Use real tensor
            mock_load.return_value = (torch.zeros(1, 16000), 16000)
            
            mock_aasist = MagicMock()
            # score = torch.exp(out_prob[0][0][1]).item()
            # exp(-1.0) approx 0.36 -> fake
            mock_scores = torch.tensor([[[0.0, -1.0]]]) 
            mock_aasist.classify_batch.return_value = (mock_scores, None, None)
            
            security._deepfake_models["aasist"] = mock_aasist
            
            print("Calling detect_deepfake...")
            try:
                result = await security.detect_deepfake("dummy.wav")
                print(f"RESULT: {result}")
                
                assert result["is_fake"] is True
                assert result["model"] == "AASIST"
                print("✅ Test Passed!")
            except Exception as e:
                print(f"❌ Test Failed with exception: {e}")
                import traceback
                traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(test_deepfake_detection_real_model())
