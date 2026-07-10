"""Tests for audio steganography module."""

import pytest
from src.stego_audio import AudioStego, hide_in_audio, extract_from_audio


class TestAudioStego:
    def test_embed_extract_roundtrip(self, sample_wav, sample_message, tmp_path):
        output = str(tmp_path / "stego_audio.wav")
        hide_in_audio(sample_wav, sample_message, output)
        extracted = extract_from_audio(output)
        assert extracted == sample_message

    def test_stego_class_direct(self, sample_wav, sample_message, tmp_path):
        stego = AudioStego(sample_wav)
        output = str(tmp_path / "stego_direct.wav")
        stego.embed(sample_message, output)
        extracted = extract_from_audio(output)
        assert extracted == sample_message
