"""
Pipeline DAG - Compatibility Shim
This module has been refactored into the pipeline package.
Import from pipeline package for new code.
"""

# Backward compatibility - re-export from new package
from .pipeline import (
    PipelineData,
    PipelineStage,
    StageType,
    PipelineBuilder,
    PipelineExecutor,
    get_pipeline_executor,
    get_voiceforge_pipeline,
)

__all__ = [
    "PipelineData",
    "PipelineStage",
    "StageType",
    "PipelineBuilder",
    "PipelineExecutor",
    "get_pipeline_executor",
    "get_voiceforge_pipeline",
]
