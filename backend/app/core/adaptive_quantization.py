"""
Adaptive Quantization Manager
Auto-selects optimal quantization (GGUF/GPTQ/AWQ) based on hardware
"""

import os
import sys
import psutil
import torch
import torch.nn as nn
from typing import Dict, Any, Optional, Tuple
from enum import Enum
from dataclasses import dataclass
import logging

logger = logging.getLogger(__name__)


class QuantizationFormat(Enum):
    """Supported quantization formats"""
    AWQ = "awq"           # Best for GPU, 1.7x speedup
    GPTQ = "gptq"         # Good balance
    GGUF = "gguf"         # Best for CPU, 200% energy efficient
    FP16 = "fp16"         # Half precision
    BF16 = "bf16"         # BFloat16
    INT8 = "int8"         # INT8 dynamic


@dataclass
class QuantizationProfile:
    """Quantization profile for a hardware tier"""
    format: QuantizationFormat
    bits: int
    group_size: Optional[int] = None
    backend: str = "auto"
    desc_act: bool = False  # GPTQ activation order
    qtype: Optional[str] = None  # GGUF specific


class HardwareProfiler:
    """Detect and profile hardware capabilities"""
    
    def __init__(self):
        self.profile = self._detect_hardware()
        logger.info(f"🔧 Hardware profile: {self.profile}")
    
    def _detect_hardware(self) -> str:
        """Detect hardware tier"""
        # Check GPU
        if torch.cuda.is_available():
            gpu_props = torch.cuda.get_device_properties(0)
            gpu_mem_gb = gpu_props.total_memory / (1024**3)
            gpu_name = gpu_props.name
            
            # High-end GPU
            if gpu_mem_gb >= 16 or "RTX 4090" in gpu_name or "RTX 3090" in gpu_name:
                return "high_end_gpu"
            
            # Mid-range GPU
            elif gpu_mem_gb >= 8 or "RTX 3070" in gpu_name or "RTX 4060" in gpu_name:
                return "mid_gpu"
            
            # Low-end GPU
            else:
                return "low_gpu"
        
        # CPU-only
        ram_gb = psutil.virtual_memory().total / (1024**3)
        cpu_count = psutil.cpu_count(logical=False)
        
        if ram_gb >= 32 and cpu_count >= 8:
            return "cpu_optimized"
        elif ram_gb >= 16:
            return "cpu_standard"
        else:
            return "edge_device"
    
    def get_profile(self) -> str:
        return self.profile
    
    def get_specs(self) -> Dict[str, Any]:
        """Get detailed hardware specs"""
        specs = {
            'profile': self.profile,
            'cpu_count': psutil.cpu_count(),
            'ram_gb': psutil.virtual_memory().total / (1024**3),
        }
        
        if torch.cuda.is_available():
            specs['gpu_name'] = torch.cuda.get_device_name(0)
            specs['gpu_memory_gb'] = torch.cuda.get_device_properties(0).total_memory / (1024**3)
            specs['cuda_version'] = torch.version.cuda
        
        return specs


