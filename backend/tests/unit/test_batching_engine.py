import pytest
import asyncio
import time
import torch
from unittest.mock import MagicMock, patch

from app.core.batching_engine import (
    InferenceRequest,
    ContinuousBatchingEngine,
    KVCacheManager,
    AdaptiveBatcher,
    BatchingEngineFactory,
    get_batcher_factory,
)

@pytest.fixture
def mock_model():
    model = MagicMock(spec=torch.nn.Module)
    # Return dummy output that can be indexed
    model.return_value = torch.ones(10, 5) 
    return model

def test_inference_request_defaults():
    req = InferenceRequest(request_id="1", data=[1, 2, 3])
    assert req.priority == 0
    assert req.max_latency_ms == 100.0
    # deadline should be properly defaulted
    assert req.deadline > time.time()

def test_kv_cache_manager():
    kv = KVCacheManager(page_size=10)
    pages = kv.allocate_pages("req1", 25)
    assert len(pages) == 3 # 25 / 10 = 2.5 -> 3 pages
    assert "req1" in kv.page_table
    assert len(kv.free_pages) == 997

@pytest.mark.asyncio
async def test_continuous_batching_engine_submit(mock_model):
    engine = ContinuousBatchingEngine(mock_model, max_batch_size=4)
    req = InferenceRequest(request_id="1", data=[1, 2])
    future = await engine.submit(req)
    assert future in engine.pending_futures.values()
    assert engine.request_queue.qsize() == 1

@pytest.mark.asyncio
async def test_continuous_batching_engine_loop(mock_model):
    engine = ContinuousBatchingEngine(mock_model, max_batch_size=2)
    # mock _process_batch so we don't actually run tensor operations that might fail
    with patch.object(engine, '_process_batch') as mock_process:
        await engine.start()
        
        req1 = InferenceRequest(request_id="1", data=[1])
        req2 = InferenceRequest(request_id="2", data=[1, 2])
        
        await engine.submit(req1)
        await engine.submit(req2)
        
        # let event loop process
        await asyncio.sleep(0.1)
        
        assert mock_process.called
        await engine.stop()

def test_adaptive_batcher():
    batcher = AdaptiveBatcher(min_batch_size=2, max_batch_size=16)
    
    # Target is 100ms. Measured is 50ms. Ratio = 0.5 < 0.8 (increase threshold). Result should increase.
    new_size = batcher.adjust_batch_size(50.0)
    assert new_size > 8 # Default start is 8
    
    # Measured is 150ms. Ratio = 1.5 > 1.2. Result should decrease.
    new_size2 = batcher.adjust_batch_size(150.0)
    assert new_size2 < new_size

def test_adaptive_batcher_queue_depth():
    batcher = AdaptiveBatcher()
    batcher.current_batch_size = 8
    assert batcher.get_optimal_batch_size(25) > 8 # deeper queue = larger batch
    
    batcher.current_batch_size = 8
    assert batcher.get_optimal_batch_size(2) < 8 # shallow queue = smaller batch

def test_batcher_factory():
    factory = get_batcher_factory()
    model = MagicMock()
    engine = factory.create_engine(model, "whisper")
    assert engine.max_batch_size == 8
    assert engine.max_wait_ms == 15.0
