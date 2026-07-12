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


BG = "#111827"
BG_CARD = "#1f2937"
BG_INPUT = "#374151"
FG = "#f9fafb"
FG_DIM = "#9ca3af"
ACCENT = "#10b981"
ACCENT_DIM = "#059669"
RED = "#ef4444"
YELLOW = "#f59e0b"
BORDER = "#374151"
BORDER_HOVER = "#10b981"

FONT_TITLE = ("Helvetica", 20, "bold")
FONT_SUBTITLE = ("Helvetica", 11)
FONT_BTN = ("Helvetica", 11, "bold")
FONT_BTN_BIG = ("Helvetica", 13, "bold")
FONT_LABEL = ("Helvetica", 10)
FONT_BODY = ("Courier", 10)
FONT_SMALL = ("Helvetica", 9)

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


class CovertGuardApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("CovertGuard Pro v1.0.0")
        self.geometry("1000x680")
        self.minsize(800, 560)
        self.configure(bg=BG)

        self.status_var = tk.StringVar(value="Ready")

        self._apply_theme()
        self._ensure_key()

        self.current_page = None
        self.pages = {}

        self._build_sidebar()
        self._build_content_area()
        self._build_pages()
        self._build_status_bar()

        self.show_page("dashboard")

    def _apply_theme(self):
        style = ttk.Style(self)
        style.theme_use("clam")

        style.configure(".", background=BG, foreground=FG, borderwidth=0, font=FONT_LABEL)
        style.configure("TFrame", background=BG)
        style.configure("TLabel", background=BG, foreground=FG, font=FONT_LABEL)
        style.configure("Card.TLabel", background=BG_CARD, foreground=FG, font=FONT_LABEL)
        style.configure("Title.TLabel", background=BG, foreground=FG, font=FONT_TITLE)
        style.configure("Subtitle.TLabel", background=BG, foreground=FG_DIM, font=FONT_SUBTITLE)
        style.configure("Accent.TLabel", background=BG, foreground=ACCENT, font=FONT_LABEL)
        style.configure("CardTitle.TLabel", background=BG_CARD, foreground=FG,
                         font=("Helvetica", 12, "bold"))
        style.configure("CardDesc.TLabel", background=BG_CARD, foreground=FG_DIM, font=FONT_SMALL)

        style.configure("Accent.TButton", background=ACCENT, foreground="#ffffff",
                         font=FONT_BTN, padding=(14, 8))
        style.map("Accent.TButton",
                   background=[("active", ACCENT_DIM), ("disabled", BORDER)],
                   foreground=[("disabled", FG_DIM)])

        style.configure("Dark.TEntry", fieldbackground=BG_INPUT, foreground=FG,
                         insertcolor=FG, borderwidth=1, relief="flat")
        style.map("Dark.TEntry", fieldbackground=[("focus", "#4b5563")])

        style.configure("Horizontal.TProgressbar", background=ACCENT,
                         troughcolor=BG_INPUT, borderwidth=0)

    def _ensure_key(self):
        if not secret_key_exists():
            self.status_var.set("Generating decryption key...")
            create_decryptor()
            self.status_var.set("Key generated. Give decryptor.py to recipients.")

    def _build_sidebar(self):
        sidebar = tk.Frame(self, bg="#0d1117", width=200)
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)

        tk.Label(sidebar, text="CovertGuard", bg="#0d1117", fg=ACCENT,
                 font=("Helvetica", 14, "bold")).pack(pady=(24, 4))
        tk.Label(sidebar, text="v1.0.0", bg="#0d1117", fg=FG_DIM,
                 font=FONT_SMALL).pack(pady=(0, 20))

        tk.Frame(sidebar, bg=BORDER, height=1).pack(fill="x", padx=16)

        self.nav_buttons = {}
        nav_items = [
            ("dashboard", "  Dashboard"),
            ("hide", "  Hide Message"),
            ("extract", "  Extract Message"),
            ("detect", "  Detect Stego"),
            ("about", "  About"),
        ]
        for page_name, label in nav_items:
            btn = tk.Label(sidebar, text=label, bg="#0d1117", fg=FG_DIM,
                           font=("Helvetica", 11), anchor="w", padx=16, pady=10,
                           cursor="hand2")
            btn.pack(fill="x")
            btn.bind("<Button-1>", lambda e, p=page_name: self.show_page(p))
            btn.bind("<Enter>", lambda e, b=btn: b.config(fg=FG, bg="#1a2332"))
            btn.bind("<Leave>", lambda e, b=btn, p=page_name: self._nav_leave(b, p))
            self.nav_buttons[page_name] = btn

        tk.Frame(sidebar, bg="#0d1117").pack(fill="both", expand=True)
        tk.Frame(sidebar, bg=BORDER, height=1).pack(fill="x", padx=16)
        tk.Label(sidebar, text="AES-256 Encryption", bg="#0d1117", fg=FG_DIM,
                 font=FONT_SMALL).pack(pady=(8, 4))
        tk.Label(sidebar, text="Pure Python", bg="#0d1117", fg=FG_DIM,
                 font=FONT_SMALL).pack(pady=(0, 16))

    def _nav_leave(self, btn, page_name):
        if self.current_page != page_name:
            btn.config(fg=FG_DIM, bg="#0d1117")

    def _build_content_area(self):
        self.content = tk.Frame(self, bg=BG)
        self.content.pack(side="left", fill="both", expand=True)

    def _build_pages(self):
        self.pages["dashboard"] = DashboardPage(self.content, self)
        self.pages["hide"] = HidePage(self.content, self)
        self.pages["extract"] = ExtractPage(self.content, self)
        self.pages["detect"] = DetectPage(self.content, self)
        self.pages["about"] = AboutPage(self.content, self)

        for page in self.pages.values():
            page.place(x=0, y=0, relwidth=1, relheight=1)

        self.show_page("dashboard")

    def _build_status_bar(self):
        bar = tk.Frame(self, bg=BG_CARD, height=32)
        bar.pack(side="bottom", fill="x")
        bar.pack_propagate(False)
        tk.Frame(bar, bg=ACCENT, height=2).pack(side="top", fill="x")
        tk.Label(bar, textvariable=self.status_var, bg=BG_CARD, fg=FG_DIM,
                 font=FONT_SMALL, anchor="w", padx=12).pack(fill="both", expand=True)

    def show_page(self, name):
        if self.current_page:
            old_btn = self.nav_buttons.get(self.current_page)
            if old_btn:
                old_btn.config(fg=FG_DIM, bg="#0d1117")

        self.current_page = name
        new_btn = self.nav_buttons.get(name)
        if new_btn:
            new_btn.config(fg="#ffffff", bg="#1a2332")

        self.pages[name].tkraise()
        if name == "dashboard":
            self.status_var.set("Ready")

    def set_status(self, text):
        self.status_var.set(text)


