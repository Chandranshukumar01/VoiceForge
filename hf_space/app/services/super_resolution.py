"""Super Resolution - Compatibility Shim"""

from .super_resolution import (
    AudioUpscaler,
    AudioEnhancer,
    SuperResolutionService,
    get_super_resolution_service,
)

__all__ = [
    "AudioUpscaler",
    "AudioEnhancer",
    "SuperResolutionService",
    "get_super_resolution_service",
]
