import pytest
from unittest.mock import patch, MagicMock
from app.services.emotion_service import UnifiedEmotionService

@pytest.fixture
def mock_pipeline():
    with patch("transformers.pipeline") as mock:
        yield mock

@pytest.mark.asyncio
async def test_emotion_text_happy(mock_pipeline):
    # Mock the pipeline return
    mock_pipe_instance = MagicMock()
    # Should return [{'label': 'joy', 'score': 0.98}] when called with text
    mock_pipe_instance.return_value = [{'label': 'joy', 'score': 0.98}]
    mock_pipeline.return_value = mock_pipe_instance

    service = UnifiedEmotionService()
    
    # Run text only analysis
    result = await service.analyze_multimodal(text="I am so happy today!")
    
    assert "text" in result
    assert result["text"]["sentiment"] == "happy" # 'joy' is mapped to 'happy'
    assert result["text"]["score"] == 0.98
    
    # Check fusion fallback when only text is present
    assert "fused" in result
    assert result["fused"]["dominant"] == "happy"
    assert result["fused"]["confidence"] == 0.98

@pytest.mark.asyncio
async def test_emotion_text_sad(mock_pipeline):
    mock_pipe_instance = MagicMock()
    mock_pipe_instance.return_value = [{'label': 'sadness', 'score': 0.85}]
    mock_pipeline.return_value = mock_pipe_instance

    service = UnifiedEmotionService()
    result = await service.analyze_multimodal(text="This makes me feel terrible.")
    
    assert "text" in result
    assert result["text"]["sentiment"] == "sad" # mapped from 'sadness'
    assert result["text"]["score"] == 0.85

@pytest.mark.asyncio
async def test_emotion_text_error(mock_pipeline):
    mock_pipe_instance = MagicMock()
    mock_pipe_instance.side_effect = Exception("Model inference failed")
    mock_pipeline.return_value = mock_pipe_instance

    service = UnifiedEmotionService()
    result = await service.analyze_multimodal(text="Error text")
    
    assert "text" in result
    assert "error" in result["text"]
    assert "Model inference failed" in result["text"]["error"]