class DashboardPage(tk.Frame):
    def __init__(self, parent, app: CovertGuardApp):
        super().__init__(parent, bg=BG)
        self.app = app

        center = tk.Frame(self, bg=BG)
        center.place(relx=0.5, rely=0.42, anchor="center")

        tk.Label(center, text="CovertGuard Pro", bg=BG, fg=FG,
                 font=("Helvetica", 26, "bold")).pack(pady=(0, 4))
        tk.Label(center, text="Encrypted Steganography Forensics Suite", bg=BG,
                 fg=FG_DIM, font=FONT_SUBTITLE).pack(pady=(0, 28))

        cards_frame = tk.Frame(center, bg=BG)
        cards_frame.pack()
        cards_frame.grid_columnconfigure((0, 1, 2, 3), weight=1, uniform="c")
        cards_frame.grid_rowconfigure(0, weight=1)

        self._make_card(cards_frame, 0, 0, "HIDE", "Embed secret\nmessage in file",
                        lambda: app.show_page("hide"), "#3b82f6")
        self._make_card(cards_frame, 0, 1, "EXTRACT", "Reveal hidden\nmessage",
                        lambda: app.show_page("extract"), "#8b5cf6")
        self._make_card(cards_frame, 0, 2, "DETECT", "Scan for hidden\ndata",
                        lambda: app.show_page("detect"), "#f59e0b")
        self._make_card(cards_frame, 0, 3, "ABOUT", "How it\nworks",
                        lambda: app.show_page("about"), "#6b7280")

    def _make_card(self, parent, row, col, title, desc, cmd, color):
        card = tk.Frame(parent, bg=BG_CARD, bd=0, highlightthickness=2,
                        highlightbackground=BORDER, cursor="hand2",
                        highlightcolor=color, width=180, height=160)
        card.grid(row=row, column=col, padx=10, pady=10, sticky="nsew")
        card.grid_propagate(False)

        accent_bar = tk.Frame(card, bg=color, height=4)
        accent_bar.pack(fill="x", side="top")

        inner = tk.Frame(card, bg=BG_CARD)
        inner.pack(fill="both", expand=True, padx=20, pady=(16, 16))

        tk.Label(inner, text=title, bg=BG_CARD, fg=color,
                 font=("Helvetica", 14, "bold")).pack(anchor="w")
        tk.Label(inner, text=desc, bg=BG_CARD, fg=FG_DIM,
                 font=FONT_SMALL, justify="left").pack(anchor="w", pady=(8, 0))

        def on_enter(e):
            card.config(highlightbackground=color)
        def on_leave(e):
            card.config(highlightbackground=BORDER)
        def on_click(e):
            cmd()

        for w in (card, inner, accent_bar):
            w.bind("<Enter>", on_enter)
            w.bind("<Leave>", on_leave)
            w.bind("<Button-1>", on_click)

        for child in inner.winfo_children():
            child.bind("<Enter>", on_enter)
            child.bind("<Leave>", on_leave)
            child.bind("<Button-1>", on_click)


