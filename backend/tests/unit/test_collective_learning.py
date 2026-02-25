import pytest
import pytest_asyncio
import numpy as np
from app.services.collective_learning import CollectiveLearningEngine

@pytest.fixture
def collective_engine(monkeypatch):
    # Mock SentenceTransformer to avoid downloading weights in tests
    class MockEncoder:
        def encode(self, text):
            return np.random.rand(384)
            
    monkeypatch.setattr("sentence_transformers.SentenceTransformer", lambda x: MockEncoder())
    return CollectiveLearningEngine()

def test_pii_sanitization_fallback(collective_engine, monkeypatch):
    """Test the fallback sanitization logic."""
    monkeypatch.setattr(collective_engine, "analyzer", None)
    text = "My phone number is 555-0199"
    sanitized = collective_engine._sanitize(text)
    assert "[SANITIZED]" in sanitized

@pytest.mark.asyncio
async def test_contribute_knowledge(collective_engine):
    """Test knowledge contribution with DP noise."""
    user_id = "user_789"
    text = "Important meeting notes about Project X."
    
    result = await collective_engine.contribute_knowledge(user_id, text)
    
    assert result["status"] == "contributed"
    assert result["privacy_applied"] is True

def test_dp_noise_injection(collective_engine):
    """Test that noise is actually added to embeddings."""
    base_embedding = np.zeros(10)
    noisy_embedding = collective_engine._add_dp_noise(base_embedding)
    
    # It's mathematically possible but extremely unlikely for noise to be exactly 0
    assert not np.array_equal(base_embedding, noisy_embedding)
    assert noisy_embedding.shape == (10,)
