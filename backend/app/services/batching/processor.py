"""
Batch processor for executing batched operations.
"""

import asyncio
import logging
from typing import List, Any, Callable, Dict
import time

logger = logging.getLogger(__name__)


class BatchProcessor:
    """Process batches of requests efficiently"""
    
    def __init__(self, process_func: Callable[[List[Any]], List[Any]], max_batch_size: int = 32):
        self.process_func = process_func
        self.max_batch_size = max_batch_size
        self.stats = {
            'batches_processed': 0,
            'items_processed': 0,
            'avg_batch_size': 0,
            'avg_latency_ms': 0,
        }
    
    async def process(self, items: List[Any]) -> List[Any]:
        """Process a batch of items"""
        if not items:
            return []
        
        start_time = time.time()
        
        try:
            results = await self.process_func(items)
            
            # Update stats
            self.stats['batches_processed'] += 1
            self.stats['items_processed'] += len(items)
            
            # Moving average
            n = self.stats['batches_processed']
            self.stats['avg_batch_size'] = (
                (self.stats['avg_batch_size'] * (n - 1) + len(items)) / n
            )
            
            latency_ms = (time.time() - start_time) * 1000
            self.stats['avg_latency_ms'] = (
                (self.stats['avg_latency_ms'] * (n - 1) + latency_ms) / n
            )
            
            return results
            
        except Exception as e:
            logger.error(f"Batch processing error: {e}")
            raise
