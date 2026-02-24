"""
Pipeline executor for running DAG pipelines.
"""

import asyncio
import time
import logging
from typing import Dict, List, Any, Optional
import torch

from .models import PipelineData, PipelineStage
from .builder import PipelineBuilder

logger = logging.getLogger(__name__)


class PipelineExecutor:
    """
    Self-optimizing inference pipeline with NetworkX
    """
    
    def __init__(self):
        self.builder = PipelineBuilder()
        self._running = False
        self.metrics: Dict[str, List[float]] = {
            'latency_ms': [],
            'throughput_rps': [],
            'memory_mb': [],
        }
    
    def add_stage(self, *args, **kwargs):
        """Proxy to builder.add_stage"""
        return self.builder.add_stage(*args, **kwargs)
    
    def add_conditional_edge(self, *args, **kwargs):
        """Proxy to builder.add_conditional_edge"""
        return self.builder.add_conditional_edge(*args, **kwargs)
    
    async def start(self):
        """Start all stage workers"""
        self._running = True
        
        # Start workers for each stage
        for stage_name, stage in self.builder.stages.items():
            self.builder.workers[stage_name] = []
            for i in range(stage.parallel_workers):
                task = asyncio.create_task(
                    self._stage_worker(stage_name, stage, worker_id=i)
                )
                self.builder.workers[stage_name].append(task)
        
        # Start auto-scaling monitor
        asyncio.create_task(self._auto_scaling_loop())
        
        logger.info(f"🚀 Pipeline started with {len(self.builder.stages)} stages")
    
    async def stop(self):
        """Stop all workers gracefully"""
        self._running = False
        
        # Cancel all workers
        for stage_workers in self.builder.workers.values():
            for task in stage_workers:
                task.cancel()
                try:
                    await task
                except asyncio.CancelledError:
                    pass
        
        logger.info("⏹️  Pipeline stopped")
    
    async def submit(self, data: PipelineData, entry_stage: str = None) -> str:
        """Submit data to pipeline entry point"""
        
        # Find entry stage (first stage with no inputs)
        if entry_stage is None:
            entry_stage = self._get_entry_stage()
        
        # Add timestamp
        data.timestamps['submitted'] = time.time()
        
        # Put in entry queue
        queue_key = f"{entry_stage}_input"
        await self.builder.queues[queue_key].put(data)
        
        return data.request_id
    
    async def _stage_worker(self, stage_name: str, stage: PipelineStage, worker_id: int):
        """Worker loop for a pipeline stage"""
        
        input_queue = self.builder.queues.get(f"{stage_name}_input", asyncio.Queue())
        output_queue = self.builder.queues.get(f"{stage_name}_output", asyncio.Queue())
        
        while self._running:
            try:
                # Collect batch
                batch = []
                deadline = time.time() + (stage.max_latency_ms / 1000)
                
                while len(batch) < stage.batch_size and time.time() < deadline:
                    try:
                        data = await asyncio.wait_for(
                            input_queue.get(),
                            timeout=0.01
                        )
                        batch.append(data)
                    except asyncio.TimeoutError:
                        break
                
                if batch:
                    # Process batch
                    start = time.perf_counter()
                    results = await self._process_batch(stage, batch)
                    latency_ms = (time.perf_counter() - start) * 1000
                    
                    # Record metrics
                    self.metrics['latency_ms'].append(latency_ms)
                    
                    # Route to next stages
                    for result in results:
                        await self._route_to_next_stages(stage_name, result)
                        
            except Exception as e:
                logger.error(f"Worker error in stage {stage_name}: {e}")
                await asyncio.sleep(0.1)
    
    async def _process_batch(self, stage: PipelineStage, batch: List[PipelineData]) -> List[PipelineData]:
        """Process a batch of data through a stage"""
        results = []
        
        for data in batch:
            try:
                # Record stage entry
                data.record_stage(stage.name)
                
                # Process
                if asyncio.iscoroutinefunction(stage.process_func):
                    result = await stage.process_func(data)
                else:
                    result = stage.process_func(data)
                
                if result:
                    results.append(result)
                    
            except Exception as e:
                logger.error(f"Error processing data in stage {stage.name}: {e}")
                data.metadata['error'] = str(e)
                results.append(data)
        
        return results
    
    async def _route_to_next_stages(self, current_stage: str, data: PipelineData):
        """Route data to next stages based on graph edges"""
        # Get outgoing edges
        for _, next_stage, edge_data in self.builder.graph.edges(current_stage, data=True):
            # Check condition if present
            condition = edge_data.get('condition')
            if condition and not condition(data):
                continue
            
            # Add to next stage's queue
            queue_key = f"{next_stage}_input"
            if queue_key in self.builder.queues:
                await self.builder.queues[queue_key].put(data)
    
    def _get_entry_stage(self) -> str:
        """Find the entry stage (no incoming edges)"""
        for node in self.builder.graph.nodes():
            if self.builder.graph.in_degree(node) == 0:
                return node
        return list(self.builder.stages.keys())[0]
    
    async def _auto_scaling_loop(self):
        """Monitor and auto-scale workers"""
        while self._running:
            await asyncio.sleep(60)  # Check every minute
            
            for stage_name, stage in self.builder.stages.items():
                queue_key = f"{stage_name}_input"
                queue = self.builder.queues.get(queue_key)
                
                if queue and queue.qsize() > 50:  # Queue backing up
                    # Scale up
                    if stage.parallel_workers < 8:
                        stage.parallel_workers += 1
                        task = asyncio.create_task(
                            self._stage_worker(stage_name, stage, worker_id=stage.parallel_workers-1)
                        )
                        self.builder.workers[stage_name].append(task)
                        logger.info(f"Scaled up stage {stage_name} to {stage.parallel_workers} workers")

    def get_stats(self) -> Dict[str, Any]:
        """Get pipeline performance stats"""
        stats = {
            "stages": len(self.builder.stages),
        }
        for k, v in self.metrics.items():
            stats[k] = (sum(v) / len(v)) if v else 0
        return stats


# Singleton
_pipeline_executor: Optional[PipelineExecutor] = None


def get_pipeline_executor() -> PipelineExecutor:
    """Get singleton pipeline executor"""
    global _pipeline_executor
    if _pipeline_executor is None:
        _pipeline_executor = PipelineExecutor()
    return _pipeline_executor
