"""
Legal & Compliance Service
Provides specialized processing for legal transcripts:
- PII Redaction (Privacy Protection)
- Legal Entity Extraction (Parties, Dates, Obligations)
- Compliance Scanning (GDPR/HIPAA patterns)
"""

import re
import logging
from typing import Dict, Any, List, Optional

logger = logging.getLogger(__name__)

class LegalService:
    def __init__(self):
        # Patterns for PII
        self.pii_patterns = {
            "email": r"[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+",
            "phone": r"\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}",
            "ssn": r"\d{3}-\d{2}-\d{4}",
            "credit_card": r"\d{4}[-\s]?\d{4}[-\s]?\d{4}[-\s]?\d{4}",
            "date_of_birth": r"\d{1,2}[/-]\d{1,2}[/-]\d{2,4}"
        }

        # Patterns for Legal Entities
        self.legal_entities = {
            "party": r"(Plaintiff|Defendant|Petitioner|Respondent|Appellant|Appellee|The Court|Counsel)",
            "obligation": r"(shall|must|required to|agrees to|covenants|undertakes)",
            "citation": r"\d{1,4}\s[A-Z\.]+\.?\s\d{1,4}",
            "monetary": r"\$\d+(?:\.\d{2})?(?:\s(?:million|billion|thousand))?"
        }

    def redact_pii(self, text: str, placeholder: str = "[REDACTED]") -> str:
        """Redact sensitive information from text"""
        redacted = text
        for pii_type, pattern in self.pii_patterns.items():
            redacted = re.sub(pattern, f"{placeholder} ({pii_type})", redacted)
        return redacted

    def extract_entities(self, text: str) -> List[Dict[str, Any]]:
        """Extract legal entities from text"""
        entities = []
        for entity_type, pattern in self.legal_entities.items():
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                entities.append({
                    "type": entity_type,
                    "text": match.group(),
                    "start": match.start(),
                    "end": match.end()
                })
        return entities

    def check_compliance(self, text: str) -> Dict[str, Any]:
        """Scan for potential compliance risks"""
        issues = []

        # Simple GDPR check: Presence of PII
        pii_found = []
        for pii_type, pattern in self.pii_patterns.items():
            if re.search(pattern, text):
                pii_found.append(pii_type)

        if pii_found:
            issues.append({
                "category": "GDPR/Privacy",
                "risk": "High",
                "detail": f"Contains unredacted PII: {', '.join(pii_found)}"
            })

        # Obligation check
        obligations = re.findall(self.legal_entities["obligation"], text, re.IGNORECASE)

        return {
            "compliant": len(issues) == 0,
            "risk_score": 0.9 if issues else 0.1,
            "issues": issues,
            "obligation_count": len(obligations)
        }

    async def process_legal_transcript(self, text: str) -> Dict[str, Any]:
        """Unified processing for legal transcripts"""
        redacted_text = self.redact_pii(text)
        entities = self.extract_entities(text)
        compliance = self.check_compliance(text)

        return {
            "original_text_sample": text[:200] + "...",
            "redacted_text": redacted_text,
            "entities": entities,
            "compliance_report": compliance,
            "industry": "Legal/Compliance"
        }

_legal_service = None

def get_legal_service() -> LegalService:
    global _legal_service
    if _legal_service is None:
        _legal_service = LegalService()
    return _legal_service
