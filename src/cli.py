"""Command-line interface for CovertGuard Pro."""

import sys
import os


def main():
    if len(sys.argv) <= 1:
        from .interactive import main_menu
        main_menu()
    else:
        _click_main()


def _click_main():
    import click
    from .crypto import CryptoEngine
    from .stego_image import hide_in_image, extract_from_image
    from .stego_audio import hide_in_audio, extract_from_audio
    from .stego_pdf import hide_in_pdf, extract_from_pdf
    from .detector import detect_steganography, scan_directory

    def _detect_format(file_path: str) -> str:
        ext = os.path.splitext(file_path)[1].lower()
        if ext in (".jpg", ".jpeg", ".png", ".bmp", ".gif"):
            return "image"
        elif ext in (".wav", ".mp3", ".flac"):
            return "audio"
        elif ext == ".pdf":
            return "pdf"
        return "unknown"

    @click.group()
    @click.version_option(version="1.0.0")
    def cli():
        """CovertGuard Pro - Enterprise Encrypted Steganography Tool."""
        pass

    @cli.command()
    @click.option("--message", "-m", required=True, help="Secret message to hide")
    @click.option("--password", "-p", required=True, help="Encryption password")
    @click.option("--input", "-i", "input_file", required=True, help="Carrier file path")
    @click.option("--output", "-o", required=True, help="Output file path")
    def hide(message, password, input_file, output):
        if not os.path.exists(input_file):
            click.echo(f"Error: Input file '{input_file}' not found", err=True)
            return
        engine = CryptoEngine(password)
        encrypted = engine.encrypt(message.encode("utf-8"))
        fmt = _detect_format(input_file)
        try:
            if fmt == "image":
                actual = hide_in_image(input_file, encrypted, output)
                click.echo(f"Successfully hidden data in '{actual}'")
            elif fmt == "audio":
                hide_in_audio(input_file, encrypted, output)
                click.echo(f"Successfully hidden data in '{output}'")
            elif fmt == "pdf":
                hide_in_pdf(input_file, encrypted, output)
                click.echo(f"Successfully hidden data in '{output}'")
            else:
                click.echo(f"Error: Unsupported file format '{fmt}'", err=True)
                return
        except Exception as e:
            click.echo(f"Error: {e}", err=True)

    @cli.command()
    @click.option("--input", "-i", "input_file", required=True, help="File with hidden data")
    @click.option("--output", "-o", required=True, help="Output file for extracted data")
    def extract(input_file, output):
        if not os.path.exists(input_file):
            click.echo(f"Error: Input file '{input_file}' not found", err=True)
            return
        fmt = _detect_format(input_file)
        try:
            if fmt == "image":
                data = extract_from_image(input_file)
            elif fmt == "audio":
                data = extract_from_audio(input_file)
            elif fmt == "pdf":
                data = extract_from_pdf(input_file)
            else:
                click.echo(f"Error: Unsupported file format '{fmt}'", err=True)
                return
            with open(output, "wb") as f:
                f.write(data)
            click.echo(f"Successfully extracted {len(data)} bytes to '{output}'")
        except Exception as e:
            click.echo(f"Error: {e}", err=True)

    @cli.command()
    @click.option("--input", "-i", "input_file", required=True, help="Encrypted file")
    @click.option("--password", "-p", required=True, help="Decryption password")
    @click.option("--output", "-o", default=None, help="Output file")
    def decrypt(input_file, password, output):
        if not os.path.exists(input_file):
            click.echo(f"Error: Input file '{input_file}' not found", err=True)
            return
        engine = CryptoEngine(password)
        try:
            with open(input_file, "rb") as f:
                encrypted = f.read()
            decrypted = engine.decrypt(encrypted)
            if output:
                with open(output, "wb") as f:
                    f.write(decrypted)
                click.echo(f"Successfully decrypted to '{output}'")
            else:
                click.echo(decrypted.decode("utf-8", errors="replace"))
        except Exception as e:
            click.echo(f"Error: {e}", err=True)

    @cli.command()
    @click.option("--input", "-i", "input_file", required=True, help="File to scan")
    def detect(input_file):
        if not os.path.exists(input_file):
            click.echo(f"Error: Input file '{input_file}' not found", err=True)
            return
        result = detect_steganography(input_file)
        click.echo(f"File: {result['file']}")
        click.echo(f"Entropy: {result.get('entropy', 'N/A')}")
        click.echo(f"Suspicious: {result.get('is_suspicious', False)}")

    @cli.command()
    @click.option("--scan-directory", "-d", "scan_dir", required=True, help="Directory to scan")
    def scan(scan_dir):
        if not os.path.isdir(scan_dir):
            click.echo(f"Error: Directory '{scan_dir}' not found", err=True)
            return
        results = scan_directory(scan_dir)
        suspicious = [r for r in results if r.get("is_suspicious", False)]
        click.echo(f"Scanned {len(results)} files")
        click.echo(f"Suspicious: {len(suspicious)}")
        for r in suspicious:
            click.echo(f"  - {r['file']} (entropy: {r.get('entropy', 'N/A')})")

    cli()


if __name__ == "__main__":
    main()
