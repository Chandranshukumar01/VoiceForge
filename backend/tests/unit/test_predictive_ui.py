import pytest
import pytest_asyncio
from app.services.predictive_ui_engine import get_predictive_engine, PredictiveUIEngine

@pytest.fixture
def predictive_engine():
    return PredictiveUIEngine()

@pytest.mark.asyncio
async def test_predictive_ui_habit_tracking(predictive_engine):
    """Test that the engine records and utilizes user habits."""
    user_id = "test_user_123"
    action = "Export to PDF"
    
    # Record a habit
    predictive_engine.record_interaction(user_id, action)
    assert action in predictive_engine.habit_window[user_id]
    
    # Record another habit
    phrase = "Hello team"
    predictive_engine.record_interaction(user_id, phrase)
    assert len(predictive_engine.habit_window[user_id]) == 2
    
    # Record duplicate (should be ignored if consecutive)
    predictive_engine.record_interaction(user_id, phrase)
    assert len(predictive_engine.habit_window[user_id]) == 2

@pytest.mark.asyncio
async def test_predictive_ui_mocked_agent(predictive_engine, monkeypatch):
    """Test the prediction logic with a mocked agent response."""
    user_id = "test_user_456"
    
    async def mock_chat(prompt):
        # Return a structured JSON string
        yield '[{"text": "Schedule Meeting", "type": "action", "confidence": 0.9, "reason": "Consistent with context"}]'

    monkeypatch.setattr(predictive_engine.agent, "chat", mock_chat)
    
    predictions = await predictive_engine.predict_next_steps(["We should meet."], user_id)
    
    assert len(predictions) == 1
    assert predictions[0]["text"] == "Schedule Meeting"
    assert predictions[0]["type"] == "action"
    assert "timestamp" in predictions[0]

@pytest.mark.asyncio
async def test_predictive_ui_fallback(predictive_engine, monkeypatch):
    """Test that the engine falls back gracefully on agent failure."""
    async def mock_chat_fail(prompt):
        if False: yield "" # Make it a generator
        raise Exception("Agent offline")

    monkeypatch.setattr(predictive_engine.agent, "chat", mock_chat_fail)
    
    predictions = await predictive_engine.predict_next_steps([], "user_fail")
    assert len(predictions) > 0
    assert predictions[0]["text"] == "Continue recording" # Default fallback
