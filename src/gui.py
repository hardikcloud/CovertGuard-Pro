"""CovertGuard Pro — Desktop GUI Application (tkinter)."""

import os
import sys
import threading
import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext

from .keygen import secret_key_exists, create_decryptor
from .crypto import KeyCryptoEngine
from .stego_image import hide_in_image, extract_from_image
from .stego_audio import hide_in_audio, extract_from_audio
from .stego_pdf import hide_in_pdf, extract_from_pdf
from .stego_video import hide_in_video, extract_from_video
from .stego_office import (
    hide_in_docx, extract_from_docx,
    hide_in_xlsx, extract_from_xlsx,
)
from .detector import detect_steganography, scan_directory


BG = "#0f1117"
BG_CARD = "#1a1d27"
BG_INPUT = "#252836"
FG = "#e0e0e0"
FG_DIM = "#7a7f96"
ACCENT = "#00d4aa"
ACCENT_HOVER = "#00f5c4"
RED = "#ff5555"
YELLOW = "#f1fa8c"
BORDER = "#2a2d3a"

FONT_TITLE = ("Segoe UI", 22, "bold")
FONT_SUBTITLE = ("Segoe UI", 11)
FONT_BTN = ("Segoe UI", 12, "bold")
FONT_BTN_BIG = ("Segoe UI", 14, "bold")
FONT_LABEL = ("Segoe UI", 10)
FONT_BODY = ("Consolas", 10)
FONT_SMALL = ("Segoe UI", 9)

FILETYPES_IMAGE = [
    ("Image files", "*.png *.jpg *.jpeg *.bmp *.gif"),
    ("All files", "*.*"),
]
FILETYPES_AUDIO = [("Audio files", "*.wav"), ("All files", "*.*")]
FILETYPES_PDF = [("PDF files", "*.pdf"), ("All files", "*.*")]
FILETYPES_VIDEO = [
    ("Video files", "*.mp4 *.avi *.mkv *.mov"),
    ("All files", "*.*"),
]
FILETYPES_OFFICE = [
    ("Office files", "*.docx *.xlsx"),
    ("All files", "*.*"),
]
FILETYPES_ALL = [
    ("All supported", "*.png *.jpg *.jpeg *.bmp *.gif *.wav *.pdf *.mp4 *.avi *.mkv *.mov *.docx *.xlsx"),
    ("All files", "*.*"),
]


def _detect_format(path: str) -> str:
    ext = os.path.splitext(path)[1].lower()
    if ext in (".jpg", ".jpeg", ".png", ".bmp", ".gif"):
        return "image"
    if ext in (".wav", ".mp3", ".flac"):
        return "audio"
    if ext == ".pdf":
        return "pdf"
    if ext in (".mp4", ".avi", ".mkv", ".mov"):
        return "video"
    if ext in (".docx", ".xlsx"):
        return "office"
    return "unknown"


def _format_size(n: int) -> str:
    for unit in ("B", "KB", "MB", "GB"):
        if n < 1024:
            return f"{n:.1f} {unit}"
        n /= 1024
    return f"{n:.1f} TB"


class CovertGuardApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("CovertGuard Pro v1.0.0")
        self.geometry("960x640")
        self.minsize(780, 520)
        self.configure(bg=BG)

        self.status_var = tk.StringVar(value="Ready")

        self._apply_theme()
        self._ensure_key()

        container = tk.Frame(self, bg=BG)
        container.pack(fill="both", expand=True)
        container.grid_rowconfigure(0, weight=1)
        container.grid_columnconfigure(0, weight=1)

        self.frames = {}
        for Frame in (DashboardFrame, HideFrame, ExtractFrame, DetectFrame, AboutFrame):
            frame = Frame(container, self)
            self.frames[Frame.__name__] = frame
            frame.grid(row=0, column=0, sticky="nsew")

        self.show_frame("DashboardFrame")

        status_bar = tk.Label(
            self, textvariable=self.status_var, bg=BG_CARD, fg=FG_DIM,
            font=FONT_SMALL, anchor="w", padx=12, pady=4,
        )
        status_bar.pack(side="bottom", fill="x")
        tk.Frame(self, bg=ACCENT, height=2).pack(side="bottom", fill="x")

        self.show_frame("DashboardFrame")

    def _apply_theme(self):
        style = ttk.Style(self)
        style.theme_use("clam")

        style.configure(".", background=BG, foreground=FG, borderwidth=0,
                         font=FONT_LABEL)
        style.configure("TFrame", background=BG)
        style.configure("Card.TFrame", background=BG_CARD)
        style.configure("TLabel", background=BG, foreground=FG, font=FONT_LABEL)
        style.configure("Card.TLabel", background=BG_CARD, foreground=FG, font=FONT_LABEL)
        style.configure("Title.TLabel", background=BG, foreground=FG, font=FONT_TITLE)
        style.configure("Subtitle.TLabel", background=BG, foreground=FG_DIM, font=FONT_SUBTITLE)
        style.configure("Accent.TLabel", background=BG, foreground=ACCENT, font=FONT_LABEL)
        style.configure("CardTitle.TLabel", background=BG_CARD, foreground=FG,
                         font=("Segoe UI", 13, "bold"))
        style.configure("CardDesc.TLabel", background=BG_CARD, foreground=FG_DIM,
                         font=FONT_SMALL)

        style.configure("Accent.TButton", background=ACCENT, foreground="#0f1117",
                         font=FONT_BTN, padding=(16, 10))
        style.map("Accent.TButton",
                   background=[("active", ACCENT_HOVER), ("disabled", FG_DIM)],
                   foreground=[("disabled", BG)])

        style.configure("Card.TButton", background=BG_CARD, foreground=FG,
                         font=FONT_BTN, padding=(20, 14), relief="flat")
        style.map("Card.TButton",
                   background=[("active", BORDER), ("pressed", "#1f2230")])

        style.configure("Dark.TEntry", fieldbackground=BG_INPUT, foreground=FG,
                         insertcolor=FG, borderwidth=1, relief="flat")
        style.map("Dark.TEntry", fieldbackground=[("focus", "#2e3142")])

        style.configure("Dark.TCombobox", fieldbackground=BG_INPUT, foreground=FG,
                         borderwidth=1, arrowcolor=FG)
        style.map("Dark.TCombobox",
                   fieldbackground=[("readonly", BG_INPUT)],
                   selectbackground=[("readonly", BG_INPUT)])

        style.configure("Horizontal.TProgressbar", background=ACCENT,
                         troughcolor=BG_INPUT, borderwidth=0)

    def _ensure_key(self):
        if not secret_key_exists():
            self.status_var.set("Generating decryption key...")
            create_decryptor()
            self.status_var.set("Decryption key generated. Distribute decryptor.py to recipients.")

    def show_frame(self, name: str):
        frame = self.frames[name]
        frame.tkraise()
        frame.event("<<show>>")

    def set_status(self, text: str):
        self.status_var.set(text)