class HidePage(tk.Frame):
    def __init__(self, parent, app: CovertGuardApp):
        super().__init__(parent, bg=BG)
        self.app = app
        self.file_path = ""

        self._build_ui()

    def _build_ui(self):
        header = tk.Frame(self, bg=BG)
        header.pack(fill="x", padx=30, pady=(24, 4))
        tk.Label(header, text="Hide Secret Message", bg=BG, fg=FG,
                 font=FONT_TITLE).pack(side="left")
        tk.Label(header, text="Embed an encrypted message inside a carrier file",
                 bg=BG, fg=FG_DIM, font=FONT_SUBTITLE).pack(side="left", padx=(16, 0))

        tk.Frame(self, bg=BORDER, height=1).pack(fill="x", padx=30, pady=(12, 16))

        form = tk.Frame(self, bg=BG)
        form.pack(fill="both", expand=True, padx=30, pady=(0, 20))
        form.grid_columnconfigure(1, weight=1)
        form.grid_rowconfigure(3, weight=1)

        tk.Label(form, text="Carrier File", bg=BG, fg=FG,
                 font=FONT_BTN).grid(row=0, column=0, sticky="w", pady=(0, 6))

        file_row = tk.Frame(form, bg=BG)
        file_row.grid(row=0, column=1, sticky="ew", pady=(0, 12))
        file_row.grid_columnconfigure(0, weight=1)

        self.file_var = tk.StringVar(value="No file selected")
        tk.Label(file_row, textvariable=self.file_var, bg=BG_INPUT, fg=FG_DIM,
                 font=FONT_SMALL, anchor="w", padx=10, pady=8).grid(row=0, column=0, sticky="ew")

        ttk.Button(file_row, text="Browse", style="Accent.TButton",
                   command=self._browse_file).grid(row=0, column=1, padx=(8, 0))

        self.format_var = tk.StringVar()
        fmt_row = tk.Frame(form, bg=BG)
        fmt_row.grid(row=1, column=1, sticky="w", pady=(0, 12))
        tk.Label(fmt_row, text="Format: ", bg=BG, fg=FG_DIM, font=FONT_SMALL).pack(side="left")
        tk.Label(fmt_row, textvariable=self.format_var, bg=BG, fg=ACCENT,
                 font=FONT_SMALL).pack(side="left")

        tk.Label(form, text="Message", bg=BG, fg=FG,
                 font=FONT_BTN).grid(row=2, column=0, sticky="nw", pady=(0, 6))

        self.msg_text = scrolledtext.ScrolledText(
            form, bg=BG_INPUT, fg=FG, insertbackground=FG,
            font=FONT_BODY, relief="flat", height=8, wrap="word",
            selectbackground=ACCENT, selectforeground="#ffffff",
            bd=0, padx=10, pady=8,
        )
        self.msg_text.grid(row=3, column=1, sticky="nsew", pady=(0, 12))

        tk.Label(form, text="Output File", bg=BG, fg=FG,
                 font=FONT_BTN).grid(row=4, column=0, sticky="w", pady=(0, 6))

        out_row = tk.Frame(form, bg=BG)
        out_row.grid(row=4, column=1, sticky="ew", pady=(0, 16))
        out_row.grid_columnconfigure(0, weight=1)

        self.out_var = tk.StringVar()
        tk.Entry(out_row, textvariable=self.out_var, bg=BG_INPUT, fg=FG,
                 insertbackground=FG, font=FONT_BODY, relief="flat",
                 bd=0).grid(row=0, column=0, sticky="ew", ipady=6, ipadx=8)

        ttk.Button(out_row, text="Browse", style="Accent.TButton",
                   command=self._browse_out).grid(row=0, column=1, padx=(8, 0))

        btn_row = tk.Frame(form, bg=BG)
        btn_row.grid(row=5, column=1, sticky="e")

        self.progress = ttk.Progressbar(btn_row, mode="indeterminate", length=100)
        self.progress.grid(row=0, column=0, padx=(0, 12))

        self.hide_btn = tk.Button(btn_row, text="  Hide Message  ", bg=ACCENT,
                                   fg="#ffffff", font=FONT_BTN, relief="flat",
                                   activebackground=ACCENT_DIM, activeforeground="#ffffff",
                                   cursor="hand2", command=self._do_hide, bd=0,
                                   padx=20, pady=8)
        self.hide_btn.grid(row=0, column=1)

    def _browse_file(self):
        path = filedialog.askopenfilename(filetypes=FILETYPES_ALL)
        if path:
            self.file_path = path
            name = os.path.basename(path)
            if len(name) > 40:
                name = name[:37] + "..."
            self.file_var.set(name)
            fmt = _detect_format(path)
            self.format_var.set(fmt.upper())
            if not self.out_var.get():
                base, ext = os.path.splitext(path)
                self.out_var.set(f"{base}_hidden.png")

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

        self.hide_btn.config(state="disabled", text="  Hiding...  ")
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
        self.hide_btn.config(state="normal", text="  Hide Message  ")
        self.app.set_status(f"Message hidden: {path}")
        messagebox.showinfo("Success",
                            f"Message hidden successfully!\n\nSaved to: {path}\n\n"
                            f"Send this file to your recipient.")

    def _fail(self, err):
        self.progress.stop()
        self.hide_btn.config(state="normal", text="  Hide Message  ")
        self.app.set_status("Error")
        messagebox.showerror("Error", err)