class AdaptiveQuantizationManager:
    """
    Manages adaptive quantization based on hardware profile
    Automatically selects best quantization format
    """
    
    # Optimal profiles per hardware tier
    PROFILES = {
        "high_end_gpu": QuantizationProfile(
            format=QuantizationFormat.AWQ,
            bits=4,
            group_size=128,
            backend="vllm",  # PagedAttention
        ),
        "mid_gpu": QuantizationProfile(
            format=QuantizationFormat.GPTQ,
            bits=4,
            group_size=128,
            desc_act=True,
            backend="exllamav2",
        ),
        "low_gpu": QuantizationProfile(
            format=QuantizationFormat.GGUF,
            bits=4,
            qtype="Q4_K_M",  # 92% quality retention
            backend="llama-cpp",
        ),
        "cpu_optimized": QuantizationProfile(
            format=QuantizationFormat.INT8,
            bits=8,
            backend="onnxruntime", # SOTA: Focus on ONNX for CPU
        ),
        "cpu_standard": QuantizationProfile(
            format=QuantizationFormat.GGUF,
            bits=4,
            qtype="Q5_K_S",
            backend="llama-cpp",
        ),
        "edge_device": QuantizationProfile(
            format=QuantizationFormat.GGUF,
            bits=4,
            qtype="Q4_K_M",
            backend="llama-cpp",
        ),
    }
    
    def __init__(self, hardware_profiler: Optional[HardwareProfiler] = None):
        self.hardware = hardware_profiler or HardwareProfiler()
        self.profile = self.PROFILES.get(
            self.hardware.get_profile(),
            self.PROFILES["cpu_standard"]
        )
        self.loaded_models: Dict[str, Any] = {}
        
        logger.info(f"📦 Quantization: {self.profile.format.value} {self.profile.bits}bit ({self.hardware.get_profile()})")
    
    def get_quantization_config(self) -> QuantizationProfile:
        """Get current quantization configuration"""
        return self.profile
    
    async def load_model(
        self,
        model_name: str,
        model_path: Optional[str] = None,
        task_type: str = "general"
    ) -> nn.Module:
        """
        Load model with optimal quantization
        """
        cache_key = f"{model_name}_{self.profile.format.value}"
        
        if cache_key in self.loaded_models:
            return self.loaded_models[cache_key]
        
        # Load based on format
        if self.profile.format == QuantizationFormat.GGUF:
            model = await self._load_gguf(model_name, model_path)
        elif self.profile.format == QuantizationFormat.AWQ:
            model = await self._load_awq(model_name, model_path)
        elif self.profile.format == QuantizationFormat.GPTQ:
            model = await self._load_gptq(model_name, model_path)
        else:
            model = await self._load_standard(model_name, model_path)
        
        self.loaded_models[cache_key] = model
        return model
    
    async def _load_gguf(self, model_name: str, model_path: Optional[str] = None):
        """Load GGUF quantized model with mmap"""
        try:
            from llama_cpp import Llama
            
            # Construct model path
            if model_path is None:
                qtype = self.profile.qtype or "Q4_K_M"
                model_path = f"models/{model_name}.{qtype}.gguf"
            
            # Load with optimal settings
            model = Llama(
                model_path=model_path,
                n_threads=psutil.cpu_count(logical=False),
                use_mmap=True,        # Zero-copy loading
                use_mlock=False,     # Allow swapping
                verbose=False,
                n_gpu_layers=0 if "cpu" in self.hardware.get_profile() else 35,
            )
            
            logger.info(f"Loaded GGUF model: {model_path}")
            return model
            
        except Exception as e:
            logger.error(f"Failed to load GGUF: {e}")
            # Fallback to standard
            return await self._load_standard(model_name, model_path)
    
    async def _load_awq(self, model_name: str, model_path: Optional[str] = None):
        """Load AWQ quantized model"""
        try:
            from awq import AutoAWQForCausalLM
            from transformers import AutoTokenizer
            
            if model_path is None:
                model_path = f"models/{model_name}-awq"
            
            model = AutoAWQForCausalLM.from_quantized(
                model_path,
                fuse_layers=True,
                use_exllama=True,
            )
            
            logger.info(f"Loaded AWQ model: {model_path}")
            return model
            
        except Exception as e:
            logger.error(f"Failed to load AWQ: {e}")
            return await self._load_gptq(model_name, model_path)
    
    async def _load_gptq(self, model_name: str, model_path: Optional[str] = None):
        """Load GPTQ quantized model"""
        try:
            from auto_gptq import AutoGPTQForCausalLM
            from transformers import AutoTokenizer
            
            if model_path is None:
                model_path = f"models/{model_name}-gptq"
            
            model = AutoGPTQForCausalLM.from_quantized(
                model_path,
                device_map="auto",
                use_triton=True,
            )
            
            logger.info(f"Loaded GPTQ model: {model_path}")
            return model
            
        except Exception as e:
            logger.error(f"Failed to load GPTQ: {e}")
            return await self._load_standard(model_name, model_path)
    
    async def _load_standard(self, model_name: str, model_path: Optional[str] = None):
        """Load standard FP16/BF16 model"""
        try:
            from transformers import AutoModelForCausalLM
            
            if model_path is None:
                model_path = f"models/{model_name}"
            
            model = AutoModelForCausalLM.from_pretrained(
                model_path,
                torch_dtype=torch.float16 if self.profile.format == QuantizationFormat.FP16 else torch.bfloat16,
                device_map="auto",
            )
            
            logger.info(f"Loaded standard model: {model_path}")
            return model
            
        except Exception as e:
            logger.error(f"Failed to load standard model: {e}")
            raise
    
    def quantize_model(
        self,
        model: nn.Module,
        output_path: str,
        calibration_data: Optional[list] = None
    ) -> str:
        """
        Quantize a model to the optimal format
        """
        if self.profile.format == QuantizationFormat.GGUF:
            return self._quantize_gguf(model, output_path, calibration_data)
        elif self.profile.format == QuantizationFormat.AWQ:
            return self._quantize_awq(model, output_path, calibration_data)
        elif self.profile.format == QuantizationFormat.GPTQ:
            return self._quantize_gptq(model, output_path, calibration_data)
        elif self.profile.format == QuantizationFormat.INT8:
            raise ValueError(f"Quantization not supported for {self.profile.format}")
        else:
            raise ValueError(f"Quantization not supported for {self.profile.format}")
    
    def _quantize_gguf(
        self,
        model: nn.Module,
        output_path: str,
        calibration_data: Optional[list] = None
    ) -> str:
        """Quantize to GGUF format"""
        logger.info(f"Quantizing to GGUF ({self.profile.qtype}): {output_path}")
        
        # This would use llama.cpp convert script
        # For now, return path as-is
        return output_path
    
    def _quantize_awq(
        self,
        model: nn.Module,
        output_path: str,
        calibration_data: Optional[list] = None
    ) -> str:
        """Quantize to AWQ format"""
        logger.info(f"Quantizing to AWQ: {output_path}")
        
        # This would use AWQ quantizer
        return output_path
    
    def _quantize_gptq(
        self,
        model: nn.Module,
        output_path: str,
        calibration_data: Optional[list] = None
    ) -> str:
        """Quantize to GPTQ format"""
        logger.info(f"Quantizing to GPTQ: {output_path}")
        
        # This would use AutoGPTQ
        return output_path
    
    def get_model_memory_usage(self, model: nn.Module) -> Dict[str, float]:
        """Get memory usage statistics for loaded model"""
        param_size = sum(p.numel() * p.element_size() for p in model.parameters())
        buffer_size = sum(b.numel() * b.element_size() for b in model.buffers())
        
        total_mb = (param_size + buffer_size) / (1024**2)
        
        return {
            'parameters_mb': param_size / (1024**2),
            'buffers_mb': buffer_size / (1024**2),
            'total_mb': total_mb,
            'quantization': self.profile.format.value.lower(),
            'bits': self.profile.bits,
        }
    
    def get_stats(self) -> Dict[str, Any]:
        """Get quantization manager statistics"""
        return {
            'hardware_profile': self.hardware.get_profile(),
            'hardware_specs': self.hardware.get_specs(),
            'quantization_format': self.profile.format.value.lower(),
            'quantization_bits': self.profile.bits,
            'loaded_models': len(self.loaded_models),
            'profile': {
                'format': self.profile.format.value,
                'bits': self.profile.bits,
                'group_size': self.profile.group_size,
                'backend': self.profile.backend,
            }
        }


