"""
Batch service implementation.
"""

import asyncio
import uuid
import logging
from typing import List, Any, Optional, Dict
from datetime import datetime

from .models import BatchJob, BatchResult, BatchStatus
from .scheduler import BatchScheduler

logger = logging.getLogger(__name__)


class BatchService:
    """
    Batch processing service for large-scale operations
    """

    def __init__(self):
        self.scheduler = BatchScheduler()
        self._running = False

    async def start(self):
        """Start batch service"""
        self._running = True
        await self.scheduler.start()
        logger.info("📦 Batch service started")

    async def stop(self):
        """Stop batch service"""
        self._running = False
        await self.scheduler.stop()
        logger.info("📦 Batch service stopped")

    async def create_job(self, items: List[Any], operation: str) -> str:
        """Create a new batch job"""
        job = BatchJob(
            id=str(uuid.uuid4()),
            items=items,
            operation=operation,
            status=BatchStatus.PENDING,
            created_at=datetime.now(),
        )

        await self.scheduler.submit_job(job)
        return job.id

    async def get_job_result(self, job_id: str) -> Optional[BatchResult]:
        """Get result of a completed job"""
        job = self.scheduler.get_job_status(job_id)
        if job and job.result:
            return job.result
        return None

    def get_stats(self) -> Dict:
        """Get batch service statistics"""
        return {
            'running': self._running,
            **self.scheduler.get_stats(),
        }


# Singleton
_service: Optional[BatchService] = None


def get_batch_service() -> BatchService:
    """Get singleton batch service"""
    global _service
    if _service is None:
        _service = BatchService()
    return _service
