"""Steganography detection engine using entropy analysis."""

import math
import os
import numpy as np
from PIL import Image


class SteganographyDetector:
    """Entropy-based detection for steganographic content."""

    ENTROPY_THRESHOLD = 7.5
    CHI_SQUARE_THRESHOLD = 0.05
    LSB_ANALYSIS_THRESHOLD = 0.1

    def __init__(self, file_path: str):
        self.file_path = file_path
        self.results = {}

    def _calculate_entropy(self, data: bytes) -> float:
        if not data:
            return 0.0
        freq = [0] * 256
        for byte in data:
            freq[byte] += 1
        entropy = 0.0
        for count in freq:
            if count > 0:
                p = count / len(data)
                entropy -= p * math.log2(p)
        return entropy

    def _chi_square_test(self, data: bytes) -> float:
        if len(data) < 256:
            return 1.0
        freq = [0] * 256
        for byte in data:
            freq[byte] += 1
        expected = len(data) / 256
        chi_sq = sum(
            ((f - expected) ** 2) / expected for f in freq if f > 0
        )
        return chi_sq / (len(data) - 1)

    def _lsb_analysis(self, data: bytes) -> dict:
        bits = []
        for byte in data:
            for i in range(7, -1, -1):
                bits.append((byte >> i) & 1)

        lsb_zeros = bits[::2].count(0) / max(len(bits[::2]), 1)
        lsb_ones = bits[1::2].count(1) / max(len(bits[1::2]), 1)

        return {
            "lsb_zero_ratio": lsb_zeros,
            "lsb_one_ratio": lsb_ones,
            "imbalance": abs(lsb_zeros - lsb_ones),
        }

    def _image_analysis(self, file_path: str) -> dict:
        try:
            img = Image.open(file_path)
            pixels = np.array(img)
            flat = pixels.flatten()

            entropy = self._calculate_entropy(bytes(flat[:10000]))
            lsb_data = self._lsb_analysis(bytes(flat[:10000]))

            return {
                "entropy": entropy,
                "lsb_analysis": lsb_data,
                "suspicious": entropy > self.ENTROPY_THRESHOLD
                or lsb_data["imbalance"] < self.LSB_ANALYSIS_THRESHOLD,
            }
        except Exception as e:
            return {"error": str(e)}

    def _binary_analysis(self, file_path: str) -> dict:
        try:
            with open(file_path, "rb") as f:
                data = f.read()

            entropy = self._calculate_entropy(data)
            chi_sq = self._chi_square_test(data)
            lsb_data = self._lsb_analysis(data)

            return {
                "entropy": entropy,
                "chi_square": chi_sq,
                "lsb_analysis": lsb_data,
                "suspicious": entropy > self.ENTROPY_THRESHOLD
                or chi_sq < self.CHI_SQUARE_THRESHOLD,
            }
        except Exception as e:
            return {"error": str(e)}

    def scan(self) -> dict:
        ext = os.path.splitext(self.file_path)[1].lower()

        if ext in (".jpg", ".jpeg", ".png", ".bmp", ".gif"):
            self.results = self._image_analysis(self.file_path)
        else:
            self.results = self._binary_analysis(self.file_path)

        self.results["file"] = self.file_path
        self.results["is_suspicious"] = self.results.get("suspicious", False)

        return self.results

    def scan_directory(self, directory: str) -> list:
        results = []
        for root, _, files in os.walk(directory):
            for file in files:
                file_path = os.path.join(root, file)
                detector = SteganographyDetector(file_path)
                results.append(detector.scan())
        return results


def detect_steganography(file_path: str) -> dict:
    detector = SteganographyDetector(file_path)
    return detector.scan()


def scan_directory(directory: str) -> list:
    detector = SteganographyDetector("")
    return detector.scan_directory(directory)
