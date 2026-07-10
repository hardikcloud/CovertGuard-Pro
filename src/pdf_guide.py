"""Comprehensive PDF guide generator for CovertGuard Pro."""

from fpdf import FPDF
import os
from datetime import datetime


class CovertGuardPDF(FPDF):
    def header(self):
        self.set_font("Helvetica", "B", 10)
        self.set_text_color(100, 100, 100)
        self.cell(0, 8, "CovertGuard Pro - User Guide", align="C")
        self.ln(10)

    def footer(self):
        self.set_y(-15)
        self.set_font("Helvetica", "I", 8)
        self.set_text_color(128, 128, 128)
        self.cell(0, 10, f"Page {self.page_no()}/{{nb}}", align="C")

    def chapter_title(self, title):
        self.set_font("Helvetica", "B", 16)
        self.set_text_color(30, 80, 160)
        self.cell(0, 12, title, new_x="LMARGIN", new_y="NEXT")
        self.set_draw_color(30, 80, 160)
        self.line(10, self.get_y(), 200, self.get_y())
        self.ln(6)

    def section_title(self, title):
        self.set_font("Helvetica", "B", 12)
        self.set_text_color(50, 50, 50)
        self.cell(0, 10, title, new_x="LMARGIN", new_y="NEXT")
        self.ln(2)

    def body_text(self, text):
        self.set_font("Helvetica", "", 10)
        self.set_text_color(40, 40, 40)
        self.multi_cell(0, 6, text)
        self.ln(3)

    def code_block(self, code):
        self.set_font("Courier", "", 9)
        self.set_fill_color(240, 240, 240)
        self.set_text_color(30, 30, 30)
        self.multi_cell(0, 5, code, fill=True)
        self.ln(4)

    def bullet_point(self, text):
        self.set_font("Helvetica", "", 10)
        self.set_text_color(40, 40, 40)
        self.cell(8, 6, "-")
        self.multi_cell(0, 6, text)
        self.ln(1)

    def info_box(self, title, text):
        self.set_fill_color(230, 240, 255)
        self.set_draw_color(30, 80, 160)
        y_start = self.get_y()
        self.set_font("Helvetica", "B", 10)
        self.cell(0, 8, title, fill=True, new_x="LMARGIN", new_y="NEXT")
        self.set_font("Helvetica", "", 9)
        self.multi_cell(0, 5, text, fill=True)
        self.ln(4)


