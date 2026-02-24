import psutil
import torch
import logging
from app.core.config import get_settings

logger = logging.getLogger(__name__)

class AdaptiveModelManager:
    def __init__(self):
        self.settings = get_settings()
        self.hardware_profile = self._detect_hardware()
        self.cpu_threshold = 80.0
        self.memory_threshold = 85.0
        self.mem_threshold = self.memory_threshold  # alias
        logger.info(f"🚀 Hardware Profile Detected: {self.hardware_profile}")

    def _detect_hardware(self):
        # Detect GPU memory
        gpu_mem = 0
        if torch.cuda.is_available():
            try:
                gpu_mem = torch.cuda.get_device_properties(0).total_memory / (1024**3)
            except: gpu_mem = 0

        # Detect System RAM
        ram = psutil.virtual_memory().total / (1024**3)

        if gpu_mem >= 8 or ram >= 24:
            return "high_end"      # 24GB+ RAM or 8GB+ VRAM
        elif gpu_mem >= 4 or ram >= 16:
            return "mid_range"     # 16GB RAM or 4GB+ VRAM
        elif ram >= 12:
            return "cpu_optimized" # 12GB RAM
        else:
            return "edge"          # <= 8GB RAM

    def get_stt_model_name(self):
        profiles = {
            "high_end": "large-v3-turbo",
            "mid_range": "medium",
            "cpu_optimized": "medium",
            "edge": "base" # Upgraded from tiny
        }
        return profiles[self.hardware_profile]

    def get_tts_model_name(self):
        # For Kokoro and other TTS
        profiles = {
            "high_end": "kokoro-v1.0",
            "mid_range": "kokoro-v1.0",
            "cpu_optimized": "kokoro-v1.0",
            "edge": "kokoro-v1.0" # Kokoro is light enough for Edge
        }
        return profiles[self.hardware_profile]

    def get_llm_model_name(self):
        profiles = {
            "high_end": "llama3.2:3b",
            "mid_range": "llama3.2:3b",    # 16GB can handle 3B
            "cpu_optimized": "llama3.2:3b", # 12GB+ can handle 3B
            "edge": "llama3.2:1b"          # Upgraded from tinyllama
        }
        return profiles[self.hardware_profile]

_adaptive_manager = None

def get_adaptive_manager() -> AdaptiveModelManager:
    global _adaptive_manager
    if _adaptive_manager is None:
        _adaptive_manager = AdaptiveModelManager()
    return _adaptive_manager
