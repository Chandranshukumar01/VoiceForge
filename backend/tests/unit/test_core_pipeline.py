"""
Unit tests for pipeline core package.
"""

import pytest
import asyncio
from datetime import datetime
from app.core.pipeline.models import PipelineData, PipelineStage, StageType
from app.core.pipeline.builder import PipelineBuilder
from app.core.pipeline.executor import PipelineExecutor, get_pipeline_executor


class TestPipelineData:
    """Test PipelineData model"""
    
    def test_create_pipeline_data(self):
        """Test creating pipeline data"""
        data = PipelineData(
            data="test input",
            request_id="req-123",
            timestamps={},
            metadata={},
            stage_history=[]
        )
        
        assert data.data == "test input"
        assert data.request_id == "req-123"
        assert 'created' in data.timestamps
    
    def test_record_stage(self):
        """Test recording stage execution"""
        data = PipelineData(
            data="test",
            request_id="req-123",
            timestamps={},
            metadata={},
            stage_history=[]
        )
        
        data.record_stage("transform")
        assert "transform" in data.stage_history
        assert f'stage_transform' in data.timestamps


class TestPipelineStage:
    """Test PipelineStage model"""
    
    def test_stage_creation(self):
        """Test creating pipeline stage"""
        def process_func(x):
            return x
        
        stage = PipelineStage(
            name="test_stage",
            stage_type=StageType.TRANSFORM,
            process_func=process_func,
            batch_size=4,
            max_latency_ms=50.0,
            parallel_workers=2
        )
        
        assert stage.name == "test_stage"
        assert stage.stage_type == StageType.TRANSFORM
        assert stage.batch_size == 4
        assert stage.max_latency_ms == 50.0
        assert stage.parallel_workers == 2
    
    def test_stage_hash(self):
        """Test stage hashing"""
        stage1 = PipelineStage("stage1", StageType.TRANSFORM, lambda x: x)
        stage2 = PipelineStage("stage1", StageType.FILTER, lambda x: x)
        
        assert stage1 == stage2  # Same name
        assert hash(stage1) == hash(stage2)


class TestPipelineBuilder:
    """Test PipelineBuilder functionality"""
    
    def test_add_stage(self):
        """Test adding stage to pipeline"""
        builder = PipelineBuilder()
        
        builder.add_stage(
            name="extract",
            stage_type=StageType.TRANSFORM,
            process_func=lambda x: x,
            batch_size=8
        )
        
        assert "extract" in builder.stages
        assert builder.stages["extract"].batch_size == 8
    
    def test_add_stage_with_inputs(self):
        """Test adding stage with input dependencies"""
        builder = PipelineBuilder()
        
        builder.add_stage(
            name="stage1",
            stage_type=StageType.TRANSFORM,
            process_func=lambda x: x
        )
        
        builder.add_stage(
            name="stage2",
            stage_type=StageType.FILTER,
            process_func=lambda x: x,
            input_stages=["stage1"]
        )
        
        assert builder.graph.has_edge("stage1", "stage2")
    
    def test_add_conditional_edge(self):
        """Test adding conditional routing"""
        builder = PipelineBuilder()
        
        builder.add_stage("source", StageType.TRANSFORM, lambda x: x)
        builder.add_stage("target", StageType.OUTPUT, lambda x: x)
        
        condition = lambda data: len(data.data) > 10
        builder.add_conditional_edge("source", "target", condition)
        
        assert builder.graph.has_edge("source", "target")
    
    def test_validate_pipeline(self):
        """Test pipeline validation"""
        builder = PipelineBuilder()
        
        builder.add_stage(
            name="valid_stage",
            stage_type=StageType.TRANSFORM,
            process_func=lambda x: x
        )
        
        assert builder.validate() is True
    
    def test_validate_detects_cycle(self):
        """Test cycle detection in validation"""
        builder = PipelineBuilder()
        
        # Create cycle
        builder.add_stage("a", StageType.TRANSFORM, lambda x: x)
        builder.add_stage("b", StageType.TRANSFORM, lambda x: x)
        builder.graph.add_edge("a", "b")
        builder.graph.add_edge("b", "a")  # Creates cycle
        
        assert builder.validate() is False


class TestPipelineExecutor:
    """Test PipelineExecutor functionality"""
    
    @pytest.mark.asyncio
    async def test_executor_initialization(self):
        """Test executor initialization"""
        executor = PipelineExecutor()
        assert executor.builder is not None
        assert len(executor.metrics) == 3
    
    @pytest.mark.asyncio
    async def test_add_stage_through_executor(self):
        """Test adding stage through executor"""
        executor = PipelineExecutor()
        
        executor.add_stage(
            name="test",
            stage_type=StageType.TRANSFORM,
            process_func=lambda x: x
        )
        
        assert "test" in executor.builder.stages
    
    @pytest.mark.asyncio
    async def test_get_entry_stage(self):
        """Test entry stage detection"""
        executor = PipelineExecutor()
        
        executor.add_stage(
            name="entry",
            stage_type=StageType.TRANSFORM,
            process_func=lambda x: x
        )
        
        executor.add_stage(
            name="second",
            stage_type=StageType.TRANSFORM,
            process_func=lambda x: x,
            input_stages=["entry"]
        )
        
        entry = executor._get_entry_stage()
        assert entry == "entry"
    
    def test_get_stats(self):
        """Test getting executor statistics"""
        executor = PipelineExecutor()
        
        stats = executor.get_stats()
        assert 'latency_ms' in stats
        assert 'throughput_rps' in stats
        assert 'memory_mb' in stats


class TestPipelineExecutorFactory:
    """Test executor factory functions"""
    
    def test_get_pipeline_executor_singleton(self):
        """Test singleton pattern"""
        exec1 = get_pipeline_executor()
        exec2 = get_pipeline_executor()
        assert exec1 is exec2


class TestStageType:
    """Test StageType enum"""
    
    def test_stage_type_values(self):
        """Test all stage types exist"""
        assert StageType.TRANSFORM.value == "transform"
        assert StageType.FILTER.value == "filter"
        assert StageType.AGGREGATE.value == "aggregate"
        assert StageType.INFERENCE.value == "inference"
        assert StageType.OUTPUT.value == "output"