class DashboardFrame(ttk.Frame):
    def __init__(self, parent, app: CovertGuardApp):
        super().__init__(parent)
        self.app = app
        self.configure(style="TFrame")

        outer = tk.Frame(self, bg=BG)
        outer.pack(fill="both", expand=True, padx=40, pady=30)

        tk.Label(outer, text="CovertGuard Pro", bg=BG, fg=FG,
                 font=("Segoe UI", 28, "bold")).pack(pady=(20, 4))
        tk.Label(outer, text="Encrypted Steganography Forensics Suite",
                 bg=BG, fg=FG_DIM, font=FONT_SUBTITLE).pack(pady=(0, 6))
        tk.Frame(outer, bg=ACCENT, width=60, height=3).pack(pady=(0, 30))

        cards = tk.Frame(outer, bg=BG)
        cards.pack(fill="both", expand=True)
        cards.grid_columnconfigure((0, 1), weight=1, uniform="card")
        cards.grid_rowconfigure((0, 1), weight=1, uniform="card")

        self._card(cards, 0, 0, "HIDE", "Embed a secret message\ninside a file",
                   lambda: app.show_frame("HideFrame"), "\U0001F512")
        self._card(cards, 0, 1, "EXTRACT", "Reveal a hidden message\nfrom a file",
                   lambda: app.show_frame("ExtractFrame"), "\U0001F50D")
        self._card(cards, 1, 0, "DETECT", "Scan files for hidden\ndata (forensics)",
                   lambda: app.show_frame("DetectFrame"), "\u26A0\uFE0F")
        self._card(cards, 1, 1, "ABOUT", "How it works &\ndecryptor info",
                   lambda: app.show_frame("AboutFrame"), "\u2139\uFE0F")

    def _card(self, parent, row, col, title, desc, cmd, icon):
        frame = tk.Frame(parent, bg=BG_CARD, bd=0, highlightthickness=1,
                         highlightbackground=BORDER, highlightcolor=ACCENT,
                         cursor="hand2")
        frame.grid(row=row, column=col, padx=10, pady=10, sticky="nsew")

        inner = tk.Frame(frame, bg=BG_CARD)
        inner.pack(fill="both", expand=True, padx=24, pady=24)

        tk.Label(inner, text=icon, bg=BG_CARD, fg=ACCENT,
                 font=("Segoe UI", 30)).pack(anchor="w")
        tk.Label(inner, text=title, bg=BG_CARD, fg=FG,
                 font=("Segoe UI", 15, "bold")).pack(anchor="w", pady=(10, 2))
        tk.Label(inner, text=desc, bg=BG_CARD, fg=FG_DIM,
                 font=FONT_SMALL, justify="left").pack(anchor="w")

        for widget in (frame, inner):
            for seq in ("<Enter>", "<Leave>", "<Button-1>"):
                widget.bind(seq, self._hover(frame, cmd))

    def _hover(self, frame, cmd):
        def handler(e):
            if e.type == "Enter":
                frame.config(highlightbackground=ACCENT)
            elif e.type == "Leave":
                frame.config(highlightbackground=BORDER)
            elif e.type == "Button-1":
                cmd()
        return handler

    def event(self, sequence):
        pass


