"""Image steganography using LSB (Least Significant Bit) embedding.

For PNG files, works directly with raw zlib-compressed pixel bytes to ensure
compatibility with the zero-dependency decryptor.py.
For other formats (JPG/BMP/GIF), uses PIL.
"""

import numpy as np
from PIL import Image
import struct
import zlib
import io
import os


def _bits_to_bytes(bits):
    data = bytearray()
    for i in range(0, len(bits), 8):
        byte = 0
        for j in range(8):
            if i + j < len(bits):
                byte = (byte << 1) | (bits[i + j] & 1)
        data.append(byte)
    return bytes(data)


def _bytes_to_bits(data):
    bits = []
    for byte in data:
        for i in range(7, -1, -1):
            bits.append((byte >> i) & 1)
    return bits


def _parse_png_chunks(filepath):
    """Parse PNG file, return (header_bytes, chunks_list, idat_indices).

    chunks_list is a list of (chunk_type, chunk_data) tuples.
    idat_indices are indices into chunks_list that are IDAT chunks.
    """
    with open(filepath, "rb") as f:
        sig = f.read(8)
        if sig != b"\x89PNG\r\n\x1a\n":
            return None, None, None

        header = sig
        chunks = []
        idat_indices = []
        while True:
            raw = f.read(8)
            if len(raw) < 8:
                break
            length = struct.unpack(">I", raw[:4])[0]
            chunk_type = raw[4:8]
            data = f.read(length)
            crc = f.read(4)
            chunks.append((chunk_type, data))
            if chunk_type == b"IDAT":
                idat_indices.append(len(chunks) - 1)
            if chunk_type == b"IEND":
                break

        return header, chunks, idat_indices


def _rebuild_png(header, chunks):
    """Rebuild a PNG file from parsed chunks."""
    buf = io.BytesIO()
    buf.write(header)
    for chunk_type, data in chunks:
        buf.write(struct.pack(">I", len(data)))
        buf.write(chunk_type)
        buf.write(data)
        crc = zlib.crc32(chunk_type + data) & 0xFFFFFFFF
        buf.write(struct.pack(">I", crc))
    return buf.getvalue()


def _is_png(filepath):
    ext = os.path.splitext(filepath)[1].lower()
    if ext == ".png":
        return True
    if ext in (".jpg", ".jpeg", ".bmp", ".gif"):
        return False
    try:
        with open(filepath, "rb") as f:
            sig = f.read(8)
            return sig == b"\x89PNG\r\n\x1a\n"
    except Exception:
        return False