class ModelQuantizer:
    """Utility class for model quantization"""
    
    @staticmethod
    def estimate_size_reduction(
        original_bits: int = 32,
        quantized_bits: int = 4,
        model_size_gb: float = 7.0
    ) -> Dict[str, float]:
        """Estimate size reduction from quantization"""
        reduction = original_bits / quantized_bits
        quantized_size = model_size_gb / reduction
        
        return {
            'original_size_gb': model_size_gb,
            'quantized_size_gb': quantized_size,
            'reduction_factor': reduction,
            'savings_gb': model_size_gb - quantized_size,
            'savings_percent': (1 - 1/reduction) * 100,
        }
    
    @staticmethod
    def recommend_quantization(
        model_size_gb: float,
        available_ram_gb: float,
        has_gpu: bool = False
    ) -> QuantizationFormat:
        """Recommend best quantization format"""
        if has_gpu and model_size_gb < 13:  # Fits in 24GB VRAM
            return QuantizationFormat.AWQ
        elif has_gpu:
            return QuantizationFormat.GPTQ
        elif available_ram_gb >= 16:
            return QuantizationFormat.GGUF
        else:
            return QuantizationFormat.GGUF  # Most efficient for CPU


# Singleton instance
_quant_manager: Optional[AdaptiveQuantizationManager] = None


def get_quantization_manager() -> AdaptiveQuantizationManager:
    """Get singleton quantization manager"""
    global _quant_manager
    if _quant_manager is None:
        _quant_manager = AdaptiveQuantizationManager()
    return _quant_manager


def get_hardware_profiler() -> HardwareProfiler:
    """Get hardware profiler"""
    return HardwareProfiler()