class HideFrame(ttk.Frame):
    def __init__(self, parent, app: CovertGuardApp):
        super().__init__(parent)
        self.app = app
        self.configure(style="TFrame")
        self.file_path = ""

        outer = tk.Frame(self, bg=BG)
        outer.pack(fill="both", expand=True, padx=40, pady=30)

        top = tk.Frame(outer, bg=BG)
        top.pack(fill="x")
        ttk.Button(top, text="< Back", style="Accent.TButton",
                   command=lambda: app.show_frame("DashboardFrame")).pack(side="left")
        tk.Label(top, text="  Hide Secret Message", bg=BG, fg=FG,
                 font=FONT_TITLE).pack(side="left", padx=10)

        sep = tk.Frame(outer, bg=BORDER, height=1)
        sep.pack(fill="x", pady=(16, 20))

        form = tk.Frame(outer, bg=BG)
        form.pack(fill="both", expand=True)
        form.grid_columnconfigure(1, weight=1)
        form.grid_rowconfigure(3, weight=1)

        tk.Label(form, text="Carrier File:", bg=BG, fg=FG,
                 font=FONT_LABEL).grid(row=0, column=0, sticky="w", pady=(0, 6))
        file_row = tk.Frame(form, bg=BG)
        file_row.grid(row=0, column=1, sticky="ew", pady=(0, 6))
        file_row.grid_columnconfigure(0, weight=1)

        self.file_var = tk.StringVar(value="No file selected")
        self.file_label = tk.Label(file_row, textvariable=self.file_var, bg=BG_INPUT,
                                    fg=FG_DIM, font=FONT_SMALL, anchor="w", padx=8, pady=6)
        self.file_label.grid(row=0, column=0, sticky="ew")
        ttk.Button(file_row, text="Browse...", style="Accent.TButton",
                   command=self._browse).grid(row=0, column=1, padx=(8, 0))

        self.format_var = tk.StringVar()
        tk.Label(form, text="Format:", bg=BG, fg=FG_DIM,
                 font=FONT_SMALL).grid(row=1, column=0, sticky="w", pady=(0, 6))
        tk.Label(form, textvariable=self.format_var, bg=BG, fg=ACCENT,
                 font=FONT_SMALL).grid(row=1, column=1, sticky="w", pady=(0, 6))

        tk.Label(form, text="Secret Message:", bg=BG, fg=FG,
                 font=FONT_LABEL).grid(row=2, column=0, sticky="nw", pady=(0, 6))
        self.msg_text = scrolledtext.ScrolledText(
            form, bg=BG_INPUT, fg=FG, insertbackground=FG,
            font=FONT_BODY, relief="flat", height=8, wrap="word",
            selectbackground=ACCENT, selectforeground=BG,
        )
        self.msg_text.grid(row=3, column=1, sticky="nsew", pady=(0, 6))

        tk.Label(form, text="Output File:", bg=BG, fg=FG,
                 font=FONT_LABEL).grid(row=4, column=0, sticky="w", pady=(0, 6))
        out_row = tk.Frame(form, bg=BG)
        out_row.grid(row=4, column=1, sticky="ew", pady=(0, 16))
        out_row.grid_columnconfigure(0, weight=1)
        self.out_var = tk.StringVar()
        ttk.Entry(out_row, textvariable=self.out_var, style="Dark.TEntry",
                  font=FONT_BODY).grid(row=0, column=0, sticky="ew")
        ttk.Button(out_row, text="Browse...", style="Accent.TButton",
                   command=self._browse_out).grid(row=0, column=1, padx=(8, 0))

        btn_row = tk.Frame(form, bg=BG)
        btn_row.grid(row=5, column=1, sticky="e")
        self.progress = ttk.Progressbar(btn_row, mode="indeterminate", length=120)
        self.progress.grid(row=0, column=0, padx=(0, 12))
        self.hide_btn = ttk.Button(btn_row, text="Hide Message", style="Accent.TButton",
                                    command=self._do_hide)
        self.hide_btn.grid(row=0, column=1)

    def _browse(self):
        path = filedialog.askopenfilename(filetypes=FILETYPES_ALL)
        if path:
            self.file_path = path
            self.file_var.set(path)
            fmt = _detect_format(path)
            self.format_var.set(fmt.upper())
            if not self.out_var.get():
                base, ext = os.path.splitext(path)
                self.out_var.set(f"{base}_hidden{ext}")

    def _browse_out(self):
        path = filedialog.asksaveasfilename(
            defaultextension=".png",
            filetypes=[("PNG image", "*.png"), ("All files", "*.*")],
        )
        if path:
            self.out_var.set(path)

    def _do_hide(self):
        if not self.file_path:
            messagebox.showwarning("No file", "Select a carrier file first.")
            return
        msg = self.msg_text.get("1.0", "end").strip()
        if not msg:
            messagebox.showwarning("Empty", "Type your secret message.")
            return
        out = self.out_var.get().strip()
        if not out:
            messagebox.showwarning("No output", "Specify an output file path.")
            return

        self.hide_btn.config(state="disabled")
        self.progress.start(10)
        self.app.set_status("Encrypting and hiding message...")

        def work():
            try:
                engine = KeyCryptoEngine.from_decryptor()
                encrypted = engine.encrypt(msg.encode("utf-8"))
                fmt = _detect_format(self.file_path)
                if fmt == "image":
                    actual = hide_in_image(self.file_path, encrypted, out)
                elif fmt == "audio":
                    hide_in_audio(self.file_path, encrypted, out)
                    actual = out
                elif fmt == "pdf":
                    hide_in_pdf(self.file_path, encrypted, out)
                    actual = out
                elif fmt == "video":
                    hide_in_video(self.file_path, encrypted, out)
                    actual = out
                elif fmt == "office":
                    ext = os.path.splitext(self.file_path)[1].lower()
                    if ext == ".docx":
                        hide_in_docx(self.file_path, encrypted, out)
                    else:
                        hide_in_xlsx(self.file_path, encrypted, out)
                    actual = out
                else:
                    raise ValueError(f"Unsupported format: {fmt}")

                self.after(0, lambda: self._done(actual))
            except Exception as e:
                self.after(0, lambda: self._fail(str(e)))

        threading.Thread(target=work, daemon=True).start()

    def _done(self, path):
        self.progress.stop()
        self.hide_btn.config(state="normal")
        self.app.set_status(f"Message hidden in: {path}")
        messagebox.showinfo("Success", f"Message hidden!\n\n{path}\n\nSend this file to your recipient.")

    def _fail(self, err):
        self.progress.stop()
        self.hide_btn.config(state="normal")
        self.app.set_status("Error")
        messagebox.showerror("Error", err)

    def event(self, sequence):
        pass


