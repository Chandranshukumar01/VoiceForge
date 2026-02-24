"""
Cache data models and types.
"""

from enum import Enum
from dataclasses import dataclass
from datetime import datetime
from typing import Any


class CacheTier(Enum):
    """Cache tier levels"""
    L1_IN_MEMORY = "l1"
    L2_SHARED_MEMORY = "l2" 
    L3_DISTRIBUTED = "l3"
    L4_DISK = "l4"


@dataclass
class CacheEntry:
    """Cache entry metadata"""
    key: str
    data: Any
    tier: CacheTier
    created_at: datetime
    last_accessed: datetime
    access_count: int
    size_bytes: int
    
    def touch(self):
        """Update access time and count"""
        from datetime import timedelta
        now = datetime.now()
        # Ensure timestamp is strictly greater than previous
        if now <= self.last_accessed:
            now = self.last_accessed + timedelta(microseconds=1)
        self.last_accessed = now
        self.access_count += 1
