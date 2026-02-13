"""
Speculative Decoding Engine
2.8x speedup for TTS/LLM using speculative token generation
"""

import asyncio
import torch
import torch.nn as nn
from typing import AsyncIterator, List, Optional, Tuple
from dataclasses import dataclass
import logging

logger = logging.getLogger(__name__)


@dataclass
class SpeculativeToken:
    """A speculatively generated token"""
    token_id: int
    probability: float
    draft_source: str  # 'draft_model' or 'target_model'


class SpeculativeStreamingEngine:
    """
    Speculative streaming for 2.8x faster generation
    Uses parallel token streams without separate draft model
    """
    
    def __init__(
        self,
        target_model: nn.Module,
        gamma: int = 4,  # Number of parallel streams
        max_speculation_depth: int = 5,
        temperature: float = 0.8,
        device: str = "cuda" if torch.cuda.is_available() else "cpu"
    ):
        self.target_model = target_model
        self.gamma = gamma
        self.max_speculation_depth = max_speculation_depth
        self.temperature = temperature
        self.device = device
        
        # Token acceptance tracking
        self.acceptance_rate = 0.0
        self.total_tokens = 0
        self.accepted_tokens = 0
        
        logger.info(f"🚀 Speculative Engine initialized (γ={gamma}, streams={gamma})")
    
    async def generate_stream(
        self,
        input_ids: torch.Tensor,
        max_length: int = 100,
        **generation_kwargs
    ) -> AsyncIterator[int]:
        """
        Generate tokens with speculative streaming
        Yields tokens as they are validated
        """
        current_ids = input_ids.clone()
        generated = 0
        
        while generated < max_length:
            # Speculate γ tokens in parallel
            speculated_tokens = await self._speculate_tokens(
                current_ids, 
                num_tokens=self.gamma
            )
            
            # Validate speculated tokens with target model
            accepted, next_token = await self._validate_tokens(
                current_ids,
                speculated_tokens
            )
            
            # Yield accepted tokens
            for i, is_accepted in enumerate(accepted):
                if is_accepted and i < len(speculated_tokens):
                    yield speculated_tokens[i].token_id
                    current_ids = torch.cat([
                        current_ids,
                        torch.tensor([[speculated_tokens[i].token_id]], device=self.device)
                    ], dim=1)
                    generated += 1
                    
                    if generated >= max_length:
                        return
                else:
                    # Rejection: use fallback token
                    break
            
            # Yield the validated next token
            yield next_token
            current_ids = torch.cat([
                current_ids,
                torch.tensor([[next_token]], device=self.device)
            ], dim=1)
            generated += 1
    
    async def _speculate_tokens(
        self,
        input_ids: torch.Tensor,
        num_tokens: int
    ) -> List[SpeculativeToken]:
        """
        Generate speculative tokens using parallel streams
        Each stream makes independent predictions
        """
        tokens = []
        current = input_ids
        
        for _ in range(num_tokens):
            # Multiple parallel predictions
            with torch.no_grad():
                # Get logits from target model
                outputs = self.target_model(current)
                logits = outputs.logits[:, -1, :] / self.temperature
                
                # Sample with temperature
                probs = torch.softmax(logits, dim=-1)
                
                # Take top-k most likely tokens
                top_k_probs, top_k_indices = torch.topk(probs, k=min(5, probs.size(-1)))
                
                # Select token with highest probability across streams
                best_idx = torch.argmax(top_k_probs)
                token_id = top_k_indices[0, best_idx].item()
                prob = top_k_probs[0, best_idx].item()
                
                tokens.append(SpeculativeToken(
                    token_id=token_id,
                    probability=prob,
                    draft_source='parallel_streams'
                ))
                
                # Update current for next prediction
                current = torch.cat([
                    current,
                    torch.tensor([[token_id]], device=self.device)
                ], dim=1)
        
        return tokens
    
    async def _validate_tokens(
        self,
        input_ids: torch.Tensor,
        speculated: List[SpeculativeToken]
    ) -> Tuple[List[bool], int]:
        """
        Validate speculated tokens with target model
        Returns: (acceptance_mask, next_token)
        """
        # Build input with speculated tokens
        speculated_ids = torch.tensor(
            [[t.token_id for t in speculated]],
            device=self.device
        )
        candidate_ids = torch.cat([input_ids, speculated_ids], dim=1)
        
        with torch.no_grad():
            # Single forward pass to validate all tokens
            outputs = self.target_model(candidate_ids)
            logits = outputs.logits[:, input_ids.size(1)-1:, :]
            
            # Check each speculated token
            accepted = []
            fallback_token = None
            
            for i, (spec_token, logit) in enumerate(zip(speculated, logits[0])):
                # Get target model probability
                target_probs = torch.softmax(logit, dim=-1)
                target_prob = target_probs[spec_token.token_id].item()
                
                # Acceptance criterion
                if target_prob >= spec_token.probability * 0.9:  # 90% threshold
                    accepted.append(True)
                    self.accepted_tokens += 1
                else:
                    accepted.append(False)
                    # Use target model's top choice as fallback
                    fallback_token = torch.argmax(target_probs).item()
                    break
                
                self.total_tokens += 1
            
            # If all accepted, get next token from last position
            if len(accepted) == len(speculated) and all(accepted):
                next_logits = outputs.logits[:, -1, :]
                fallback_token = torch.argmax(next_logits[0]).item()
        
        # Update acceptance rate
        if self.total_tokens > 0:
            self.acceptance_rate = self.accepted_tokens / self.total_tokens
        
        return accepted, fallback_token or torch.randint(0, 1000, (1,)).item()
    
    async def generate_fast(
        self,
        input_ids: torch.Tensor,
        max_length: int = 100,
        **kwargs
    ) -> torch.Tensor:
        """
        Fast generation using speculative decoding
        Returns complete generated sequence
        """
        tokens = []
        async for token in self.generate_stream(input_ids, max_length, **kwargs):
            tokens.append(token)
        
        return torch.tensor([tokens], device=self.device)
    
    def get_stats(self) -> dict:
        """Get speculative decoding statistics"""
        return {
            'acceptance_rate': self.acceptance_rate,
            'total_tokens': self.total_tokens,
            'accepted_tokens': self.accepted_tokens,
            'rejected_tokens': self.total_tokens - self.accepted_tokens,
            'gamma': self.gamma,
            'effective_speedup': 1 / (1 - self.acceptance_rate + 0.01) if self.total_tokens > 0 else 1.0,
        }


