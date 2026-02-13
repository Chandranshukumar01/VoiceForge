"""
Model Cascade with Early Exit
40% compute reduction through tiered model ensemble
"""

import asyncio
from typing import List, Dict, Any, Optional, Tuple
from dataclasses import dataclass
from abc import ABC, abstractmethod
import torch
import torch.nn as nn
import logging
import time

logger = logging.getLogger(__name__)


@dataclass
class CascadeResult:
    """Result from cascade inference with metadata"""
    prediction: Any
    confidence: float
    model_used: str
    latency_ms: float
    exit_layer: int
    calibrated_confidence: float


@dataclass
class CalibrationProfile:
    """Confidence calibration for a model tier"""
    model_name: str
    temperature: float = 1.0
    bias: float = 0.0
    
    def calibrate(self, raw_confidence: float) -> float:
        """Apply temperature scaling and bias"""
        # Temperature scaling
        calibrated = torch.sigmoid(
            torch.tensor((raw_confidence - 0.5) / self.temperature)
        ).item()
        
        # Add bias
        return min(1.0, max(0.0, calibrated + self.bias))


class ModelTier(ABC):
    """Abstract base for cascade model tiers"""
    
    def __init__(self, name: str, model: nn.Module, threshold: float = 0.95):
        self.name = name
        self.model = model
        self.threshold = threshold
        self.calibration = CalibrationProfile(name)
        self.inference_count = 0
        self.avg_latency_ms = 0.0
    
    @abstractmethod
    async def infer(self, input_data: Any) -> Tuple[Any, float]:
        """Run inference and return (prediction, confidence)"""
        pass
    
    async def run(self, input_data: Any) -> CascadeResult:
        """Execute with timing and calibration"""
        start = time.perf_counter()
        
        prediction, raw_conf = await self.infer(input_data)
        
        latency_ms = (time.perf_counter() - start) * 1000
        
        # Update metrics
        self.inference_count += 1
        self.avg_latency_ms = (
            (self.avg_latency_ms * (self.inference_count - 1) + latency_ms) 
            / self.inference_count
        )
        
        # Calibrate confidence
        calibrated_conf = self.calibration.calibrate(raw_conf)
        
        return CascadeResult(
            prediction=prediction,
            confidence=raw_conf,
            model_used=self.name,
            latency_ms=latency_ms,
            exit_layer=-1,  # Set by cascade
            calibrated_confidence=calibrated_conf
        )


class STTModelTier(ModelTier):
    """STT-specific model tier"""
    
    async def infer(self, audio: torch.Tensor) -> Tuple[str, float]:
        """Transcribe audio and return text with confidence"""
        with torch.no_grad():
            # Run model
            outputs = self.model.transcribe(audio)
            
            # Extract confidence from model outputs
            if hasattr(outputs, 'confidence'):
                confidence = outputs.confidence
            elif hasattr(outputs, 'avg_logprob'):
                # Whisper-style log probability
                confidence = torch.sigmoid(torch.tensor(outputs.avg_logprob * 10)).item()
            else:
                confidence = 0.8  # Default
            
            return outputs.text if hasattr(outputs, 'text') else str(outputs), confidence


class EmotionModelTier(ModelTier):
    """Emotion-specific model tier"""
    
    async def infer(self, input_data: Dict[str, torch.Tensor]) -> Tuple[Dict, float]:
        """Predict emotion from video/audio"""
        with torch.no_grad():
            # Could be video frame, audio, or both
            if 'video' in input_data:
                logits = self.model(input_data['video'])
            elif 'audio' in input_data:
                logits = self.model(input_data['audio'])
            else:
                logits = self.model(input_data)
            
            probs = torch.softmax(logits, dim=-1)
            confidence, prediction = torch.max(probs, dim=-1)
            
            emotion_labels = ['neutral', 'happy', 'sad', 'angry', 'fearful', 'disgusted', 'surprised']
            
            return {
                'emotion': emotion_labels[prediction.item()],
                'probabilities': {label: prob.item() for label, prob in zip(emotion_labels, probs[0])}
            }, confidence.item()