def generate_guide(output_path: str = None) -> str:
    if output_path is None:
        output_path = os.path.join(
            os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
            "CovertGuard_Pro_User_Guide.pdf",
        )

    pdf = CovertGuardPDF()
    pdf.alias_nb_pages()
    pdf.set_auto_page_break(auto=True, margin=20)

    # COVER PAGE
    pdf.add_page()
    pdf.ln(40)
    pdf.set_font("Helvetica", "B", 28)
    pdf.set_text_color(30, 80, 160)
    pdf.cell(0, 15, "CovertGuard Pro", align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "", 14)
    pdf.set_text_color(80, 80, 80)
    pdf.cell(0, 10, "Encrypted Steganography Forensics Suite", align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(10)
    pdf.set_font("Helvetica", "", 12)
    pdf.cell(0, 8, "Version 1.0.0", align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.cell(0, 8, f"Generated: {datetime.now().strftime('%B %d, %Y')}", align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(20)
    pdf.set_font("Helvetica", "I", 10)
    pdf.set_text_color(100, 100, 100)
    pdf.cell(0, 8, "Complete User Guide for Non-Technical Users", align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.cell(0, 8, "Installation | Usage | Security | Troubleshooting", align="C", new_x="LMARGIN", new_y="NEXT")

    # TABLE OF CONTENTS
    pdf.add_page()
    pdf.chapter_title("Table of Contents")
    toc = [
        ("1. What is CovertGuard Pro?", 3),
        ("2. How It Works", 3),
        ("3. Installation Guide", 4),
        ("4. First Time Setup", 6),
        ("5. Sending a Secret Message", 7),
        ("6. Receiving a Secret Message", 9),
        ("7. Supported File Types", 10),
        ("8. Interactive Menu Guide", 11),
        ("9. Security Features", 12),
        ("10. Key Terms Glossary", 13),
        ("11. Tips and Best Practices", 14),
        ("12. Troubleshooting", 15),
        ("13. FAQ", 16),
        ("14. System Requirements", 17),
    ]
    for title, page in toc:
        pdf.set_font("Helvetica", "", 11)
        pdf.set_text_color(40, 40, 40)
        pdf.cell(150, 8, title)
        pdf.cell(0, 8, str(page), align="R", new_x="LMARGIN", new_y="NEXT")

    # CHAPTER 1: WHAT IS COVERTGUARD PRO
    pdf.add_page()
    pdf.chapter_title("1. What is CovertGuard Pro?")
    pdf.body_text(
        "CovertGuard Pro is a cybersecurity tool that hides secret messages inside "
        "normal-looking files like photos, audio, PDFs, and videos. Think of it like "
        "writing a secret message in invisible ink on a normal letter - the letter "
        "looks completely normal, but contains hidden information."
    )
    pdf.body_text(
        "This tool is designed for penetration testers, security researchers, and "
        "anyone who needs to communicate securely. It combines two powerful techniques:"
    )
    pdf.bullet_point(
        "Steganography: Hiding data inside other files so nobody knows it exists"
    )
    pdf.bullet_point(
        "Encryption: Scrambling data so even if found, it cannot be read"
    )
    pdf.info_box(
        "Key Point",
        "The person receiving the file does NOT need to install any packages. "
        "They just need Python installed and the special decryptor.py file.",
    )

    # CHAPTER 2: HOW IT WORKS
    pdf.add_page()
    pdf.chapter_title("2. How It Works")
    pdf.section_title("The Two-Layer Security Model")
    pdf.body_text(
        "CovertGuard Pro uses a two-layer security approach:"
    )
    pdf.bullet_point(
        "Layer 1 - Steganography: Your message is hidden inside a normal file. "
        "The file looks completely normal - a photo still looks like a photo, "
        "an audio file still plays normally."
    )
    pdf.bullet_point(
        "Layer 2 - Encryption: Before hiding, your message is encrypted with "
        "AES-256 military-grade encryption. Even if someone extracts the hidden "
        "data, they see only gibberish."
    )
    pdf.section_title("The Complete Flow")
    pdf.body_text("Sending a secret message:")
    pdf.code_block(
        "Step 1: You run covertguard\n"
        "Step 2: Choose 'Hide Secret Message'\n"
        "Step 3: Select your carrier file (photo, audio, etc.)\n"
        "Step 4: Type your secret message\n"
        "Step 5: Send the file to your recipient"
    )
    pdf.body_text("Receiving a secret message:")
    pdf.code_block(
        "Step 1: Friend runs: python decryptor.py\n"
        "Step 2: Enters the file path\n"
        "Step 3: Reads the secret message"
    )

    # CHAPTER 3: INSTALLATION
    pdf.add_page()
    pdf.chapter_title("3. Installation Guide")
    pdf.section_title("Prerequisites")
    pdf.body_text("Before installing CovertGuard Pro, you need:")
    pdf.bullet_point("Python 3.8 or higher installed on your computer")
    pdf.bullet_point("Internet connection (for downloading dependencies)")
    pdf.bullet_point("About 100 MB of free disk space")
    pdf.section_title("Step-by-Step Installation")
    pdf.body_text("Option 1: Install from source (recommended)")
    pdf.code_block(
        "# 1. Open terminal/command prompt\n"
        "# 2. Navigate to the project folder:\n"
        "cd /path/to/covertguard-pro\n\n"
        "# 3. Create a virtual environment:\n"
        "python3 -m venv venv\n\n"
        "# 4. Activate the virtual environment:\n"
        "# On Linux/Mac:\n"
        "source venv/bin/activate\n"
        "# On Windows:\n"
        "venv\\Scripts\\activate\n\n"
        "# 5. Install dependencies:\n"
        "pip install -r requirements.txt\n\n"
        "# 6. Install the tool:\n"
        "pip install -e .\n\n"
        "# 7. Verify installation:\n"
        "covertguard --version"
    )
    pdf.section_title("Option 2: Quick Install")
    pdf.code_block(
        "# If you have the .whl file:\n"
        "pip install covertguard_pro-1.0.0-py3-none-any.whl"
    )
    pdf.info_box(
        "Note",
        "On Kali Linux, you may need to use a virtual environment due to "
        "Python's externally managed environment policy. The steps above "
        "already include creating a virtual environment.",
    )

    # CHAPTER 4: FIRST TIME SETUP
    pdf.add_page()
    pdf.chapter_title("4. First Time Setup")
    pdf.body_text(
        "When you run CovertGuard Pro for the first time, it automatically "
        "creates a special file called decryptor.py. This file contains a "
        "unique secret key that is used for all your encrypted messages."
    )
    pdf.section_title("What Happens on First Run")
    pdf.code_block(
        "$ covertguard\n\n"
        "  First time setup: Generating decryption key...\n"
        "  Created: /path/to/covertguard-pro/decryptor.py\n\n"
        "  IMPORTANT: Give 'decryptor.py' to your recipient NOW!\n"
        "  They need this file to decrypt your secret messages."
    )
    pdf.section_title("Understanding decryptor.py")
    pdf.body_text("The decryptor.py file is:")
    pdf.bullet_point("Created ONCE during first installation")
    pdf.bullet_point("Contains a unique 32-byte secret key")
    pdf.bullet_point("Works for ALL messages you send")
    pdf.bullet_point("Can be given to multiple recipients")
    pdf.bullet_point("Permanent - never needs to be regenerated")
    pdf.bullet_point("ZERO dependencies - pure Python, no pip install needed")
    pdf.info_box(
        "Critical",
        "Give decryptor.py to your recipient BEFORE sending any secret messages. "
        "They need this file to decrypt your messages. Without it, decryption "
        "is impossible.",
    )

    # CHAPTER 5: SENDING
    pdf.add_page()
    pdf.chapter_title("5. Sending a Secret Message")
    pdf.section_title("Using the Interactive Menu")
    pdf.code_block(
        "$ covertguard\n\n"
        "  =====================================================\n"
        "  |          CovertGuard Pro v1.0.0                   |\n"
        "  |  Encrypted Steganography Forensics Suite          |\n"
        "  =====================================================\n\n"
        "  [1] Hide Secret Message\n"
        "  [2] Extract Secret Message\n"
        "  [3] Detect Steganography\n"
        "  [4] Exit\n\n"
        "  Choose option [1-4]: 1"
    )
    pdf.section_title("Step-by-Step Process")
    pdf.body_text("1. Select option [1] Hide Secret Message")
    pdf.body_text("2. Enter the path to your carrier file:")
    pdf.code_block("  Select carrier file: /home/user/photos/vacation.png")
    pdf.body_text("3. Type your secret message:")
    pdf.code_block(
        "  Enter your secret message (type 'END' on a new line to finish):\n"
        "  Meeting at midnight, bring the documents\n"
        "  END"
    )
    pdf.body_text("4. Choose output file name:")
    pdf.code_block("  Output file [/home/user/photos/vacation.png]: secret_photo.png")
    pdf.body_text("5. The tool encrypts and hides your message:")
    pdf.code_block(
        "  Encrypting and hiding message...\n\n"
        "  [SUCCESS] Message hidden in: secret_photo.png\n"
        "  Send this file to your recipient."
    )
    pdf.section_title("What Happened Internally")
    pdf.bullet_point("Your message was encrypted with AES-256 encryption")
    pdf.bullet_point("The encrypted data was hidden using LSB steganography")
    pdf.bullet_point("The output file looks identical to the original")
    pdf.bullet_point("The file size changed by only a few bytes")

    # CHAPTER 6: RECEIVING
    pdf.add_page()
    pdf.chapter_title("6. Receiving a Secret Message")
    pdf.section_title("What You Need")
    pdf.bullet_point("The special decryptor.py file (given by the sender)")
    pdf.bullet_point("Python installed on your computer")
    pdf.bullet_point("The stego file (photo, audio, etc.)")
    pdf.section_title("Step-by-Step Process")
    pdf.code_block(
        "$ python decryptor.py\n\n"
        "  ==================================================\n"
        "  CovertGuard Pro - Decryption Tool\n"
        "  ==================================================\n\n"
        "  Enter file path: /path/to/secret_photo.png\n\n"
        "  Extracting hidden data...\n\n"
        "  ===============================================\n"
        "  SECRET MESSAGE:\n"
        "  ----------------------------------------------\n"
        "  Meeting at midnight, bring the documents\n"
        "  ==============================================="
    )
    pdf.info_box(
        "Important",
        "The decryptor.py file is pure Python. Your recipient does NOT need "
        "to install any packages. They just need Python and this file.",
    )

    # CHAPTER 7: SUPPORTED FILES
    pdf.add_page()
    pdf.chapter_title("7. Supported File Types")
    pdf.body_text("CovertGuard Pro supports hiding messages in various file types:")
    pdf.section_title("Image Files")
    pdf.bullet_point("PNG - Best quality, no compression loss")
    pdf.bullet_point("JPG/JPEG - Supported, but quality=100 recommended")
    pdf.bullet_point("BMP - Uncompressed, good capacity")
    pdf.bullet_point("GIF - Supported for simple images")
    pdf.section_title("Audio Files")
    pdf.bullet_point("WAV - Uncompressed audio, best for steganography")
    pdf.section_title("Document Files")
    pdf.bullet_point("PDF - Uses invisible text and metadata")
    pdf.section_title("Video Files")
    pdf.bullet_point("MP4 - Frame-level LSB embedding")
    pdf.bullet_point("AVI - Frame-level LSB embedding")
    pdf.bullet_point("MKV - Frame-level LSB embedding")
    pdf.section_title("Office Files")
    pdf.bullet_point("DOCX (Word) - Metadata and hidden XML parts")
    pdf.bullet_point("XLSX (Excel) - Metadata and hidden XML parts")
    pdf.section_title("Network Covert Channels")
    pdf.bullet_point("DNS - Data hidden in DNS queries")
    pdf.bullet_point("ICMP - Data hidden in ping packets")
    pdf.info_box(
        "Capacity Guide",
        "A 1000x1000 PNG image can hide approximately 375 KB of data. "
        "A 30-second WAV audio file can hide approximately 160 KB. "
        "Use larger files for more hidden data capacity.",
    )

    # CHAPTER 8: INTERACTIVE MENU
    pdf.add_page()
    pdf.chapter_title("8. Interactive Menu Guide")
    pdf.section_title("Main Menu Options")
    pdf.body_text(
        "When you run 'covertguard' without any arguments, you get the "
        "interactive menu:"
    )
    pdf.code_block(
        "[1] Hide Secret Message\n"
        "    - Encrypt and hide a message in a file\n"
        "    - Supports all file types\n"
        "    - Auto-detects file format\n\n"
        "[2] Extract Secret Message\n"
        "    - Extract and decrypt hidden message\n"
        "    - Works with files you created\n\n"
        "[3] Detect Steganography\n"
        "    - Scan a file or directory\n"
        "    - Shows entropy analysis\n"
        "    - Identifies suspicious files\n\n"
        "[4] Exit\n"
        "    - Close the program"
    )
    pdf.section_title("Command-Line Mode")
    pdf.body_text(
        "You can also use the tool with command-line arguments:"
    )
    pdf.code_block(
        "# Hide a message\n"
        "covertguard hide -m 'Secret' -p 'Password' -i photo.png -o hidden.png\n\n"
        "# Extract hidden data\n"
        "covertguard extract -i hidden.png -o extracted.bin\n\n"
        "# Detect steganography\n"
        "covertguard detect -i suspicious.png\n\n"
        "# Scan directory\n"
        "covertguard scan -d /path/to/files"
    )

    # CHAPTER 9: SECURITY
    pdf.add_page()
    pdf.chapter_title("9. Security Features")
    pdf.section_title("Encryption Standard")
    pdf.body_text("CovertGuard Pro uses military-grade security:")
    pdf.bullet_point("Algorithm: AES-256 (Advanced Encryption Standard)")
    pdf.bullet_point("Key Derivation: PBKDF2 with 100,000 iterations")
    pdf.bullet_point("Authentication: HMAC-SHA256")
    pdf.bullet_point("Salt: 16 bytes random salt per encryption")
    pdf.bullet_point("Effective Key Strength: 256-bit")
    pdf.section_title("Steganography Method")
    pdf.bullet_point("LSB (Least Significant Bit) embedding")
    pdf.bullet_point("Changes only the last bit of pixel/audio values")
    pdf.bullet_point("No visible change to the file")
    pdf.bullet_point("File size increases by minimal amount")
    pdf.section_title("Why It's Secure")
    pdf.bullet_point(
        "The file looks completely normal - nobody suspects hidden data"
    )
    pdf.bullet_point(
        "Even if extracted, the data is encrypted and unreadable"
    )
    pdf.bullet_point(
        "The decryptor.py contains a unique key - cannot be recreated"
    )
    pdf.bullet_point(
        "Each installation has a different secret key"
    )
    pdf.info_box(
        "Security Tip",
        "Never share the decryptor.py file with untrusted parties. "
        "Anyone with this file can decrypt ALL messages you send.",
    )

    # CHAPTER 10: GLOSSARY
    pdf.add_page()
    pdf.chapter_title("10. Key Terms Glossary")
    terms = [
        ("Steganography", "The practice of hiding data inside other data. Like hiding a letter inside a book."),
        ("Encryption", "Scrambling data so it cannot be read without a key. Like writing in a secret code."),
        ("LSB (Least Significant Bit)", "The smallest possible change in a digital value. Changing it has no visible effect."),
        ("AES-256", "Advanced Encryption Standard with 256-bit key. Used by banks and governments."),
        ("PBKDF2", "Password-Based Key Derivation Function 2. Makes encryption keys stronger."),
        ("Carrier File", "The normal-looking file that contains hidden data. Like an envelope carrying a secret letter."),
        ("Decryptor.py", "The special script that extracts and reads hidden messages."),
        ("Secret Key", "A unique 32-byte value embedded in decryptor.py. Used for encryption/decryption."),
        ("Entropy", "A measure of randomness. High entropy in unexpected places may indicate hidden data."),
        ("Covert Channel", "A hidden communication path that hides data in normal-looking traffic."),
    ]
    for term, definition in terms:
        pdf.set_font("Helvetica", "B", 10)
        pdf.set_text_color(30, 80, 160)
        pdf.cell(0, 7, term, new_x="LMARGIN", new_y="NEXT")
        pdf.set_font("Helvetica", "", 9)
        pdf.set_text_color(60, 60, 60)
        pdf.multi_cell(0, 5, definition)
        pdf.ln(3)

    # CHAPTER 11: TIPS
    pdf.add_page()
    pdf.chapter_title("11. Tips and Best Practices")
    pdf.section_title("For Best Results")
    pdf.bullet_point("Use large, high-quality images for better capacity")
    pdf.bullet_point("PNG format works better than JPG for steganography")
    pdf.bullet_point("WAV audio files provide good capacity for messages")
    pdf.bullet_point("Test with small messages first before sending large ones")
    pdf.section_title("Security Tips")
    pdf.bullet_point("Only give decryptor.py to people you trust completely")
    pdf.bullet_point("Delete stego files after the message has been read")
    pdf.bullet_point("Use different carrier files for different recipients")
    pdf.bullet_point("Never send the decryptor.py along with the stego file")
    pdf.section_title("Troubleshooting Tips")
    pdf.bullet_point("If extraction fails, the file may have been corrupted")
    pdf.bullet_point("Make sure the file hasn't been re-compressed or modified")
    pdf.bullet_point("Check that you're using the correct decryptor.py file")
    pdf.bullet_point("Verify the file path is correct (use full path if needed)")

    # CHAPTER 12: TROUBLESHOOTING
    pdf.add_page()
    pdf.chapter_title("12. Troubleshooting")
    problems = [
        (
            "Error: 'No hidden message found'",
            "This means the file doesn't contain hidden data, or it was "
            "created by a different installation. Make sure you're using "
            "the decryptor.py from the same installation that created the file.",
        ),
        (
            "Error: 'File not found'",
            "Check the file path. Use the full path (e.g., /home/user/photo.png). "
            "Make sure you're typing the path correctly.",
        ),
        (
            "Error: 'Unsupported file type'",
            "CovertGuard Pro supports PNG, JPG, BMP, GIF, WAV, PDF, MP4, AVI, "
            "MKV, DOCX, and XLSX. Check that your file has one of these extensions.",
        ),
        (
            "Error: 'Data too large'",
            "The carrier file is too small for your message. Use a larger file "
            "or split your message into smaller parts.",
        ),
        (
            "The file looks different after hiding",
            "This shouldn't happen. If it does, try using a PNG file instead "
            "of JPG (JPEG compression can affect quality).",
        ),
        (
            "Friend cannot decrypt",
            "Make sure your recipient is using YOUR decryptor.py file, not a "
            "different one. Each installation has a unique key.",
        ),
    ]
    for problem, solution in problems:
        pdf.set_font("Helvetica", "B", 10)
        pdf.set_text_color(180, 50, 50)
        pdf.cell(0, 7, f"Problem: {problem}", new_x="LMARGIN", new_y="NEXT")
        pdf.set_font("Helvetica", "", 9)
        pdf.set_text_color(60, 60, 60)
        pdf.multi_cell(0, 5, f"Solution: {solution}")
        pdf.ln(4)

    # CHAPTER 13: FAQ
    pdf.add_page()
    pdf.chapter_title("13. Frequently Asked Questions")
    faqs = [
        (
            "Is this legal to use?",
            "Yes, when used for authorized purposes like penetration testing, "
            "security research, or protecting your own data. Always get written "
            "authorization before testing others' systems.",
        ),
        (
            "How much data can I hide?",
            "It depends on the file size. A 1000x1000 PNG image can hide about "
            "375 KB. A 30-second WAV audio can hide about 160 KB. Use larger "
            "files for more capacity.",
        ),
        (
            "Will the file look different?",
            "No. The file looks completely identical to the original. Nobody "
            "can tell it contains hidden data by looking at it.",
        ),
        (
            "Can I send the file via email?",
            "Yes. The file can be sent via email, WhatsApp, USB drive, or any "
            "method. Just make sure the file isn't compressed or modified during "
            "transfer.",
        ),
        (
            "What if I lose decryptor.py?",
            "You can run covertguard again to generate a new one, but you will "
            "NOT be able to decrypt messages hidden with the old key. Keep "
            "backup copies of decryptor.py.",
        ),
        (
            "Can multiple people decrypt my messages?",
            "Yes. Give the same decryptor.py to multiple recipients. They can all "
            "decrypt your messages.",
        ),
        (
            "Is it detectable by antivirus?",
            "The tool itself is not malicious. However, some antivirus software "
            "may flag steganography tools. This is a false positive.",
        ),
    ]
    for question, answer in faqs:
        pdf.set_font("Helvetica", "B", 10)
        pdf.set_text_color(30, 80, 160)
        pdf.cell(0, 7, f"Q: {question}", new_x="LMARGIN", new_y="NEXT")
        pdf.set_font("Helvetica", "", 9)
        pdf.set_text_color(60, 60, 60)
        pdf.multi_cell(0, 5, f"A: {answer}")
        pdf.ln(4)

    # CHAPTER 14: SYSTEM REQUIREMENTS
    pdf.add_page()
    pdf.chapter_title("14. System Requirements")
    pdf.section_title("Minimum Requirements")
    pdf.bullet_point("Python 3.8 or higher")
    pdf.bullet_point("2 GB RAM")
    pdf.bullet_point("100 MB disk space")
    pdf.bullet_point("Internet connection for installation")
    pdf.section_title("Supported Operating Systems")
    pdf.bullet_point("Linux (Ubuntu, Debian, CentOS, Fedora, Kali)")
    pdf.bullet_point("macOS (Intel and Apple Silicon)")
    pdf.bullet_point("Windows 10 and later")
    pdf.section_title("For Video Steganography")
    pdf.bullet_point("ffmpeg must be installed")
    pdf.bullet_point("Install on Ubuntu: sudo apt install ffmpeg")
    pdf.bullet_point("Install on Mac: brew install ffmpeg")
    pdf.section_title("For Receiver (Friend)")
    pdf.bullet_point("Python 3.8 or higher")
    pdf.bullet_point("The decryptor.py file")
    pdf.bullet_point("That's it! No other dependencies needed")

    # CONTACT
    pdf.add_page()
    pdf.chapter_title("15. Support and Contact")
    pdf.body_text("For help and support:")
    pdf.bullet_point("Read this user guide carefully")
    pdf.bullet_point("Check the troubleshooting section")
    pdf.bullet_point("Contact your system administrator")
    pdf.bullet_point("Contact the person who gave you decryptor.py")
    pdf.ln(10)
    pdf.set_font("Helvetica", "I", 10)
    pdf.set_text_color(100, 100, 100)
    pdf.cell(0, 8, "CovertGuard Pro - Securing Data, Detecting Threats", align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.cell(0, 8, "Version 1.0.0", align="C", new_x="LMARGIN", new_y="NEXT")

    pdf.output(output_path)
    return output_path


if __name__ == "__main__":
    path = generate_guide()
    print(f"PDF guide generated: {path}")
