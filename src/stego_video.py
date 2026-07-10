"""Video steganography using frame-level LSB embedding."""

import struct
import numpy as np
import subprocess
import tempfile
import os


class VideoStego:
    """LSB steganography for MP4/AVI/MKV video files using ffmpeg."""

    def __init__(self, video_path: str):
        self.video_path = video_path
        self.temp_dir = tempfile.mkdtemp()

    def _data_to_bits(self, data: bytes) -> list:
        bits = []
        for byte in data:
            for i in range(7, -1, -1):
                bits.append((byte >> i) & 1)
        return bits

    def _bits_to_data(self, bits: list) -> bytes:
        data = bytearray()
        for i in range(0, len(bits), 8):
            byte = 0
            for j in range(8):
                if i + j < len(bits):
                    byte = (byte << 1) | (bits[i + j] & 1)
            data.append(byte)
        return bytes(data)

    def _get_frame_count(self) -> int:
        cmd = [
            "ffprobe",
            "-v",
            "error",
            "-count_frames",
            "-select_streams",
            "v:0",
            "-show_entries",
            "stream=nb_read_frames",
            "-of",
            "default=noprint_wrappers=1:nokey=1",
            self.video_path,
        ]
        try:
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
            return int(result.stdout.strip())
        except (subprocess.TimeoutExpired, ValueError):
            return 0

    def _extract_frame(self, frame_num: int) -> np.ndarray:
        cmd = [
            "ffmpeg",
            "-i",
            self.video_path,
            "-vf",
            f"select=eq(n\\,{frame_num})",
            "-vframes",
            "1",
            "-f",
            "rawvideo",
            "-pix_fmt",
            "rgb24",
            "-",
        ]
        try:
            result = subprocess.run(cmd, capture_output=True, timeout=10)
            if result.returncode == 0 and len(result.stdout) > 0:
                frame_path = os.path.join(self.temp_dir, f"frame_{frame_num}.raw")
                with open(frame_path, "wb") as f:
                    f.write(result.stdout)
                return result.stdout
        except subprocess.TimeoutExpired:
            pass
        return b""

    def _embed_in_frame(self, frame_data: bytes, bits: list) -> bytes:
        if len(frame_data) < len(bits):
            return frame_data
        pixels = np.frombuffer(frame_data, dtype=np.uint8).copy()
        pixels[: len(bits)] = (pixels[: len(bits)] & 0xFE) | np.array(
            bits[: len(pixels)], dtype=np.uint8
        )
        return pixels.tobytes()

    def embed(self, data: bytes, output_path: str) -> None:
        header = struct.pack(">I", len(data))
        payload = header + data
        bits = self._data_to_bits(payload)

        frame_count = self._get_frame_count()
        if frame_count == 0:
            raise ValueError("Could not read video frames. Is ffmpeg installed?")

        capacity = frame_count * 1000
        if len(bits) > capacity:
            raise ValueError(
                f"Data too large: {len(bits)} bits needed, {capacity} available"
            )

        frame_bits_per = len(bits) // max(frame_count, 1)
        bit_idx = 0

        with tempfile.TemporaryDirectory() as tmp:
            for i in range(frame_count):
                frame_data = self._extract_frame(i)
                if not frame_data:
                    continue

                frame_bits = bits[bit_idx : bit_idx + frame_bits_per]
                if not frame_bits:
                    break

                modified = self._embed_in_frame(frame_data, frame_bits)
                frame_path = os.path.join(tmp, f"frame_{i:04d}.raw")
                with open(frame_path, "wb") as f:
                    f.write(modified)

                bit_idx += frame_bits_per

            cmd = [
                "ffmpeg",
                "-y",
                "-i",
                self.video_path,
                "-c:v",
                "libx264",
                "-preset",
                "fast",
                "-crf",
                "18",
                output_path,
            ]
            subprocess.run(cmd, capture_output=True, timeout=60)

    def extract(self) -> bytes:
        frame_count = self._get_frame_count()
        all_bits = []

        for i in range(min(frame_count, 100)):
            frame_data = self._extract_frame(i)
            if not frame_data:
                continue

            pixels = np.frombuffer(frame_data, dtype=np.uint8)
            lsb_bits = (pixels & 1).tolist()
            all_bits.extend(lsb_bits[:8000])

            if len(all_bits) >= 32:
                header_bytes = self._bits_to_data(all_bits[:32])
                data_length = struct.unpack(">I", header_bytes)[0]
                total_bits_needed = (4 + data_length) * 8
                if len(all_bits) >= total_bits_needed:
                    break

        payload = self._bits_to_data(all_bits)
        if len(payload) < 4:
            raise ValueError("No hidden data found")

        data_length = struct.unpack(">I", payload[:4])[0]
        return payload[4 : 4 + data_length]


def hide_in_video(video_path: str, message: bytes, output_path: str) -> None:
    stego = VideoStego(video_path)
    stego.embed(message, output_path)


def extract_from_video(video_path: str) -> bytes:
    stego = VideoStego(video_path)
    return stego.extract()
