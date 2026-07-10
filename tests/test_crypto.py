"""Tests for crypto module."""

import pytest
from src.crypto import CryptoEngine


class TestCryptoEngine:
    def test_encrypt_decrypt_roundtrip(self, password, sample_message):
        engine = CryptoEngine(password)
        encrypted = engine.encrypt(sample_message)
        decrypted = engine.decrypt(encrypted)
        assert decrypted == sample_message

    def test_different_passwords_fail(self, password, sample_message):
        engine1 = CryptoEngine(password)
        engine2 = CryptoEngine("WrongPassword123!")
        encrypted = engine1.encrypt(sample_message)
        with pytest.raises(Exception):
            engine2.decrypt(encrypted)

    def test_different_encryptions(self, password, sample_message):
        engine = CryptoEngine(password)
        enc1 = engine.encrypt(sample_message)
        enc2 = engine.encrypt(sample_message)
        assert enc1 != enc2

    def test_encrypt_empty_data(self, password):
        engine = CryptoEngine(password)
        encrypted = engine.encrypt(b"")
        decrypted = engine.decrypt(encrypted)
        assert decrypted == b""

    def test_encrypt_large_data(self, password):
        engine = CryptoEngine(password)
        large_data = b"x" * 100000
        encrypted = engine.encrypt(large_data)
        decrypted = engine.decrypt(encrypted)
        assert decrypted == large_data

    def test_encrypt_decrypt_file(self, password, tmp_path):
        input_file = tmp_path / "input.txt"
        encrypted_file = tmp_path / "encrypted.bin"
        decrypted_file = tmp_path / "decrypted.txt"

        content = b"File content to encrypt"
        input_file.write_bytes(content)

        CryptoEngine.encrypt_file(str(input_file), str(encrypted_file), password)
        CryptoEngine.decrypt_file(str(encrypted_file), str(decrypted_file), password)

        assert decrypted_file.read_bytes() == content