class ExtractFrame(ttk.Frame):
    def __init__(self, parent, app: CovertGuardApp):
        super().__init__(parent)
        self.app = app
        self.configure(style="TFrame")
        self.file_path = ""

        outer = tk.Frame(self, bg=BG)
        outer.pack(fill="both", expand=True, padx=40, pady=30)

        top = tk.Frame(outer, bg=BG)
        top.pack(fill="x")
        ttk.Button(top, text="< Back", style="Accent.TButton",
                   command=lambda: app.show_frame("DashboardFrame")).pack(side="left")
        tk.Label(top, text="  Extract Secret Message", bg=BG, fg=FG,
                 font=FONT_TITLE).pack(side="left", padx=10)

        sep = tk.Frame(outer, bg=BORDER, height=1)
        sep.pack(fill="x", pady=(16, 20))

        form = tk.Frame(outer, bg=BG)
        form.pack(fill="both", expand=True)
        form.grid_columnconfigure(1, weight=1)
        form.grid_rowconfigure(2, weight=1)

        tk.Label(form, text="Stego File:", bg=BG, fg=FG,
                 font=FONT_LABEL).grid(row=0, column=0, sticky="w", pady=(0, 6))
        file_row = tk.Frame(form, bg=BG)
        file_row.grid(row=0, column=1, sticky="ew", pady=(0, 12))
        file_row.grid_columnconfigure(0, weight=1)

        self.file_var = tk.StringVar(value="No file selected")
        tk.Label(file_row, textvariable=self.file_var, bg=BG_INPUT, fg=FG_DIM,
                 font=FONT_SMALL, anchor="w", padx=8, pady=6).grid(row=0, column=0, sticky="ew")
        ttk.Button(file_row, text="Browse...", style="Accent.TButton",
                   command=self._browse).grid(row=0, column=1, padx=(8, 0))

        btn_row = tk.Frame(form, bg=BG)
        btn_row.grid(row=1, column=1, sticky="e", pady=(0, 8))
        self.progress = ttk.Progressbar(btn_row, mode="indeterminate", length=120)
        self.progress.grid(row=0, column=0, padx=(0, 12))
        self.extract_btn = ttk.Button(btn_row, text="Extract Message", style="Accent.TButton",
                                       command=self._do_extract)
        self.extract_btn.grid(row=0, column=1)

        tk.Label(form, text="Decrypted Message:", bg=BG, fg=FG,
                 font=FONT_LABEL).grid(row=2, column=0, sticky="nw")
        self.result_text = scrolledtext.ScrolledText(
            form, bg=BG_INPUT, fg=ACCENT, insertbackground=FG,
            font=FONT_BODY, relief="flat", height=12, wrap="word",
            state="disabled", selectbackground=ACCENT, selectforeground=BG,
        )
        self.result_text.grid(row=2, column=1, sticky="nsew")

    def _browse(self):
        path = filedialog.askopenfilename(filetypes=FILETYPES_ALL)
        if path:
            self.file_path = path
            self.file_var.set(path)

    def _do_extract(self):
        if not self.file_path:
            messagebox.showwarning("No file", "Select a file with hidden data.")
            return

        self.extract_btn.config(state="disabled")
        self.progress.start(10)
        self.app.set_status("Extracting and decrypting...")

        def work():
            try:
                fmt = _detect_format(self.file_path)
                if fmt == "image":
                    data = extract_from_image(self.file_path)
                elif fmt == "audio":
                    data = extract_from_audio(self.file_path)
                elif fmt == "pdf":
                    data = extract_from_pdf(self.file_path)
                elif fmt == "video":
                    data = extract_from_video(self.file_path)
                elif fmt == "office":
                    ext = os.path.splitext(self.file_path)[1].lower()
                    if ext == ".docx":
                        data = extract_from_docx(self.file_path)
                    else:
                        data = extract_from_xlsx(self.file_path)
                else:
                    raise ValueError(f"Unsupported format: {fmt}")

                engine = KeyCryptoEngine.from_decryptor()
                decrypted = engine.decrypt(data)
                message = decrypted.decode("utf-8")
                self.after(0, lambda: self._show_result(message))
            except Exception as e:
                self.after(0, lambda: self._fail(str(e)))

        threading.Thread(target=work, daemon=True).start()

    def _show_result(self, message):
        self.progress.stop()
        self.extract_btn.config(state="normal")
        self.result_text.config(state="normal")
        self.result_text.delete("1.0", "end")
        self.result_text.insert("1.0", message)
        self.result_text.config(state="disabled")
        self.app.set_status("Message extracted successfully")

    def _fail(self, err):
        self.progress.stop()
        self.extract_btn.config(state="normal")
        self.app.set_status("Extraction failed")
        messagebox.showerror("Error", f"Extraction failed:\n{err}")

    def event(self, sequence):
        pass


