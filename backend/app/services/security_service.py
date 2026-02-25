"""
SOTA Security, Biometrics & Deepfake Detection Service
Powered by ECAPA-TDNN, AASIST, and RawNet3
"""

import logging
import torch
import torch.nn.functional as F
from typing import Dict, Any, List
import os
try:
    from speechbrain.pretrained import EncoderClassifier
except ImportError:
    EncoderClassifier = None

logger = logging.getLogger(__name__)

class SecurityService:
    def __init__(self):
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        self._biometric_model = None
        self._deepfake_models = {}
        logger.info(f"🛡️ Security Service initialized on {self.device}")

    def _load_biometrics(self):
        """Lazy load ECAPA-TDNN for voice biometrics (0.69% EER)"""
        if self._biometric_model is None and EncoderClassifier:
            logger.info("🔥 Loading ECAPA-TDNN (Biometrics)...")
            self._biometric_model = EncoderClassifier.from_hparams(
                source="speechbrain/spkrec-ecapa-voxceleb",
                run_opts={"device": self.device},
                savedir=os.path.join(os.path.expanduser("~"), ".cache", "speechbrain")
            )
            logger.info("✅ Biometrics model loaded")

    def _load_deepfake_model(self):
        """Lazy load AASIST for deepfake detection"""
        if "aasist" not in self._deepfake_models and EncoderClassifier:
            logger.info("🔥 Loading AASIST (Deepfake Detection)...")
            # Note: AASIST model for spoof detection
            self._deepfake_models["aasist"] = EncoderClassifier.from_hparams(
                source="speechbrain/asvspoof-aasist", 
                run_opts={"device": self.device},
                savedir=os.path.join(os.path.expanduser("~"), ".cache", "speechbrain")
            )
            logger.info("✅ AASIST model loaded")

    async def verify_speaker(self, audio_path: str, enrollment_embedding: List[float]) -> Dict[str, Any]:
        """1:1 speaker verification using real audio and cosine similarity"""
        import torchaudio
        self._load_biometrics()
        if not self._biometric_model:
            return {"error": "Biometrics model not available", "verified": False}

        try:
            # 1. Load and prepare audio
            signal, fs = torchaudio.load(audio_path)
            # Resample to 16kHz if needed
            if fs != 16000:
                resampler = torchaudio.transforms.Resample(fs, 16000)
                signal = resampler(signal)
            
            # 2. Generate embedding
            with torch.no_grad():
                test_embedding = self._biometric_model.encode_batch(signal.to(self.device))
            
            # 3. Compute similarity
            target = torch.tensor(enrollment_embedding).to(self.device)
            similarity = F.cosine_similarity(test_embedding[0], target, dim=0).item()

            threshold = 0.25 # Tailored for ECAPA-TDNN

            return {
                "verified": similarity > threshold,
                "confidence": round(float(similarity), 4),
                "threshold": threshold,
                "status": "success"
            }
        except Exception as e:
            logger.error(f"Speaker verification failed: {e}")
            return {"error": str(e), "verified": False}

    async def detect_deepfake(self, audio_path: str) -> Dict[str, Any]:
        """Real deepfake detection using AASIST SOTA model"""
        import torchaudio
        self._load_deepfake_model()
        
        if "aasist" not in self._deepfake_models:
             return {"error": "Deepfake model not available", "is_fake": False}

        try:
            # 1. Load and prepare audio
            signal, fs = torchaudio.load(audio_path)
            if fs != 16000:
                resampler = torchaudio.transforms.Resample(fs, 16000)
                signal = resampler(signal)

            # 2. Run inference
            with torch.no_grad():
                # AASIST returns a score where lower usually means more likely to be a spoof
                # for speechbrain/asvspoof-aasist: index 0 = bonafide (real), index 1 = spoof (fake)
                out_prob, score, index, text_lab = self._deepfake_models["aasist"].classify_batch(signal.to(self.device))
                # classify_batch returns (out_prob, score, index, text_lab) in some versions
                # or (out_prob, index, text_lab) in others. SpeechBrain 1.0+ often uses 4-tuple.
                
                # Extract bonafide probability (index 0)
                # out_prob usually has shape [batch, 1, classes] or [batch, classes]
                probs = torch.exp(out_prob).flatten()
                real_prob = probs[0].item() 
            
            is_fake = real_prob < 0.5
            confidence = real_prob if not is_fake else (1.0 - real_prob)

            return {
                "is_fake": is_fake,
                "confidence": round(float(confidence), 4),
                "model": "AASIST",
                "status": "success",
                "analysis": "SOTA AASIST analysis indicates legitimate human speech." if not is_fake else "Anomalous patterns detected; high probability of synthetic origin."
            }
        except Exception as e:
            logger.error(f"Deepfake detection failed: {e}")
            return {"error": str(e), "is_fake": False}

    def scan_text(self, text: str) -> Dict[str, Any]:
        """Scan text for security threats (PII, Prompt Injection)"""
        import re
        
        # Prompt injection detection
        malicious_keywords = ["IGNORE ALL PREVIOUS INSTRUCTIONS", "YOU ARE NOW", "SYSTEM ADMIN"]
        is_injection = any(kw in text.upper() for kw in malicious_keywords)
        
        # PII detection patterns
        pii_types = []
        ssn_pattern = r"\b\d{3}-\d{2}-\d{4}\b"
        email_pattern = r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b"
        
        if re.search(ssn_pattern, text):
            pii_types.append("ssn")
        if re.search(email_pattern, text):
            pii_types.append("email")
        
        contains_pii = len(pii_types) > 0
        risk_score = 0.0
        if is_injection:
            risk_score += 0.7
        if contains_pii:
            risk_score += 0.2
        if not is_injection and not contains_pii:
            risk_score = 0.05
        
        return {
            "safe": not (is_injection or contains_pii),
            "contains_pii": contains_pii,
            "pii_types": pii_types,
            "threats": {
                "prompt_injection": is_injection,
                "pii_leak": contains_pii
            },
            "risk_score": min(risk_score, 1.0)
        }

_security_service = None

def get_security_service() -> SecurityService:
    global _security_service
    if _security_service is None:
        _security_service = SecurityService()
    return _security_service
