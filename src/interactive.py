"""Interactive menu system for CovertGuard Pro."""

import os
import sys
from .keygen import secret_key_exists, create_decryptor
from .crypto import CryptoEngine, KeyCryptoEngine
from .stego_image import hide_in_image, extract_from_image
from .stego_audio import hide_in_audio, extract_from_audio
from .stego_pdf import hide_in_pdf, extract_from_pdf
from .stego_video import hide_in_video, extract_from_video
from .stego_office import hide_in_docx, extract_from_docx, hide_in_xlsx, extract_from_xlsx
from .detector import detect_steganography, scan_directory


BANNER = """
  =====================================================
  |          CovertGuard Pro v1.0.0                   |
  |  Encrypted Steganography Forensics Suite          |
  =====================================================
"""

MENU = """
  [1] Hide Secret Message
  [2] Extract Secret Message
  [3] Detect Steganography
  [4] Exit
"""


def _clear():
    os.system("cls" if os.name == "nt" else "clear")


def _detect_format(file_path: str) -> str:
    ext = os.path.splitext(file_path)[1].lower()
    if ext in (".jpg", ".jpeg", ".png", ".bmp", ".gif"):
        return "image"
    elif ext in (".wav", ".mp3", ".flac"):
        return "audio"
    elif ext == ".pdf":
        return "pdf"
    elif ext in (".mp4", ".avi", ".mkv", ".mov"):
        return "video"
    elif ext in (".docx", ".xlsx"):
        return "office"
    return "unknown"


def _get_file_path(prompt: str) -> str:
    while True:
        path = input(prompt).strip()
        if os.path.exists(path):
            return path
        print(f"  [ERROR] File not found: {path}")
        print()


def _get_message() -> str:
    print()
    print("  Enter your secret message (type 'END' on a new line to finish):")
    lines = []
    while True:
        line = input()
        if line.strip() == "END":
            break
        lines.append(line)
    return "\n".join(lines)


def _ensure_decryptor():
    if not secret_key_exists():
        print()
        print("  First time setup: Generating decryption key...")
        path = create_decryptor()
        print(f"  Created: {path}")
        print()
        print("  IMPORTANT: Give 'decryptor.py' to your recipient NOW!")
        print("  They need this file to decrypt your secret messages.")
        print()


def menu_hide_message():
    _ensure_decryptor()

    print()
    print("  --- Hide Secret Message ---")
    print()

    file_path = _get_file_path("  Select carrier file (image/audio/pdf/video/docx/xlsx): ")
    fmt = _detect_format(file_path)

    if fmt == "unknown":
        print("  [ERROR] Unsupported file type!")
        return

    print(f"  Detected format: {fmt}")
    message = _get_message()

    if not message.strip():
        print("  [ERROR] Empty message!")
        return

    default_output = file_path
    output_path = input(f"  Output file [{default_output}]: ").strip()
    if not output_path:
        output_path = default_output

    print()
    print("  Encrypting and hiding message...")

    try:
        key_engine = KeyCryptoEngine.from_decryptor()
        encrypted = key_engine.encrypt(message.encode("utf-8"))

        if fmt == "image":
            actual_path = hide_in_image(file_path, encrypted, output_path)
            if actual_path != output_path:
                print(f"  [INFO] Output saved as PNG (lossless) for reliable steganography.")
                output_path = actual_path
        elif fmt == "audio":
            hide_in_audio(file_path, encrypted, output_path)
        elif fmt == "pdf":
            hide_in_pdf(file_path, encrypted, output_path)
        elif fmt == "video":
            hide_in_video(file_path, encrypted, output_path)
        elif fmt == "office":
            ext = os.path.splitext(file_path)[1].lower()
            if ext == ".docx":
                hide_in_docx(file_path, encrypted, output_path)
            elif ext == ".xlsx":
                hide_in_xlsx(file_path, encrypted, output_path)

        print()
        print(f"  [SUCCESS] Message hidden in: {output_path}")
        print(f"  Send this file to your recipient.")
        print()
    except Exception as e:
        print(f"  [ERROR] {e}")
        print()


def menu_extract_message():
    print()
    print("  --- Extract Secret Message ---")
    print()

    file_path = _get_file_path("  Select file with hidden message: ")
    fmt = _detect_format(file_path)

    if fmt == "unknown":
        print("  [ERROR] Unsupported file type!")
        return

    print()
    print("  Extracting and decrypting...")

    try:
        if fmt == "image":
            data = extract_from_image(file_path)
        elif fmt == "audio":
            data = extract_from_audio(file_path)
        elif fmt == "pdf":
            data = extract_from_pdf(file_path)
        elif fmt == "video":
            data = extract_from_video(file_path)
        elif fmt == "office":
            ext = os.path.splitext(file_path)[1].lower()
            if ext == ".docx":
                data = extract_from_docx(file_path)
            elif ext == ".xlsx":
                data = extract_from_xlsx(file_path)

        key_engine = KeyCryptoEngine.from_decryptor()
        decrypted = key_engine.decrypt(data)
        message = decrypted.decode("utf-8")

        print()
        print("  " + "=" * 50)
        print("  SECRET MESSAGE:")
        print("  " + "-" * 50)
        for line in message.split("\n"):
            print(f"  {line}")
        print("  " + "=" * 50)
        print()
    except Exception as e:
        print(f"  [ERROR] {e}")
        print()


def menu_detect_steganography():
    print()
    print("  --- Detect Steganography ---")
    print()

    choice = input("  [1] Scan single file  [2] Scan directory: ").strip()

    if choice == "1":
        file_path = _get_file_path("  Enter file path: ")
        result = detect_steganography(file_path)

        print()
        print(f"  File: {result['file']}")
        print(f"  Entropy: {result.get('entropy', 'N/A')}")
        print(f"  Suspicious: {result.get('is_suspicious', False)}")
        if "chi_square" in result:
            print(f"  Chi-Square: {result['chi_square']}")
        if "lsb_analysis" in result:
            lsb = result["lsb_analysis"]
            print(f"  LSB Imbalance: {lsb.get('imbalance', 'N/A')}")
        print()

    elif choice == "2":
        dir_path = input("  Enter directory path: ").strip()
        if not os.path.isdir(dir_path):
            print("  [ERROR] Directory not found!")
            return

        print()
        print("  Scanning...")
        results = scan_directory(dir_path)
        suspicious = [r for r in results if r.get("is_suspicious", False)]

        print(f"  Scanned: {len(results)} files")
        print(f"  Suspicious: {len(suspicious)}")
        for r in suspicious:
            print(f"    - {r['file']} (entropy: {r.get('entropy', 'N/A')})")
        print()


def main_menu():
    _clear()
    print(BANNER)

    if not secret_key_exists():
        print("  [!] No decryption key found.")
        print("  Run 'covertguard' to generate one.")
        print()

    while True:
        print(MENU)
        choice = input("  Choose option [1-4]: ").strip()

        if choice == "1":
            menu_hide_message()
        elif choice == "2":
            menu_extract_message()
        elif choice == "3":
            menu_detect_steganography()
        elif choice == "4":
            print()
            print("  Goodbye!")
            print()
            sys.exit(0)
        else:
            print("  [ERROR] Invalid option!")
            print()
