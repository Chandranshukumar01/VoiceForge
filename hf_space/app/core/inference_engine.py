"""
vLLM-style Continuous Batching Inference Engine
Optimizes throughput by merging in-flight requests
"""

import asyncio
import time
import logging
from typing import List, Dict, Any, Tuple
from app.core.config import get_settings

logger = logging.getLogger(__name__)

class InferenceRequest:
    def __init__(self, data: Any, deadline: float):
        self.data = data
        self.deadline = deadline
        self.future = asyncio.Future()

class ContinuousBatchingEngine:
    def __init__(self, model_name: str, max_batch_size: int = 16):
        self.model_name = model_name
        self.max_batch_size = max_batch_size
        self.request_queue = asyncio.Queue()
        self._is_running = False
        logger.info(f"⚡ Continuous Batching Engine initialized for {model_name}")

    async def start(self):
        if not self._is_running:
            self._is_running = True
            asyncio.create_task(self._processor_loop())

    async def submit(self, data: Any, max_latency_ms: int = 500) -> Any:
        deadline = time.time() + (max_latency_ms / 1000)
        request = InferenceRequest(data, deadline)
        await self.request_queue.put(request)
        return await request.future

    async def _processor_loop(self):
        while self._is_running:
            batch = []
            # Collect first request
            request = await self.request_queue.get()
            batch.append(request)

            # Opportunistically collect more for continuous batching
            while len(batch) < self.max_batch_size and not self.request_queue.empty():
                try:
                    next_req = self.request_queue.get_nowait()
                    batch.append(next_req)
                except asyncio.QueueEmpty:
                    break

            # Simulate batch processing
            logger.info(f"💎 Processing continuous batch of size {len(batch)} for {self.model_name}")
            start_time = time.perf_counter()

            # (In reality, we would call the model here)
            await asyncio.sleep(0.05)

            latency = (time.perf_counter() - start_time) * 1000
            for req in batch:
                if not req.future.done():
                    req.future.set_result({"status": "success", "latency_ms": latency})

    def stop(self):
        self._is_running = False
