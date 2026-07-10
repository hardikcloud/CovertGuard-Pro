"""Key generation module — creates the special decryptor.py with embedded secret key."""

import os
import base64


def get_project_root() -> str:
    return os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def decryptor_path() -> str:
    return os.path.join(get_project_root(), "decryptor.py")


def secret_key_exists() -> bool:
    path = decryptor_path()
    if not os.path.exists(path):
        return False
    with open(path, "r") as f:
        return "SECRET_KEY" in f.read()


def extract_key_from_decryptor() -> bytes:
    path = decryptor_path()
    with open(path, "r") as f:
        for line in f:
            if line.strip().startswith("SECRET_KEY"):
                parts = line.split("=", 1)
                if len(parts) == 2:
                    key_b64 = parts[1].strip().strip('"').strip("'")
                    return base64.b64decode(key_b64)
    raise ValueError("No secret key found in decryptor.py")


def create_decryptor(force: bool = False) -> str:
    path = decryptor_path()
    if os.path.exists(path) and not force:
        return path

    secret_key = os.urandom(32)
    key_b64 = base64.b64encode(secret_key).decode("ascii")

    decryptor_code = _build_decryptor_code(key_b64)

    with open(path, "w") as f:
        f.write(decryptor_code)
    os.chmod(path, 0o755)

    return path