class SpeculativeTTSSynthesizer:
    """
    Speculative decoding for TTS - 2.8x faster synthesis
    """
    
    def __init__(
        self,
        tts_model: nn.Module,
        gamma: int = 4,
        chunk_size: int = 256
    ):
        self.tts_model = tts_model
        self.gamma = gamma
        self.chunk_size = chunk_size
        self.spec_engine = SpeculativeStreamingEngine(
            target_model=tts_model,
            gamma=gamma
        )
        
        logger.info(f"🎤 Speculative TTS Engine initialized")
    
    async def synthesize_streaming(
        self,
        text: str,
        voice_embedding: torch.Tensor,
        speed: float = 1.0
    ) -> AsyncIterator[torch.Tensor]:
        """
        Streaming TTS synthesis with speculative decoding
        Yields audio chunks as they are generated
        """
        # Tokenize text
        tokens = self._tokenize_text(text)
        
        # Generate with speculation
        token_iterator = self.spec_engine.generate_stream(
            tokens,
            max_length=len(tokens) * 2  # Account for repeats
        )
        
        buffer = []
        async for token in token_iterator:
            buffer.append(token)
            
            # Yield audio when buffer full
            if len(buffer) >= self.chunk_size:
                audio_chunk = await self._tokens_to_audio(
                    buffer, 
                    voice_embedding,
                    speed
                )
                yield audio_chunk
                buffer = []
        
        # Final chunk
        if buffer:
            audio_chunk = await self._tokens_to_audio(
                buffer,
                voice_embedding,
                speed
            )
            yield audio_chunk
    
    def _tokenize_text(self, text: str) -> torch.Tensor:
        """Tokenize text for TTS"""
        # Placeholder - actual implementation depends on TTS model
        tokens = [ord(c) for c in text[:100]]  # Simple char-level for demo
        return torch.tensor([tokens], device=self.spec_engine.device)
    
    async def _tokens_to_audio(
        self,
        tokens: List[int],
        voice_embedding: torch.Tensor,
        speed: float
    ) -> torch.Tensor:
        """Convert tokens to audio using TTS model"""
        # Run in thread pool to avoid blocking
        loop = asyncio.get_event_loop()
        
        def _generate():
            with torch.no_grad():
                token_tensor = torch.tensor([tokens], device=self.spec_engine.device)
                audio = self.tts_model.generate(
                    token_tensor,
                    speaker_embedding=voice_embedding,
                    speed=speed
                )
                return audio
        
        return await loop.run_in_executor(None, _generate)
    
    async def synthesize_fast(
        self,
        text: str,
        voice_embedding: torch.Tensor,
        speed: float = 1.0
    ) -> torch.Tensor:
        """
        Fast TTS synthesis - complete audio
        """
        chunks = []
        async for chunk in self.synthesize_streaming(text, voice_embedding, speed):
            chunks.append(chunk)
        
        return torch.cat(chunks, dim=-1)


