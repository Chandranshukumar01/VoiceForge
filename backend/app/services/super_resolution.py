"""
BAE-Net Audio Super-Resolution Service
Bandwidth Extension Neural Network for 16kHz → 48kHz upsampling
"""

import torch
import torch.nn as nn
import torch.nn.functional as F
import numpy as np
import logging
from typing import Optional, Tuple, Union
from pathlib import Path
import asyncio

logger = logging.getLogger(__name__)


class ResidualBlock(nn.Module):
    """Residual block for BAE-Net"""
    
    def __init__(self, channels: int, kernel_size: int = 3):
        super().__init__()
        padding = kernel_size // 2
        
        self.conv1 = nn.Conv1d(channels, channels, kernel_size, padding=padding)
        self.bn1 = nn.BatchNorm1d(channels)
        self.conv2 = nn.Conv1d(channels, channels, kernel_size, padding=padding)
        self.bn2 = nn.BatchNorm1d(channels)
        
    def forward(self, x):
        residual = x
        x = F.relu(self.bn1(self.conv1(x)))
        x = self.bn2(self.conv2(x))
        x += residual
        return F.relu(x)


class BAE_Net(nn.Module):
    """
    BAE-Net: Bandwidth Extension Neural Network
    Upsamples 16kHz audio to 48kHz (3x upsampling)
    """
    
    def __init__(
        self,
        input_channels: int = 1,
        hidden_channels: int = 64,
        num_residual_blocks: int = 6,
        upsample_factor: int = 3
    ):
        super().__init__()
        
        self.upsample_factor = upsample_factor
        
        # Initial convolution
        self.input_conv = nn.Conv1d(
            input_channels, 
            hidden_channels, 
            kernel_size=7, 
            padding=3
        )
        
        # Residual blocks
        self.residual_blocks = nn.ModuleList([
            ResidualBlock(hidden_channels) for _ in range(num_residual_blocks)
        ])
        
        # Upsampling layers
        self.upsample_layers = nn.ModuleList()
        current_channels = hidden_channels
        
        for i in range(int(np.log2(upsample_factor))):
            out_channels = hidden_channels if i < int(np.log2(upsample_factor)) - 1 else hidden_channels // 2
            self.upsample_layers.append(
                nn.ConvTranspose1d(
                    current_channels,
                    out_channels,
                    kernel_size=4,
                    stride=2,
                    padding=1
                )
            )
            current_channels = out_channels
        
        # Final output layer
        self.output_conv = nn.Conv1d(
            current_channels,
            input_channels,
            kernel_size=7,
            padding=3
        )
        
    def forward(self, x):
        """
        Forward pass
        Args:
            x: Input audio [batch, channels, samples] at 16kHz
        Returns:
            Upsampled audio [batch, channels, samples*3] at 48kHz
        """
        # Initial convolution
        x = F.relu(self.input_conv(x))
        
        # Residual blocks
        for block in self.residual_blocks:
            x = block(x)
        
        # Upsampling
        for layer in self.upsample_layers:
            x = F.relu(layer(x))
        
        # Final convolution
        x = torch.tanh(self.output_conv(x))
        
        return x