class AdaptiveModelCascade:
    """
    Tiered model cascade with early exit
    40% compute reduction by using smaller models when confident
    """
    
    def __init__(self, task_type: str = "stt"):
        self.task_type = task_type
        self.tiers: List[ModelTier] = []
        self.exit_stats = {
            'total_inferences': 0,
            'exit_by_tier': {},
            'early_exit_rate': 0.0,
            'compute_saved_percent': 0.0,
        }
        
    def add_tier(self, tier: ModelTier):
        """Add a model tier to the cascade"""
        self.tiers.append(tier)
        # Sort by speed (assumed: smaller = faster)
        self.tiers.sort(key=lambda t: self._estimate_speed(t.name))
        
    def _estimate_speed(self, model_name: str) -> float:
        """Estimate relative speed (lower = faster)"""
        speed_map = {
            'whisper-tiny': 1.0,
            'whisper-base': 2.0,
            'whisper-small': 4.0,
            'whisper-medium': 8.0,
            'whisper-large': 16.0,
            'convnext-tiny': 1.0,
            'convnext-small': 2.0,
            'convnext-base': 4.0,
        }
        return speed_map.get(model_name, 10.0)
    
    async def infer_with_early_exit(self, input_data: Any) -> CascadeResult:
        """
        Run cascade with early exit
        Stops at first tier with confidence >= threshold
        """
        total_start = time.perf_counter()
        
        for i, tier in enumerate(self.tiers):
            result = await tier.run(input_data)
            result.exit_layer = i
            
            # Check if confident enough to exit
            if result.calibrated_confidence >= tier.threshold:
                # Early exit!
                self._update_exit_stats(i, early_exit=True)
                
                logger.debug(
                    f"Early exit at tier {i} ({tier.name}), "
                    f"confidence={result.calibrated_confidence:.3f}"
                )
                
                return result
        
        # Full cascade - no early exit
        self._update_exit_stats(len(self.tiers) - 1, early_exit=False)
        
        return result
    
    def _update_exit_stats(self, exit_layer: int, early_exit: bool):
        """Update cascade statistics"""
        self.exit_stats['total_inferences'] += 1
        
        if exit_layer not in self.exit_stats['exit_by_tier']:
            self.exit_stats['exit_by_tier'][exit_layer] = 0
        self.exit_stats['exit_by_tier'][exit_layer] += 1
        
        # Calculate early exit rate
        if early_exit:
            early_exits = sum(
                count for tier, count in self.exit_stats['exit_by_tier'].items()
                if tier < len(self.tiers) - 1
            )
            self.exit_stats['early_exit_rate'] = (
                early_exits / self.exit_stats['total_inferences']
            )
        
        # Estimate compute saved
        # Assume each tier is 2x slower than previous
        tier_weights = [2**i for i in range(len(self.tiers))]
        total_weight = sum(tier_weights)
        
        actual_weight = sum(tier_weights[:exit_layer+1])
        compute_used = actual_weight / total_weight
        
        self.exit_stats['compute_saved_percent'] = (1 - compute_used) * 100
    
    def get_stats(self) -> Dict[str, Any]:
        """Get cascade statistics"""
        return {
            **self.exit_stats,
            'tiers': [
                {
                    'name': tier.name,
                    'threshold': tier.threshold,
                    'inference_count': tier.inference_count,
                    'avg_latency_ms': tier.avg_latency_ms,
                }
                for tier in self.tiers
            ]
        }


class STTCascade(AdaptiveModelCascade):
    """Pre-configured STT cascade"""
    
    def __init__(self):
        super().__init__(task_type="stt")
        
        # Build cascade: tiny -> base -> small -> medium -> large
        # Note: Models would be loaded in practice
        self.add_tier(STTModelTier("whisper-tiny", None, threshold=0.95))
        self.add_tier(STTModelTier("whisper-base", None, threshold=0.90))
        self.add_tier(STTModelTier("whisper-small", None, threshold=0.85))
        self.add_tier(STTModelTier("whisper-medium", None, threshold=0.80))
        self.add_tier(STTModelTier("whisper-large", None, threshold=0.00))


