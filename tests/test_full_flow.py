"""Tests for the full end-to-end flow."""

import pytest
import os
import numpy as np
from PIL import Image
from src.keygen import create_decryptor, extract_key_from_decryptor, secret_key_exists
from src.crypto import CryptoEngine, KeyCryptoEngine
from src.stego_image import hide_in_image, extract_from_image
from src.stego_audio import hide_in_audio, extract_from_audio
from src.stego_pdf import hide_in_pdf, extract_from_pdf
from src.stego_network import DNSCovertChannel, ICMPCovertChannel


class TestKeyGeneration:
    def test_create_decryptor(self, tmp_path, monkeypatch):
        monkeypatch.setattr("src.keygen.get_project_root", lambda: str(tmp_path))
        path = create_decryptor()
        assert os.path.exists(path)
        assert secret_key_exists()

    def test_extract_key(self, tmp_path, monkeypatch):
        monkeypatch.setattr("src.keygen.get_project_root", lambda: str(tmp_path))
        create_decryptor()
        key = extract_key_from_decryptor()
        assert len(key) == 32

    def test_same_key_extracted(self, tmp_path, monkeypatch):
        monkeypatch.setattr("src.keygen.get_project_root", lambda: str(tmp_path))
        create_decryptor()
        key1 = extract_key_from_decryptor()
        key2 = extract_key_from_decryptor()
        assert key1 == key2


class TestKeyBasedEncryption:
    def test_encrypt_decrypt_roundtrip(self, tmp_path, monkeypatch):
        monkeypatch.setattr("src.keygen.get_project_root", lambda: str(tmp_path))
        create_decryptor()
        engine = KeyCryptoEngine.from_decryptor()
        message = b"Secret message for testing"
        encrypted = engine.encrypt(message)
        decrypted = engine.decrypt(encrypted)
        assert decrypted == message

    def test_different_encryptions(self, tmp_path, monkeypatch):
        monkeypatch.setattr("src.keygen.get_project_root", lambda: str(tmp_path))
        create_decryptor()
        engine = KeyCryptoEngine.from_decryptor()
        message = b"Same message"
        enc1 = engine.encrypt(message)
        enc2 = engine.encrypt(message)
        assert enc1 != enc2

    def test_large_data(self, tmp_path, monkeypatch):
        monkeypatch.setattr("src.keygen.get_project_root", lambda: str(tmp_path))
        create_decryptor()
        engine = KeyCryptoEngine.from_decryptor()
        message = b"x" * 100000
        encrypted = engine.encrypt(message)
        decrypted = engine.decrypt(encrypted)
        assert decrypted == message


class TestFullFlowImage:
    def test_hide_extract_decrypt_image(self, tmp_path, monkeypatch):
        monkeypatch.setattr("src.keygen.get_project_root", lambda: str(tmp_path))
        create_decryptor()

        img = Image.fromarray(
            np.random.randint(0, 256, (200, 200, 3), dtype=np.uint8)
        )
        carrier = tmp_path / "carrier.png"
        img.save(str(carrier))

        stego = tmp_path / "stego.png"
        message = b"Top secret message"

        engine = KeyCryptoEngine.from_decryptor()
        encrypted = engine.encrypt(message)
        hide_in_image(str(carrier), encrypted, str(stego))

        extracted = extract_from_image(str(stego))
        decrypted = engine.decrypt(extracted)
        assert decrypted == message


class TestFullFlowAudio:
    def test_hide_extract_decrypt_audio(self, tmp_path, monkeypatch):
        monkeypatch.setattr("src.keygen.get_project_root", lambda: str(tmp_path))
        create_decryptor()

        import wave
        sample_rate = 44100
        num_samples = sample_rate * 1
        samples = np.random.randint(-32768, 32767, num_samples, dtype=np.int16)
        carrier = tmp_path / "carrier.wav"
        with wave.open(str(carrier), "wb") as wav:
            wav.setnchannels(1)
            wav.setsampwidth(2)
            wav.setframerate(sample_rate)
            wav.writeframes(samples.tobytes())

        stego = tmp_path / "stego.wav"
        message = b"Secret audio message"

        engine = KeyCryptoEngine.from_decryptor()
        encrypted = engine.encrypt(message)
        hide_in_audio(str(carrier), encrypted, str(stego))

        extracted = extract_from_audio(str(stego))
        decrypted = engine.decrypt(extracted)
        assert decrypted == message


