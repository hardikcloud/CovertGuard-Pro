"""Test configuration for CovertGuard Pro."""

import os
import pytest
import numpy as np
from PIL import Image
import wave
import struct


@pytest.fixture
def sample_image(tmp_path):
    img = Image.fromarray(
        np.random.randint(0, 256, (100, 100, 3), dtype=np.uint8)
    )
    path = tmp_path / "test_image.png"
    img.save(path)
    return str(path)


@pytest.fixture
def sample_wav(tmp_path):
    sample_rate = 44100
    duration = 1
    num_samples = sample_rate * duration
    samples = np.random.randint(-32768, 32767, num_samples, dtype=np.int16)

    path = tmp_path / "test_audio.wav"
    with wave.open(str(path), "wb") as wav:
        wav.setnchannels(1)
        wav.setsampwidth(2)
        wav.setframerate(sample_rate)
        wav.writeframes(samples.tobytes())
    return str(path)


@pytest.fixture
def sample_pdf(tmp_path):
    path = tmp_path / "test_document.pdf"
    with open(path, "wb") as f:
        f.write(b"%PDF-1.4\n")
        f.write(b"1 0 obj<</Type/Catalog/Pages 2 0 R>>endobj\n")
        f.write(b"2 0 obj<</Type/Pages/Kids[3 0 R]/Count 1>>endobj\n")
        f.write(b"3 0 obj<</Type/Page/MediaBox[0 0 612 792]/Parent 2 0 R>>endobj\n")
        f.write(b"xref\n0 4\n")
        f.write(b"trailer<</Size 4/Root 1 0 R>>\n")
        f.write(b"startxref\n0\n%%EOF")
    return str(path)


@pytest.fixture
def sample_text():
    return "This is a sample text file with some content for testing."


@pytest.fixture
def password():
    return "SecurePassword123!"


@pytest.fixture
def sample_message():
    return b"Secret intelligence data that needs to be hidden."
