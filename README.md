<p align="center">
  <img src="heading.jpeg" alt="CovertGuard Pro" width="100%"/>
</p>

<h1 align="center">CovertGuard Pro</h1>

<p align="center">
  <b>Enterprise-Grade Encrypted Steganography & Detection Suite</b><br>
  Hide secret messages inside normal-looking files using AES-256 encryption + LSB steganography.
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.8+-blue?logo=python&logoColor=white" alt="Python"/>
  <img src="https://img.shields.io/badge/AES--256-Encryption-green" alt="AES-256"/>
  <img src="https://img.shields.io/badge/HMAC--SHA256-Tamper_Detect-red" alt="HMAC"/>
  <img src="https://img.shields.io/badge/License-MIT-yellow" alt="License"/>
  <img src="https://img.shields.io/badge/Platform-Linux%20%7C%20macOS%20%7C%20Windows-purple" alt="Platform"/>
</p>

<p align="center">
  <b>Author:</b> Hardik Prajapati — Pentester & Security Researcher
</p>

---

## Dashboard

<p align="center">
  <img src="docs/dashboard.png" alt="CovertGuard Pro Dashboard" width="700"/>
</p>

---

## Quick Start

### One-Click Launch

```bash
chmod +x run.sh
./run.sh
```

The `run.sh` script automatically:
- Creates a Python virtual environment (if not present)
- Installs all dependencies
- Launches the desktop GUI

### Manual Setup

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python -m src.cli
```

---

## Screenshots

### Hide Message

<p align="center">
  <img src="docs/hidemessage.png" alt="Hide Message Page" width="700"/>
</p>

- Select a carrier file (image, audio, PDF, video, document)
- Type your secret message
- Choose output folder and filename
- Click **Hide Message** — file is encrypted and saved

### Extract Message

<p align="center">
  <img src="docs/extractmessage.png" alt="Extract Message Page" width="700"/>
</p>

- Browse for the stego file
- Click **Extract Message**
- Decrypted message appears instantly

### Detect Steganography

<p align="center">
  <img src="docs/detection.png" alt="Detect Page" width="700"/>
</p>

- Scan a single file or an entire folder
- Entropy analysis, chi-square test, LSB imbalance detection
- Results show suspicious files with entropy scores

### About

<p align="center">
  <img src="docs/about.png" alt="About Page" width="700"/>
</p>

---

## How It Works

### Sender Workflow

1. Run `./run.sh` to open the desktop GUI
2. Click **Hide Message** in the sidebar
3. Select a carrier file (image, audio, PDF, video, DOCX/XLSX)
4. Type your secret message in the text area
5. Choose output folder and filename
6. Click **Hide Message** — file is encrypted with AES-256 and saved
7. Send the file via **email attachment** or **USB**

### Recipient Workflow

1. Get `decryptor.py` from the sender (only needed once)
2. Run `python3 decryptor.py`
3. Enter the file path when prompted
4. Read the decrypted secret message

> `decryptor.py` is a **zero-dependency** Python script. No pip install, no libraries needed — just Python.

---

## Workflow Diagram

```
┌─────────────┐     ┌──────────────────┐     ┌─────────────────┐
│   SENDER    │     │   STEGO FILE     │     │   RECIPIENT     │
│             │     │                  │     │                 │
│ 1. Hide msg │────>│  Normal-looking  │────>│ 1. Run          │
│ 2. AES-256  │     │  file with hidden│     │    decryptor.py │
│ 3. LSB embed│     │  encrypted data  │     │ 2. Extract msg  │
│ 4. Send via │     │                  │     │ 3. Read message │
│    email/USB│     │                  │     │                 │
└─────────────┘     └──────────────────┘     └─────────────────┘
```

---

## Supported File Types

| Type | Formats | Method |
|------|---------|--------|
| Images | PNG, JPG, BMP, GIF | LSB steganography |
| Audio | WAV | LSB steganography |
| Documents | PDF | PDF steganography |
| Video | MP4, AVI, MKV | Frame-level LSB (via ffmpeg) |
| Office | DOCX, XLSX | Metadata steganography |
| Network | DNS, ICMP | Covert channel encoding |

---

## Security Model

- **No passwords** — secret key is embedded in `decryptor.py`
- **AES-256-CBC** with PBKDF2 key derivation (100,000 iterations)
- **HMAC-SHA256** for tamper detection
- **Zero dependencies** for the recipient — pure Python decryptor
- Stego output auto-saved to `~/encrypted/` directory

---

## CLI Usage

```bash
# Launch GUI (default when no arguments)
python -m src.cli

# Hide a message in an image
python -m src.cli hide -i image.png -m "Secret message" -o hidden.png

# Extract a message
python -m src.cli extract -i hidden.png

# Detect steganography
python -m src.cli detect -i suspicious.png
```

---

## Run Tests

```bash
python -m pytest tests/ -v
```

---

## Important Notes

- **Do NOT send stego files via WhatsApp/Telegram** — messaging apps re-encode images, destroying hidden data. Use **email attachments** or **USB**.
- **JPEG carriers** are auto-converted to **PNG** for lossless steganography.
- All hidden files are saved with `.png` extension for consistency.

---

## Project Structure

```
covertguard-pro/
├── run.sh                 # One-click launcher
├── decryptor.py           # Zero-dep recipient decryptor
├── requirements.txt       # Python dependencies
├── heading.jpeg           # Banner image
├── docs/                  # Screenshots
│   ├── dashboard.png
│   ├── hidemessage.png
│   ├── extractmessage.png
│   ├── detection.png
│   └── about.png
├── src/
│   ├── gui.py             # Desktop GUI (tkinter)
│   ├── cli.py             # CLI interface
│   ├── crypto.py          # AES-256 encryption engine
│   ├── pure_aes.py        # Pure-Python AES implementation
│   ├── keygen.py          # Secret key & decryptor generation
│   ├── detector.py        # Steganography detection
│   ├── stego_image.py     # Image steganography (LSB)
│   ├── stego_audio.py     # Audio steganography
│   ├── stego_pdf.py       # PDF steganography
│   ├── stego_video.py     # Video steganography
│   └── stego_office.py    # DOCX/XLSX steganography
└── tests/
    └── test_full_flow.py  # 35 automated tests
```

---

## License

MIT License