class ExtractPage(tk.Frame):
    def __init__(self, parent, app: CovertGuardApp):
        super().__init__(parent, bg=BG)
        self.app = app
        self.file_path = ""

        self._build_ui()

    def _build_ui(self):
        header = tk.Frame(self, bg=BG)
        header.pack(fill="x", padx=30, pady=(24, 4))
        tk.Label(header, text="Extract Secret Message", bg=BG, fg=FG,
                 font=FONT_TITLE).pack(side="left")
        tk.Label(header, text="Reveal a hidden message from a stego file",
                 bg=BG, fg=FG_DIM, font=FONT_SUBTITLE).pack(side="left", padx=(16, 0))

        tk.Frame(self, bg=BORDER, height=1).pack(fill="x", padx=30, pady=(12, 16))

        form = tk.Frame(self, bg=BG)
        form.pack(fill="both", expand=True, padx=30, pady=(0, 20))
        form.grid_columnconfigure(1, weight=1)
        form.grid_rowconfigure(2, weight=1)

        tk.Label(form, text="Stego File", bg=BG, fg=FG,
                 font=FONT_BTN).grid(row=0, column=0, sticky="w", pady=(0, 6))

        file_row = tk.Frame(form, bg=BG)
        file_row.grid(row=0, column=1, sticky="ew", pady=(0, 12))
        file_row.grid_columnconfigure(0, weight=1)

        self.file_var = tk.StringVar(value="No file selected")
        tk.Label(file_row, textvariable=self.file_var, bg=BG_INPUT, fg=FG_DIM,
                 font=FONT_SMALL, anchor="w", padx=10, pady=8).grid(row=0, column=0, sticky="ew")

        ttk.Button(file_row, text="Browse", style="Accent.TButton",
                   command=self._browse).grid(row=0, column=1, padx=(8, 0))

        btn_row = tk.Frame(form, bg=BG)
        btn_row.grid(row=1, column=1, sticky="e", pady=(0, 10))

        self.progress = ttk.Progressbar(btn_row, mode="indeterminate", length=100)
        self.progress.grid(row=0, column=0, padx=(0, 12))

        self.extract_btn = tk.Button(btn_row, text="  Extract Message  ", bg="#8b5cf6",
                                      fg="#ffffff", font=FONT_BTN, relief="flat",
                                      activebackground="#7c3aed", activeforeground="#ffffff",
                                      cursor="hand2", command=self._do_extract, bd=0,
                                      padx=20, pady=8)
        self.extract_btn.grid(row=0, column=1)

        tk.Label(form, text="Decrypted Message", bg=BG, fg=FG,
                 font=FONT_BTN).grid(row=2, column=0, sticky="nw", pady=(0, 6))

        self.result_text = scrolledtext.ScrolledText(
            form, bg=BG_CARD, fg=ACCENT, insertbackground=FG,
            font=FONT_BODY, relief="flat", height=12, wrap="word",
            state="disabled", selectbackground=ACCENT, selectforeground="#ffffff",
            bd=0, padx=10, pady=8,
        )
        self.result_text.grid(row=2, column=1, sticky="nsew")

    def _browse(self):
        path = filedialog.askopenfilename(filetypes=FILETYPES_ALL)
        if path:
            self.file_path = path
            name = os.path.basename(path)
            if len(name) > 40:
                name = name[:37] + "..."
            self.file_var.set(name)

    def _do_extract(self):
        if not self.file_path:
            messagebox.showwarning("No file", "Select a file with hidden data.")
            return

        self.extract_btn.config(state="disabled", text="  Extracting...  ")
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
        self.extract_btn.config(state="normal", text="  Extract Message  ")
        self.result_text.config(state="normal")
        self.result_text.delete("1.0", "end")
        self.result_text.insert("1.0", message)
        self.result_text.config(state="disabled")
        self.app.set_status("Message extracted successfully")

    def _fail(self, err):
        self.progress.stop()
        self.extract_btn.config(state="normal", text="  Extract Message  ")
        self.app.set_status("Extraction failed")
        messagebox.showerror("Error", f"Extraction failed:\n{err}")


