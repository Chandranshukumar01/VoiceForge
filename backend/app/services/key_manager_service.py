import os
import json
import logging
from pathlib import Path
from typing import Dict, List, Optional
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
import base64

logger = logging.getLogger(__name__)

class SecureKeyStorage:
    """
    SecureKeyStorage provides AES-256 encrypted local storage for API keys.
    It generates a master key locally and encrypts all stored keys at rest.
    """
    def __init__(self, storage_path: str = None):
        if storage_path is None:
            # Store keys config locally in user's home directory or app data
            self.storage_path = Path.home() / ".voiceforge" / "api_keys.json"
        else:
            self.storage_path = Path(storage_path)
            
        self.storage_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_encryption_key()

    def _init_encryption_key(self):
        """Initialize or load the local master encryption key"""
        try:
            key_path = self.storage_path.parent / ".master_key"
            if key_path.exists():
                with open(key_path, "rb") as f:
                    self.fernet = Fernet(f.read())
            else:
                key = Fernet.generate_key()
                with open(key_path, "wb") as f:
                    f.write(key)
                
                # Try to secure permissions (works best on Unix, but might not do much on Windows)
                try:
                    key_path.chmod(0o600)
                except Exception:
                    pass
                
                self.fernet = Fernet(key)
        except Exception as e:
            logger.error(f"Failed to initialize master encryption key: {e}")
            raise

    def _read_storage(self) -> Dict[str, str]:
        if not self.storage_path.exists():
            return {}
        try:
            with open(self.storage_path, "r") as f:
                return json.load(f)
        except Exception as e:
            logger.error(f"Failed to read key storage: {e}")
            return {}

    def _write_storage(self, data: Dict[str, str]):
        self.storage_path.parent.mkdir(parents=True, exist_ok=True)
        try:
            with open(self.storage_path, "w") as f:
                json.dump(data, f)
            try:
                self.storage_path.chmod(0o600)
            except Exception:
                pass
        except Exception as e:
            logger.error(f"Failed to write key storage: {e}")

    def store_key(self, provider: str, api_key: str):
        data = self._read_storage()
        encrypted_key = self.fernet.encrypt(api_key.encode()).decode()
        data[provider] = encrypted_key
        self._write_storage(data)
        logger.info(f"API key for {provider} stored securely.")

    def get_key(self, provider: str) -> Optional[str]:
        # 1. Environment variables have highest priority
        env_key = os.getenv(f"{provider.upper()}_API_KEY")
        if env_key:
            return env_key
            
        # 2. Check secure storage
        data = self._read_storage()
        encrypted_key = data.get(provider)
        if not encrypted_key:
            return None
        try:
            return self.fernet.decrypt(encrypted_key.encode()).decode()
        except Exception as e:
            logger.error(f"Failed to decrypt key for {provider}: {e}")
            return None

    def remove_key(self, provider: str):
        data = self._read_storage()
        if provider in data:
            del data[provider]
            self._write_storage(data)
            logger.info(f"API key for {provider} removed.")

    def list_configured_providers(self) -> List[str]:
        data = self._read_storage()
        env_providers = [k.replace("_API_KEY", "").lower() for k in os.environ.keys() if k.endswith("_API_KEY")]
        return list(set(list(data.keys()) + env_providers))

_key_storage = None

def get_key_storage() -> SecureKeyStorage:
    global _key_storage
    if _key_storage is None:
        _key_storage = SecureKeyStorage()
    return _key_storage