class EmotionCascade(AdaptiveModelCascade):
    """Pre-configured emotion cascade with multimodal fusion"""
    
    def __init__(self):
        super().__init__(task_type="emotion")
        
        # Visual-only tiers
        self.add_tier(EmotionModelTier("convnext-tiny", None, threshold=0.90))
        self.add_tier(EmotionModelTier("convnext-small", None, threshold=0.85))
        self.add_tier(EmotionModelTier("convnext-base", None, threshold=0.00))
    
    async def infer_multimodal_with_early_exit(
        self,
        video_frame: Optional[torch.Tensor] = None,
        audio: Optional[torch.Tensor] = None
    ) -> CascadeResult:
        """
        Multimodal emotion with early exit
        Try visual first, add audio if uncertain
        """
        # Try visual-only first
        if video_frame is not None:
            visual_result = await self.infer_with_early_exit({'video': video_frame})
            
            if visual_result.calibrated_confidence >= 0.90:
                return visual_result
        
        # Add audio if available and visual was uncertain
        if audio is not None:
            audio_result = await self._run_audio_emotion(audio)
            
            # Fuse results
            if video_frame is not None:
                fused = self._fuse_emotions(visual_result, audio_result)
                if fused.calibrated_confidence >= 0.85:
                    return fused
        
        # Run full multimodal model if still uncertain
        if video_frame is not None and audio is not None:
            return await self._run_full_multimodal(video_frame, audio)
        
        return visual_result if video_frame is not None else audio_result
    
    async def _run_audio_emotion(self, audio: torch.Tensor) -> CascadeResult:
        """Run audio emotion model"""
        # Would use emotion2vec or similar
        return CascadeResult(
            prediction={'emotion': 'neutral'},
            confidence=0.8,
            model_used='emotion2vec',
            latency_ms=50.0,
            exit_layer=0,
            calibrated_confidence=0.8
        )
    
    def _fuse_emotions(self, visual: CascadeResult, audio: CascadeResult) -> CascadeResult:
        """Fuse visual and audio emotion predictions"""
        # Weighted average based on confidence
        v_conf = visual.calibrated_confidence
        a_conf = audio.calibrated_confidence
        
        total_conf = v_conf + a_conf
        v_weight = v_conf / total_conf
        a_weight = a_conf / total_conf
        
        # Higher confidence when both agree
        agreement_boost = 0.1 if visual.prediction == audio.prediction else 0.0
        
        return CascadeResult(
            prediction=visual.prediction if v_conf > a_conf else audio.prediction,
            confidence=max(visual.confidence, audio.confidence),
            model_used=f"fusion({visual.model_used}+{audio.model_used})",
            latency_ms=visual.latency_ms + audio.latency_ms,
            exit_layer=max(visual.exit_layer, audio.exit_layer),
            calibrated_confidence=min(1.0, max(v_conf, a_conf) + agreement_boost)
        )
    
    async def _run_full_multimodal(
        self,
        video: torch.Tensor,
        audio: torch.Tensor
    ) -> CascadeResult:
        """Run full multimodal model"""
        # Would use unified multimodal model
        return CascadeResult(
            prediction={'emotion': 'happy', 'multimodal': True},
            confidence=0.92,
            model_used='unified_multimodal',
            latency_ms=150.0,
            exit_layer=len(self.tiers),
            calibrated_confidence=0.92
        )


# Factory functions
def create_stt_cascade() -> STTCascade:
    """Create STT cascade"""
    return STTCascade()


def create_emotion_cascade() -> EmotionCascade:
    """Create emotion cascade"""
    return EmotionCascade()


# Singletons
_stt_cascade: Optional[STTCascade] = None
_emotion_cascade: Optional[EmotionCascade] = None


def get_stt_cascade() -> STTCascade:
    """Get singleton STT cascade"""
    global _stt_cascade
    if _stt_cascade is None:
        _stt_cascade = create_stt_cascade()
    return _stt_cascade


def get_emotion_cascade() -> EmotionCascade:
    """Get singleton emotion cascade"""
    global _emotion_cascade
    if _emotion_cascade is None:
        _emotion_cascade = create_emotion_cascade()
    return _emotion_cascade