class DetectPage(tk.Frame):
    def __init__(self, parent, app: CovertGuardApp):
        super().__init__(parent, bg=BG)
        self.app = app
        self.scan_path = ""

        self._build_ui()

    def _build_ui(self):
        header = tk.Frame(self, bg=BG)
        header.pack(fill="x", padx=30, pady=(24, 4))
        tk.Label(header, text="Detect Steganography", bg=BG, fg=FG,
                 font=FONT_TITLE).pack(side="left")
        tk.Label(header, text="Analyze files for hidden data (forensics)",
                 bg=BG, fg=FG_DIM, font=FONT_SUBTITLE).pack(side="left", padx=(16, 0))

        tk.Frame(self, bg=BORDER, height=1).pack(fill="x", padx=30, pady=(12, 16))

        ctrl = tk.Frame(self, bg=BG)
        ctrl.pack(fill="x", padx=30)

        self.path_var = tk.StringVar(value="No file or directory selected")
        tk.Label(ctrl, textvariable=self.path_var, bg=BG_INPUT, fg=FG_DIM,
                 font=FONT_SMALL, anchor="w", padx=10, pady=8).pack(side="left", fill="x", expand=True)

        ttk.Button(ctrl, text="File", style="Accent.TButton",
                   command=self._browse_file).pack(side="left", padx=(8, 4))
        ttk.Button(ctrl, text="Directory", style="Accent.TButton",
                   command=self._browse_dir).pack(side="left", padx=(0, 4))

        self.progress = ttk.Progressbar(ctrl, mode="indeterminate", length=80)
        self.progress.pack(side="left", padx=(8, 4))

        self.scan_btn = tk.Button(ctrl, text="  Scan  ", bg="#f59e0b",
                                   fg="#111827", font=FONT_BTN, relief="flat",
                                   activebackground="#d97706", activeforeground="#111827",
                                   cursor="hand2", command=self._do_scan, bd=0,
                                   padx=16, pady=6)
        self.scan_btn.pack(side="left")

        result_frame = tk.Frame(self, bg=BG_CARD, highlightthickness=1,
                                 highlightbackground=BORDER)
        result_frame.pack(fill="both", expand=True, padx=30, pady=(16, 20))

        self.result_text = scrolledtext.ScrolledText(
            result_frame, bg=BG_CARD, fg=FG, insertbackground=FG,
            font=FONT_BODY, relief="flat", wrap="word",
            state="disabled", selectbackground=ACCENT, selectforeground="#ffffff",
            bd=0, padx=12, pady=10,
        )
        self.result_text.pack(fill="both", expand=True)

    def _browse_file(self):
        path = filedialog.askopenfilename(filetypes=FILETYPES_ALL)
        if path:
            self.scan_path = path
            name = os.path.basename(path)
            if len(name) > 50:
                name = name[:47] + "..."
            self.path_var.set(name)

    def _browse_dir(self):
        path = filedialog.askdirectory()
        if path:
            self.scan_path = path
            name = path
            if len(name) > 50:
                name = "..." + name[-47:]
            self.path_var.set(name)

    def _do_scan(self):
        if not self.scan_path:
            messagebox.showwarning("No target", "Select a file or directory to scan.")
            return

        self.scan_btn.config(state="disabled", text="  Scanning...  ")
        self.progress.start(10)
        self.app.set_status("Scanning...")

        def work():
            try:
                if os.path.isdir(self.scan_path):
                    results = scan_directory(self.scan_path)
                    suspicious = [r for r in results if r.get("is_suspicious", False)]
                    lines = [f"Scanned {len(results)} files",
                             f"Suspicious: {len(suspicious)}", ""]
                    for r in suspicious:
                        lines.append(f"  {r['file']}")
                        lines.append(f"    entropy: {r.get('entropy', 'N/A')}")
                        lines.append("")
                    text = "\n".join(lines) if lines[2:] else "No suspicious files found."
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
        self.scan_btn.config(state="normal", text="  Scan  ")
        self.result_text.config(state="normal")
        self.result_text.delete("1.0", "end")
        self.result_text.insert("1.0", text)
        self.result_text.config(state="disabled")
        self.app.set_status("Scan complete")

    def _fail(self, err):
        self.progress.stop()
        self.scan_btn.config(state="normal", text="  Scan  ")
        self.app.set_status("Scan failed")
        messagebox.showerror("Error", f"Scan failed:\n{err}")


