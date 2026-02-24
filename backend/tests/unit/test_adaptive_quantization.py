import pytest
from unittest.mock import patch, MagicMock
import torch
import torch.nn as nn
from app.core.adaptive_quantization import (
    QuantizationFormat,
    QuantizationProfile,
    HardwareProfiler,
    AdaptiveQuantizationManager,
    ModelQuantizer,
)

@pytest.fixture
def mock_cuda_high_end():
    with patch("torch.cuda.is_available", return_value=True):
        mock_props = MagicMock()
        mock_props.total_memory = 24 * (1024**3)
        mock_props.name = "RTX 4090"
        with patch("torch.cuda.get_device_properties", return_value=mock_props):
            with patch("torch.cuda.get_device_name", return_value="RTX 4090"):
                yield

@pytest.fixture
def mock_cuda_mid():
    with patch("torch.cuda.is_available", return_value=True):
        mock_props = MagicMock()
        mock_props.total_memory = 8 * (1024**3)
        mock_props.name = "RTX 3070"
        with patch("torch.cuda.get_device_properties", return_value=mock_props):
            with patch("torch.cuda.get_device_name", return_value="RTX 3070"):
                yield

@pytest.fixture
def mock_cuda_low():
    with patch("torch.cuda.is_available", return_value=True):
        mock_props = MagicMock()
        mock_props.total_memory = 4 * (1024**3)
        mock_props.name = "GTX 1650"
        with patch("torch.cuda.get_device_properties", return_value=mock_props):
            with patch("torch.cuda.get_device_name", return_value="GTX 1650"):
                yield

@pytest.fixture
def mock_cpu_optimized():
    with patch("torch.cuda.is_available", return_value=False):
        with patch("psutil.virtual_memory") as mock_mem:
            mock_mem.return_value.total = 32 * (1024**3)
            with patch("psutil.cpu_count", return_value=8):
                yield

@pytest.fixture
def mock_cpu_standard():
    with patch("torch.cuda.is_available", return_value=False):
        with patch("psutil.virtual_memory") as mock_mem:
            mock_mem.return_value.total = 16 * (1024**3)
            with patch("psutil.cpu_count", return_value=4):
                yield

@pytest.fixture
def mock_edge_device():
    with patch("torch.cuda.is_available", return_value=False):
        with patch("psutil.virtual_memory") as mock_mem:
            mock_mem.return_value.total = 4 * (1024**3)
            with patch("psutil.cpu_count", return_value=2):
                yield

def test_hardware_profiler_high_end(mock_cuda_high_end):
    profiler = HardwareProfiler()
    assert profiler.get_profile() == "high_end_gpu"
    specs = profiler.get_specs()
    assert specs["gpu_name"] == "RTX 4090"

def test_hardware_profiler_cpu_optimized(mock_cpu_optimized):
    profiler = HardwareProfiler()
    assert profiler.get_profile() == "cpu_optimized"

def test_adaptive_manager_profiles(mock_cuda_high_end):
    manager = AdaptiveQuantizationManager()
    assert manager.profile.format == QuantizationFormat.AWQ
    assert manager.profile.bits == 4

def test_adaptive_manager_cpu_profiles(mock_cpu_optimized):
    manager = AdaptiveQuantizationManager()
    assert manager.profile.format == QuantizationFormat.INT8
    assert manager.profile.bits == 8

def test_adaptive_manager_edge_profiles(mock_edge_device):
    manager = AdaptiveQuantizationManager()
    assert manager.profile.format == QuantizationFormat.GGUF
    assert manager.profile.qtype == "Q4_K_M"

@pytest.mark.asyncio
async def test_load_model_standard(mock_cuda_high_end):
    manager = AdaptiveQuantizationManager()
    manager.profile = QuantizationProfile(format=QuantizationFormat.FP16, bits=16)
    
    with patch("transformers.AutoModelForCausalLM.from_pretrained") as mock_load:
        mock_model = MagicMock(spec=nn.Module)
        mock_load.return_value = mock_model
        
        model = await manager.load_model("test-model")
        assert model == mock_model
        mock_load.assert_called_once()
        assert manager.loaded_models["test-model_fp16"] == mock_model