class ImageStego:
    """LSB steganography for image files."""

    MAX_HEADER = 64

    def __init__(self, image_path: str):
        self.image_path = image_path

    def _data_to_bits(self, data: bytes) -> list:
        return _bytes_to_bits(data)

    def _bits_to_data(self, bits: list) -> bytes:
        return _bits_to_bytes(bits)

    def _get_capacity_png(self, filepath):
        header, chunks, idat_indices = _parse_png_chunks(filepath)
        if header is None:
            return 0
        idat_data = b"".join(chunks[i][1] for i in idat_indices)
        raw = zlib.decompress(idat_data)
        return len(raw) // 8

    def _get_capacity_pil(self, filepath):
        img = Image.open(filepath)
        pixels = np.array(img)
        return pixels.flatten().size // 8

    def _get_capacity(self) -> int:
        if _is_png(self.image_path):
            return self._get_capacity_png(self.image_path)
        return self._get_capacity_pil(self.image_path)

    def embed(self, data: bytes, output_path: str) -> str:
        if _is_png(self.image_path):
            self._embed_png(data, output_path)
            return output_path
        else:
            return self._embed_pil(data, output_path)

    def extract(self) -> bytes:
        if _is_png(self.image_path):
            return self._embed_png_extract(self.image_path)
        return self._embed_pil_extract(self.image_path)

    @staticmethod
    def _get_png_pixel_indices(header, chunks, idat_indices):
        """Get indices of actual pixel bytes (not filter bytes) in raw PNG data."""
        idat_data = b"".join(chunks[i][1] for i in idat_indices)
        raw = zlib.decompress(idat_data)

        ihdr_data = None
        for chunk_type, chunk_data in chunks:
            if chunk_type == b"IHDR":
                ihdr_data = chunk_data
                break
        if ihdr_data is None:
            return list(range(len(raw)))

        width = struct.unpack(">I", ihdr_data[:4])[0]
        color_type = ihdr_data[9]
        channels = {0: 1, 2: 3, 3: 1, 4: 2, 6: 4}.get(color_type, 3)
        row_stride = 1 + width * channels

        pixel_indices = []
        for row in range(len(raw) // row_stride):
            base = row * row_stride
            pixel_indices.extend(range(base + 1, base + row_stride))
        return pixel_indices

    def _embed_png(self, data: bytes, output_path: str) -> None:
        header, chunks, idat_indices = _parse_png_chunks(self.image_path)
        if header is None:
            raise ValueError("Invalid PNG file")

        idat_data = b"".join(chunks[i][1] for i in idat_indices)
        raw_pixels = bytearray(zlib.decompress(idat_data))

        payload_header = struct.pack(">I", len(data))
        payload = payload_header + data
        bits = self._data_to_bits(payload)

        pixel_indices = self._get_png_pixel_indices(header, chunks, idat_indices)
        if len(bits) > len(pixel_indices):
            raise ValueError(
                f"Data too large: {len(bits)} bits needed, {len(pixel_indices)} available"
            )

        raw_pixels_arr = np.frombuffer(raw_pixels, dtype=np.uint8).copy()
        embed_indices = np.array(pixel_indices[: len(bits)], dtype=np.intp)
        raw_pixels_arr[embed_indices] = (
            raw_pixels_arr[embed_indices] & 0xFE
        ) | np.array(bits, dtype=np.uint8)

        compressed = zlib.compress(bytes(raw_pixels_arr), 9)

        new_chunks = []
        for i, (chunk_type, chunk_data) in enumerate(chunks):
            if i in idat_indices:
                if i == idat_indices[0]:
                    new_chunks.append((chunk_type, compressed))
                else:
                    continue
            else:
                new_chunks.append((chunk_type, chunk_data))

        png_bytes = _rebuild_png(header, new_chunks)
        with open(output_path, "wb") as f:
            f.write(png_bytes)

    def _embed_png_extract(self, filepath) -> bytes:
        header, chunks, idat_indices = _parse_png_chunks(filepath)
        if header is None:
            raise ValueError("No hidden message found in this file")

        idat_data = b"".join(chunks[i][1] for i in idat_indices)
        raw_pixels = zlib.decompress(idat_data)

        pixel_indices = self._get_png_pixel_indices(header, chunks, idat_indices)

        if len(pixel_indices) < 32:
            raise ValueError("No hidden message found in this file")

        header_bits = [raw_pixels[i] for i in pixel_indices[:32]]
        header_bytes = self._bits_to_data(header_bits[:32])
        if len(header_bytes) < 4:
            raise ValueError("No hidden message found in this file")

        data_length = struct.unpack(">I", header_bytes)[0]

        total_bits = (4 + data_length) * 8
        if total_bits > len(pixel_indices) or data_length > 10 * 1024 * 1024:
            raise ValueError("No hidden message found in this file")

        data_bits = [raw_pixels[i] for i in pixel_indices[:total_bits]]
        payload = self._bits_to_data(data_bits)
        return payload[4:]

    def _embed_pil(self, data: bytes, output_path: str) -> str:
        img = Image.open(self.image_path)
        pixels = np.array(img)

        payload_header = struct.pack(">I", len(data))
        payload = payload_header + data
        bits = self._data_to_bits(payload)

        flat_pixels = pixels.flatten().copy()
        capacity = len(flat_pixels) // 8
        if len(bits) > capacity:
            raise ValueError(
                f"Data too large: {len(bits)} bits needed, {capacity} available"
            )

        flat_pixels[: len(bits)] = (flat_pixels[: len(bits)] & 0xFE) | np.array(bits, dtype=np.uint8)
        stego_pixels = flat_pixels.reshape(pixels.shape)

        final_path = os.path.splitext(output_path)[0] + ".png"
        self._save_as_unfiltered_png(stego_pixels, img.mode, final_path)
        return final_path

    @staticmethod
    def _save_as_unfiltered_png(pixels, mode, filepath):
        """Save numpy pixel array as PNG with filter=None (unfiltered) so raw bytes == pixel values."""
        import io

        channels = {"L": 1, "RGB": 3, "RGBA": 4}.get(mode, 3)
        height, width = pixels.shape[:2]

        ihdr_data = struct.pack(">IIBBBBB", width, height, 8, {1: 0, 3: 2, 4: 6}.get(channels, 2), 0, 0, 0)

        raw_rows = bytearray()
        for row in range(height):
            raw_rows.append(0)  # filter type None
            row_data = pixels[row].tobytes()
            raw_rows.extend(row_data)

        compressed = zlib.compress(bytes(raw_rows), 9)

        def _make_chunk(chunk_type, chunk_data):
            c = chunk_type + chunk_data
            crc = zlib.crc32(c) & 0xFFFFFFFF
            return struct.pack(">I", len(chunk_data)) + c + struct.pack(">I", crc)

        buf = io.BytesIO()
        buf.write(b"\x89PNG\r\n\x1a\n")
        buf.write(_make_chunk(b"IHDR", ihdr_data))
        buf.write(_make_chunk(b"IDAT", compressed))
        buf.write(_make_chunk(b"IEND", b""))

        with open(filepath, "wb") as f:
            f.write(buf.getvalue())

    def _embed_pil_extract(self, filepath) -> bytes:
        img = Image.open(filepath)
        pixels = np.array(img)
        flat_pixels = pixels.flatten()

        if len(flat_pixels) < 32:
            raise ValueError("No hidden message found in this file")

        header_bits = flat_pixels[: self.MAX_HEADER * 8].tolist()
        header_bytes = self._bits_to_data(header_bits[:32])
        if len(header_bytes) < 4:
            raise ValueError("No hidden message found in this file")

        data_length = struct.unpack(">I", header_bytes)[0]

        total_bits = (4 + data_length) * 8
        if total_bits > len(flat_pixels) or data_length > 10 * 1024 * 1024:
            raise ValueError("No hidden message found in this file")

        data_bits = flat_pixels[:total_bits].tolist()
        payload = self._bits_to_data(data_bits)
        return payload[4:]


def hide_in_image(
    image_path: str, message: bytes, output_path: str
) -> str:
    stego = ImageStego(image_path)
    return stego.embed(message, output_path)


def extract_from_image(image_path: str) -> bytes:
    stego = ImageStego(image_path)
    return stego.extract()
