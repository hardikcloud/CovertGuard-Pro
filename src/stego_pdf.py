"""PDF steganography using invisible text and metadata injection."""

import struct
import os


class PDFStego:
    """Steganography for PDF documents using invisible text and metadata."""

    def __init__(self, pdf_path: str):
        self.pdf_path = pdf_path
        with open(pdf_path, "rb") as f:
            self.data = f.read()

    def _data_to_hex(self, data: bytes) -> str:
        return data.hex()

    def _hex_to_data(self, hex_str: str) -> bytes:
        return bytes.fromhex(hex_str)

    def _get_capacity(self) -> int:
        return len(self.data) // 4

    def embed(self, data: bytes, output_path: str) -> None:
        capacity = self._get_capacity()
        if len(data) > capacity:
            raise ValueError(
                f"Data too large: {len(data)} bytes needed, {capacity} available"
            )

        header = struct.pack(">I", len(data))
        payload = header + data

        invisible_text = f"\n%{''.join(format(b, '02x') for b in payload)}\n"

        modified_pdf = self.data + invisible_text.encode("latin-1")

        with open(output_path, "wb") as f:
            f.write(modified_pdf)

    def extract(self) -> bytes:
        content = self.data.decode("latin-1", errors="ignore")

        start = content.rfind("\n%")
        if start == -1:
            raise ValueError("No hidden data found")

        hex_start = start + 2
        hex_end = content.find("\n", hex_start)
        if hex_end == -1:
            hex_end = len(content)

        hex_str = content[hex_start:hex_end]
        payload = self._hex_to_data(hex_str)

        data_length = struct.unpack(">I", payload[:4])[0]
        return payload[4 : 4 + data_length]


def hide_in_pdf(pdf_path: str, message: bytes, output_path: str) -> None:
    stego = PDFStego(pdf_path)
    stego.embed(message, output_path)


def extract_from_pdf(pdf_path: str) -> bytes:
    stego = PDFStego(pdf_path)
    return stego.extract()
