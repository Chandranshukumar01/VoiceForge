import pytest
import asyncio
import time
import torch
from unittest.mock import MagicMock
from app.core.batching_engine import (
    InferenceRequest,
    ContinuousBatchingEngine,
    BatchResult,
)
from app.core.auto_scaler import (
    AutoScalerManager,
    ScalingPolicy,
    ScalingStrategy,
)

@pytest.fixture
def mock_slow_model():
    """A model that simulates heavy duty compute latency (e.g. 50ms per batch)"""
    class MockModel(torch.nn.Module):
        def forward(self, batch):
            time.sleep(0.05)
            # return mock tensor of shape (batch, 1)
            return torch.ones((len(batch), 1))
    
    return MockModel()

@pytest.mark.asyncio
async def test_heavy_duty_latency_batcher(mock_slow_model):
    """
    Simulate a heavy traffic spike with strict max_latency_ms requirements.
    This tests the continuous batching engine's ability to coalesce requests 
    and maintain throughput under load.
    """
    engine = ContinuousBatchingEngine(mock_slow_model, max_batch_size=32)
    # Start background processing loop
    await engine.start()
    
    start_time = time.time()
    num_requests = 100
    
    futures = []
    # Rapidly submit 100 requests (traffic spike)
    for i in range(num_requests):
        req = InferenceRequest(
            request_id=f"req_{i}",
            data=[1, 2, 3], # mock token stream
            max_latency_ms=200.0, # 200ms strict deadline
            priority=0
        )
        fut = await engine.submit(req)
        futures.append(fut)
        
    # Wait for all futures to resolve
    results = await asyncio.gather(*futures)
    
    total_time = time.time() - start_time
    
    await engine.stop()
    
    # Assertions
    assert len(results) == num_requests
    for r in results:
        # Pytorch tensor should be returned
        assert isinstance(r, torch.Tensor)
        
    # Stats assertion
    stats = engine.get_stats()
    assert stats['batches_processed'] > 0
    # Because 100 requests submitted instantly and max batch is 32,
    # it should process in approx 4 batches (100 // 32 + 1)
    assert stats['batches_processed'] <= 5
    
    # Ensure our throughput RPS is calculated and not 0
    assert stats['throughput_rps'] > 0

@pytest.mark.asyncio
async def test_autoscaler_duty_cycle():
    """
    Test that the auto scaler correctly scales up and respects maximum constraints
    when subjected to sustained heavy queue load.
    """
    scaler = AutoScalerManager()
    
    # 2 vCPU limit for free tier
    policy = ScalingPolicy(
        strategy=ScalingStrategy.QUEUE_DEPTH,
        min_workers=1,
        max_workers=2,
        queue_depth_high=10, 
        scale_up_cooldown=0,  # disable cooldown to speed up test
        scale_down_cooldown=0
    )
    
    def fake_worker_factory():
        return MagicMock()
        
    pool = scaler.create_pool("test_duty", policy, worker_factory=fake_worker_factory)
    
    await scaler.start_all()
    
    # Start with min workers
    metrics = pool.get_metrics()
    assert metrics['current_workers'] == 1
    
    # Simulate heavy sustained load
    pool.metrics.queue_depth = 50
    
    # Evaluate a few times
    for _ in range(3):
        await pool._evaluate_scaling()
        
    # Should cap at max_workers = 2
    metrics = pool.get_metrics()
    assert metrics['current_workers'] == 2
    
    # Scale back down
    pool.metrics.queue_depth = 0
    pool._last_scale_up = time.time() - 10  # bypass cooldown
    
    # Evaluate
    for _ in range(3):
        await pool._evaluate_scaling()
        
    metrics = pool.get_metrics()
    assert metrics['current_workers'] == 1
    
    await scaler.stop_all()
