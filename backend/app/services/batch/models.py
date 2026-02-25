"""
Batch service data models.
"""

from dataclasses import dataclass
from typing import Any, List, Optional, Dict
from datetime import datetime
from enum import Enum


class BatchStatus(Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"


@dataclass
class BatchJob:
    """Batch job definition"""
    id: str
    items: List[Any]
    operation: str
    status: BatchStatus
    created_at: datetime
    completed_at: Optional[datetime] = None
    result: Optional['BatchResult'] = None
    metadata: Dict = None

    def __post_init__(self):
        if self.metadata is None:
            self.metadata = {}


@dataclass
class BatchResult:
    """Batch job result"""
    job_id: str
    successful: int
    failed: int
    results: List[Any]
    errors: List[str]
    processing_time_ms: float
    completed_at: datetime
