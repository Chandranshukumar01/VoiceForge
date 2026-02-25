"""
Speculative token generation.
"""

import torch
from typing import List, Optional, Tuple


class SpeculativeTokenGenerator:
    """Generate tokens speculatively for faster decoding"""
    
    def __init__(self, gamma: int = 4):
        self.gamma = gamma  # Number of tokens to speculate
        self.acceptance_rate = 0.0
        self.total_attempts = 0
        self.successful_attempts = 0
    
    def generate_speculative_tokens(
        self,
        draft_model,
        input_ids: torch.Tensor,
        attention_mask: Optional[torch.Tensor] = None
    ) -> Tuple[torch.Tensor, torch.Tensor]:
        """Generate gamma speculative tokens from draft model"""
        speculated_ids = []
        current_ids = input_ids.clone()
        
        with torch.no_grad():
            for _ in range(self.gamma):
                # Get logits from draft model
                outputs = draft_model(current_ids, attention_mask=attention_mask)
                
                # SOTA: Handle both raw logits and CausalLMOutput objects
                if hasattr(outputs, 'logits'):
                    logits = outputs.logits[:, -1, :]
                else:
                    logits = outputs[:, -1, :]
                
                # Sample next token
                probs = torch.softmax(logits / 0.8, dim=-1)  # Temperature = 0.8
                next_token = torch.multinomial(probs, num_samples=1)
                
                speculated_ids.append(next_token.item())
                current_ids = torch.cat([current_ids, next_token], dim=-1)
                
                # Extend attention mask
                if attention_mask is not None:
                    attention_mask = torch.cat([
                        attention_mask,
                        torch.ones((1, 1), device=attention_mask.device)
                    ], dim=-1)
        
        return torch.tensor(speculated_ids, device=input_ids.device).long(), current_ids
    
    def verify_tokens(
        self,
        target_model,
        input_ids: torch.Tensor,
        speculated_ids: torch.Tensor,
        attention_mask: Optional[torch.Tensor] = None
    ) -> Tuple[List[int], int, float]:
        """
        Verify speculated tokens with target model
        Returns: (accepted_tokens, first_rejected_index, acceptance_rate)
        """
        batch_size = input_ids.shape[0]
        
        # Prepare input with all speculated tokens
        full_input = torch.cat([input_ids, speculated_ids.unsqueeze(0)], dim=-1)
        
        with torch.no_grad():
            outputs = target_model(full_input, attention_mask=attention_mask)
            
            # SOTA: Handle object vs raw tensor
            if hasattr(outputs, 'logits'):
                logits = outputs.logits
            else:
                logits = outputs
        
        # Check each speculated token
        accepted = []
        first_rejected = len(speculated_ids)
        
        for i, spec_token in enumerate(speculated_ids):
            # Get target distribution for position i
            target_dist = torch.softmax(logits[0, input_ids.shape[1] + i - 1, :], dim=-1)
            
            # Get draft distribution (simplified - in practice would store from generation)
            # For now, accept if target probability > threshold
            if target_dist[spec_token] > 0.1:  # Simple threshold
                accepted.append(spec_token.item())
            else:
                first_rejected = i
                break
        
        # Sample from target distribution at rejection point
        if first_rejected < len(speculated_ids):
            target_dist = torch.softmax(logits[0, input_ids.shape[1] + first_rejected - 1, :], dim=-1)
            corrected_token = torch.multinomial(target_dist, num_samples=1)
            accepted.append(corrected_token.item())
        
        # Update stats
        self.total_attempts += len(speculated_ids)
        self.successful_attempts += len(accepted)
        self.acceptance_rate = self.successful_attempts / max(self.total_attempts, 1)
        
        return accepted, first_rejected, self.acceptance_rate
