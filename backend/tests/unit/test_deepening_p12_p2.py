import pytest
import asyncio
import time
from unittest.mock import MagicMock, patch, AsyncMock
from app.core.observability import get_observability, INFERENCE_LATENCY, SECURITY_EVENTS
from app.services.legal_service import get_legal_service
from app.services.ws_stt_service import StreamManager
from app.services.stt_service import get_stt_service
from app.services.batching.processor import BatchProcessor

@pytest.mark.asyncio
async def test_prometheus_metrics():
    obs = get_observability()
    
    with patch.object(INFERENCE_LATENCY, "labels") as mock_inf_labels, \
         patch.object(SECURITY_EVENTS, "labels") as mock_sec_labels:
        
        mock_inf_metric = MagicMock()
        mock_inf_labels.return_value = mock_inf_metric
        
        mock_sec_metric = MagicMock()
        mock_sec_labels.return_value = mock_sec_metric
        
        obs.log_inference("test-model", 150.0)
        mock_inf_labels.assert_called_with(model="test-model")
        assert mock_inf_metric.observe.called
        
        obs.log_security_event("test-event", "WARNING", {})
        mock_sec_labels.assert_called_with(type="test-event", severity="WARNING")
        assert mock_sec_metric.inc.called

@pytest.mark.asyncio
async def test_legal_risk_granular():
    service = get_legal_service()
    
    # Test high risk (2 PII + 1 obligation)
    # email: test@example.com, phone: 555-123-4567, obligation: shall
    text = "My email is test@example.com and phone is 555-123-4567. You shall pay."
    report = service.check_compliance(text)
    # 0.05 (base) + (2 * 0.3) + (1 * 0.05) = 0.70
    assert report["risk_score"] == 0.7
    assert report["risk_level"] == "High"
    
    # Test low risk (One obligation)
    text = "We shall meet tomorrow."
    report = service.check_compliance(text)
    # 0.05 + 0.05 = 0.1
    assert report["risk_score"] == 0.1
    assert report["compliant"] is True

@pytest.mark.asyncio
async def test_ws_heartbeat_timeout():
    mock_ws = AsyncMock()
    # Speed up timeout for test
    with patch("asyncio.get_event_loop") as mock_loop:
        mock_loop().time.return_value = 1000.0
        
        sm = StreamManager(mock_ws)
        sm.timeout_seconds = 0.1 # Very short for test
        sm.last_activity = 1000.0
        
        # Advance time to trigger timeout
        mock_loop().time.return_value = 1001.0
        
        # We need to wait for the heartbeat task to run
        # Since it sleep(10), we'll manually call the check logic or mock sleep
        with patch("asyncio.sleep", return_value=None):
            # Run one iteration of _check_timeout
            # We'll just call it and expect it to close WS
            await asyncio.wait_for(sm._check_timeout(), timeout=1.0)
            
        assert mock_ws.close.called

@pytest.mark.asyncio
async def test_stt_language_confidence():
    service = get_stt_service()
    with patch.object(service, "_load_model"), \
         patch.object(service, "_model") as mock_whisper:
        
        mock_info = MagicMock()
        mock_info.duration = 1.0
        mock_info.language = "en"
        mock_info.language_probability = 0.987
        mock_whisper.transcribe.return_value = ([], mock_info)
        
        result = await service.transcribe("dummy.wav")
        assert result["language"] == "en"
        assert result["language_confidence"] == 0.987

@pytest.mark.asyncio
async def test_batch_webhook_fire():
    async def mock_process(items):
        return [i * 2 for i in items]
        
    processor = BatchProcessor(mock_process)
    
    with patch("httpx.AsyncClient.post", new_callable=AsyncMock) as mock_post:
        mock_post.return_value = MagicMock(status_code=200)
        
        await processor.process([1, 2, 3], webhook_url="http://example.com/hook", job_id="job123")
        
        # Give async task time to fire
        await asyncio.sleep(0.1)
        
        assert mock_post.called
        args, kwargs = mock_post.call_args
        assert kwargs["json"]["job_id"] == "job123"
        assert kwargs["json"]["status"] == "completed"
