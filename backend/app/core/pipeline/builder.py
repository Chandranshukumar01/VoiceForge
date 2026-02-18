"""
Pipeline builder for constructing DAG pipelines.
"""

import logging
import asyncio
from typing import Dict, List, Any, Optional, Callable, Set
from dataclasses import dataclass, field
from datetime import datetime
import networkx as nx

from .models import PipelineData, PipelineStage, StageType

logger = logging.getLogger(__name__)


class PipelineBuilder:
    """Build and configure pipeline DAG"""
    
    def __init__(self):
        self.graph = nx.DiGraph()
        self.stages: Dict[str, PipelineStage] = {}
        self.queues: Dict[str, asyncio.Queue] = {}
        self.workers: Dict[str, List[asyncio.Task]] = {}
        self._running = False
    
    def add_stage(
        self,
        name: str,
        stage_type: StageType,
        process_func: Callable,
        input_stages: Optional[List[str]] = None,
        batch_size: int = 1,
        max_latency_ms: float = 100.0,
        parallel_workers: int = 1
    ):
        """Add a processing stage to the pipeline"""
        
        stage = PipelineStage(
            name=name,
            stage_type=stage_type,
            process_func=process_func,
            batch_size=batch_size,
            max_latency_ms=max_latency_ms,
            parallel_workers=parallel_workers
        )
        
        self.stages[name] = stage
        self.graph.add_node(name, stage=stage)
        
        # Create queue for this stage
        queue_key = f"{name}_input"
        self.queues[queue_key] = asyncio.Queue(maxsize=100)
        
        # Add edges from input stages
        if input_stages:
            for input_stage in input_stages:
                self.graph.add_edge(input_stage, name)
                self.stages[name].input_queues.append(f"{input_stage}_output")
            self.stages[name].input_queues = [f"{s}_output" for s in input_stages]
        
        self.stages[name].output_queues = [f"{name}_output"]
        
        logger.debug(f"Added stage: {name} (batch={batch_size}, workers={parallel_workers})")
    
    def add_conditional_edge(
        self,
        from_stage: str,
        to_stage: str,
        condition: Callable[[PipelineData], bool]
    ):
        """Add conditional routing between stages"""
        self.graph.add_edge(from_stage, to_stage, condition=condition)
        logger.debug(f"Added conditional edge: {from_stage} -> {to_stage}")
    
    def get_stage(self, name: str) -> Optional[PipelineStage]:
        """Get stage by name"""
        return self.stages.get(name)
    
    def list_stages(self) -> List[str]:
        """List all stage names"""
        return list(self.stages.keys())
    
    def validate(self) -> bool:
        """Validate pipeline configuration"""
        try:
            # Check for cycles
            if not nx.is_directed_acyclic_graph(self.graph):
                logger.error("Pipeline has cycles!")
                return False
            
            # Check all stages have required attributes
            for name, stage in self.stages.items():
                if not stage.process_func:
                    logger.error(f"Stage {name} has no process function")
                    return False
            
            return True
        except Exception as e:
            logger.error(f"Validation error: {e}")
            return False
