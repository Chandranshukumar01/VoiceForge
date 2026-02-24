"""
Pipeline package for DAG-based inference orchestration.
"""

from .models import PipelineData, PipelineStage, StageType
from .builder import PipelineBuilder
from .executor import PipelineExecutor, get_pipeline_executor

# Create compatibility alias
get_voiceforge_pipeline = get_pipeline_executor

__all__ = [
    "PipelineData",
    "PipelineStage", 
    "StageType",
    "PipelineBuilder",
    "PipelineExecutor",
    "get_pipeline_executor",
    "get_voiceforge_pipeline",
]