class DetectFrame(ttk.Frame):
    def __init__(self, parent, app: CovertGuardApp):
        super().__init__(parent)
        self.app = app
        self.configure(style="TFrame")
        self.scan_path = ""

        outer = tk.Frame(self, bg=BG)
        outer.pack(fill="both", expand=True, padx=40, pady=30)

        top = tk.Frame(outer, bg=BG)
        top.pack(fill="x")
        ttk.Button(top, text="< Back", style="Accent.TButton",
                   command=lambda: app.show_frame("DashboardFrame")).pack(side="left")
        tk.Label(top, text="  Detect Steganography", bg=BG, fg=FG,
                 font=FONT_TITLE).pack(side="left", padx=10)

        sep = tk.Frame(outer, bg=BORDER, height=1)
        sep.pack(fill="x", pady=(16, 20))

        ctrl = tk.Frame(outer, bg=BG)
        ctrl.pack(fill="x")

        tk.Label(ctrl, text="Target:", bg=BG, fg=FG,
                 font=FONT_LABEL).pack(side="left")
        self.path_var = tk.StringVar(value="No file selected")
        tk.Label(ctrl, textvariable=self.path_var, bg=BG_INPUT, fg=FG_DIM,
                 font=FONT_SMALL, anchor="w", padx=8, pady=4, width=50).pack(side="left", padx=(8, 0))

        ttk.Button(ctrl, text="Browse File", style="Accent.TButton",
                   command=self._browse_file).pack(side="left", padx=(12, 4))
        ttk.Button(ctrl, text="Browse Dir", style="Accent.TButton",
                   command=self._browse_dir).pack(side="left", padx=(0, 4))

        self.progress = ttk.Progressbar(ctrl, mode="indeterminate", length=100)
        self.progress.pack(side="left", padx=(12, 4))
        ttk.Button(ctrl, text="Scan", style="Accent.TButton",
                   command=self._do_scan).pack(side="left")

        result_frame = tk.Frame(outer, bg=BG_CARD, highlightthickness=1,
                                 highlightbackground=BORDER)
        result_frame.pack(fill="both", expand=True, pady=(16, 0))

        self.result_text = scrolledtext.ScrolledText(
            result_frame, bg=BG_CARD, fg=FG, insertbackground=FG,
            font=FONT_BODY, relief="flat", height=14, wrap="word",
            state="disabled", selectbackground=ACCENT, selectforeground=BG,
        )
        self.result_text.pack(fill="both", expand=True, padx=2, pady=2)

    def _browse_file(self):
        path = filedialog.askopenfilename(filetypes=FILETYPES_ALL)
        if path:
            self.scan_path = path
            self.path_var.set(path)

    def _browse_dir(self):
        path = filedialog.askdirectory()
        if path:
            self.scan_path = path
            self.path_var.set(path)

    def _do_scan(self):
        if not self.scan_path:
            messagebox.showwarning("No target", "Select a file or directory to scan.")
            return

        self.progress.start(10)
        self.app.set_status("Scanning...")

        def work():
            try:
                if os.path.isdir(self.scan_path):
                    results = scan_directory(self.scan_path)
                    suspicious = [r for r in results if r.get("is_suspicious", False)]
                    lines = [f"Scanned: {len(results)} files",
                             f"Suspicious: {len(suspicious)}", ""]
                    for r in suspicious:
                        lines.append(f"  {r['file']}")
                        lines.append(f"    entropy: {r.get('entropy', 'N/A')}")
                        lines.append("")
                    text = "\n".join(lines)
                else:
                    r = detect_steganography(self.scan_path)
                    lines = [
                        f"File: {r['file']}",
                        f"Entropy: {r.get('entropy', 'N/A')}",
                        f"Suspicious: {r.get('is_suspicious', False)}",
                    ]
                    if "chi_square" in r:
                        lines.append(f"Chi-Square: {r['chi_square']}")
                    if "lsb_analysis" in r:
                        lsb = r["lsb_analysis"]
                        lines.append(f"LSB Imbalance: {lsb.get('imbalance', 'N/A')}")
                    text = "\n".join(lines)
                self.after(0, lambda: self._show(text))
            except Exception as e:
                self.after(0, lambda: self._fail(str(e)))

        threading.Thread(target=work, daemon=True).start()

    def _show(self, text):
        self.progress.stop()
        self.result_text.config(state="normal")
        self.result_text.delete("1.0", "end")
        self.result_text.insert("1.0", text)
        self.result_text.config(state="disabled")
        self.app.set_status("Scan complete")

    def _fail(self, err):
        self.progress.stop()
        self.app.set_status("Scan failed")
        messagebox.showerror("Error", f"Scan failed:\n{err}")

    def event(self, sequence):
        pass


