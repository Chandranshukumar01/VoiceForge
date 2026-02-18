"""
Model cascade strategies and tiers.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Any, Optional
from enum import Enum


class ModelTier(Enum):
    """Model quality/performance tiers"""
    FAST = "fast"
    BALANCED = "balanced"
    QUALITY = "quality"


@dataclass
class ModelStrategy(ABC):
    """Abstract base for model cascade strategies"""
    
    name: str
    confidence_threshold: float = 0.9
    
    @abstractmethod
    async def can_handle(self, input_data: Any) -> bool:
        """Check if this strategy can handle the input"""
        pass
    
    @abstractmethod
    async def predict(self, input_data: Any) -> Any:
        """Run prediction"""
        pass
    
    async def try_predict(self, input_data: Any) -> Optional[Any]:
        """Attempt prediction with confidence check"""
        if await self.can_handle(input_data):
            return await self.predict(input_data)
        return None
