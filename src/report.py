"""PDF report generator for non-technical users."""

import os
from datetime import datetime


def generate_report(output_path: str = None) -> str:
    if output_path is None:
        output_path = os.path.join(
            os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
            "CovertGuard_User_Guide.txt",
        )

    report = """
============================================================
        CovertGuard Pro - User Guide
        For Non-Technical Users
============================================================

Generated: {date}

------------------------------------------------------------
1. WHAT IS COVERTGUARD PRO?
------------------------------------------------------------

CovertGuard Pro is a tool that hides secret messages inside
normal-looking files like photos, audio, PDFs, and videos.

Think of it like writing a secret message in invisible ink on
a normal letter. The letter looks completely normal, but the
secret message is hidden inside.

------------------------------------------------------------
2. HOW DOES IT WORK?
------------------------------------------------------------

Step 1: You write your secret message
Step 2: The tool encrypts it (scrambles it so nobody can read it)
Step 3: The tool hides it inside a normal file (like a photo)
Step 4: You send the file to your recipient
Step 5: Your recipient uses the special decryptor.py to read it

------------------------------------------------------------
3. WHAT FILES CAN HIDE MESSAGES?
------------------------------------------------------------

  - Photos:     PNG, JPG, BMP, GIF
  - Audio:      WAV files
  - Documents:  PDF files
  - Videos:     MP4, AVI, MKV files
  - Office:     DOCX (Word), XLSX (Excel)

------------------------------------------------------------
4. HOW TO SEND A SECRET MESSAGE
------------------------------------------------------------

  Step 1: Open terminal/command prompt
  Step 2: Type: covertguard
  Step 3: Choose option [1] Hide Secret Message
  Step 4: Enter the file you want to use (e.g., photo.png)
  Step 5: Type your secret message
  Step 6: Press Enter when done (type END to finish)
  Step 7: The file is now ready! Send it to your recipient.

------------------------------------------------------------
5. HOW TO RECEIVE A SECRET MESSAGE
------------------------------------------------------------

  Step 1: Make sure you have decryptor.py (given by sender)
  Step 2: Open terminal/command prompt
  Step 3: Type: python decryptor.py
  Step 4: Enter the file path your recipient sent you
  Step 5: Read the secret message!

------------------------------------------------------------
6. IS IT SAFE?
------------------------------------------------------------

  YES! Here's why:

  a) The file looks COMPLETELY NORMAL
     - A photo still looks like a photo
     - An audio file still plays normally
     - Nobody can tell it has hidden data

  b) The message is ENCRYPTED
     - Even if someone extracts it, they see gibberish
     - Only the special decryptor.py can read it

  c) The decryptor.py is UNIQUE
     - Each installation has a different secret key
     - Nobody can recreate your decryptor.py
     - Without it, decryption is impossible

------------------------------------------------------------
7. GLOSSARY (KEY TERMS)
------------------------------------------------------------

  STEGANOGRAPHY:
    Hiding data inside other data. Like hiding a letter
    inside a book. The book looks normal, but contains
    a secret.

  ENCRYPTION:
    Scrambling data so it can't be read without a key.
    Like writing in a code that only you and your recipient
    understand.

  LSB (Least Significant Bit):
    The smallest change possible in a digital file.
    Changing the last bit of a pixel color makes no
    visible difference, but can store hidden data.

  DECRYPTOR.PY:
    The special script that extracts and reads hidden
    messages. Only YOUR decryptor.py works with YOUR
    messages.

  CARRIER FILE:
    The normal-looking file that contains hidden data.
    Like the envelope that carries a secret letter.

  AES-256:
    A very strong encryption standard used by banks and
    governments. Would take billions of years to crack.

  PBKDF2:
    A method to make encryption keys stronger by
    processing them many times. Makes brute force attacks
    impractical.

------------------------------------------------------------
8. TIPS
------------------------------------------------------------

  - Use large files (high resolution photos) for more
    hidden data capacity

  - Send the decryptor.py to your recipient ONCE, they keep
    it forever

  - The file with hidden data can be sent via email,
    WhatsApp, USB drive, or any method

  - If the file gets corrupted, the hidden data may be
    lost

  - You can hide data in multiple files for different
    recipients

------------------------------------------------------------
9. TROUBLESHOOTING
------------------------------------------------------------

  PROBLEM: "No hidden message found"
  SOLUTION: Make sure the file was created by CovertGuard
            Pro and hasn't been modified or corrupted.

  PROBLEM: "File not found"
  SOLUTION: Check the file path. Use the full path if
            needed (e.g., /home/user/photos/photo.png)

  PROBLEM: "Unsupported file type"
  SOLUTION: CovertGuard Pro supports PNG, JPG, BMP, GIF,
            WAV, PDF, MP4, AVI, MKV, DOCX, and XLSX.

------------------------------------------------------------
10. SUPPORT
------------------------------------------------------------

  For help, contact your system administrator or the
  person who gave you the decryptor.py file.

============================================================
        CovertGuard Pro - Securing Data, Detecting Threats
============================================================
"""

    report = report.replace("{date}", datetime.now().strftime("%Y-%m-%d %H:%M:%S"))

    with open(output_path, "w") as f:
        f.write(report)

    return output_path