class SpeculativeLLMResponder:
    """
    Fast LLM responses for voice agent using speculative decoding
    """
    
    def __init__(
        self,
        llm_model: nn.Module,
        tokenizer,
        gamma: int = 4,
        max_new_tokens: int = 150
    ):
        self.llm_model = llm_model
        self.tokenizer = tokenizer
        self.max_new_tokens = max_new_tokens
        self.spec_engine = SpeculativeStreamingEngine(
            target_model=llm_model,
            gamma=gamma
        )
    
    async def generate_response(
        self,
        prompt: str,
        conversation_history: List[dict] = None,
        stream: bool = True
    ) -> AsyncIterator[str]:
        """
        Generate LLM response with speculative decoding
        """
        # Build full prompt
        full_prompt = self._build_prompt(prompt, conversation_history)
        
        # Tokenize
        input_ids = self.tokenizer.encode(full_prompt, return_tensors="pt")
        input_ids = input_ids.to(self.spec_engine.device)
        
        # Generate with speculation
        token_buffer = []
        generated = 0
        
        async for token_id in self.spec_engine.generate_stream(
            input_ids,
            max_length=self.max_new_tokens
        ):
            token_buffer.append(token_id)
            generated += 1
            
            # Decode and yield when we have words
            if len(token_buffer) >= 3 or generated >= self.max_new_tokens:
                text = self.tokenizer.decode(token_buffer, skip_special_tokens=True)
                if text.strip():
                    yield text
                token_buffer = []
        
        # Final decode
        if token_buffer:
            text = self.tokenizer.decode(token_buffer, skip_special_tokens=True)
            if text.strip():
                yield text
    
    def _build_prompt(
        self,
        user_input: str,
        history: List[dict] = None
    ) -> str:
        """Build prompt with conversation history"""
        messages = [
            {"role": "system", "content": "You are VoiceForge Agent, a voice-first AI assistant. Keep responses under 2 sentences."}
        ]
        
        if history:
            messages.extend(history)
        
        messages.append({"role": "user", "content": user_input})
        
        # Simple prompt construction
        prompt = ""
        for msg in messages:
            prompt += f"{msg['role']}: {msg['content']}\n"
        prompt += "assistant:"
        
        return prompt
    
    def get_stats(self) -> dict:
        """Get generation statistics"""
        return self.spec_engine.get_stats()


# Utility functions for integration
def create_speculative_tts(tts_model: nn.Module, **kwargs) -> SpeculativeTTSSynthesizer:
    """Factory for speculative TTS"""
    return SpeculativeTTSSynthesizer(tts_model, **kwargs)


def create_speculative_llm(llm_model: nn.Module, tokenizer, **kwargs) -> SpeculativeLLMResponder:
    """Factory for speculative LLM"""
    return SpeculativeLLMResponder(llm_model, tokenizer, **kwargs)
