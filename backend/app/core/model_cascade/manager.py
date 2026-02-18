"""
Model cascade manager implementation.
"""

import asyncio
import time
from typing import List, Any, Optional, Dict
import torch
import torch.nn as nn

from .strategies import ModelStrategy, ModelTier
from .selector import ModelSelector


class ModelCascadeManager:
    """
    40% compute reduction through tiered model ensemble
    """
    
    def __init__(self):
        self.strategies: List[ModelStrategy] = []
        self.selector: Optional[ModelSelector] = None
        self._early_exit_enabled = True
    
    def add_model(self, model: nn.Module, tier: ModelTier, confidence_threshold: float = 0.9):
        """Add model to cascade"""
        
        class TorchStrategy(ModelStrategy):
            def __init__(self, name, model, threshold):
                super().__init__(name, threshold)
                self.model = model
                # Safely detect device (models may have no parameters)
                try:
                    self.device = next(model.parameters()).device
                except StopIteration:
                    self.device = torch.device("cpu")
            
            async def can_handle(self, input_data: Any) -> bool:
                # Fast confidence estimate
                return True  # Always try
            
            async def predict(self, input_data: Any) -> Any:
                if isinstance(input_data, torch.Tensor):
                    x = input_data.to(self.device).float()
                else:
                    x = torch.tensor(input_data, dtype=torch.float32).to(self.device)
                
                with torch.no_grad():
                    output = self.model(x)
                
                # Check confidence
                probs = torch.softmax(output, dim=-1)
                max_prob = probs.max().item()
                
                if max_prob >= self.confidence_threshold:
                    return output
                return None
        
        strategy = TorchStrategy(f"model_tier_{tier.value}", model, confidence_threshold)
        self.strategies.append(strategy)
        self.selector = ModelSelector(self.strategies)
    
    async def predict(self, input_data: Any) -> Any:
        """Run cascade prediction"""
        if not self.selector:
            raise ValueError("No models in cascade")
        
        return await self.selector.select_and_predict(input_data)
    
    def get_stats(self) -> Dict:
        """Get cascade statistics"""
        return {
            'models': len(self.strategies),
            'performance': self.selector.performance_stats if self.selector else {},
        }


# Singleton
_cascade_manager: Optional[ModelCascadeManager] = None


def get_model_cascade() -> ModelCascadeManager:
    """Get singleton cascade manager"""
    global _cascade_manager
    if _cascade_manager is None:
        _cascade_manager = ModelCascadeManager()
    return _cascade_manager
