"""
Legal & Compliance Service
Provides specialized processing for legal transcripts:
- PII Redaction (Privacy Protection) using Microsoft Presidio
- Legal Entity Extraction (Parties, Dates, Obligations)
- Compliance Scanning (GDPR/HIPAA patterns)
"""

import re
import logging
from typing import Dict, Any, List, Optional

logger = logging.getLogger(__name__)

# Try to import Presidio for ML-based PII detection
try:
    from presidio_analyzer import AnalyzerEngine
    from presidio_anonymizer import AnonymizerEngine
    from presidio_anonymizer.entities import RecognizerResult
    PRESIDIO_AVAILABLE = True
    logger.info("✅ Presidio PII detection enabled")
except ImportError:
    PRESIDIO_AVAILABLE = False
    logger.warning("⚠️ Presidio not available, falling back to regex-based PII detection")

class LegalService:
    def __init__(self):
        # Initialize Presidio if available
        self.analyzer = None
        self.anonymizer = None
        if PRESIDIO_AVAILABLE:
            try:
                self.analyzer = AnalyzerEngine()
                self.anonymizer = AnonymizerEngine()
                logger.info("✅ Presidio analyzer initialized")
            except Exception as e:
                logger.error(f"❌ Failed to initialize Presidio: {e}")
        
        # Fallback regex patterns for PII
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
        """Redact sensitive information from text using Presidio or regex fallback"""
        # Try Presidio first if available
        if self.analyzer and self.anonymizer:
            try:
                results = self.analyzer.analyze(text=text, language='en')
                if results:
                    anonymized = self.anonymizer.anonymize(
                        text=text,
                        analyzer_results=results
                    )
                    return anonymized.text
                return text
            except Exception as e:
                logger.warning(f"Presidio redaction failed, using regex fallback: {e}")
        
        # Fallback to regex-based redaction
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
        """Scan for potential compliance risks using Presidio or regex fallback"""
        issues = []
        pii_found = []
        
        # Try Presidio first if available
        if self.analyzer:
            try:
                results = self.analyzer.analyze(text=text, language='en')
                for result in results:
                    pii_found.append(result.entity_type)
            except Exception as e:
                logger.warning(f"Presidio compliance check failed, using regex fallback: {e}")
        
        # Fallback to regex patterns
        if not pii_found:
            for pii_type, pattern in self.pii_patterns.items():
                if re.search(pattern, text):
                    pii_found.append(pii_type)

        if pii_found:
            issues.append({
                "category": "GDPR/Privacy",
                "risk": "High",
                "detail": f"Contains unredacted PII: {', '.join(set(pii_found))}"
            })

        # Obligation check
        obligations = re.findall(self.legal_entities["obligation"], text, re.IGNORECASE)

        return {
            "compliant": len(issues) == 0,
            "risk_score": 0.9 if issues else 0.1,
            "issues": issues,
            "obligation_count": len(obligations),
            "pii_entities_detected": list(set(pii_found)) if pii_found else []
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