def _build_decryptor_code(key_b64: str) -> str:
    return r'''#!/usr/bin/env python3
"""
CovertGuard Pro - Special Decryption Tool
This file contains a unique secret key. Do NOT share or lose it.
Give this file to trusted recipients so they can decrypt your secret messages.
"""

import struct
import zlib
import wave
import hashlib
import hmac
import base64
import os
import sys

SECRET_KEY = "''' + key_b64 + r'''"

_SBOX = (
    0x63,0x7C,0x77,0x7B,0xF2,0x6B,0x6F,0xC5,0x30,0x01,0x67,0x2B,0xFE,0xD7,0xAB,0x76,
    0xCA,0x82,0xC9,0x7D,0xFA,0x59,0x47,0xF0,0xAD,0xD4,0xA2,0xAF,0x9C,0xA4,0x72,0xC0,
    0xB7,0xFD,0x93,0x26,0x36,0x3F,0xF7,0xCC,0x34,0xA5,0xE5,0xF1,0x71,0xD8,0x31,0x15,
    0x04,0xC7,0x23,0xC3,0x18,0x96,0x05,0x9A,0x07,0x12,0x80,0xE2,0xEB,0x27,0xB2,0x75,
    0x09,0x83,0x2C,0x1A,0x1B,0x6E,0x5A,0xA0,0x52,0x3B,0xD6,0xB3,0x29,0xE3,0x2F,0x84,
    0x53,0xD1,0x00,0xED,0x20,0xFC,0xB1,0x5B,0x6A,0xCB,0xBE,0x39,0x4A,0x4C,0x58,0xCF,
    0xD0,0xEF,0xAA,0xFB,0x43,0x4D,0x33,0x85,0x45,0xF9,0x02,0x7F,0x50,0x3C,0x9F,0xA8,
    0x51,0xA3,0x40,0x8F,0x92,0x9D,0x38,0xF5,0xBC,0xB6,0xDA,0x21,0x10,0xFF,0xF3,0xD2,
    0xCD,0x0C,0x13,0xEC,0x5F,0x97,0x44,0x17,0xC4,0xA7,0x7E,0x3D,0x64,0x5D,0x19,0x73,
    0x60,0x81,0x4F,0xDC,0x22,0x2A,0x90,0x88,0x46,0xEE,0xB8,0x14,0xDE,0x5E,0x0B,0xDB,
    0xE0,0x32,0x3A,0x0A,0x49,0x06,0x24,0x5C,0xC2,0xD3,0xAC,0x62,0x91,0x95,0xE4,0x79,
    0xE7,0xC8,0x37,0x6D,0x8D,0xD5,0x4E,0xA9,0x6C,0x56,0xF4,0xEA,0x65,0x7A,0xAE,0x08,
    0xBA,0x78,0x25,0x2E,0x1C,0xA6,0xB4,0xC6,0xE8,0xDD,0x74,0x1F,0x4B,0xBD,0x8B,0x8A,
    0x70,0x3E,0xB5,0x66,0x48,0x03,0xF6,0x0E,0x61,0x35,0x57,0xB9,0x86,0xC1,0x1D,0x9E,
    0xE1,0xF8,0x98,0x11,0x69,0xD9,0x8E,0x94,0x9B,0x1E,0x87,0xE9,0xCE,0x55,0x28,0xDF,
    0x8C,0xA1,0x89,0x0D,0xBF,0xE6,0x42,0x68,0x41,0x99,0x2D,0x0F,0xB0,0x54,0xBB,0x16,
)

_INV_SBOX = [0] * 256
for _i in range(256):
    _INV_SBOX[_SBOX[_i]] = _i

_RCON = (0x00,0x01,0x02,0x04,0x08,0x10,0x20,0x40,
         0x80,0x1B,0x36,0x6C,0xD8,0xAB,0x4D,0x9A,
         0x2F,0x5E,0xBC,0x63,0xC6,0x97,0x35,0x6A,
         0xD4,0xB3,0x7D,0xFA,0xEF,0xC5,0x91,0x39)

def _xtime(a):
    return (((a << 1) ^ 0x1B) & 0xFF) if (a & 0x80) else (a << 1)

def _mix_single(a):
    t = a[0] ^ a[1] ^ a[2] ^ a[3]
    u = a[0]
    a[0] ^= t ^ _xtime(a[0] ^ a[1])
    a[1] ^= t ^ _xtime(a[1] ^ a[2])
    a[2] ^= t ^ _xtime(a[2] ^ a[3])
    a[3] ^= t ^ _xtime(a[3] ^ u)

def _inv_mix_single(a):
    u = _xtime(_xtime(a[0] ^ a[2]))
    v = _xtime(_xtime(a[1] ^ a[3]))
    a[0] ^= u
    a[1] ^= v
    a[2] ^= u
    a[3] ^= v
    _mix_single(a)

class _AES:
    def __init__(self, key):
        assert len(key) in (16, 24, 32)
        nk = len(key) // 4
        nr = nk + 6
        self._nr = nr
        self._w = [list(key[i*4:(i+1)*4]) for i in range(nk)]
        for i in range(nk, 4 * (nr + 1)):
            temp = list(self._w[i - 1])
            if i % nk == 0:
                temp = [_SBOX[b] for b in [temp[1], temp[2], temp[3], temp[0]]]
                temp[0] ^= _RCON[i // nk]
            elif nk > 6 and i % nk == 4:
                temp = [_SBOX[b] for b in temp]
            self._w.append([a ^ b for a, b in zip(self._w[i - nk], temp)])

    def _add_round_key(self, s, rnd):
        for i in range(4):
            w = self._w[rnd * 4 + i]
            for j in range(4):
                s[j][i] ^= w[j]

    def encrypt_block(self, pt):
        s = [[pt[j + 4*i] for j in range(4)] for i in range(4)]
        self._add_round_key(s, 0)
        for rnd in range(1, self._nr):
            s = [[_SBOX[b] for b in row] for row in s]
            s[0][1], s[1][1], s[2][1], s[3][1] = s[1][1], s[2][1], s[3][1], s[0][1]
            s[0][2], s[1][2], s[2][2], s[3][2] = s[2][2], s[3][2], s[0][2], s[1][2]
            s[0][3], s[1][3], s[2][3], s[3][3] = s[3][3], s[0][3], s[1][3], s[2][3]
            for i in range(4):
                _mix_single(s[i])
            self._add_round_key(s, rnd)
        s = [[_SBOX[b] for b in row] for row in s]
        s[0][1], s[1][1], s[2][1], s[3][1] = s[1][1], s[2][1], s[3][1], s[0][1]
        s[0][2], s[1][2], s[2][2], s[3][2] = s[2][2], s[3][2], s[0][2], s[1][2]
        s[0][3], s[1][3], s[2][3], s[3][3] = s[3][3], s[0][3], s[1][3], s[2][3]
        self._add_round_key(s, self._nr)
        return bytes([s[i][j] for i in range(4) for j in range(4)])

    def decrypt_block(self, ct):
        s = [[ct[j + 4*i] for j in range(4)] for i in range(4)]
        self._add_round_key(s, self._nr)
        for rnd in range(self._nr - 1, 0, -1):
            s[0][1], s[1][1], s[2][1], s[3][1] = s[3][1], s[0][1], s[1][1], s[2][1]
            s[0][2], s[1][2], s[2][2], s[3][2] = s[2][2], s[3][2], s[0][2], s[1][2]
            s[0][3], s[1][3], s[2][3], s[3][3] = s[1][3], s[2][3], s[3][3], s[0][3]
            s = [[_INV_SBOX[b] for b in row] for row in s]
            self._add_round_key(s, rnd)
            for i in range(4):
                _inv_mix_single(s[i])
        s[0][1], s[1][1], s[2][1], s[3][1] = s[3][1], s[0][1], s[1][1], s[2][1]
        s[0][2], s[1][2], s[2][2], s[3][2] = s[2][2], s[3][2], s[0][2], s[1][2]
        s[0][3], s[1][3], s[2][3], s[3][3] = s[1][3], s[2][3], s[3][3], s[0][3]
        s = [[_INV_SBOX[b] for b in row] for row in s]
        self._add_round_key(s, 0)
        return bytes([s[i][j] for i in range(4) for j in range(4)])

def _pkcs7_unpad(data):
    pad_len = data[-1]
    if pad_len < 1 or pad_len > 16:
        return data
    if data[-pad_len:] != bytes([pad_len] * pad_len):
        return data
    return data[:-pad_len]

def _pkcs7_pad(data):
    pad_len = 16 - (len(data) % 16)
    return data + bytes([pad_len] * pad_len)

def _aes_cbc_encrypt(key, iv, plaintext):
    aes = _AES(key)
    padded = _pkcs7_pad(plaintext)
    ciphertext = b""
    prev = iv
    for i in range(0, len(padded), 16):
        block = bytes(a ^ b for a, b in zip(padded[i:i+16], prev))
        encrypted = aes.encrypt_block(block)
        ciphertext += encrypted
        prev = encrypted
    return ciphertext

def _aes_cbc_decrypt(key, iv, ciphertext):
    aes = _AES(key)
    plaintext = b""
    prev = iv
    for i in range(0, len(ciphertext), 16):
        block = ciphertext[i:i+16]
        decrypted = aes.decrypt_block(block)
        plain_block = bytes(a ^ b for a, b in zip(decrypted, prev))
        plaintext += plain_block
        prev = block
    return _pkcs7_unpad(plaintext)

def _derive_key(secret_key_bytes, salt, iterations=100000):
    return hashlib.pbkdf2_hmac("sha256", secret_key_bytes, salt, iterations, dklen=32)

def _extract_png_pixels(filepath):
    with open(filepath, "rb") as f:
        sig = f.read(8)
        if sig != b"\x89PNG\r\n\x1a\n":
            return None, None
        idat_data = b""
        ihdr_data = None
        while True:
            raw = f.read(8)
            if len(raw) < 8:
                break
            length = struct.unpack(">I", raw[:4])[0]
            chunk_type = raw[4:8].decode("ascii", errors="replace")
            data = f.read(length)
            f.read(4)
            if chunk_type == "IHDR":
                ihdr_data = data
            if chunk_type == "IDAT":
                idat_data += data
            if chunk_type == "IEND":
                break
        if not idat_data:
            return None, None
        raw_pixels = zlib.decompress(idat_data)
        return raw_pixels, ihdr_data

def _get_pixel_indices(raw_len, ihdr_data):
    if ihdr_data is None or len(ihdr_data) < 13:
        return list(range(raw_len))
    width = struct.unpack(">I", ihdr_data[:4])[0]
    color_type = ihdr_data[9]
    channels = {0: 1, 2: 3, 3: 1, 4: 2, 6: 4}.get(color_type, 3)
    row_stride = 1 + width * channels
    pixel_indices = []
    for row in range(raw_len // row_stride):
        base = row * row_stride
        pixel_indices.extend(range(base + 1, base + row_stride))
    return pixel_indices

def _extract_wav_samples(filepath):
    with wave.open(filepath, "rb") as wf:
        params = wf.getparams()
        raw = wf.readframes(params.nframes)
    samples = list(struct.unpack("<" + str(params.nframes) + "h", raw))
    return samples

def _bits_to_bytes(bits):
    data = bytearray()
    for i in range(0, len(bits), 8):
        byte = 0
        for j in range(8):
            if i + j < len(bits):
                byte = (byte << 1) | (bits[i + j] & 1)
        data.append(byte)
    return bytes(data)

def _extract_from_image(filepath):
    raw_pixels, ihdr_data = _extract_png_pixels(filepath)
    if raw_pixels is None:
        return None
    pixel_indices = _get_pixel_indices(len(raw_pixels), ihdr_data)
    header_bits = [raw_pixels[i] for i in pixel_indices[:32]]
    header_bytes = _bits_to_bytes(header_bits)
    data_length = struct.unpack(">I", header_bytes)[0]
    total_bits = (4 + data_length) * 8
    data_bits = [raw_pixels[i] for i in pixel_indices[:total_bits]]
    payload = _bits_to_bytes(data_bits)
    return payload[4:]

def _extract_from_audio(filepath):
    samples = _extract_wav_samples(filepath)
    header_bits = samples[:32]
    header_bytes = _bits_to_bytes(header_bits)
    data_length = struct.unpack(">I", header_bytes)[0]
    total_bits = (4 + data_length) * 8
    data_bits = samples[:total_bits]
    payload = _bits_to_bytes(data_bits)
    return payload[4:]

def _extract_from_pdf(filepath):
    with open(filepath, "rb") as f:
        content = f.read().decode("latin-1", errors="ignore")
    start = content.rfind("\n%")
    if start == -1:
        return None
    hex_start = start + 2
    hex_end = content.find("\n", hex_start)
    if hex_end == -1:
        hex_end = len(content)
    hex_str = content[hex_start:hex_end]
    payload = bytes.fromhex(hex_str)
    data_length = struct.unpack(">I", payload[:4])[0]
    return payload[4:4 + data_length]

def _extract_hidden_data(filepath):
    ext = os.path.splitext(filepath)[1].lower()
    if ext in (".png", ".jpg", ".jpeg", ".bmp", ".gif"):
        return _extract_from_image(filepath)
    elif ext in (".wav", ".mp3", ".flac"):
        return _extract_from_audio(filepath)
    elif ext == ".pdf":
        return _extract_from_pdf(filepath)
    return None

def decrypt_message(filepath):
    secret_key = base64.b64decode(SECRET_KEY)
    encrypted_payload = _extract_hidden_data(filepath)
    if encrypted_payload is None:
        return None
    salt = encrypted_payload[:16]
    iv = encrypted_payload[16:32]
    ciphertext = encrypted_payload[32:-32]
    stored_hmac = encrypted_payload[-32:]
    key = _derive_key(secret_key, salt)
    computed_hmac = hmac.new(key, ciphertext, hashlib.sha256).digest()
    if not hmac.compare_digest(stored_hmac, computed_hmac):
        return None
    plaintext = _aes_cbc_decrypt(key, iv, ciphertext)
    return plaintext.decode("utf-8", errors="replace")

def main():
    print()
    print("=" * 50)
    print("  CovertGuard Pro - Decryption Tool")
    print("=" * 50)
    print()
    filepath = input("  Enter file path: ").strip()
    if not os.path.exists(filepath):
        print()
        print("  [ERROR] File not found!")
        print()
        return
    print()
    print("  Extracting hidden data...")
    message = decrypt_message(filepath)
    if message is None:
        print()
        print("  [ERROR] No hidden message found or file is corrupted!")
        print()
        return
    print()
    print("  " + "=" * 46)
    print("  SECRET MESSAGE:")
    print("  " + "-" * 46)
    for line in message.split("\n"):
        print("  " + line)
    print("  " + "=" * 46)
    print()

if __name__ == "__main__":
    main()
'''
