<p align="center">
  <img src="heading.jpeg" alt="CovertGuard Pro" width="100%"/>
</p>

<h1 align="center">CovertGuard Pro</h1>

<p align="center">
  <b>Enterprise-Grade Encrypted Steganography & Detection Tool</b><br>
  Hide secret messages inside images, audio, PDFs, videos, and documents using AES-256 encryption + LSB steganography.
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.8+-blue?logo=python&logoColor=white" alt="Python"/>
  <img src="https://img.shields.io/badge/AES--256-Encryption-green" alt="AES-256"/>
  <img src="https://img.shields.io/badge/License-MIT-yellow" alt="License"/>
  <img src="https://img.shields.io/badge/Platform-Cross--platform-purple" alt="Platform"/>
</p>

---

## Screenshot

<p align="center">
  <img src="screenshot.png" alt="CovertGuard Pro Desktop GUI" width="700"/>
</p>

---

## Quick Start

### One-Click Launch

```bash
chmod +x run.sh
./run.sh
```

The `run.sh` script automatically:
- Creates a virtual environment (if not present)
- Installs all dependencies
- Launches the desktop GUI

### Manual Setup

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python -m src.gui
```

---

## Features

| Feature | Description |
|---------|-------------|
| **Desktop GUI** | Modern dark-themed tkinter interface with responsive layout |
| **Hide Messages** | Embed secret messages in images, audio, PDFs, videos, DOCX/XLSX |
| **AES-256 Encryption** | Military-grade encryption with PBKDF2 key derivation |
| **Recipient Decryptor** | Zero-dependency `decryptor.py` — recipient just runs it, no pip install needed |
| **Lossless Output** | JPEG/BMP/GIF carriers auto-converted to PNG for reliable steganography |
| **Steganography Detection** | Entropy analysis, chi-square test, LSB imbalance detection |
| **Directory Scanner** | Batch scan directories for suspicious files |
| **Multiple Formats** | PNG, JPG, BMP, GIF, WAV, PDF, MP4, AVI, MKV, DOCX, XLSX |
| **DNS/ICMP Covert Channels** | Hide data in network protocol fields |

---

## How It Works

### Sender (You)
1. Run `./run.sh` to open the desktop GUI
2. Click **HIDE** and select a carrier file (image, audio, PDF, etc.)
3. Type your secret message
4. Save the output file
5. Send the file to your recipient via **email, USB, or any file transfer**

### Recipient
1. Run `python decryptor.py` (zero dependencies — just Python needed)
2. Enter the file path
3. Read the secret message

> The `decryptor.py` contains an embedded secret key. Give this file to your recipient **once** — it works for all future messages.

---

## Supported File Types

| Type | Formats | Method |
|------|---------|--------|
| Images | PNG, JPG, BMP, GIF | LSB steganography |
| Audio | WAV | LSB steganography |
| Documents | PDF | Invisible text steganography |
| Video | MP4, AVI, MKV | Frame-level LSB (via ffmpeg) |
| Office | DOCX, XLSX | Metadata steganography |
| Network | DNS, ICMP | Covert channel encoding |

---

## CLI Usage

```bash
# Launch GUI
python -m src.gui

# CLI mode (hide)
python -m src.cli hide -m "Secret message" -p "Password123" -i image.png -o hidden.png

# CLI mode (extract)
python -m src.cli extract -i hidden.png -o extracted.bin

# CLI mode (detect)
python -m src.cli detect -i suspicious.png
```

---

## Run Tests

```bash
python -m pytest tests/ -v
```

---

## Security Model

- **No passwords for the decryptor** — the secret key is embedded in `decryptor.py`
- **AES-256-CBC** with PBKDF2 key derivation (100,000 iterations)
- **HMAC-SHA256** for tamper detection
- **Zero dependencies** for the recipient — pure Python decryptor

---

## Important Notes

- **Do NOT send steganographic images via WhatsApp/Telegram** — messaging apps re-encode images, destroying hidden data. Use **email attachments** or **USB** instead.
- **JPEG carriers** are auto-converted to **PNG** for lossless steganography.

---

## License

MIT License
