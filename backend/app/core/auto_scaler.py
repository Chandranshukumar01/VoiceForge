"""
Enhanced Auto-Scaling Worker Pool Manager
Dynamic scaling for Huey task queues based on load
"""

import asyncio
import logging
import psutil
from typing import Dict, Any, Optional, Callable
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum
import threading
import time

logger = logging.getLogger(__name__)


class ScalingStrategy(Enum):
    """Worker scaling strategies"""
    QUEUE_DEPTH = "queue_depth"      # Scale based on queue depth
    CPU_UTILIZATION = "cpu"            # Scale based on CPU usage
    MEMORY_PRESSURE = "memory"       # Scale based on memory usage
    LATENCY_BASED = "latency"        # Scale based on task latency
    HYBRID = "hybrid"                # Combine multiple metrics


@dataclass
class ScalingPolicy:
    """Scaling policy configuration"""
    strategy: ScalingStrategy = ScalingStrategy.HYBRID
    min_workers: int = 2
    max_workers: int = 2
    scale_up_threshold: float = 0.75    # Scale up when metric > 75%
    scale_down_threshold: float = 0.25  # Scale down when metric < 25%
    scale_up_cooldown: int = 60        # Seconds between scale-up
    scale_down_cooldown: int = 120     # Seconds between scale-down
    check_interval: int = 30           # Seconds between checks
    
    # Queue-specific settings
    queue_depth_high: int = 100        # Queue depth for scale-up
    queue_depth_low: int = 10          # Queue depth for scale-down
    
    # Resource limits
    cpu_threshold: float = 80.0        # CPU % for scale-up
    memory_threshold: float = 85.0     # Memory % for scale-up
    
    # Latency thresholds (seconds)
    latency_threshold: float = 10.0    # Scale up if avg latency > 10s


@dataclass
class WorkerPoolMetrics:
    """Metrics for a worker pool"""
    pool_name: str
    current_workers: int
    queue_depth: int = 0
    tasks_per_second: float = 0.0
    avg_latency: float = 0.0
    cpu_percent: float = 0.0
    memory_percent: float = 0.0
    last_scale_time: Optional[datetime] = None
    scale_count: int = 0
    metrics_history: list = field(default_factory=list)


