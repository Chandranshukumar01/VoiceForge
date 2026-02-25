"""
Model wrappers for draft and target models.
"""

import torch
import torch.nn as nn
from typing import Optional


class DraftModelWrapper:
    """Lightweight draft model wrapper"""
    
    def __init__(self, model: nn.Module, device: str = "cpu"):
        self.model = model
        self.device = device
        self.model.to(device)
        self.model.eval()
    
    def __call__(self, input_ids: torch.Tensor, attention_mask: Optional[torch.Tensor] = None):
        """Forward pass through draft model"""
        kwargs = {}
        if attention_mask is not None:
            kwargs["attention_mask"] = attention_mask.to(self.device)
        x = input_ids.to(self.device)
        # SOTA: Support both token IDs (Long) and embeddings (Float)
        # If the model is a standard Linear layer (as in tests), it expects Float
        # If it's a Transformer, it often handles Long IDs via an Embedding layer.
        # We explicitly cast to float() if the input is already floating or if it's a Linear layer.
        if isinstance(self.model, nn.Linear):
            x = x.float()
        return self.model(x, **kwargs)
    
    @torch.no_grad()
    def generate_single(self, input_ids: torch.Tensor) -> torch.Tensor:
        """Generate single token"""
        outputs = self(input_ids)
        # Handle both raw tensor and object with .logits
        if hasattr(outputs, 'logits'):
            raw = outputs.logits
        else:
            raw = outputs
        # Handle 2D (batch, vocab) vs 3D (batch, seq, vocab)
        if raw.dim() == 3:
            logits = raw[:, -1, :]
        else:
            logits = raw
        probs = torch.softmax(logits, dim=-1)
        return torch.multinomial(probs, num_samples=1)


class TargetModelWrapper:
    """Full target model wrapper"""
    
    def __init__(self, model: nn.Module, device: str = "cpu"):
        self.model = model
        self.device = device
        self.model.to(device)
        self.model.eval()
    
    def __call__(self, input_ids: torch.Tensor, attention_mask: Optional[torch.Tensor] = None):
        """Forward pass through target model"""
        kwargs = {}
        if attention_mask is not None:
            kwargs["attention_mask"] = attention_mask.to(self.device)
        x = input_ids.to(self.device)
        if isinstance(self.model, nn.Linear):
            x = x.float()
        return self.model(x, **kwargs)
    
    @torch.no_grad() 
    def get_logits(self, input_ids: torch.Tensor) -> torch.Tensor:
        """Get logits for input sequence"""
        outputs = self(input_ids)
        # Handle both raw tensor and object with .logits
        if hasattr(outputs, 'logits'):
            return outputs.logits
        return outputs.unsqueeze(0) if outputs.dim() == 2 else outputs