class TestFullFlowPDF:
    def test_hide_extract_decrypt_pdf(self, tmp_path, monkeypatch):
        monkeypatch.setattr("src.keygen.get_project_root", lambda: str(tmp_path))
        create_decryptor()

        carrier = tmp_path / "carrier.pdf"
        with open(str(carrier), "wb") as f:
            f.write(b"%PDF-1.4\n")
            f.write(b"1 0 obj<</Type/Catalog/Pages 2 0 R>>endobj\n")
            f.write(b"2 0 obj<</Type/Pages/Kids[3 0 R]/Count 1>>endobj\n")
            f.write(b"3 0 obj<</Type/Page/MediaBox[0 0 612 792]/Parent 2 0 R>>endobj\n")
            content_stream = b"BT /F1 12 Tf 100 700 Td (Hello World) Tj ET"
            f.write(b"4 0 obj<</Length " + str(len(content_stream)).encode() + b" >>stream\n")
            f.write(content_stream)
            f.write(b"\nendstream\nendobj\n")
            f.write(b"xref\n0 5\n")
            f.write(b"trailer<</Size 5/Root 1 0 R>>\n")
            f.write(b"startxref\n0\n%%EOF")
            f.write(b"\n" * 500)

        stego = tmp_path / "stego.pdf"
        message = b"Secret PDF message"

        engine = KeyCryptoEngine.from_decryptor()
        encrypted = engine.encrypt(message)
        hide_in_pdf(str(carrier), encrypted, str(stego))

        extracted = extract_from_pdf(str(stego))
        decrypted = engine.decrypt(extracted)
        assert decrypted == message


class TestDNSCovertChannel:
    def test_encode_decode_roundtrip(self):
        channel = DNSCovertChannel()
        message = b"Secret DNS message"
        queries = channel.encode_as_dns_queries(message)
        assert len(queries) > 0
        decoded = channel.decode_from_dns_queries(queries)
        assert decoded == message

    def test_large_message(self):
        channel = DNSCovertChannel()
        message = b"x" * 1000
        queries = channel.encode_as_dns_queries(message)
        decoded = channel.decode_from_dns_queries(queries)
        assert decoded == message


class TestICMPCovertChannel:
    def test_encode_decode_roundtrip(self):
        channel = ICMPCovertChannel()
        message = b"Secret ICMP message"
        packets = channel.encode_as_icmp(message)
        assert len(packets) > 0
        decoded = channel.decode_from_icmp(packets)
        assert decoded == message


class TestDecryptorFile:
    def test_decryptor_is_pure_python(self, tmp_path, monkeypatch):
        monkeypatch.setattr("src.keygen.get_project_root", lambda: str(tmp_path))
        path = create_decryptor()
        with open(path, "r") as f:
            content = f.read()
        assert "import" in content
        assert "SECRET_KEY" in content
        assert "def main" in content
        assert "from cryptography" not in content
        assert "from PIL" not in content
        assert "import numpy" not in content

    def test_decryptor_decrypts_hidden_message(self, tmp_path, monkeypatch):
        monkeypatch.setattr("src.keygen.get_project_root", lambda: str(tmp_path))
        create_decryptor()

        img = Image.fromarray(
            np.random.randint(0, 256, (200, 200, 3), dtype=np.uint8)
        )
        carrier = tmp_path / "carrier.png"
        img.save(str(carrier))

        stego = tmp_path / "stego.png"
        message = b"Hello from the decryptor test!"

        engine = KeyCryptoEngine.from_decryptor()
        encrypted = engine.encrypt(message)
        hide_in_image(str(carrier), encrypted, str(stego))

        ns = {}
        with open(str(tmp_path / "decryptor.py"), "r") as f:
            code = f.read()
        exec(compile(code, "decryptor.py", "exec"), ns)
        result = ns["decrypt_message"](str(stego))
        assert result == "Hello from the decryptor test!"

    def test_jpeg_carrier_outputs_png_and_decryptor_reads(self, tmp_path, monkeypatch):
        monkeypatch.setattr("src.keygen.get_project_root", lambda: str(tmp_path))
        create_decryptor()

        img = Image.fromarray(
            np.random.randint(0, 256, (200, 200, 3), dtype=np.uint8)
        )
        carrier = tmp_path / "photo.jpg"
        img.save(str(carrier), "JPEG", quality=100)

        output = tmp_path / "output.jpg"
        message = b"JPEG carrier test"
        engine = KeyCryptoEngine.from_decryptor()
        encrypted = engine.encrypt(message)
        actual_path = hide_in_image(str(carrier), encrypted, str(output))

        assert actual_path.endswith(".png")
        assert os.path.exists(actual_path)

        extracted = extract_from_image(actual_path)
        decrypted = engine.decrypt(extracted)
        assert decrypted == message

        ns = {}
        with open(str(tmp_path / "decryptor.py"), "r") as f:
            code = f.read()
        exec(compile(code, "decryptor.py", "exec"), ns)
        result = ns["decrypt_message"](actual_path)
        assert result == "JPEG carrier test"
