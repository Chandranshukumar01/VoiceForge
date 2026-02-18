"""
Pipeline data models and types.
"""

import time
from dataclasses import dataclass, field
from typing import Dict, List, Any, Optional, Callable
from enum import Enum


class StageType(Enum):
    """Pipeline stage types"""
    TRANSFORM = "transform"
    FILTER = "filter"
    AGGREGATE = "aggregate"
    INFERENCE = "inference"
    OUTPUT = "output"


@dataclass
class PipelineData:
    """Data flowing through pipeline"""
    data: Any
    request_id: str
    timestamps: Dict[str, float] = field(default_factory=dict)
    metadata: Dict[str, Any] = field(default_factory=dict)
    stage_history: List[str] = field(default_factory=list)
    
    def __post_init__(self):
        if 'created' not in self.timestamps:
            self.timestamps['created'] = time.time()
    
    def record_stage(self, stage_name: str):
        """Record that data passed through a stage"""
        self.stage_history.append(stage_name)
        self.timestamps[f'stage_{stage_name}'] = time.time()


@dataclass
class PipelineStage:
    """Definition of a pipeline stage"""
    name: str
    stage_type: StageType
    process_func: Callable
    batch_size: int = 1
    max_latency_ms: float = 100.0
    parallel_workers: int = 1
    input_queues: List[str] = field(default_factory=list)
    output_queues: List[str] = field(default_factory=list)
    
    def __hash__(self):
        return hash(self.name)
    
    def __eq__(self, other):
        if isinstance(other, PipelineStage):
            return self.name == other.name
        return False
