"""Audio steganography using sample-level LSB embedding."""

import numpy as np
import struct
import wave


class AudioStego:
    """LSB steganography for WAV audio files."""

    def __init__(self, audio_path: str):
        self.audio_path = audio_path
        self.wav = wave.open(audio_path, "rb")
        self.params = self.wav.getparams()
        self.frames = self.wav.readframes(self.params.nframes)
        self.wav.close()

        self.samples = np.frombuffer(self.frames, dtype=np.int16)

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

    def _get_capacity(self) -> int:
        return len(self.samples) // 8

    def embed(self, data: bytes, output_path: str) -> None:
        header = struct.pack(">I", len(data))
        payload = header + data
        bits = self._data_to_bits(payload)

        capacity = self._get_capacity()
        if len(bits) > capacity:
            raise ValueError(
                f"Data too large: {len(bits)} bits needed, {capacity} available"
            )

        modified_samples = self.samples.copy()
        modified_samples[: len(bits)] = (
            modified_samples[: len(bits)] & np.int16(~1)
        ) | np.int16(bits)

        audio_bytes = modified_samples.tobytes()

        with wave.open(output_path, "wb") as wav_out:
            wav_out.setparams(self.params)
            wav_out.writeframes(audio_bytes)

    def extract(self) -> bytes:
        header_bits = self.samples[:32].tolist()
        header_bytes = self._bits_to_data(header_bits)
        data_length = struct.unpack(">I", header_bytes)[0]

        total_bits = (4 + data_length) * 8
        data_bits = self.samples[:total_bits].tolist()
        payload = self._bits_to_data(data_bits)

        return payload[4:]


def hide_in_audio(
    audio_path: str, message: bytes, output_path: str
) -> None:
    stego = AudioStego(audio_path)
    stego.embed(message, output_path)


def extract_from_audio(audio_path: str) -> bytes:
    stego = AudioStego(audio_path)
    return stego.extract()
