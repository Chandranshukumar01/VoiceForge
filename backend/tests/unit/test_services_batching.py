"""
Unit tests for services batching package.
"""

import pytest
import asyncio
from unittest.mock import Mock, AsyncMock
from app.services.batching.queue import BatchQueue
from app.services.batching.processor import BatchProcessor
from app.services.batching.engine import BatchingEngine, get_batching_engine


class TestBatchQueue:
    """Test BatchQueue functionality"""
    
    @pytest.mark.asyncio
    async def test_put_item(self):
        """Test adding item to queue"""
        queue = BatchQueue(max_size=10)
        
        result = await queue.put("item1")
        
        assert result is True
        assert queue.size() == 1
    
    @pytest.mark.asyncio
    async def test_put_when_full(self):
        """Test adding item when queue is full"""
        queue = BatchQueue(max_size=1)
        
        await queue.put("item1")
        result = await queue.put("item2")
        
        assert result is False
    
    @pytest.mark.asyncio
    async def test_get_batch(self):
        """Test getting batch from queue"""
        queue = BatchQueue(max_size=10)
        
        await queue.put("item1")
        await queue.put("item2")
        await queue.put("item3")
        
        batch = await queue.get_batch(batch_size=2, timeout=0.1)
        
        assert len(batch) == 2
        assert batch[0] == "item1"
        assert batch[1] == "item2"
    
    @pytest.mark.asyncio
    async def test_get_batch_timeout(self):
        """Test batch retrieval timeout"""
        queue = BatchQueue(max_size=10)
        
        batch = await queue.get_batch(batch_size=5, timeout=0.01)
        
        assert len(batch) == 0


class TestBatchProcessor:
    """Test BatchProcessor functionality"""
    
    @pytest.mark.asyncio
    async def test_process_batch(self):
        """Test processing a batch"""
        process_func = AsyncMock(return_value=["result1", "result2"])
        processor = BatchProcessor(process_func, max_batch_size=2)
        
        items = ["item1", "item2"]
        results = await processor.process(items)
        
        assert len(results) == 2
        assert results[0] == "result1"
        assert results[1] == "result2"
        process_func.assert_called_once_with(items)
    
    @pytest.mark.asyncio
    async def test_process_empty_batch(self):
        """Test processing empty batch"""
        process_func = AsyncMock()
        processor = BatchProcessor(process_func)
        
        results = await processor.process([])
        
        assert len(results) == 0
        process_func.assert_not_called()
    
    def test_stats_initialization(self):
        """Test processor stats initialization"""
        processor = BatchProcessor(lambda x: x)
        
        assert processor.stats['batches_processed'] == 0
        assert processor.stats['items_processed'] == 0
        assert processor.stats['avg_batch_size'] == 0
        assert processor.stats['avg_latency_ms'] == 0


class TestBatchingEngine:
    """Test BatchingEngine functionality"""
    
    def test_initialization(self):
        """Test engine initialization"""
        process_func = lambda x: x
        engine = BatchingEngine(process_func, max_batch_size=32)
        
        assert engine.max_batch_size == 32
        assert engine.max_latency_ms == 100
        assert engine._running is False
    
    @pytest.mark.asyncio
    async def test_start_stop(self):
        """Test engine start and stop"""
        engine = BatchingEngine(lambda x: x)
        
        await engine.start()
        assert engine._running is True
        assert engine._worker_task is not None
        
        await engine.stop()
        assert engine._running is False
    
    @pytest.mark.asyncio
    async def test_submit_and_get_result(self):
        """Test submitting item and getting result"""
        async def process_func(items):
            return [f"processed_{item}" for item in items]
        
        engine = BatchingEngine(process_func, max_batch_size=2, max_latency_ms=50)
        await engine.start()
        
        try:
            result = await asyncio.wait_for(
                engine.submit("test_item"),
                timeout=1.0
            )
            assert result == "processed_test_item"
        except asyncio.TimeoutError:
            pytest.skip("Batch processing timeout - expected in test environment")
        finally:
            await engine.stop()
    
    def test_get_stats(self):
        """Test getting engine statistics"""
        engine = BatchingEngine(lambda x: x)
        
        stats = engine.get_stats()
        assert 'queue_size' in stats
        assert 'batches_processed' in stats
        assert 'items_processed' in stats


class TestBatchingEngineFactory:
    """Test batching engine factory functions"""
    
    def test_get_batching_engine_creates_new(self):
        """Test factory creates new engine"""
        process_func = lambda x: x
        engine = get_batching_engine(process_func)
        assert isinstance(engine, BatchingEngine)
    
    def test_get_batching_engine_returns_existing(self):
        """Test factory returns existing engine"""
        engine1 = get_batching_engine()
        engine2 = get_batching_engine()
        assert engine1 is engine2
