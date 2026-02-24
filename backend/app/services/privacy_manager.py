"""
GDPR/CCPA Privacy Manager Service
Handles consent management, data export, auto-purge, and right-to-erasure.
"""

import os
import json
import logging
import shutil
from pathlib import Path
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional
from dataclasses import dataclass, field, asdict

logger = logging.getLogger(__name__)

@dataclass
class ConsentRecord:
    user_id: str
    purpose: str
    granted: bool
    timestamp: str
    expires_at: Optional[str] = None

@dataclass
class PrivacyProfile:
    user_id: str
    consents: List[ConsentRecord] = field(default_factory=list)
    data_retention_days: int = 90
    auto_purge_enabled: bool = True
    created_at: str = ""
    last_updated: str = ""


class PrivacyManager:
    """
    Manages user privacy preferences, consent records, and data lifecycle.
    
    Features:
    - Consent management (record/revoke per purpose)
    - Right to erasure (GDPR Art. 17)
    - Data export (GDPR Art. 20 - data portability)
    - Auto-purge of expired data
    - Audit trail
    """

    CONSENT_PURPOSES = [
        "voice_processing",       # Processing voice for STT/TTS
        "voice_cloning",          # Storing voice samples for cloning
        "analytics",              # Usage analytics
        "model_improvement",      # Using data to improve models
        "third_party_apis",       # Sending data to external APIs
    ]

    def __init__(self, data_dir: str = None):
        if data_dir:
            self.data_dir = Path(data_dir)
        else:
            self.data_dir = Path.home() / ".voiceforge" / "privacy"
        self.data_dir.mkdir(parents=True, exist_ok=True)

    def _profile_path(self, user_id: str) -> Path:
        return self.data_dir / f"{user_id}.json"

    def _audit_path(self) -> Path:
        return self.data_dir / "audit_log.jsonl"

    def _log_audit(self, user_id: str, action: str, details: str = ""):
        entry = {
            "timestamp": datetime.utcnow().isoformat(),
            "user_id": user_id,
            "action": action,
            "details": details
        }
        with open(self._audit_path(), "a") as f:
            f.write(json.dumps(entry) + "\n")

    def get_profile(self, user_id: str) -> PrivacyProfile:
        path = self._profile_path(user_id)
        if path.exists():
            with open(path, "r") as f:
                data = json.load(f)
            consents = [ConsentRecord(**c) for c in data.get("consents", [])]
            return PrivacyProfile(
                user_id=data["user_id"],
                consents=consents,
                data_retention_days=data.get("data_retention_days", 90),
                auto_purge_enabled=data.get("auto_purge_enabled", True),
                created_at=data.get("created_at", ""),
                last_updated=data.get("last_updated", "")
            )
        return PrivacyProfile(
            user_id=user_id,
            created_at=datetime.utcnow().isoformat(),
            last_updated=datetime.utcnow().isoformat()
        )

    def save_profile(self, profile: PrivacyProfile):
        profile.last_updated = datetime.utcnow().isoformat()
        data = {
            "user_id": profile.user_id,
            "consents": [asdict(c) for c in profile.consents],
            "data_retention_days": profile.data_retention_days,
            "auto_purge_enabled": profile.auto_purge_enabled,
            "created_at": profile.created_at,
            "last_updated": profile.last_updated
        }
        with open(self._profile_path(profile.user_id), "w") as f:
            json.dump(data, f, indent=2)

    def grant_consent(self, user_id: str, purpose: str, retention_days: int = 90) -> ConsentRecord:
        if purpose not in self.CONSENT_PURPOSES:
            raise ValueError(f"Unknown consent purpose: {purpose}. Valid: {self.CONSENT_PURPOSES}")

        profile = self.get_profile(user_id)
        now = datetime.utcnow()
        consent = ConsentRecord(
            user_id=user_id,
            purpose=purpose,
            granted=True,
            timestamp=now.isoformat(),
            expires_at=(now + timedelta(days=retention_days)).isoformat()
        )

        # Replace existing consent for same purpose
        profile.consents = [c for c in profile.consents if c.purpose != purpose]
        profile.consents.append(consent)
        self.save_profile(profile)
        self._log_audit(user_id, "consent_granted", f"purpose={purpose}")
        return consent

    def revoke_consent(self, user_id: str, purpose: str):
        profile = self.get_profile(user_id)
        profile.consents = [c for c in profile.consents if c.purpose != purpose]
        self.save_profile(profile)
        self._log_audit(user_id, "consent_revoked", f"purpose={purpose}")

    def has_consent(self, user_id: str, purpose: str) -> bool:
        profile = self.get_profile(user_id)
        for c in profile.consents:
            if c.purpose == purpose and c.granted:
                if c.expires_at:
                    if datetime.fromisoformat(c.expires_at) > datetime.utcnow():
                        return True
                else:
                    return True
        return False

    def export_user_data(self, user_id: str) -> Dict[str, Any]:
        """GDPR Art. 20 - Data portability: export all user data as JSON"""
        profile = self.get_profile(user_id)

        # Collect all user data from storage
        user_data_dir = Path.home() / ".voiceforge" / "user_data" / user_id
        files = []
        if user_data_dir.exists():
            for f in user_data_dir.rglob("*"):
                if f.is_file():
                    files.append(str(f.relative_to(user_data_dir)))

        export = {
            "user_id": user_id,
            "export_timestamp": datetime.utcnow().isoformat(),
            "privacy_profile": asdict(profile),
            "stored_files": files,
            "data_categories": {
                "voice_recordings": [],
                "transcriptions": [],
                "voice_clones": [],
                "preferences": {}
            }
        }

        self._log_audit(user_id, "data_exported")
        return export

    def erase_user_data(self, user_id: str) -> Dict[str, Any]:
        """GDPR Art. 17 - Right to erasure: delete all user data"""
        erased = {"files_deleted": 0, "profiles_deleted": 0}

        # Delete privacy profile
        profile_path = self._profile_path(user_id)
        if profile_path.exists():
            profile_path.unlink()
            erased["profiles_deleted"] += 1

        # Delete user data directory
        user_data_dir = Path.home() / ".voiceforge" / "user_data" / user_id
        if user_data_dir.exists():
            file_count = sum(1 for _ in user_data_dir.rglob("*") if _.is_file())
            shutil.rmtree(user_data_dir)
            erased["files_deleted"] = file_count

        # Delete voice clones
        clones_dir = Path.home() / ".voiceforge" / "clones" / user_id
        if clones_dir.exists():
            shutil.rmtree(clones_dir)

        self._log_audit(user_id, "data_erased", json.dumps(erased))
        return erased

    def auto_purge_expired(self) -> Dict[str, int]:
        """Purge data for users whose retention period has expired"""
        purged = {"users_purged": 0, "consents_expired": 0}
        now = datetime.utcnow()

        for profile_file in self.data_dir.glob("*.json"):
            if profile_file.name == "audit_log.jsonl":
                continue
            try:
                with open(profile_file) as f:
                    data = json.load(f)

                if not data.get("auto_purge_enabled", True):
                    continue

                # Check if all consents have expired
                consents = data.get("consents", [])
                active = False
                for c in consents:
                    if c.get("expires_at"):
                        if datetime.fromisoformat(c["expires_at"]) > now:
                            active = True
                        else:
                            purged["consents_expired"] += 1

                if not active and consents:
                    user_id = data["user_id"]
                    self.erase_user_data(user_id)
                    purged["users_purged"] += 1

            except Exception as e:
                logger.error(f"Error processing {profile_file}: {e}")

        return purged


_privacy_manager = None

def get_privacy_manager() -> PrivacyManager:
    global _privacy_manager
    if _privacy_manager is None:
        _privacy_manager = PrivacyManager()
    return _privacy_manager