class AboutFrame(ttk.Frame):
    def __init__(self, parent, app: CovertGuardApp):
        super().__init__(parent)
        self.app = app
        self.configure(style="TFrame")

        outer = tk.Frame(self, bg=BG)
        outer.pack(fill="both", expand=True, padx=40, pady=30)

        top = tk.Frame(outer, bg=BG)
        top.pack(fill="x")
        ttk.Button(top, text="< Back", style="Accent.TButton",
                   command=lambda: app.show_frame("DashboardFrame")).pack(side="left")
        tk.Label(top, text="  About", bg=BG, fg=FG,
                 font=FONT_TITLE).pack(side="left", padx=10)

        sep = tk.Frame(outer, bg=BORDER, height=1)
        sep.pack(fill="x", pady=(16, 20))

        content = tk.Frame(outer, bg=BG)
        content.pack(fill="both", expand=True)

        info = (
            "CovertGuard Pro v1.0.0\n"
            "Enterprise-Grade Encrypted Steganography & Detection\n\n"
            "HOW IT WORKS:\n"
            "  1. You hide a secret message inside a file (image, audio, PDF, etc.)\n"
            "  2. Send the file to your recipient via email, USB, or any method\n"
            "  3. Recipient runs decryptor.py and enters the file path\n"
            "  4. The secret message is extracted and decrypted\n\n"
            "SECURITY:\n"
            "  - AES-256-CBC encryption with PBKDF2 (100,000 iterations)\n"
            "  - HMAC-SHA256 for tamper detection\n"
            "  - Secret key embedded in decryptor.py (give to recipients once)\n"
            "  - Zero dependencies for the recipient — pure Python\n\n"
            "SUPPORTED FORMATS:\n"
            "  - Images: PNG, JPG, BMP, GIF (LSB steganography)\n"
            "  - Audio: WAV (LSB steganography)\n"
            "  - Documents: PDF, DOCX, XLSX (metadata steganography)\n"
            "  - Video: MP4, AVI, MKV (frame-level LSB via ffmpeg)\n\n"
            "NOTE: Messaging apps (WhatsApp, Telegram) RE-ENCODE images,\n"
            "which destroys hidden data. Use email attachments or USB instead."
        )

        text = scrolledtext.ScrolledText(
            content, bg=BG_CARD, fg=FG, font=FONT_BODY, relief="flat",
            wrap="word", state="normal", highlightthickness=1,
            highlightbackground=BORDER, selectbackground=ACCENT,
            selectforeground=BG,
        )
        text.pack(fill="both", expand=True)
        text.insert("1.0", info)
        text.config(state="disabled")

    def event(self, sequence):
        pass


def main():
    app = CovertGuardApp()
    app.mainloop()


if __name__ == "__main__":
    main()