class AboutPage(tk.Frame):
    def __init__(self, parent, app: CovertGuardApp):
        super().__init__(parent, bg=BG)
        self.app = app
        self._build_ui()

    def _build_ui(self):
        header = tk.Frame(self, bg=BG)
        header.pack(fill="x", padx=30, pady=(24, 4))
        tk.Label(header, text="About CovertGuard Pro", bg=BG, fg=FG,
                 font=FONT_TITLE).pack(side="left")

        tk.Frame(self, bg=BORDER, height=1).pack(fill="x", padx=30, pady=(12, 16))

        info_frame = tk.Frame(self, bg=BG_CARD, highlightthickness=1,
                               highlightbackground=BORDER)
        info_frame.pack(fill="both", expand=True, padx=30, pady=(0, 20))

        info = (
            "CovertGuard Pro v1.0.0\n"
            "Enterprise-Grade Encrypted Steganography & Detection\n\n"
            "HOW IT WORKS:\n"
            "  1. You hide a secret message inside a file\n"
            "     (image, audio, PDF, video, DOCX, XLSX)\n"
            "  2. Send the file to your recipient via email or USB\n"
            "  3. Recipient runs decryptor.py and enters the file path\n"
            "  4. The secret message is extracted and decrypted\n\n"
            "SECURITY:\n"
            "  - AES-256-CBC encryption with PBKDF2 (100,000 iterations)\n"
            "  - HMAC-SHA256 for tamper detection\n"
            "  - Secret key embedded in decryptor.py (distribute once)\n"
            "  - Zero dependencies for the recipient\n\n"
            "SUPPORTED FORMATS:\n"
            "  Images:  PNG, JPG, BMP, GIF  (LSB steganography)\n"
            "  Audio:   WAV                  (LSB steganography)\n"
            "  PDF:     PDF                  (invisible text)\n"
            "  Video:   MP4, AVI, MKV        (frame-level LSB)\n"
            "  Office:  DOCX, XLSX           (metadata stego)\n\n"
            "IMPORTANT:\n"
            "  Messaging apps (WhatsApp, Telegram) RE-ENCODE images,\n"
            "  which destroys hidden data. Use email or USB instead.\n"
            "  JPEG carriers are auto-converted to PNG (lossless)."
        )

        text = scrolledtext.ScrolledText(
            info_frame, bg=BG_CARD, fg=FG, font=FONT_BODY, relief="flat",
            wrap="word", state="normal", bd=0, padx=16, pady=16,
            selectbackground=ACCENT, selectforeground="#ffffff",
        )
        text.pack(fill="both", expand=True)
        text.insert("1.0", info)
        text.config(state="disabled")


def main():
    app = CovertGuardApp()
    app.mainloop()


if __name__ == "__main__":
    main()
