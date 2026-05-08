import hashlib
import hmac
import os
from datetime import UTC, datetime, timedelta

import jwt

from time_manager.infra.config import settings


class Pbkdf2PasswordHasher:
    def hash(self, password: str) -> str:
        salt = os.urandom(16)
        digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, 100_000)
        return f"{salt.hex()}:{digest.hex()}"

    def verify(self, password: str, password_hash: str) -> bool:
        salt_hex, digest_hex = password_hash.split(":", 1)
        digest = hashlib.pbkdf2_hmac("sha256", password.encode(), bytes.fromhex(salt_hex), 100_000)
        return hmac.compare_digest(digest.hex(), digest_hex)


class PyJwtTokenProvider:
    def create_access_token(self, subject: str) -> str:
        expires_at = datetime.now(UTC) + timedelta(minutes=settings.access_token_expire_minutes)
        payload = {"sub": subject, "exp": expires_at}
        return jwt.encode(payload, settings.secret_key, algorithm=settings.jwt_algorithm)
