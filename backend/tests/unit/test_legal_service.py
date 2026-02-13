import pytest
from app.services.legal_service import LegalService

@pytest.mark.asyncio
async def test_legal_pii_redaction():
    service = LegalService()
    text = "Contact me at test@example.com or 123-456-7890"
    redacted = service.redact_pii(text)
    assert "test@example.com" not in redacted
    assert "123-456-7890" not in redacted
    assert "[REDACTED] (email)" in redacted
    assert "[REDACTED] (phone)" in redacted

@pytest.mark.asyncio
async def test_legal_entity_extraction():
    service = LegalService()
    text = "The Plaintiff shall pay $1,000 to the Defendant."
    entities = service.extract_entities(text)
    types = [e["type"] for e in entities]
    assert "party" in types
    assert "obligation" in types
    assert "monetary" in types

@pytest.mark.asyncio
async def test_legal_compliance_check():
    service = LegalService()
    text = "No PII here"
    report = service.check_compliance(text)
    assert report["compliant"] == True

    text_with_pii = "My SSN is 123-45-6789"
    report_pii = service.check_compliance(text_with_pii)
    assert report_pii["compliant"] == False
    assert any(issue["category"] == "GDPR/Privacy" for issue in report_pii["issues"])
