"""
vLLM-style Continuous Batching Inference Engine
Optimizes throughput by merging in-flight requests
Functionalized for VoiceForge v4.1.0
"""

import asyncio
import time
import logging
from typing import List, Dict, Any, Tuple, Optional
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
        self._tts_service = None
        logger.info(f"⚡ Continuous Batching Engine initialized for {model_name}")

    async def start(self):
        if not self._is_running:
            from app.services.tts_service import get_tts_service
            self._tts_service = get_tts_service()
            self._is_running = True
            asyncio.create_task(self._processor_loop())
            logger.info(f"🚀 Continuous Batching Processor started for {self.model_name}")

    async def submit(self, data: Any, max_latency_ms: int = 500) -> Any:
        deadline = time.time() + (max_latency_ms / 1000)
        request = InferenceRequest(data, deadline)
        await self.request_queue.put(request)
        return await request.future

    async def _processor_loop(self):
        while self._is_running:
            try:
                batch = []
                # Collect first request with timeout to avoid busy wait if empty
                # but Queue.get() is already blocking
                request = await self.request_queue.get()
                batch.append(request)

                # Opportunistically collect more for continuous batching
                # Wait a very short time (5ms) to see if more arrive
                await asyncio.sleep(0.005) 
                
                while len(batch) < self.max_batch_size and not self.request_queue.empty():
                    try:
                        next_req = self.request_queue.get_nowait()
                        batch.append(next_req)
                    except asyncio.QueueEmpty:
                        break

                logger.info(f"💎 Processing real batch of size {len(batch)} for {self.model_name}")
                start_time = time.perf_counter()

                # Functional Reality: Process each request in the batch
                # In SOTA systems like vLLM, this is a single batched kernel call.
                # Here we bridge to the TTS service calls.
                for req in batch:
                    try:
                        # Extract text and voice from the data dict or string
                        data = req.data
                        text = data.get("text", "") if isinstance(data, dict) else str(data)
                        voice = data.get("voice", "af_bella") if isinstance(data, dict) else "af_bella"
                        
                        # Call real synthesis
                        result = await self._tts_service.synthesize(text, voice=voice)
                        
                        if not req.future.done():
                            req.future.set_result({
                                "status": "success", 
                                "data": result,
                                "batch_size": len(batch)
                            })
                    except Exception as e:
                        logger.error(f"❌ Batch item processing failed: {e}")
                        if not req.future.done():
                            req.future.set_exception(e)

                latency = (time.perf_counter() - start_time) * 1000
                logger.debug(f"Batch processed in {latency:.2f}ms")

            except Exception as e:
                logger.error(f"⚠️ Continuous Batching Loop Error: {e}")
                await asyncio.sleep(1) # Prevent rapid loop on fatal error

    def stop(self):
        self._is_running = False

_batching_engine = None

def get_batching_engine(model_name: str = "kokoro-tts") -> ContinuousBatchingEngine:
    global _batching_engine
    if _batching_engine is None:
        _batching_engine = ContinuousBatchingEngine(model_name)
    return _batching_engine
