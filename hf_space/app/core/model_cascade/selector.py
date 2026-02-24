"""
Model selection and routing logic.
"""

import asyncio
from typing import List, Any, Optional, Dict
import time

from .strategies import ModelStrategy, ModelTier


class ModelSelector:
    """Select best model strategy for input"""
    
    def __init__(self, strategies: List[ModelStrategy]):
        self.strategies = strategies
        self.performance_stats: Dict[str, Dict] = {
            s.name: {'calls': 0, 'successes': 0, 'avg_time': 0.0}
            for s in strategies
        }
    
    async def select_and_predict(self, input_data: Any) -> Any:
        """Try strategies in order until one succeeds"""
        for strategy in self.strategies:
            start = time.time()
            
            result = await strategy.try_predict(input_data)
            
            elapsed = time.time() - start
            self._update_stats(strategy.name, result is not None, elapsed)
            
            if result is not None:
                return result
        
        raise Exception("No model could handle the input")
    
    def _update_stats(self, name: str, success: bool, elapsed: float):
        """Update performance statistics"""
        stats = self.performance_stats[name]
        stats['calls'] += 1
        if success:
            stats['successes'] += 1
        # Moving average
        stats['avg_time'] = (stats['avg_time'] * (stats['calls'] - 1) + elapsed) / stats['calls']
    
    def get_best_strategy(self) -> Optional[ModelStrategy]:
        """Get strategy with highest success rate"""
        if not self.strategies:
            return None
        
        best = max(
            self.strategies,
            key=lambda s: self.performance_stats[s.name]['successes'] / max(self.performance_stats[s.name]['calls'], 1)
        )
        return best
