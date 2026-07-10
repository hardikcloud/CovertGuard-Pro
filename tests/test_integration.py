"""Integration tests for the full workflow."""

import pytest
from src.crypto import CryptoEngine
from src.stego_image import hide_in_image, extract_from_image
from src.stego_audio import hide_in_audio, extract_from_audio
from src.stego_text import hide_in_text, extract_from_text
from src.detector import detect_steganography


class TestIntegration:
    def test_full_hide_extract_decrypt_image(
        self, sample_image, sample_message, password, tmp_path
    ):
        stego_path = str(tmp_path / "stego.png")
        encrypted_path = str(tmp_path / "encrypted.bin")

        engine = CryptoEngine(password)
        encrypted = engine.encrypt(sample_message)
        hide_in_image(sample_image, encrypted, stego_path)

        extracted = extract_from_image(stego_path)
        assert extracted == encrypted

        decrypted = engine.decrypt(extracted)
        assert decrypted == sample_message

    def test_full_hide_extract_decrypt_audio(
        self, sample_wav, sample_message, password, tmp_path
    ):
        stego_path = str(tmp_path / "stego.wav")

        engine = CryptoEngine(password)
        encrypted = engine.encrypt(sample_message)
        hide_in_audio(sample_wav, encrypted, stego_path)

        extracted = extract_from_audio(stego_path)
        decrypted = engine.decrypt(extracted)
        assert decrypted == sample_message

    def test_text_steganography_roundtrip(self, sample_message, password):
        engine = CryptoEngine(password)
        encrypted = engine.encrypt(sample_message)

        cover_text = "This is a normal looking text file."
        stego_text = hide_in_text(cover_text, encrypted)
        assert stego_text.startswith(cover_text)

        extracted = extract_from_text(stego_text)
        decrypted = engine.decrypt(extracted)
        assert decrypted == sample_message

    def test_detection_after_hiding(
        self, sample_image, sample_message, password, tmp_path
    ):
        stego_path = str(tmp_path / "stego.png")
        engine = CryptoEngine(password)
        encrypted = engine.encrypt(sample_message)
        hide_in_image(sample_image, encrypted, stego_path)

        result = detect_steganography(stego_path)
        assert result["is_suspicious"] is True
