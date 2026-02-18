"""
Unit tests for speculative decoding core package.
"""

import pytest
import asyncio
import torch
import torch.nn as nn
from app.core.speculative.token_generator import SpeculativeTokenGenerator
from app.core.speculative.model_wrapper import DraftModelWrapper, TargetModelWrapper
from app.core.speculative.manager import SpeculativeDecoder, get_speculative_decoder


class TestSpeculativeTokenGenerator:
    """Test SpeculativeTokenGenerator functionality"""
    
    def test_initialization(self):
        """Test generator initialization"""
        gen = SpeculativeTokenGenerator(gamma=4)
        assert gen.gamma == 4
        assert gen.acceptance_rate == 0.0
        assert gen.total_attempts == 0
        assert gen.successful_attempts == 0
    
    def test_generate_speculative_tokens_shape(self):
        """Test token generation shape"""
        gen = SpeculativeTokenGenerator(gamma=4)
        
        # Create simple mock model
        class MockModel:
            def __call__(self, input_ids, attention_mask=None):
                class Output:
                    logits = torch.randn(1, input_ids.shape[1], 1000)
                return Output()
        
        draft_model = MockModel()
        input_ids = torch.tensor([[1, 2, 3]])
        
        tokens, full_sequence = gen.generate_speculative_tokens(draft_model, input_ids)
        
        assert len(tokens) == gen.gamma
        assert full_sequence.shape[1] == input_ids.shape[1] + gen.gamma
    
    def test_verify_tokens_returns_tuple(self):
        """Test token verification returns tuple"""
        gen = SpeculativeTokenGenerator(gamma=4)
        
        class MockModel:
            def __call__(self, input_ids, attention_mask=None):
                class Output:
                    logits = torch.randn(1, input_ids.shape[1], 1000)
                return Output()
        
        target_model = MockModel()
        input_ids = torch.tensor([[1, 2, 3]])
        speculated = torch.tensor([10, 20, 30, 40])
        
        accepted, first_rejected, rate = gen.verify_tokens(target_model, input_ids, speculated)
        
        assert isinstance(accepted, list)
        assert isinstance(first_rejected, int)
        assert isinstance(rate, float)


class TestDraftModelWrapper:
    """Test DraftModelWrapper functionality"""
    
    def test_initialization(self):
        """Test wrapper initialization"""
        model = nn.Linear(10, 5)
        wrapper = DraftModelWrapper(model, device="cpu")
        
        assert wrapper.model is model
        assert wrapper.device == "cpu"
    
    def test_generate_single(self):
        """Test single token generation"""
        model = nn.Linear(10, 100)
        wrapper = DraftModelWrapper(model, device="cpu")
        
        input_ids = torch.tensor([[1, 2, 3, 4, 5, 6, 7, 8, 9, 10]])
        result = wrapper.generate_single(input_ids)
        
        assert result.shape == (1, 1)


class TestTargetModelWrapper:
    """Test TargetModelWrapper functionality"""
    
    def test_initialization(self):
        """Test wrapper initialization"""
        model = nn.Linear(10, 5)
        wrapper = TargetModelWrapper(model, device="cpu")
        
        assert wrapper.model is model
        assert wrapper.device == "cpu"
    
    def test_get_logits(self):
        """Test getting logits"""
        model = nn.Linear(10, 100)
        wrapper = TargetModelWrapper(model, device="cpu")
        
        input_ids = torch.tensor([[1, 2, 3, 4, 5, 6, 7, 8, 9, 10]])
        logits = wrapper.get_logits(input_ids)
        
        assert logits.shape[0] == 1
        assert logits.shape[2] == 100


class TestSpeculativeDecoder:
    """Test SpeculativeDecoder functionality"""
    
    def test_initialization(self):
        """Test decoder initialization"""
        # Create simple mock model
        class MockModel(nn.Module):
            def __init__(self):
                super().__init__()
            def __call__(self, input_ids, attention_mask=None):
                class Output:
                    logits = torch.randn(1, input_ids.shape[1], 100).to(torch.float32)
                return Output()
        
        draft_model = MockModel()
        target_model = MockModel()
        
        decoder = SpeculativeDecoder(draft_model, target_model, gamma=4)
        
        assert decoder.gamma == 4
        assert decoder._speedup == 1.0
        assert decoder._target_calls == 0
        assert decoder._draft_calls == 0
    
    @pytest.mark.asyncio
    async def test_generate_tokens(self):
        """Test token generation"""
        # Create simple mock model
        class MockModel(nn.Module):
            def __init__(self):
                super().__init__()
            def __call__(self, input_ids, attention_mask=None):
                class Output:
                    logits = torch.randn(1, input_ids.shape[1], 100).to(torch.float32)
                return Output()
        
        draft_model = MockModel()
        target_model = MockModel()
        
        decoder = SpeculativeDecoder(draft_model, target_model, device="cpu")
        
        prompt = torch.tensor([[1, 2, 3, 4, 5, 6, 7, 8, 9, 10]])
        
        # Generate with small max tokens for testing
        result = await decoder.generate(prompt, max_new_tokens=5)
        
        assert len(result) <= 5
        assert decoder._target_calls > 0
    
    def test_get_stats(self):
        """Test getting decoder statistics"""
        # Create simple mock model
        class MockModel(nn.Module):
            def __init__(self):
                super().__init__()
            def __call__(self, input_ids, attention_mask=None):
                class Output:
                    logits = torch.randn(1, input_ids.shape[1], 100).to(torch.float32)
                return Output()
        
        draft_model = MockModel()
        target_model = MockModel()
        
        decoder = SpeculativeDecoder(draft_model, target_model)
        
        stats = decoder.get_stats()
        assert "speedup" in stats
        assert "target_model_calls" in stats
        assert "draft_model_calls" in stats
        assert "acceptance_rate" in stats


class TestSpeculativeDecoderFactory:
    """Test decoder factory functions"""
    
    def test_get_speculative_decoder_creates_new(self):
        """Test factory creates new decoder"""
        # Create simple mock model
        class MockModel(nn.Module):
            def __init__(self):
                super().__init__()
            def __call__(self, input_ids, attention_mask=None):
                class Output:
                    logits = torch.randn(1, input_ids.shape[1], 100).to(torch.float32)
                return Output()
        
        draft_model = MockModel()
        target_model = MockModel()
        
        decoder = get_speculative_decoder(draft_model, target_model, device="cpu")
        assert isinstance(decoder, SpeculativeDecoder)
    
    def test_get_speculative_decoder_returns_none_without_models(self):
        """Test factory returns None without models"""
        decoder = get_speculative_decoder()
        assert decoder is None
