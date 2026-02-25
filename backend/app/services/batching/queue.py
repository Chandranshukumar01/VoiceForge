"""
Batch queue management.
"""

import asyncio
from typing import List, Any, Callable, Optional
from collections import deque
import time


class BatchQueue:
    """Queue for batching requests"""

    def __init__(self, max_size: int = 1000, max_wait_time: float = 0.1):
        self.max_size = max_size
        self.max_wait_time = max_wait_time
        self._queue: deque = deque()
        self._lock = asyncio.Lock()
        self._item_available = asyncio.Event()

    async def put(self, item: Any) -> bool:
        """Add item to queue"""
        async with self._lock:
            if len(self._queue) >= self.max_size:
                return False
            self._queue.append({
                'item': item,
                'timestamp': time.time(),
            })
            self._item_available.set()
            return True

    async def get_batch(self, batch_size: int, timeout: float = 0.1) -> List[Any]:
        """Get a batch of items from queue"""
        try:
            await asyncio.wait_for(self._item_available.wait(), timeout=timeout)
        except asyncio.TimeoutError:
            return []

        async with self._lock:
            batch = []
            while len(batch) < batch_size and self._queue:
                item_data = self._queue.popleft()
                batch.append(item_data['item'])

            if not self._queue:
                self._item_available.clear()

            return batch

    def size(self) -> int:
        """Get current queue size"""
        return len(self._queue)
