"""AES-256 encryption module (PBKDF2 + AES-CBC + HMAC-SHA256)."""

import os
import base64
import hashlib
import hmac

from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC

from .pure_aes import aes_cbc_encrypt, aes_cbc_decrypt


class CryptoEngine:
    """Military-grade AES-256 encryption with PBKDF2 key derivation (password-based)."""

    SALT_LENGTH = 16
    ITERATIONS = 100_000
    KEY_LENGTH = 32

    def __init__(self, password: str):
        self.password = password.encode("utf-8")

    def _derive_key(self, salt: bytes) -> bytes:
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=self.KEY_LENGTH,
            salt=salt,
            iterations=self.ITERATIONS,
        )
        key = base64.urlsafe_b64encode(kdf.derive(self.password))
        return key

    def encrypt(self, data: bytes) -> bytes:
        salt = os.urandom(self.SALT_LENGTH)
        key = self._derive_key(salt)
        fernet = Fernet(key)
        encrypted = fernet.encrypt(data)
        return salt + encrypted

    def decrypt(self, data: bytes) -> bytes:
        salt = data[: self.SALT_LENGTH]
        encrypted = data[self.SALT_LENGTH :]
        key = self._derive_key(salt)
        fernet = Fernet(key)
        return fernet.decrypt(encrypted)

    @staticmethod
    def encrypt_file(input_path: str, output_path: str, password: str) -> None:
        engine = CryptoEngine(password)
        with open(input_path, "rb") as f:
            plaintext = f.read()
        encrypted = engine.encrypt(plaintext)
        with open(output_path, "wb") as f:
            f.write(encrypted)

    @staticmethod
    def decrypt_file(input_path: str, output_path: str, password: str) -> None:
        engine = CryptoEngine(password)
        with open(input_path, "rb") as f:
            encrypted = f.read()
        plaintext = engine.decrypt(encrypted)
        with open(output_path, "wb") as f:
            f.write(plaintext)


class KeyCryptoEngine:
    """Key-based encryption using the secret key from decryptor.py.

    Uses the same pure-Python AES-256 as decryptor.py for compatibility.
    Format: salt(16) + iv(16) + ciphertext + hmac(32)
    """

    SALT_LENGTH = 16
    IV_LENGTH = 16
    ITERATIONS = 100_000
    KEY_LENGTH = 32

    def __init__(self, secret_key: bytes):
        self.secret_key = secret_key

    def _derive_key(self, salt: bytes) -> bytes:
        return hashlib.pbkdf2_hmac(
            "sha256", self.secret_key, salt, self.ITERATIONS, dklen=self.KEY_LENGTH
        )

    def encrypt(self, data: bytes) -> bytes:
        salt = os.urandom(self.SALT_LENGTH)
        iv = os.urandom(self.IV_LENGTH)
        key = self._derive_key(salt)

        ciphertext = aes_cbc_encrypt(key, iv, data)

        computed_hmac = hmac.new(key, ciphertext, hashlib.sha256).digest()

        return salt + iv + ciphertext + computed_hmac

    def decrypt(self, data: bytes) -> bytes:
        if len(data) < self.SALT_LENGTH + self.IV_LENGTH + 32:
            raise ValueError("Data too short")

        salt = data[: self.SALT_LENGTH]
        iv = data[self.SALT_LENGTH : self.SALT_LENGTH + self.IV_LENGTH]
        stored_hmac = data[-32:]
        ciphertext = data[self.SALT_LENGTH + self.IV_LENGTH : -32]

        key = self._derive_key(salt)

        computed_hmac = hmac.new(key, ciphertext, hashlib.sha256).digest()
        if not hmac.compare_digest(stored_hmac, computed_hmac):
            raise ValueError("HMAC verification failed")

        return aes_cbc_decrypt(key, iv, ciphertext)

    @classmethod
    def from_decryptor(cls) -> "KeyCryptoEngine":
        from .keygen import extract_key_from_decryptor

        secret_key = extract_key_from_decryptor()
        return cls(secret_key)
