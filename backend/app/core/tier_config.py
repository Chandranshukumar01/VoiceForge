"""
VoiceForge Tier Configuration System
Auto-detects hardware and configures appropriate models
"""

import os
import psutil
import torch
from enum import Enum
from dataclasses import dataclass
from typing import Optional, Dict, Any


class DeploymentTier(Enum):
    """Deployment tiers based on available resources"""
    LARGE = "large"      # 16GB+ RAM, GPU available - Full features
    SMALL = "small"      # 8-16GB RAM, CPU only - Demo/HF Spaces
    LITE = "lite"        # <8GB RAM - Minimal features


@dataclass
class ModelConfig:
    """Configuration for a specific model"""
    name: str
    size: str  # e.g., "large-v3", "base", "tiny"
    ram_required_gb: float
    gpu_required: bool
    description: str


@dataclass
class TierConfig:
    """Complete configuration for a deployment tier"""
    tier: DeploymentTier
    name: str
    description: str
    
    # STT Configuration
    stt_model: ModelConfig
    stt_enabled: bool
    
    # TTS Configuration
    tts_model: str  # Model name/path
    tts_enabled: bool
    
    # Other features
    emotion_enabled: bool
    emotion_model: Optional[ModelConfig]
    
    sign_language_enabled: bool
    voice_cloning_enabled: bool
    voice_agent_enabled: bool
    
    # Web interface features
    webcam_enabled: bool
    real_time_stt: bool
    
    # Performance settings
    max_concurrent_requests: int
    batch_size: int
    use_quantization: bool


# Model Definitions
WHISPER_MODELS = {
    "large": ModelConfig("whisper-large-v3-turbo", "large-v3-turbo", 10.0, True, "Best quality, requires GPU"),
    "base": ModelConfig("whisper-base", "base", 1.0, False, "Good balance, works on CPU"),
    "tiny": ModelConfig("whisper-tiny", "tiny", 0.5, False, "Fastest, lowest accuracy"),
    "distil": ModelConfig("distil-large-v3", "distil-large-v3", 2.5, False, "Optimized for English, fast"),
}

EMOTION_MODELS = {
    "convnext": ModelConfig("ConvNeXt-Tiny", "convnext-tiny", 0.5, False, "Facial emotion recognition"),
    "lite": None,  # Emotion disabled in lite mode
}


# Tier Configurations
TIER_CONFIGS = {
    DeploymentTier.LARGE: TierConfig(
        tier=DeploymentTier.LARGE,
        name="Full Production",
        description="Complete VoiceForge with all features - GPU recommended",
        
        stt_model=WHISPER_MODELS["large"],
        stt_enabled=True,
        
        tts_model="hexgrad/Kokoro-82M",
        tts_enabled=True,
        
        emotion_enabled=True,
        emotion_model=EMOTION_MODELS["convnext"],
        
        sign_language_enabled=True,
        voice_cloning_enabled=True,
        voice_agent_enabled=True,
        
        webcam_enabled=True,
        real_time_stt=True,
        
        max_concurrent_requests=10,
        batch_size=4,
        use_quantization=False
    ),
    
    DeploymentTier.SMALL: TierConfig(
        tier=DeploymentTier.SMALL,
        name="Demo Mode",
        description="Limited demo for Hugging Face Spaces and low-resource environments",
        
        stt_model=WHISPER_MODELS["large"],  # Fast + highly accurate on CPU
        stt_enabled=True,
        
        tts_model="hexgrad/Kokoro-82M",
        tts_enabled=True,
        
        emotion_enabled=True,
        emotion_model=EMOTION_MODELS["convnext"],  # Works on CPU but slower
        
        sign_language_enabled=False,
        voice_cloning_enabled=False,
        voice_agent_enabled=False,
        
        webcam_enabled=True,  # Works but slower processing
        real_time_stt=False,  # Batch only
        
        max_concurrent_requests=2,
        batch_size=1,
        use_quantization=True
    ),
    
    DeploymentTier.LITE: TierConfig(
        tier=DeploymentTier.LITE,
        name="Lite Mode",
        description="Minimal features for mobile devices and very low resources",
        
        stt_model=WHISPER_MODELS["tiny"],  # Ultra fast
        stt_enabled=True,
        
        tts_model="hexgrad/Kokoro-82M",  # Still works great
        tts_enabled=True,
        
        emotion_enabled=False,
        emotion_model=None,
        
        sign_language_enabled=False,
        voice_cloning_enabled=False,
        voice_agent_enabled=False,
        
        webcam_enabled=False,
        real_time_stt=False,
        
        max_concurrent_requests=1,
        batch_size=1,
        use_quantization=True
    )
}


