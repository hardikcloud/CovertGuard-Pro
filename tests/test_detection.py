"""Tests for detection module."""

import pytest
import numpy as np
from PIL import Image
from src.detector import SteganographyDetector, detect_steganography, scan_directory


class TestDetector:
    def test_detect_clean_image(self, sample_image):
        result = detect_steganography(sample_image)
        assert "entropy" in result
        assert "is_suspicious" in result

    def test_detect_stego_image(self, sample_image, sample_message, tmp_path):
        from src.stego_image import hide_in_image

        stego_path = str(tmp_path / "stego.png")
        hide_in_image(sample_image, sample_message, stego_path)

        result = detect_steganography(stego_path)
        assert result["is_suspicious"] is True

    def test_detector_class(self, sample_image):
        detector = SteganographyDetector(sample_image)
        result = detector.scan()
        assert result["file"] == sample_image

    def test_scan_directory(self, sample_image, sample_message, tmp_path):
        from src.stego_image import hide_in_image

        stego_path = str(tmp_path / "stego.png")
        hide_in_image(sample_image, sample_message, stego_path)

        results = scan_directory(str(tmp_path))
        assert len(results) >= 1