@pytest.mark.asyncio
async def test_load_model_gguf(mock_edge_device):
    manager = AdaptiveQuantizationManager()
    
    with patch("app.core.adaptive_quantization.AdaptiveQuantizationManager._load_gguf") as mock_gguf:
        mock_model = MagicMock(spec=nn.Module)
        mock_gguf.return_value = mock_model
        
        model = await manager.load_model("test-gguf")
        assert model == mock_model
        mock_gguf.assert_called_once()

@pytest.mark.asyncio
async def test_load_model_awq(mock_cuda_high_end):
    manager = AdaptiveQuantizationManager()
    
    with patch("app.core.adaptive_quantization.AdaptiveQuantizationManager._load_awq") as mock_awq:
        mock_model = MagicMock(spec=nn.Module)
        mock_awq.return_value = mock_model
        
        model = await manager.load_model("test-awq")
        assert model == mock_model
        mock_awq.assert_called_once()

@pytest.mark.asyncio
async def test_load_model_gptq(mock_cuda_mid):
    manager = AdaptiveQuantizationManager()
    
    with patch("app.core.adaptive_quantization.AdaptiveQuantizationManager._load_gptq") as mock_gptq:
        mock_model = MagicMock(spec=nn.Module)
        mock_gptq.return_value = mock_model
        
        model = await manager.load_model("test-gptq")
        assert model == mock_model
        mock_gptq.assert_called_once()


def test_quantizer_recommendation():
    assert ModelQuantizer.recommend_quantization(10.0, 32.0, True) == QuantizationFormat.AWQ
    assert ModelQuantizer.recommend_quantization(20.0, 32.0, True) == QuantizationFormat.GPTQ
    assert ModelQuantizer.recommend_quantization(10.0, 32.0, False) == QuantizationFormat.GGUF

def test_quantizer_estimate():
    estimate = ModelQuantizer.estimate_size_reduction(32, 4, 7.0)
    assert estimate['reduction_factor'] == 8.0
    assert estimate['quantized_size_gb'] == 7.0 / 8.0

def test_get_stats(mock_edge_device):
    manager = AdaptiveQuantizationManager()
    stats = manager.get_stats()
    assert stats['hardware_profile'] == "edge_device"
    assert stats['quantization_format'] == "gguf"
    assert stats['quantization_bits'] == 4

def test_quantizer_methods(mock_edge_device):
    manager = AdaptiveQuantizationManager()
    mock_model = MagicMock(spec=nn.Module)
    res = manager.quantize_model(mock_model, "output.gguf")
    assert res == "output.gguf"
    
    # Switch format manually to test other branches
    manager.profile.format = QuantizationFormat.AWQ
    res = manager.quantize_model(mock_model, "output-awq")
    assert res == "output-awq"
    
    manager.profile.format = QuantizationFormat.GPTQ
    res = manager.quantize_model(mock_model, "output-gptq")
    assert res == "output-gptq"
    
    manager.profile.format = QuantizationFormat.INT8
    with pytest.raises(ValueError):
        manager.quantize_model(mock_model, "output-int8")

def test_get_model_memory_usage(mock_cpu_optimized):
    manager = AdaptiveQuantizationManager()
    mock_model = MagicMock(spec=nn.Module)
    
    mock_param = MagicMock()
    mock_param.numel.return_value = 1000
    mock_param.element_size.return_value = 4
    
    mock_buffer = MagicMock()
    mock_buffer.numel.return_value = 500
    mock_buffer.element_size.return_value = 4
    
    mock_model.parameters.return_value = [mock_param]
    mock_model.buffers.return_value = [mock_buffer]
    
    usage = manager.get_model_memory_usage(mock_model)
    assert usage['parameters_mb'] == (1000 * 4) / (1024**2)
    assert usage['buffers_mb'] == (500 * 4) / (1024**2)
    assert usage['quantization'] == "int8"