class SuperResolutionService:
    """
    Audio Super-Resolution Service using BAE-Net
    Enhances audio quality by upsampling from 16kHz to 48kHz
    """
    
    def __init__(
        self,
        model_path: Optional[str] = None,
        device: str = "auto",
        chunk_duration: float = 4.0  # Process 4-second chunks
    ):
        self.device = self._get_device(device)
        self.chunk_duration = chunk_duration
        self.model: Optional[BAE_Net] = None
        self.model_path = model_path or "models/baenet_16to48khz.pth"
        
        self._load_model()
        
    def _get_device(self, device: str) -> torch.device:
        """Determine compute device"""
        if device == "auto":
            if torch.cuda.is_available():
                return torch.device("cuda")
            elif torch.backends.mps.is_available():
                return torch.device("mps")
            else:
                return torch.device("cpu")
        return torch.device(device)
    
    def _load_model(self):
        """Load BAE-Net model weights"""
        try:
            self.model = BAE_Net(
                input_channels=1,
                hidden_channels=64,
                num_residual_blocks=6,
                upsample_factor=3
            )
            
            # Load weights if available
            model_file = Path(self.model_path)
            if model_file.exists():
                state_dict = torch.load(model_file, map_location=self.device)
                self.model.load_state_dict(state_dict)
                logger.info(f"✅ BAE-Net model loaded from {self.model_path}")
            else:
                logger.warning(f"⚠️ BAE-Net weights not found at {self.model_path}, using random init")
            
            self.model.to(self.device)
            self.model.eval()
            
        except Exception as e:
            logger.error(f"❌ Failed to load BAE-Net model: {e}")
            self.model = None
    
    def preprocess(self, audio: np.ndarray, sample_rate: int) -> torch.Tensor:
        """
        Preprocess audio for super-resolution
        Args:
            audio: Input audio array (any sample rate)
            sample_rate: Current sample rate
        Returns:
            Preprocessed tensor at 16kHz
        """
        # Resample to 16kHz if needed
        if sample_rate != 16000:
            # Simple resampling using linear interpolation
            target_length = int(len(audio) * 16000 / sample_rate)
            indices = np.linspace(0, len(audio) - 1, target_length)
            audio = np.interp(indices, np.arange(len(audio)), audio)
        
        # Normalize to [-1, 1]
        audio = audio.astype(np.float32)
        if audio.max() > 1.0 or audio.min() < -1.0:
            audio = audio / np.abs(audio).max()
        
        # Convert to tensor [1, 1, samples]
        tensor = torch.from_numpy(audio).unsqueeze(0).unsqueeze(0)
        
        return tensor.to(self.device)
    
    def postprocess(self, tensor: torch.Tensor) -> np.ndarray:
        """
        Postprocess model output to audio array
        Args:
            tensor: Model output [1, 1, samples]
        Returns:
            Audio array at 48kHz
        """
        # Move to CPU and convert to numpy
        audio = tensor.squeeze().cpu().numpy()
        
        # Ensure correct range
        audio = np.clip(audio, -1.0, 1.0)
        
        return audio
    
    async def upsample(
        self, 
        audio: np.ndarray, 
        sample_rate: int = 16000,
        batch_size: int = 1
    ) -> Tuple[np.ndarray, int]:
        """
        Upsample audio from input rate to 48kHz
        Args:
            audio: Input audio array
            sample_rate: Input sample rate (typically 16000)
            batch_size: Processing batch size
        Returns:
            Tuple of (upsampled_audio, new_sample_rate)
        """
        if self.model is None:
            logger.error("BAE-Net model not loaded, returning original audio")
            return audio, sample_rate
        
        try:
            # Preprocess
            input_tensor = self.preprocess(audio, sample_rate)
            
            # Process in chunks if audio is long
            chunk_samples = int(self.chunk_duration * 16000)
            total_samples = input_tensor.shape[-1]
            
            if total_samples <= chunk_samples:
                # Process entire audio at once
                with torch.no_grad():
                    output_tensor = self.model(input_tensor)
            else:
                # Process in overlapping chunks
                output_chunks = []
                overlap_samples = 1600  # 100ms overlap
                
                for start in range(0, total_samples, chunk_samples - overlap_samples):
                    end = min(start + chunk_samples, total_samples)
                    chunk = input_tensor[..., start:end]
                    
                    with torch.no_grad():
                        upsampled_chunk = self.model(chunk)
                    
                    # Remove overlap if not first chunk
                    if output_chunks and upsampled_chunk.shape[-1] > overlap_samples * 3:
                        upsampled_chunk = upsampled_chunk[..., overlap_samples * 3:]
                    
                    output_chunks.append(upsampled_chunk)
                
                # Concatenate chunks
                output_tensor = torch.cat(output_chunks, dim=-1)
            
            # Postprocess
            upsampled_audio = self.postprocess(output_tensor)
            
            logger.info(f"✅ Super-resolution complete: {len(audio)} samples @ {sample_rate}Hz → "
                       f"{len(upsampled_audio)} samples @ 48000Hz")
            
            return upsampled_audio, 48000
            
        except Exception as e:
            logger.error(f"❌ Super-resolution failed: {e}")
            return audio, sample_rate
    
    async def enhance_voice(
        self, 
        audio: np.ndarray, 
        sample_rate: int = 16000,
        noise_reduction: bool = True
    ) -> Tuple[np.ndarray, int]:
        """
        Full voice enhancement pipeline
        Args:
            audio: Input audio
            sample_rate: Input sample rate
            noise_reduction: Apply noise reduction before upsampling
        Returns:
            Enhanced audio at 48kHz
        """
        # Step 1: Optional noise reduction
        if noise_reduction:
            audio = await self._noise_reduction(audio)
        
        # Step 2: Super-resolution upsampling
        enhanced, new_sr = await self.upsample(audio, sample_rate)
        
        return enhanced, new_sr
    
    async def _noise_reduction(self, audio: np.ndarray) -> np.ndarray:
        """
        Simple noise reduction using spectral gating
        (Placeholder - integrate with actual noise reduction model)
        """
        # For now, return original audio
        # TODO: Integrate with Demucs or similar noise reduction
        return audio
    
    def get_model_info(self) -> dict:
        """Get model information"""
        if self.model is None:
            return {"error": "Model not loaded"}
        
        total_params = sum(p.numel() for p in self.model.parameters())
        trainable_params = sum(p.numel() for p in self.model.parameters() if p.requires_grad)
        
        return {
            "model": "BAE-Net",
            "input_sample_rate": 16000,
            "output_sample_rate": 48000,
            "upsample_factor": 3,
            "total_parameters": total_params,
            "trainable_parameters": trainable_params,
            "model_size_mb": total_params * 4 / (1024 * 1024),  # Assuming float32
            "device": str(self.device),
            "chunk_duration": self.chunk_duration,
        }


# Singleton
_sr_service: Optional[SuperResolutionService] = None


def get_super_resolution_service(
    model_path: Optional[str] = None,
    device: str = "auto"
) -> SuperResolutionService:
    """Get singleton super-resolution service"""
    global _sr_service
    if _sr_service is None:
        _sr_service = SuperResolutionService(model_path=model_path, device=device)
    return _sr_service
