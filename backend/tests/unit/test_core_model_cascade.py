"""
Unit tests for model cascade core package.
"""

import pytest
import asyncio
import torch
import torch.nn as nn
from app.core.model_cascade.strategies import ModelStrategy, ModelTier
from app.core.model_cascade.selector import ModelSelector
from app.core.model_cascade.manager import ModelCascadeManager, get_model_cascade


class TestModelTier:
    """Test ModelTier enum"""
    
    def test_tier_values(self):
        """Test all model tier values"""
        assert ModelTier.FAST.value == "fast"
        assert ModelTier.BALANCED.value == "balanced"
        assert ModelTier.QUALITY.value == "quality"


class TestModelStrategy:
    """Test ModelStrategy base class"""
    
    def test_strategy_creation(self):
        """Test creating strategy subclass"""
        
        class TestStrategy(ModelStrategy):
            async def can_handle(self, input_data):
                return True
            
            async def predict(self, input_data):
                return "result"
        
        strategy = TestStrategy("test", confidence_threshold=0.8)
        assert strategy.name == "test"
        assert strategy.confidence_threshold == 0.8
    
    @pytest.mark.asyncio
    async def test_try_predict_success(self):
        """Test successful prediction attempt"""
        
        class TestStrategy(ModelStrategy):
            async def can_handle(self, input_data):
                return True
            
            async def predict(self, input_data):
                return "success"
        
        strategy = TestStrategy("test")
        result = await strategy.try_predict("data")
        assert result == "success"
    
    @pytest.mark.asyncio
    async def test_try_predict_failure(self):
        """Test failed prediction attempt"""
        
        class TestStrategy(ModelStrategy):
            async def can_handle(self, input_data):
                return False
            
            async def predict(self, input_data):
                return "result"
        
        strategy = TestStrategy("test")
        result = await strategy.try_predict("data")
        assert result is None


class TestModelSelector:
    """Test ModelSelector functionality"""
    
    @pytest.mark.asyncio
    async def test_select_and_predict_first_success(self):
        """Test selecting first successful strategy"""
        
        class SuccessStrategy(ModelStrategy):
            async def can_handle(self, input_data):
                return True
            async def predict(self, input_data):
                return "success"
        
        strategies = [SuccessStrategy("success")]
        selector = ModelSelector(strategies)
        
        result = await selector.select_and_predict("test")
        assert result == "success"
    
    @pytest.mark.asyncio
    async def test_select_and_predict_fallback(self):
        """Test fallback to second strategy"""
        
        class FailStrategy(ModelStrategy):
            async def can_handle(self, input_data):
                return False
            async def predict(self, input_data):
                return "fail"
        
        class SuccessStrategy(ModelStrategy):
            async def can_handle(self, input_data):
                return True
            async def predict(self, input_data):
                return "success"
        
        strategies = [FailStrategy("fail"), SuccessStrategy("success")]
        selector = ModelSelector(strategies)
        
        result = await selector.select_and_predict("test")
        assert result == "success"
    
    @pytest.mark.asyncio
    async def test_select_and_predict_all_fail(self):
        """Test when all strategies fail"""
        
        class FailStrategy(ModelStrategy):
            async def can_handle(self, input_data):
                return False
            async def predict(self, input_data):
                return "fail"
        
        strategies = [FailStrategy("fail1"), FailStrategy("fail2")]
        selector = ModelSelector(strategies)
        
        with pytest.raises(Exception, match="No model could handle"):
            await selector.select_and_predict("test")
    
    def test_get_best_strategy(self):
        """Test getting best strategy by success rate"""
        
        class TestStrategy(ModelStrategy):
            async def can_handle(self, input_data):
                return True
            async def predict(self, input_data):
                return "result"
        
        strategies = [TestStrategy("test")]
        selector = ModelSelector(strategies)
        
        # Simulate some calls
        selector.performance_stats["test"]["calls"] = 10
        selector.performance_stats["test"]["successes"] = 8
        
        best = selector.get_best_strategy()
        assert best is not None
        assert best.name == "test"


class TestModelCascadeManager:
    """Test ModelCascadeManager functionality"""
    
    def test_initialization(self):
        """Test manager initialization"""
        manager = ModelCascadeManager()
        assert len(manager.strategies) == 0
        assert manager.selector is None
        assert manager._early_exit_enabled is True
    
    def test_add_model(self):
        """Test adding model to cascade"""
        manager = ModelCascadeManager()
        model = nn.Linear(10, 5)
        
        manager.add_model(model, ModelTier.BALANCED)
        
        assert len(manager.strategies) == 1
        assert manager.selector is not None
    
    @pytest.mark.asyncio
    async def test_predict(self):
        """Test cascade prediction"""
        manager = ModelCascadeManager()
        
        # Add a simple model
        class SimpleModel(nn.Module):
            def forward(self, x):
                return torch.randn(x.shape[0], 5)
        
        model = SimpleModel()
        manager.add_model(model, ModelTier.BALANCED, confidence_threshold=0.0)
        
        # Create input
        input_data = torch.randn(1, 10)
        
        result = await manager.predict(input_data)
        assert result is not None
    
    def test_get_stats(self):
        """Test getting cascade statistics"""
        manager = ModelCascadeManager()
        
        stats = manager.get_stats()
        assert "models" in stats
        assert "performance" in stats
        assert stats["models"] == 0  # No models added


class TestModelCascadeFactory:
    """Test model cascade factory functions"""
    
    def test_get_model_cascade_singleton(self):
        """Test singleton pattern"""
        cm1 = get_model_cascade()
        cm2 = get_model_cascade()
        assert cm1 is cm2