class TierDetector:
    """Detects hardware resources and determines appropriate tier"""
    
    @staticmethod
    def detect_resources() -> Dict[str, Any]:
        """Detect available system resources"""
        # RAM detection
        ram_gb = psutil.virtual_memory().total / (1024**3)
        
        # CPU detection
        cpu_count = psutil.cpu_count(logical=True)
        
        # GPU detection
        gpu_available = torch.cuda.is_available()
        gpu_count = torch.cuda.device_count() if gpu_available else 0
        gpu_memory_gb = 0
        if gpu_available:
            try:
                gpu_memory_gb = torch.cuda.get_device_properties(0).total_memory / (1024**3)
            except Exception as e:
                print(f"Error getting GPU memory: {e}")
        
        # Environment detection
        env = {
            'is_hf_spaces': os.getenv('SPACE_ID') is not None,
            'is_docker': os.path.exists('/.dockerenv'),
            'is_ci': os.getenv('CI') is not None,
        }
        
        return {
            'ram_gb': ram_gb,
            'cpu_count': cpu_count,
            'gpu_available': gpu_available,
            'gpu_count': gpu_count,
            'gpu_memory_gb': gpu_memory_gb,
            'environment': env
        }
    
    @staticmethod
    def determine_tier(resources: Optional[Dict[str, Any]] = None,
                       manual_tier: Optional[str] = None) -> DeploymentTier:
        """
        Determine deployment tier based on resources or manual selection
        
        Priority:
        1. Manual tier (if specified)
        2. Environment variable VOICEFORGE_TIER
        3. Auto-detect from resources
        """
        # Check manual override
        if manual_tier:
            try:
                return DeploymentTier(manual_tier.lower())
            except ValueError:
                pass
        
        # Check environment variable
        env_tier = os.getenv('VOICEFORGE_TIER')
        if env_tier:
            try:
                return DeploymentTier(env_tier.lower())
            except ValueError:
                pass
        
        # Auto-detect
        if resources is None:
            resources = TierDetector.detect_resources()
        
        ram_gb = resources['ram_gb']
        gpu_available = resources['gpu_available']
        is_hf_spaces = resources['environment'].get('is_hf_spaces', False)
        
        # HF Spaces is always small tier (CPU only, limited RAM)
        if is_hf_spaces:
            return DeploymentTier.SMALL
        
        # Large tier: 16GB+ RAM with GPU
        if ram_gb >= 16 and gpu_available:
            return DeploymentTier.LARGE
        
        # Small tier: 8GB+ RAM (can work with or without GPU)
        if ram_gb >= 8:
            return DeploymentTier.SMALL
        
        # Lite tier: <8GB RAM
        return DeploymentTier.LITE
    
    @staticmethod
    def get_config(tier: Optional[DeploymentTier] = None) -> TierConfig:
        """Get configuration for specified or auto-detected tier"""
        if tier is None:
            tier = TierDetector.determine_tier()
        return TIER_CONFIGS[tier]


# Global configuration instance
_current_config: Optional[TierConfig] = None


def get_current_config() -> TierConfig:
    """Get current tier configuration (cached)"""
    global _current_config
    if _current_config is None:
        _current_config = TierDetector.get_config()
    return _current_config


def set_tier(tier: str) -> TierConfig:
    """Manually set deployment tier"""
    global _current_config
    tier_enum = DeploymentTier(tier.lower())
    _current_config = TIER_CONFIGS[tier_enum]
    return _current_config


def refresh_config() -> TierConfig:
    """Refresh configuration (re-detect resources)"""
    global _current_config
    _current_config = TierDetector.get_config()
    return _current_config


# Convenience functions for checking feature availability
def is_feature_enabled(feature_name: str) -> bool:
    """Check if a feature is enabled in current tier"""
    config = get_current_config()
    return getattr(config, f"{feature_name}_enabled", False)


def get_tier_info() -> Dict[str, Any]:
    """Get information about current deployment tier"""
    config = get_current_config()
    resources = TierDetector.detect_resources()
    
    return {
        'tier': config.tier.value,
        'name': config.name,
        'description': config.description,
        'resources': {
            'ram_gb': round(resources['ram_gb'], 1),
            'cpu_count': resources['cpu_count'],
            'gpu_available': resources['gpu_available'],
            'gpu_memory_gb': round(resources['gpu_memory_gb'], 1) if resources['gpu_available'] else 0,
        },
        'features': {
            'stt': config.stt_enabled,
            'tts': config.tts_enabled,
            'emotion': config.emotion_enabled,
            'sign_language': config.sign_language_enabled,
            'voice_cloning': config.voice_cloning_enabled,
            'voice_agent': config.voice_agent_enabled,
            'webcam': config.webcam_enabled,
            'real_time_stt': config.real_time_stt,
        },
        'performance': {
            'max_concurrent': config.max_concurrent_requests,
            'batch_size': config.batch_size,
            'use_quantization': config.use_quantization,
        }
    }
