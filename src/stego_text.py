"""Text steganography using zero-width Unicode characters."""

import struct


class TextStego:
    """Steganography for text using zero-width Unicode characters."""

    ZERO_WIDTH_SPACE = "\u200b"
    ZERO_WIDTH_NON_JOINER = "\u200c"
    ZERO_WIDTH_JOINER = "\u200d"

    CHAR_MAP = {
        0: ZERO_WIDTH_SPACE,
        1: ZERO_WIDTH_NON_JOINER,
        2: ZERO_WIDTH_JOINER,
    }

    REVERSE_MAP = {v: k for k, v in CHAR_MAP.items()}

    def _data_to_trits(self, data: bytes) -> list:
        trits = []
        for byte in data:
            for i in range(7, -1, -1):
                trits.append((byte >> i) & 1)
        return trits

    def _trits_to_data(self, trits: list) -> bytes:
        data = bytearray()
        for i in range(0, len(trits), 8):
            byte = 0
            for j in range(8):
                if i + j < len(trits):
                    byte = (byte << 1) | (trits[i + j] & 1)
            data.append(byte)
        return bytes(data)

    def embed(self, text: str, data: bytes) -> str:
        header = struct.pack(">I", len(data))
        payload = header + data
        trits = self._data_to_trits(payload)

        hidden_chars = "".join(self.CHAR_MAP[t] for t in trits)

        return text + hidden_chars

    def extract(self, stego_text: str) -> bytes:
        trits = []
        for char in stego_text:
            if char in self.REVERSE_MAP:
                trits.append(self.REVERSE_MAP[char])

        if not trits:
            raise ValueError("No hidden data found")

        payload = self._trits_to_data(trits)
        data_length = struct.unpack(">I", payload[:4])[0]
        return payload[4 : 4 + data_length]


def hide_in_text(text: str, message: bytes) -> str:
    stego = TextStego()
    return stego.embed(text, message)


def extract_from_text(stego_text: str) -> bytes:
    stego = TextStego()
    return stego.extract(stego_text)
