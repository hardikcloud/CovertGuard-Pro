"""QR code steganography using LSB embedding in QR-like images."""

import struct
import numpy as np
from PIL import Image


class QRStego:
    """Steganography for QR codes using LSB embedding."""

    def __init__(self, qr_path: str = None):
        if qr_path:
            self.image = Image.open(qr_path)
            self.pixels = np.array(self.image)
        else:
            self.image = None
            self.pixels = None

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
            for bit in bits[i : i + 8]:
                byte = (byte << 1) | bit
            data.append(byte)
        return bytes(data)

    def _get_capacity(self) -> int:
        if self.pixels is None:
            return 0
        flat = self.pixels.flatten()
        return len(flat) // 8

    def embed_in_qr(self, data: bytes, output_path: str, qr_content: str = "placeholder") -> None:
        qr_array = np.random.randint(0, 2, (200, 200), dtype=np.uint8) * 255

        qr_array[0:7, 0:7] = 255
        qr_array[0:7, 193:200] = 255
        qr_array[193:200, 0:7] = 255

        qr_array[1:6, 1:6] = 0
        qr_array[194:199, 1:6] = 0
        qr_array[1:6, 194:199] = 0

        header = struct.pack(">I", len(data))
        payload = header + data
        bits = self._data_to_bits(payload)

        flat_pixels = qr_array.flatten()
        available = len(flat_pixels)
        if len(bits) > available:
            raise ValueError(
                f"Data too large: {len(bits)} bits needed, {available} available"
            )

        flat_pixels[: len(bits)] = (flat_pixels[: len(bits)] & 0xFE) | bits
        modified = flat_pixels.reshape(qr_array.shape)

        result = Image.fromarray(modified.astype(np.uint8))
        result.save(output_path)

    def extract_from_qr(self, qr_path: str) -> bytes:
        image = Image.open(qr_path)
        pixels = np.array(image)
        flat_pixels = pixels.flatten()

        header_bits = flat_pixels[:32].tolist()
        header_bytes = self._bits_to_data(header_bits)
        data_length = struct.unpack(">I", header_bytes)[0]

        total_bits = (4 + data_length) * 8
        data_bits = flat_pixels[:total_bits].tolist()
        payload = self._bits_to_data(data_bits)

        return payload[4:]


def hide_in_qr(data: bytes, output_path: str, qr_content: str = "placeholder") -> None:
    stego = QRStego()
    stego.embed_in_qr(data, output_path, qr_content)


def extract_from_qr(qr_path: str) -> bytes:
    stego = QRStego()
    return stego.extract_from_qr(qr_path)
