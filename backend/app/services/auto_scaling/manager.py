"""
Auto-scaler manager implementation.
"""

import asyncio
import logging
from typing import Optional, Dict, Any

from .metrics import MetricsCollector
from .strategies import ScalingStrategy, ThresholdStrategy

logger = logging.getLogger(__name__)


class AutoScaler:
    """
    Dynamic auto-scaling for workers and resources
    """

    def __init__(self, min_workers: int = 1, max_workers: int = 10):
        self.min_workers = min_workers
        self.max_workers = max_workers
        self.current_workers = min_workers

        self.metrics = MetricsCollector()
        self.strategy: ScalingStrategy = ThresholdStrategy()

        self._scaling_enabled = True
        self._check_interval = 60  # seconds

    async def start_monitoring(self):
        """Start monitoring and scaling loop"""
        while self._scaling_enabled:
            metrics = self.metrics.collect()

            # Check scaling decisions
            if self.strategy.should_scale_up(metrics):
                await self.scale_up()
            elif self.strategy.should_scale_down(metrics):
                await self.scale_down()

            await asyncio.sleep(self._check_interval)

    async def scale_up(self):
        """Scale up workers"""
        if self.current_workers < self.max_workers:
            self.current_workers += 1
            logger.info(f"Scaled up to {self.current_workers} workers")

    async def scale_down(self):
        """Scale down workers"""
        if self.current_workers > self.min_workers:
            self.current_workers -= 1
            logger.info(f"Scaled down to {self.current_workers} workers")

    def get_stats(self) -> Dict[str, Any]:
        """Get current scaling statistics"""
        return {
            'current_workers': self.current_workers,
            'min_workers': self.min_workers,
            'max_workers': self.max_workers,
            'metrics': self.metrics.get_averages(),
        }


# Singleton
_scaler: Optional[AutoScaler] = None


def get_auto_scaler() -> AutoScaler:
    """Get singleton auto-scaler instance"""
    global _scaler
    if _scaler is None:
        _scaler = AutoScaler()
    return _scaler