class WorkerPoolController:
    """
    Controls a pool of Huey workers with dynamic scaling
    """
    
    def __init__(
        self, 
        pool_name: str,
        policy: Optional[ScalingPolicy] = None,
        worker_factory: Optional[Callable] = None
    ):
        self.pool_name = pool_name
        self.policy = policy or ScalingPolicy()
        self.worker_factory = worker_factory
        
        self.metrics = WorkerPoolMetrics(pool_name=pool_name, current_workers=self.policy.min_workers)
        self._workers: list = []
        self._running = False
        self._monitor_task: Optional[asyncio.Task] = None
        self._lock = asyncio.Lock()
        
        # Scaling history
        self._last_scale_up = datetime.min
        self._last_scale_down = datetime.min
        
    async def start(self):
        """Start the worker pool and monitoring"""
        self._running = True
        
        # Initialize minimum workers
        await self._scale_to(self.policy.min_workers)
        
        # Start monitoring loop
        self._monitor_task = asyncio.create_task(self._monitor_loop())
        
        logger.info(f"✅ Worker pool '{self.pool_name}' started with {self.policy.min_workers} workers")
        
    async def stop(self):
        """Stop the worker pool"""
        self._running = False
        
        if self._monitor_task:
            self._monitor_task.cancel()
            try:
                await self._monitor_task
            except asyncio.CancelledError:
                pass
        
        # Stop all workers
        await self._scale_to(0)
        
        logger.info(f"⏹️  Worker pool '{self.pool_name}' stopped")
        
    async def _monitor_loop(self):
        """Main monitoring and scaling loop"""
        while self._running:
            try:
                # Collect metrics
                await self._collect_metrics()
                
                # Evaluate scaling decision
                await self._evaluate_scaling()
                
                # Wait before next check
                await asyncio.sleep(self.policy.check_interval)
                
            except Exception as e:
                logger.error(f"Monitor loop error: {e}")
                await asyncio.sleep(5)
                
    async def _collect_metrics(self):
        """Collect current system and queue metrics"""
        async with self._lock:
            # System metrics
            self.metrics.cpu_percent = psutil.cpu_percent(interval=1)
            self.metrics.memory_percent = psutil.virtual_memory().percent
            
            # Queue metrics (would integrate with Huey queue)
            # For now, use simulated values
            self.metrics.queue_depth = await self._get_queue_depth()
            
            # Calculate throughput
            current_time = datetime.now()
            if hasattr(self, '_last_metrics_time'):
                time_delta = (current_time - self._last_metrics_time).total_seconds()
                if time_delta > 0:
                    # Calculate tasks per second
                    completed = await self._get_completed_count()
                    self.metrics.tasks_per_second = completed / time_delta
            
            self._last_metrics_time = current_time
            
            # Keep history (last 60 points)
            self.metrics.metrics_history.append({
                'timestamp': current_time.isoformat(),
                'cpu': self.metrics.cpu_percent,
                'memory': self.metrics.memory_percent,
                'queue_depth': self.metrics.queue_depth,
                'workers': self.metrics.current_workers
            })
            
            if len(self.metrics.metrics_history) > 60:
                self.metrics.metrics_history = self.metrics.metrics_history[-60:]
            
            logger.debug(f"Metrics collected: CPU={self.metrics.cpu_percent:.1f}%, "
                        f"Memory={self.metrics.memory_percent:.1f}%, "
                        f"Queue={self.metrics.queue_depth}")
    
    async def _evaluate_scaling(self):
        """Evaluate whether to scale up, down, or maintain"""
        now = datetime.now()
        
        # Calculate composite score based on strategy
        score = self._calculate_scaling_score()
        
        # Check cooldowns
        if isinstance(self._last_scale_up, datetime):
            seconds_since_up = (now - self._last_scale_up).total_seconds()
        else:
            seconds_since_up = time.time() - self._last_scale_up
            
        if isinstance(self._last_scale_down, datetime):
            seconds_since_down = (now - self._last_scale_down).total_seconds()
        else:
            seconds_since_down = time.time() - self._last_scale_down

        can_scale_up = seconds_since_up >= self.policy.scale_up_cooldown
        can_scale_down = seconds_since_down >= self.policy.scale_down_cooldown
        
        current_workers = self.metrics.current_workers
        
        # Scale up decision
        if score > self.policy.scale_up_threshold and can_scale_up:
            if current_workers < self.policy.max_workers:
                new_workers = min(
                    current_workers + self._get_scale_delta(current_workers, 'up'),
                    self.policy.max_workers
                )
                await self._scale_to(new_workers)
                self._last_scale_up = now
                self.metrics.scale_count += 1
                logger.info(f"⬆️  Scaled up '{self.pool_name}': {current_workers} -> {new_workers} workers")
        
        # Scale down decision
        elif score < self.policy.scale_down_threshold and can_scale_down:
            if current_workers > self.policy.min_workers:
                new_workers = max(
                    current_workers - self._get_scale_delta(current_workers, 'down'),
                    self.policy.min_workers
                )
                await self._scale_to(new_workers)
                self._last_scale_down = now
                logger.info(f"⬇️  Scaled down '{self.pool_name}': {current_workers} -> {new_workers} workers")
    
    def _calculate_scaling_score(self) -> float:
        """Calculate scaling score (0.0 to 1.0) based on policy"""
        policy = self.policy
        
        if policy.strategy == ScalingStrategy.QUEUE_DEPTH:
            depth = self.metrics.queue_depth
            score = min(depth / policy.queue_depth_high, 1.0)
            
        elif policy.strategy == ScalingStrategy.CPU_UTILIZATION:
            score = self.metrics.cpu_percent / 100.0
            
        elif policy.strategy == ScalingStrategy.MEMORY_PRESSURE:
            score = self.metrics.memory_percent / 100.0
            
        elif policy.strategy == ScalingStrategy.LATENCY_BASED:
            latency = self.metrics.avg_latency
            score = min(latency / policy.latency_threshold, 1.0)
            
        elif policy.strategy == ScalingStrategy.HYBRID:
            # Combine multiple factors
            queue_score = min(self.metrics.queue_depth / policy.queue_depth_high, 1.0)
            cpu_score = self.metrics.cpu_percent / policy.cpu_threshold
            memory_score = self.metrics.memory_percent / policy.memory_threshold
            
            # Weighted average
            score = (queue_score * 0.5 + cpu_score * 0.3 + memory_score * 0.2)
            score = min(score, 1.0)
        else:
            score = 0.5
            
        return score
    
    def _get_scale_delta(self, current_workers: int, direction: str) -> int:
        """Calculate how many workers to add/remove"""
        # Scale faster when starting from low numbers
        if direction == 'up':
            if current_workers < 4:
                return 2
            elif current_workers < 8:
                return 2
            else:
                return 1
        else:  # down
            if current_workers > 8:
                return 2
            else:
                return 1
    
    async def _scale_to(self, target_workers: int):
        """Scale worker pool to target size"""
        async with self._lock:
            current = len(self._workers)
            
            if target_workers > current:
                # Add workers
                for _ in range(target_workers - current):
                    worker = await self._start_worker()
                    if worker:
                        self._workers.append(worker)
                        
            elif target_workers < current:
                # Remove workers
                to_remove = self._workers[target_workers:]
                for worker in to_remove:
                    await self._stop_worker(worker)
                self._workers = self._workers[:target_workers]
            
            self.metrics.current_workers = len(self._workers)
            self.metrics.last_scale_time = datetime.now()
    
    async def _start_worker(self) -> Optional[Any]:
        """Start a new Huey worker process"""
        import subprocess
        import sys
        
        try:
            # Command to start a Huey worker for this pool
            # Note: We use -w 1 to allow granular scaling of single-worker processes
            cmd = [
                sys.executable, "-m", "huey.bin.huey_consumer",
                "app.workers.huey_tasks.huey",
                "-w", "1",
                "-k", "thread", # Efficient for I/O and model inference with GIL release
                "-n" # No periodic tasks for auto-scaled workers
            ]
            
            process = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                start_new_session=True
            )
            logger.info(f"🚀 Started Huey worker PID: {process.pid}")
            return process
        except Exception as e:
            logger.error(f"❌ Failed to spawn Huey worker: {e}")
            return None
    
    async def _stop_worker(self, worker: Any):
        """Stop a Huey worker process gracefully"""
        try:
            if hasattr(worker, 'terminate'):
                worker.terminate()
                logger.info(f"⏹️ Terminated Huey worker PID: {worker.pid}")
        except Exception as e:
            logger.error(f"❌ Error stopping worker: {e}")
    
    async def _get_queue_depth(self) -> int:
        """Get current Huey queue depth from Redis"""
        try:
            from app.core.huey_config import huey
            # Huey uses a list named after the Huey instance
            # We use LLEN which is O(1) in Redis
            queue_name = huey.name
            client = huey.storage.conn
            
            depth = client.llen(queue_name)
            return int(depth)
        except Exception as e:
            logger.warning(f"⚠️ Could not fetch queue depth: {e}")
            return 0
    
    async def _get_completed_count(self) -> int:
        """Get completed task count (placeholder)"""
        # TODO: Implement actual completed count
        return 0
    
    def get_metrics(self) -> Dict[str, Any]:
        """Get current metrics as dict"""
        return {
            'pool_name': self.metrics.pool_name,
            'current_workers': self.metrics.current_workers,
            'queue_depth': self.metrics.queue_depth,
            'cpu_percent': self.metrics.cpu_percent,
            'memory_percent': self.metrics.memory_percent,
            'tasks_per_second': self.metrics.tasks_per_second,
            'scale_count': self.metrics.scale_count,
            'policy': {
                'strategy': self.policy.strategy.value,
                'min_workers': self.policy.min_workers,
                'max_workers': self.policy.max_workers
            }
        }


class AutoScalerManager:
    """
    Manages multiple worker pools with auto-scaling
    """
    
    def __init__(self):
        self.pools: Dict[str, WorkerPoolController] = {}
        
    def create_pool(
        self, 
        name: str, 
        policy: Optional[ScalingPolicy] = None,
        worker_factory: Optional[Callable] = None
    ) -> WorkerPoolController:
        """Create a new auto-scaling worker pool"""
        pool = WorkerPoolController(name, policy, worker_factory)
        self.pools[name] = pool
        return pool
    
    async def start_all(self):
        """Start all managed pools"""
        for pool in self.pools.values():
            await pool.start()
    
    async def stop_all(self):
        """Stop all managed pools"""
        for pool in self.pools.values():
            await pool.stop()
    
    def get_all_metrics(self) -> Dict[str, Dict]:
        """Get metrics for all pools"""
        return {name: pool.get_metrics() for name, pool in self.pools.items()}


# Singleton
_auto_scaler: Optional[AutoScalerManager] = None


def get_auto_scaler() -> AutoScalerManager:
    """Get singleton auto-scaler manager"""
    global _auto_scaler
    if _auto_scaler is None:
        _auto_scaler = AutoScalerManager()
    return _auto_scaler
