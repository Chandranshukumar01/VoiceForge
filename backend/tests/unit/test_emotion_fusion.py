import pytest
from unittest.mock import patch, MagicMock
from app.services.emotion_service import UnifiedEmotionService, get_emotion_service
import sys
sys.modules['soundfile'] = MagicMock(__spec__=MagicMock())

@pytest.fixture
def mock_visual_dependencies():
    with patch("cv2.VideoCapture") as mock_vc, \
         patch("cv2.cvtColor"), \
         patch("PIL.Image.fromarray"), \
         patch("torchvision.transforms.Compose") as mock_compose, \
         patch("app.models.emotion_convnext.predict_emotion") as mock_predict:
         
        mock_cap = MagicMock()
        mock_cap.read.return_value = (True, MagicMock())
        mock_vc.return_value = mock_cap
        
        mock_compose_inst = MagicMock()
        mock_compose_inst.return_value = MagicMock()
        mock_compose.return_value = mock_compose_inst
        
        mock_predict.return_value = ("happy", 0.95)
        
        yield {
            "predict": mock_predict,
            "vc": mock_vc
        }

@pytest.fixture
def mock_audio_dependencies():
    with patch("funasr.AutoModel") as mock_automodel:
        mock_engine = MagicMock()
        mock_engine.generate.return_value = [{
            "labels": ["angry", "happy", "neutral", "sad", "unknown"],
            "scores": [0.1, 0.8, 0.05, 0.02, 0.03]
        }]
        mock_automodel.return_value = mock_engine
        yield mock_automodel

@pytest.fixture
def mock_text_dependencies():
    with patch("transformers.pipeline") as mock_tb:
        mock_pipe = MagicMock()
        mock_pipe.return_value = [{"label": "happy", "score": 0.8}]
        mock_tb.return_value = mock_pipe
        yield mock_tb

@pytest.mark.asyncio
async def test_emotion_fusion_visual(mock_visual_dependencies):
    service = UnifiedEmotionService()
    # Mock load logic to bypass actual model loading
    service._visual_engine = MagicMock()
    
    result = await service.analyze_multimodal(video_path="test.mp4")
    
    assert "visual" in result
    assert result["visual"]["dominant"] == "happy"
    assert result["visual"]["confidence"] == 0.95
    assert result["fused"]["dominant"] == "happy"
    assert result["fused"]["confidence"] == 0.95

@pytest.mark.asyncio
async def test_emotion_fusion_audio(mock_audio_dependencies):
    service = UnifiedEmotionService()
    # Let it load the mock
    result = await service.analyze_multimodal(audio_path="test.wav")
    
    assert "audio" in result
    assert result["audio"]["dominant"] == "happy"
    assert "fused" in result
    assert result["fused"]["dominant"] == "happy"

@pytest.mark.asyncio
async def test_emotion_fusion_text(mock_text_dependencies):
    service = UnifiedEmotionService()
    
    result = await service.analyze_multimodal(text="I am incredibly happy today!")
    
    assert "text" in result
    assert result["text"]["sentiment"] == "happy"
    assert result["fused"]["dominant"] == "happy"

@pytest.mark.asyncio
async def test_emotion_fusion_discrepancy(mock_audio_dependencies, mock_text_dependencies, mock_visual_dependencies):
    service = UnifiedEmotionService()
    service._visual_engine = MagicMock()
    
    # Let visual be sad (conflict)
    mock_visual_dependencies["predict"].return_value = ("sad", 0.9)
    
    result = await service.analyze_multimodal(video_path="v.mp4", audio_path="a.wav", text="Text")
    
    assert "visual" in result
    assert "audio" in result
    assert "text" in result
    
    assert result["fused"]["discrepancy_detected"] == True


def test_get_emotion_service():
    service1 = get_emotion_service()
    service2 = get_emotion_service()
    assert service1 is service2
