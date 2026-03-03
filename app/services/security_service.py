
import os
import base64
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from app.config import settings

class SecurityService:
    """Handles encryption and decryption of sensitive credentials at rest."""
    
    _fernet = None

    @classmethod
    def _get_fernet(cls):
        if cls._fernet is None:
            # Derive a key from settings.jwt_secret
            password = settings.jwt_secret.encode()
            salt = b'ai_growth_os_salt' # Fixed salt for deterministic key derivation
            kdf = PBKDF2HMAC(
                algorithm=hashes.SHA256(),
                length=32,
                salt=salt,
                iterations=100000,
            )
            key = base64.urlsafe_b64encode(kdf.derive(password))
            cls._fernet = Fernet(key)
        return cls._fernet

    @classmethod
    def encrypt(cls, data: str) -> str:
        """Encrypts a string."""
        if not data:
            return ""
        return cls._get_fernet().encrypt(data.encode()).decode()

    @classmethod
    def decrypt(cls, token: str) -> str:
        """Decrypts a token."""
        if not token:
            return ""
        try:
            return cls._get_fernet().decrypt(token.encode()).decode()
        except Exception:
            return "DECRYPTION_FAILED"
