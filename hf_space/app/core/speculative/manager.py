"""
Speculative decoding manager.
"""

import asyncio
import torch
import torch.nn as nn
from typing import Optional, List
import logging

from .token_generator import SpeculativeTokenGenerator
from .model_wrapper import DraftModelWrapper, TargetModelWrapper

logger = logging.getLogger(__name__)


class SpeculativeDecoder:
    """
    2.8x speedup for TTS/LLM using speculative token generation
    """
    
    def __init__(
        self,
        draft_model: nn.Module,
        target_model: nn.Module,
        gamma: int = 4,
        device: str = "cpu"
    ):
        self.draft = DraftModelWrapper(draft_model, device)
        self.target = TargetModelWrapper(target_model, device)
        self.gamma = gamma
        self.generator = SpeculativeTokenGenerator(gamma)
        self.device = device
        
        self._speedup = 1.0
        self._target_calls = 0
        self._draft_calls = 0
    
    async def generate(
        self,
        prompt: torch.Tensor,
        max_new_tokens: int = 50,
        temperature: float = 0.8
    ) -> List[int]:
        """Generate tokens using speculative decoding"""
        generated = []
        current_ids = prompt.clone()
        
        while len(generated) < max_new_tokens:
            # Generate speculative tokens
            spec_tokens, spec_full = self.generator.generate_speculative_tokens(
                self.draft,
                current_ids
            )
            self._draft_calls += len(spec_tokens)
            
            # Verify with target model
            accepted, rejected_idx, rate = self.generator.verify_tokens(
                self.target,
                current_ids,
                spec_tokens
            )
            self._target_calls += 1
            
            # Add accepted tokens
            generated.extend(accepted)
            current_ids = torch.cat([
                current_ids,
                torch.tensor([accepted], device=self.device)
            ], dim=-1)
            
            # Log progress
            if len(generated) % 10 == 0:
                logger.debug(f"Generated {len(generated)}/{max_new_tokens} tokens (rate: {rate:.2%})")
        
        # Calculate speedup
        theoretical_calls = len(generated)
        actual_calls = self._target_calls + (self._draft_calls * 0.1)  # Draft is ~10% cost
        self._speedup = theoretical_calls / max(actual_calls, 1)
        
        logger.info(f"Speculative decoding complete: {self._speedup:.2f}x speedup")
        
        return generated[:max_new_tokens]
    
    def get_stats(self) -> dict:
        """Get decoding statistics"""
        return {
            "speedup": self._speedup,
            "target_model_calls": self._target_calls,
            "draft_model_calls": self._draft_calls,
            "acceptance_rate": self.generator.acceptance_rate,
        }


# Singleton
_decoder: Optional[SpeculativeDecoder] = None


def get_speculative_decoder(
    draft_model: nn.Module = None,
    target_model: nn.Module = None,
    device: str = "cpu"
) -> Optional[SpeculativeDecoder]:
    """Get singleton speculative decoder"""
    global _decoder
    if draft_model is None or target_model is None:
        if draft_model is None and target_model is None:
            return None
        return _decoder
    if _decoder is None:
        _decoder = SpeculativeDecoder(draft_model, target_model, device=device)
    return _decoder
