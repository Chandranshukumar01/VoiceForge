"""
Metrics collection for auto-scaling decisions.
"""

import psutil
import time
from typing import Dict, Any
from collections import deque


class MetricsCollector:
    """Collect system and application metrics"""

    def __init__(self, history_size: int = 60):
        self.history_size = history_size
        self.cpu_history: deque = deque(maxlen=history_size)
        self.memory_history: deque = deque(maxlen=history_size)
        self.request_history: deque = deque(maxlen=history_size)

    def collect(self) -> Dict[str, Any]:
        """Collect current metrics"""
        metrics = {
            'cpu_percent': psutil.cpu_percent(interval=1),
            'memory_percent': psutil.virtual_memory().percent,
            'disk_usage': psutil.disk_usage('/').percent,
            'timestamp': time.time(),
        }

        self.cpu_history.append(metrics['cpu_percent'])
        self.memory_history.append(metrics['memory_percent'])

        return metrics

    def get_averages(self) -> Dict[str, float]:
        """Get average metrics over history"""
        if not self.cpu_history:
            return {'cpu': 0.0, 'memory': 0.0}

        return {
            'cpu': sum(self.cpu_history) / len(self.cpu_history),
            'memory': sum(self.memory_history) / len(self.memory_history),
        }
