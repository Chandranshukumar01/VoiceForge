import pytest
import asyncio
from unittest.mock import MagicMock, patch
from datetime import datetime, timedelta
import time
from app.core.auto_scaler import (
    ScalingStrategy,
    ScalingPolicy,
    WorkerPoolMetrics,
    WorkerPoolController,
    AutoScalerManager,
    get_auto_scaler,
)

@pytest.fixture
def mock_worker_factory():
    def factory():
        return MagicMock()
    return factory

@pytest.mark.asyncio
async def test_worker_pool_controller_start(mock_worker_factory):
    policy = ScalingPolicy(min_workers=2, max_workers=4)
    controller = WorkerPoolController("test_pool", policy, worker_factory=mock_worker_factory)
    
    await controller.start()
    assert len(controller._workers) == 2
    assert controller.metrics.current_workers == 2
    
    await controller.stop()
    assert len(controller._workers) == 0

@pytest.mark.asyncio
async def test_scaling_score_calculation(mock_worker_factory):
    policy = ScalingPolicy(strategy=ScalingStrategy.HYBRID)
    controller = WorkerPoolController("test", policy, worker_factory=mock_worker_factory)
    
    # 50% queue depth, 50% cpu, 50% memory
    controller.metrics.queue_depth = 50
    controller.metrics.cpu_percent = 40.0
    controller.metrics.memory_percent = 42.5
    
    # Score = queue_score * 0.5 + cpu_score * 0.3 + memory_score * 0.2
    # queue: 50 / 100 = 0.5 * 0.5 = 0.25
    # cpu: 40 / 80 = 0.5 * 0.3 = 0.15
    # memory: 42.5 / 85 = 0.5 * 0.2 = 0.1
    # total: 0.5
    assert controller._calculate_scaling_score() == 0.5

@pytest.mark.asyncio
async def test_scale_up_down(mock_worker_factory):
    # Cooldown 0 for testing
    policy = ScalingPolicy(min_workers=1, max_workers=4, scale_up_cooldown=0, scale_down_cooldown=0)
    controller = WorkerPoolController("test", policy, worker_factory=mock_worker_factory)
    
    # start scales to 1
    await controller._scale_to(1)
    
    # fake last scale time to bypass cooldowns
    controller._last_scale_up = datetime.now() - timedelta(seconds=1)
    controller._last_scale_down = datetime.now() - timedelta(seconds=1)
    
    # force a scale UP (score > 0.75)
    with patch.object(controller, '_calculate_scaling_score', return_value=0.9):
        await controller._evaluate_scaling()
        # Should scale up from 1 -> 3 because delta is 2 for workers < 4
        assert len(controller._workers) == 3
        assert controller.metrics.current_workers == 3
        
    controller._last_scale_down = datetime.now() - timedelta(seconds=1)
        
    # force a scale DOWN (score < 0.25)
    with patch.object(controller, '_calculate_scaling_score', return_value=0.1):
        await controller._evaluate_scaling()
        # Should scale down
        # from 3 workers < 8, delta is 1, so 3 -> 2
        assert len(controller._workers) == 2

@pytest.mark.asyncio
async def test_auto_scaler_manager_all(mock_worker_factory):
    manager = get_auto_scaler()
    pool1 = manager.create_pool("p1", worker_factory=mock_worker_factory)
    pool2 = manager.create_pool("p2", worker_factory=mock_worker_factory)
    
    await manager.start_all()
    assert len(pool1._workers) == 2
    assert len(pool2._workers) == 2
    
    metrics = manager.get_all_metrics()
    assert "p1" in metrics
    assert metrics["p1"]["current_workers"] == 2
    
    await manager.stop_all()
    assert len(pool1._workers) == 0
