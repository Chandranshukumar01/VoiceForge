import pytest
import asyncio
from unittest.mock import MagicMock, patch, AsyncMock
from app.services.batch_service import get_batch_service
from app.services.security_service import get_security_service
from app.services.clone_service import get_clone_service

import sys
sys.modules['soundfile'] = MagicMock(__spec__=MagicMock())

@pytest.mark.asyncio
async def test_batch_parallelism():
    batch_service = get_batch_service()
    job = batch_service.create_job(filenames=["file1.wav", "file2.wav", "file3.wav"])
    job_id = job.job_id
    
    file_paths = {
        "file1.wav": "path1",
        "file2.wav": "path2",
        "file3.wav": "path3"
    }
    
    active_tasks = 0
    max_concurrency = 0
    
    async def mock_transcribe(*args, **kwargs):
        nonlocal active_tasks, max_concurrency
        active_tasks += 1
        max_concurrency = max(max_concurrency, active_tasks)
        await asyncio.sleep(0.1)
        active_tasks -= 1
        return {"text": "Transcribed text", "segments": []}

    with patch("app.workers.huey_tasks.transcribe_file_path") as mock_huey, \
         patch("asyncio.to_thread") as mock_thread:
        
        mock_handle = MagicMock()
        mock_huey.return_value = mock_handle
        mock_thread.side_effect = mock_transcribe
        
        await batch_service.process_job(job_id, file_paths)
        
        assert max_concurrency > 1
        assert batch_service.get_job(job_id).completed_files == 3

@pytest.mark.asyncio
async def test_deepfake_detection_real_model():
    with patch("app.services.security_service.EncoderClassifier", MagicMock()):
        security = get_security_service()
        
        with patch("torchaudio.load") as mock_load, \
             patch.object(security, "_load_deepfake_model"), \
             patch.object(security, "device", "cpu"):
            
            import torch
            mock_load.return_value = (torch.zeros(1, 16000), 16000)
            
            mock_aasist = MagicMock()
            # SpeechBrain AASIST: index 0 is bonafide, index 1 is spoof
            # Logic: is_fake = real_prob < 0.5
            # log(0.2) = -1.6, log(0.8) = -0.22
            mock_out_prob = torch.tensor([[-2.0, 0.0]]) # real_prob = exp(-2) ~ 0.135
            mock_aasist.classify_batch.return_value = (mock_out_prob, None, None, None)
            
            security._deepfake_models["aasist"] = mock_aasist
            
            result = await security.detect_deepfake("dummy.wav")
            
            assert "is_fake" in result
            assert result["is_fake"] is True
            assert result["model"] == "AASIST"

@pytest.mark.asyncio
async def test_clone_voice_quality_check():
    with patch("app.services.security_service.EncoderClassifier", MagicMock()):
        clone_service = get_clone_service()
        
        with patch("torchaudio.load") as mock_load, \
             patch("app.services.security_service.get_security_service") as mock_get_sec, \
             patch.object(clone_service, "settings", MagicMock()):
            
            clone_service.settings.DEVICE = "cpu"
            
            import torch
            mock_load.return_value = (torch.zeros(1, 16000), 16000)
            
            mock_sec = MagicMock()
            mock_sec.verify_speaker = AsyncMock(return_value={"verified": True, "confidence": 0.85, "threshold": 0.25})
            mock_get_sec.return_value = mock_sec
            
            mock_biometric = MagicMock()
            mock_biometric.encode_batch.return_value = torch.ones(1, 1, 192)
            mock_sec._biometric_model = mock_biometric
            
            result = await clone_service.quality_check("cloned.wav", "ref.wav")
            
            assert result["is_high_quality"] is True
            assert result["similarity_score"] == 0.85
            assert result["verdict"] == "High fidelity"
