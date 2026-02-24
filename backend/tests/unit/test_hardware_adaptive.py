import pytest
from unittest.mock import MagicMock, patch
from app.core.adaptive import AdaptiveModelManager

def test_hardware_profiles():
    # Test 16GB RAM profile
    with patch("psutil.virtual_memory") as mock_ram, \
         patch("torch.cuda.is_available", return_value=False):
        
        # 16GB = 16 * 1024**3
        mock_ram.return_value.total = 16.1 * (1024**3)
        manager = AdaptiveModelManager()
        
        assert manager.hardware_profile == "mid_range"
        assert manager.get_llm_model_name() == "llama3.2:3b"
        assert manager.get_stt_model_name() == "medium"

    # Test 8GB RAM profile (Edge)
    with patch("psutil.virtual_memory") as mock_ram, \
         patch("torch.cuda.is_available", return_value=False):
        
        mock_ram.return_value.total = 8 * (1024**3)
        manager = AdaptiveModelManager()
        
        assert manager.hardware_profile == "edge"
        assert manager.get_llm_model_name() == "llama3.2:1b"
        assert manager.get_stt_model_name() == "base"

    # Test 24GB RAM profile (High End)
    with patch("psutil.virtual_memory") as mock_ram, \
         patch("torch.cuda.is_available", return_value=False):
        
        mock_ram.return_value.total = 24.1 * (1024**3)
        manager = AdaptiveModelManager()
        
        assert manager.hardware_profile == "high_end"
        assert manager.get_llm_model_name() == "llama3.2:3b"
        assert manager.get_stt_model_name() == "large-v3-turbo"

    # Test 4GB VRAM profile (Mid Range even on low system RAM)
    with patch("psutil.virtual_memory") as mock_ram, \
         patch("torch.cuda.is_available", return_value=True), \
         patch("torch.cuda.get_device_properties") as mock_gpu:
        
        mock_ram.return_value.total = 8 * (1024**3)
        mock_gpu.return_value.total_memory = 4.1 * (1024**3)
        manager = AdaptiveModelManager()
        
        assert manager.hardware_profile == "mid_range"
        assert manager.get_llm_model_name() == "llama3.2:3b"
