"""
Batch scheduler for job management.
"""

import asyncio
import logging
from typing import Dict, List, Optional
from datetime import datetime
from collections import deque

from .models import BatchJob, BatchStatus

logger = logging.getLogger(__name__)


class BatchScheduler:
    """Schedule and manage batch jobs"""

    def __init__(self, max_concurrent: int = 3):
        self.max_concurrent = max_concurrent
        self.pending_queue: deque = deque()
        self.active_jobs: Dict[str, BatchJob] = {}
        self.completed_jobs: Dict[str, BatchJob] = {}
        self._running = False

    async def submit_job(self, job: BatchJob) -> bool:
        """Submit a new batch job"""
        if len(self.pending_queue) >= 1000:
            logger.warning("Job queue full, rejecting submission")
            return False

        self.pending_queue.append(job)
        logger.info(f"Job {job.id} submitted ({len(job.items)} items)")
        return True

    async def start(self):
        """Start scheduler"""
        self._running = True
        while self._running:
            # Start pending jobs if capacity available
            while (len(self.active_jobs) < self.max_concurrent and
                   self.pending_queue):
                job = self.pending_queue.popleft()
                self.active_jobs[job.id] = job
                job.status = BatchStatus.RUNNING
                logger.info(f"Job {job.id} started")

            await asyncio.sleep(1)

    async def stop(self):
        """Stop scheduler"""
        self._running = False

    def get_job_status(self, job_id: str) -> Optional[BatchJob]:
        """Get job status"""
        if job_id in self.active_jobs:
            return self.active_jobs[job_id]
        if job_id in self.completed_jobs:
            return self.completed_jobs[job_id]
        return None

    def get_stats(self) -> Dict:
        """Get scheduler statistics"""
        return {
            'pending': len(self.pending_queue),
            'active': len(self.active_jobs),
            'completed': len(self.completed_jobs),
        }
