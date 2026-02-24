import pytest
import os
import json
import base64
from unittest.mock import MagicMock, patch
from app.services.vocabulary_service import get_vocab_service
from app.services.rag_service import get_rag_service
from app.services.export_service import ExportService
from app.core.security_encryption import _get_encryption_key

@pytest.mark.asyncio
async def test_vocabulary_persistence():
    # We need to ensure we're using a clean path for testing
    from app.core.config import get_settings
    settings = get_settings()
    test_vocab_path = os.path.join(settings.upload_dir, "vocab_persistence.json")
    
    # Clean up before test
    if os.path.exists(test_vocab_path):
        os.remove(test_vocab_path)
        
    service = get_vocab_service()
    # Force reload/cleanup for test
    service.vocab_db = {}
    
    # Add words
    service.add_words("user123", ["VoiceForge", "SOTA"])
    
    # Verify file exists
    assert os.path.exists(test_vocab_path)
    
    # Reload service and check
    new_service = get_vocab_service()
    # Mocking singleton re-init is hard, so we manually check the load logic
    loaded_db = new_service._load_db()
    assert "user123" in loaded_db
    assert "VoiceForge" in loaded_db["user123"]

@pytest.mark.asyncio
async def test_rag_encoder_upgrade_and_lazy():
    service = get_rag_service()
    # Force clear encoder
    service.encoder = None
    
    # Check model name
    assert service.model_name == "BAAI/bge-small-en-v1.5"
    
    # Check lazy loading
    with patch("sentence_transformers.SentenceTransformer") as mock_st:
        service._load_encoder()
        assert mock_st.called
        assert service.encoder is not None

@pytest.mark.asyncio
async def test_export_pdf_with_speakers():
    transcript = {
        "text": "Hello world. How are you?",
        "segments": [
            {"speaker": "Alice", "text": "Hello world."},
            {"speaker": "Bob", "text": "How are you?"}
        ],
        "created_at": "2026-02-24"
    }
    
    with patch("app.services.export_service.FPDF") as mock_fpdf_class:
        mock_pdf = MagicMock()
        mock_fpdf_class.return_value = mock_pdf
        
        ExportService.to_pdf(transcript)
        
        # Alice and Bob should be in the calls
        # FPDF2 cell signature: cell(w, h=0, txt="", ...)
        # We check the 3rd argument (index 2) or the 'txt' kwarg
        all_cell_texts = []
        for call in mock_pdf.cell.call_args_list:
            args, kwargs = call
            if len(args) > 2:
                all_cell_texts.append(args[2])
            if "text" in kwargs:
                all_cell_texts.append(kwargs["text"])
            if "txt" in kwargs:
                all_cell_texts.append(kwargs["txt"])
        
        print(f"\nDEBUG: Captured cell texts: {all_cell_texts}")
                
        assert any("[Alice]" in str(t) for t in all_cell_texts)
        assert any("[Bob]" in str(t) for t in all_cell_texts)

def test_encryption_key_stability():
    # Run twice and ensure same result
    key1 = _get_encryption_key()
    key2 = _get_encryption_key()
    
    assert key1 == key2
    # Ensure it's a valid b64 (at least roughly)
    base64.urlsafe_b64decode(key1)
