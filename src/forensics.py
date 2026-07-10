"""Forensic analysis module for steganography investigations."""

import json
import os
import hashlib
from datetime import datetime
from .detector import SteganographyDetector
from .stego_image import extract_from_image
from .stego_audio import extract_from_audio
from .stego_pdf import extract_from_pdf
from .stego_qr import extract_from_qr
from .stego_text import extract_from_text


class ForensicAnalyzer:
    """Complete forensic analysis workflow for steganography detection."""

    SUPPORTED_IMAGE = (".jpg", ".jpeg", ".png", ".bmp", ".gif")
    SUPPORTED_AUDIO = (".wav", ".mp3", ".flac")
    SUPPORTED_PDF = (".pdf")
    SUPPORTED_QR = (".png", ".jpg", ".jpeg", ".bmp")

    def __init__(self):
        self.report = {
            "timestamp": datetime.now().isoformat(),
            "files_analyzed": [],
            "detections": [],
            "extractions": [],
            "summary": {},
        }

    def _calculate_hash(self, file_path: str) -> dict:
        hashes = {}
        with open(file_path, "rb") as f:
            data = f.read()
            hashes["md5"] = hashlib.md5(data).hexdigest()
            hashes["sha1"] = hashlib.sha1(data).hexdigest()
            hashes["sha256"] = hashlib.sha256(data).hexdigest()
        return hashes

    def analyze_file(self, file_path: str) -> dict:
        result = {
            "file": file_path,
            "hashes": self._calculate_hash(file_path),
            "size": os.path.getsize(file_path),
            "detection": None,
            "extraction_attempt": None,
        }

        detector = SteganographyDetector(file_path)
        detection = detector.scan()
        result["detection"] = detection
        self.report["detections"].append(detection)

        ext = os.path.splitext(file_path)[1].lower()
        try:
            if ext in self.SUPPORTED_IMAGE:
                extracted = extract_from_image(file_path)
                result["extraction_attempt"] = {
                    "success": True,
                    "size": len(extracted),
                    "sample": extracted[:100].decode("utf-8", errors="replace"),
                }
            elif ext in self.SUPPORTED_AUDIO:
                extracted = extract_from_audio(file_path)
                result["extraction_attempt"] = {
                    "success": True,
                    "size": len(extracted),
                }
            elif ext == self.SUPPORTED_PDF:
                extracted = extract_from_pdf(file_path)
                result["extraction_attempt"] = {
                    "success": True,
                    "size": len(extracted),
                }
            elif ext in (".png", ".jpg", ".jpeg", ".bmp"):
                extracted = extract_from_qr(file_path)
                result["extraction_attempt"] = {
                    "success": True,
                    "size": len(extracted),
                }
            else:
                result["extraction_attempt"] = {
                    "success": False,
                    "reason": "Unsupported format",
                }
        except Exception as e:
            result["extraction_attempt"] = {
                "success": False,
                "reason": str(e),
            }

        self.report["files_analyzed"].append(result)
        return result

    def analyze_directory(self, directory: str) -> dict:
        for root, _, files in os.walk(directory):
            for file in files:
                file_path = os.path.join(root, file)
                self.analyze_file(file_path)

        self.report["summary"] = {
            "total_files": len(self.report["files_analyzed"]),
            "suspicious_files": sum(
                1
                for d in self.report["detections"]
                if d.get("is_suspicious", False)
            ),
            "successful_extractions": sum(
                1
                for e in self.report["extractions"]
                if e.get("success", False)
            ),
        }

        return self.report

    def generate_report(self, output_path: str, fmt: str = "json") -> None:
        if fmt == "json":
            with open(output_path, "w") as f:
                json.dump(self.report, f, indent=2)
        elif fmt == "text":
            with open(output_path, "w") as f:
                f.write("CovertGuard Pro Forensic Report\n")
                f.write("=" * 40 + "\n\n")
                f.write(f"Generated: {self.report['timestamp']}\n\n")
                for file_info in self.report["files_analyzed"]:
                    f.write(f"File: {file_info['file']}\n")
                    f.write(f"  Size: {file_info['size']} bytes\n")
                    f.write(f"  SHA256: {file_info['hashes']['sha256']}\n")
                    det = file_info["detection"]
                    f.write(f"  Suspicious: {det.get('is_suspicious', False)}\n")
                    f.write(f"  Entropy: {det.get('entropy', 'N/A')}\n\n")


def forensic_analysis(
    file_path: str, output_path: str = None, fmt: str = "json"
) -> dict:
    analyzer = ForensicAnalyzer()
    result = analyzer.analyze_file(file_path)
    if output_path:
        analyzer.generate_report(output_path, fmt)
    return result


def forensic_scan_directory(
    directory: str, output_path: str = None, fmt: str = "json"
) -> dict:
    analyzer = ForensicAnalyzer()
    report = analyzer.analyze_directory(directory)
    if output_path:
        analyzer.generate_report(output_path, fmt)
    return report
