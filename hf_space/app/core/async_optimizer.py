import asyncio
from typing import AsyncIterator, List, Callable, Any, Dict
import aiohttp
import logging

logger = logging.getLogger(__name__)

class AsyncPerformanceOptimizer:
    """
    High-performance async patterns for VoiceForge
    - Controlled concurrency
    - Streaming pipelines with backpressure
    - Connection pooling
    """

    def __init__(self):
        self.session_pool: Dict[str, aiohttp.ClientSession] = {}

    async def parallel_process(
        self,
        items: List[Any],
        process_fn: Callable[[Any], Any],
        max_concurrent: int = 5
    ) -> List[Any]:
        """Process multiple items with controlled concurrency using a semaphore"""
        semaphore = asyncio.Semaphore(max_concurrent)

        async def process_with_limit(item):
            async with semaphore:
                return await process_fn(item)

        tasks = [process_with_limit(item) for item in items]
        return await asyncio.gather(*tasks)

    async def streaming_pipeline(
        self,
        data_iterator: AsyncIterator[Any],
        stages: List[Callable[[Any], Any]]
    ) -> AsyncIterator[Any]:
        """
        Streaming pipeline with backpressure using a queue
        """
        queue = asyncio.Queue(maxsize=5)

        async def producer():
            async for item in data_iterator:
                await queue.put(item)
            await queue.put(None)  # Sentinel for end of stream

        async def consumer_stream():
            while True:
                item = await queue.get()
                if item is None:
                    break

                # Run through pipeline stages
                current = item
                for stage in stages:
                    current = await stage(current)

                yield current

        # Start producer task
        producer_task = asyncio.create_task(producer())

        async for result in consumer_stream():
            yield result

        await producer_task

    async def get_session(self, service_name: str) -> aiohttp.ClientSession:
        """Get or create a connection-pooled aiohttp session"""
        if service_name not in self.session_pool or self.session_pool[service_name].closed:
            connector = aiohttp.TCPConnector(
                limit=100,
                limit_per_host=20,
                enable_cleanup_closed=True
            )
            self.session_pool[service_name] = aiohttp.ClientSession(
                connector=connector,
                timeout=aiohttp.ClientTimeout(total=60)
            )
        return self.session_pool[service_name]

    async def close(self):
        """Close all pooled sessions"""
        for session in self.session_pool.values():
            if not session.closed:
                await session.close()
        self.session_pool.clear()

# Singleton
_async_optimizer = None

def get_async_optimizer() -> AsyncPerformanceOptimizer:
    global _async_optimizer
    if _async_optimizer is None:
        _async_optimizer = AsyncPerformanceOptimizer()
    return _async_optimizer
