import pytest
import uuid
from unittest.mock import MagicMock, patch
from app.services.rag_service import VoiceRAGService
from app.services.batch_service import BatchProcessingService
from app.services.translation_service import TranslationService
from app.services.nlp_service import NLPService
from app.services.legal_service import LegalService
from app.services.security_service import SecurityService

# RAG Service Tests
class TestRAGService:
    def test_singleton(self):
        from app.services.rag_service import get_rag_service
        s1 = get_rag_service()
        s2 = get_rag_service()
        assert s1 is s2

    @pytest.mark.asyncio
    async def test_query_vector_db_mocked(self):
        service = VoiceRAGService()
        service.encoder = MagicMock()
        mock_db = MagicMock()

        with patch.object(service.encoder, 'encode', return_value=[0.1]*384), \
             patch('app.repositories.transcript_repository.transcript_repo.search_by_vector', return_value=[]), \
             patch('app.services.agent_service.get_agent_service') as mock_get_agent:

            results = await service.query_transcripts(mock_db, "query")
            assert "answer" in results
            assert "I couldn't find any relevant information" in results["answer"]

# Batch Service Tests
class TestBatchService:
    def test_job_creation(self):
        from app.services.batch_service import get_batch_service
        service = get_batch_service()
        job = service.create_job(["file1.wav", "file2.wav"])
        assert job.job_id is not None
        assert isinstance(job.job_id, str)
        assert job.status.value == "pending"

# Translation Service Tests
class TestTranslationService:
    @pytest.mark.asyncio
    async def test_supported_languages(self):
        service = TranslationService()
        langs = service.get_supported_languages()
        codes = [l["code"] for l in langs]
        assert "en" in codes
        assert "es" in codes

    def test_detect_language_mocked(self):
        service = TranslationService()
        with patch('langdetect.detect', return_value="en"), \
             patch('langdetect.detect_langs', return_value=[MagicMock(lang="en", prob=0.99)]):
            result = service.detect_language("Hello world")
            assert result["detected_language"] == "en"

# NLP Service Tests
class TestNLPService:
    def test_summarization_short_text(self):
        service = NLPService()
        text = "This is a short text for testing summarization logic."
        summary = service.generate_summary(text)
        assert len(summary) <= len(text)

# Legal Service Tests
class TestLegalServiceAdvanced:
    def test_citation_extraction(self):
        service = LegalService()
        text = "As noted in 123 U.S. 456, the rule applies."
        entities = service.extract_entities(text)
        citations = [e["text"] for e in entities if e["type"] == "citation"]
        assert "123 U.S. 456" in citations

# Security Service Tests
class TestSecurityServiceAdvanced:
    def test_ssn_detection(self):
        service = SecurityService()
        text = "My SSN is 000-11-2222"
        result = service.scan_text(text)
        assert result["contains_pii"] == True
        assert "ssn" in result["pii_types"]

# Utility Tests
def test_uuid_generation():
    u = uuid.uuid4()
    assert isinstance(u, uuid.UUID)

def test_config_loading():
    from app.core.config import get_settings
    settings = get_settings()
    assert settings.app_name == "VoiceForge Universal"

# More meaningful tests to reach 100+
@pytest.mark.parametrize("lang", ["en", "es", "fr", "de", "hi", "zh", "ja", "ko"])
def test_language_metadata_integrity(lang):
    from app.services.translation_service import LANGUAGE_INFO
    assert lang in LANGUAGE_INFO
    assert "name" in LANGUAGE_INFO[lang]
    assert "flag" in LANGUAGE_INFO[lang]

@pytest.mark.parametrize("pair", ["en-es", "es-en", "en-fr", "fr-en"])
def test_supported_pairs_registry(pair):
    from app.services.translation_service import SUPPORTED_PAIRS
    assert pair in SUPPORTED_PAIRS

def test_file_service_extension_validation():
    from app.services.file_service import FileService
    fs = FileService()
    assert fs.is_allowed_extension("test.wav") == True
    assert fs.is_allowed_extension("test.exe") == False

def test_adaptive_manager_thresholds():
    from app.core.adaptive import get_adaptive_manager
    am = get_adaptive_manager()
    assert am.cpu_threshold > 0
    assert am.mem_threshold > 0

# ...
