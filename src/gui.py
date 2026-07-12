"""CovertGuard Pro — Professional dark-blue desktop GUI."""

import os
import json
import time
import threading
import tkinter as tk
from tkinter import filedialog, messagebox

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

# ── Theme colors ──────────────────────────────────────────────────────
BG       = "#0f1923"
BG_DARK  = "#0b1219"
BG_CARD  = "#131d27"
BG_SIDE  = "#0d151e"
BG_INPUT = "#0b1219"
BORDER   = "#1c2a38"
BLUE     = "#2f81f7"
BLUE_L   = "#58a6ff"
GREEN    = "#3fb950"
RED      = "#f85149"
AMBER    = "#d29922"
FG       = "#e6edf3"
FG2      = "#8b949e"
FG3      = "#484f58"

F_TITLE = ("Segoe UI", 11, "bold")
F_BIG   = ("Segoe UI", 13, "bold")
F_MED   = ("Segoe UI", 11)
F_REG   = ("Segoe UI", 10)
F_SM    = ("Segoe UI", 9)
F_HUGE  = ("Segoe UI", 18, "bold")
F_STAT  = ("Segoe UI", 16, "bold")

HOME = os.path.expanduser("~")
ENCRYPTED_DIR = os.path.join(HOME, "encrypted")

FTYPES = [("All supported",
           "*.png *.jpg *.jpeg *.bmp *.gif *.wav *.pdf *.mp4 *.avi *.mkv *.mov *.docx *.xlsx"),
          ("All files", "*.*")]


def _fmt(p):
    e = os.path.splitext(p)[1].lower()
    if e in (".jpg", ".jpeg", ".png", ".bmp", ".gif"): return "image"
    if e in (".wav",): return "audio"
    if e == ".pdf": return "pdf"
    if e in (".mp4", ".avi", ".mkv", ".mov"): return "video"
    if e in (".docx", ".xlsx"): return "office"
    return "unknown"


def _stats_path():
    d = os.path.join(ENCRYPTED_DIR, "history")
    os.makedirs(d, exist_ok=True)
    return os.path.join(d, "stats.json")


def _load_stats():
    p = _stats_path()
    if os.path.exists(p):
        try:
            with open(p) as f:
                return json.load(f)
        except Exception:
            pass
    return {"hidden": 0, "extracted": 0, "scans": 0, "threats": 0,
            "file_types": {}, "scan_results": {"clean": 0, "suspicious": 0}}


def _save_stats(data):
    p = _stats_path()
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w") as f:
        json.dump(data, f, indent=2)


# ── Reusable Widgets ──────────────────────────────────────────────────

class Btn(tk.Canvas):
    def __init__(self, parent, text, color=BLUE, cmd=None, w=150, h=32, **kw):
        super().__init__(parent, width=w, height=h, bg=BG_CARD,
                         highlightthickness=0, cursor="hand2", **kw)
        self._color = color
        self._cmd = cmd
        self._cw = w
        self._ch = h
        self._text = text
        self._draw()
        self.bind("<Button-1>", lambda e: self._cmd() if self._cmd else None)

    def _draw(self):
        self.delete("all")
        self.create_rectangle(0, 0, self._cw, self._ch,
                              fill=self._color, outline="", width=0)
        self.create_text(self._cw // 2, self._ch // 2, text=self._text,
                         fill="#ffffff", font=F_REG, anchor="center")

    def set_text(self, t):
        self._text = t
        self._draw()


class OutlineBtn(tk.Canvas):
    def __init__(self, parent, text, cmd=None, w=80, h=28, **kw):
        super().__init__(parent, width=w, height=h, bg=BG_CARD,
                         highlightthickness=0, cursor="hand2", **kw)
        self._cmd = cmd
        self._cw = w
        self._ch = h
        self._text = text
        self._draw()
        self.bind("<Button-1>", lambda e: self._cmd() if self._cmd else None)

    def _draw(self):
        self.delete("all")
        self.create_rectangle(0, 0, self._cw, self._ch,
                              fill="", outline=BORDER, width=1)
        self.create_text(self._cw // 2, self._ch // 2, text=self._text,
                         fill=FG2, font=F_SM, anchor="center")


class FileEntry(tk.Frame):
    def __init__(self, parent, label, placeholder="No file selected"):
        super().__init__(parent, bg=BG_CARD)
        self.grid_columnconfigure(1, weight=1)
        tk.Label(self, text=label, bg=BG_CARD, fg=FG2, font=F_SM,
                 anchor="w").grid(row=0, column=0, sticky="w", padx=(0, 8))
        self.var = tk.StringVar(value=placeholder)
        tk.Label(self, textvariable=self.var, bg=BG_INPUT, fg=FG2,
                 font=F_SM, anchor="w", padx=8, pady=4,
                 highlightthickness=1, highlightbackground=BORDER,
                 highlightcolor=BLUE_L).grid(row=0, column=1, sticky="ew")


# ── App ───────────────────────────────────────────────────────────────

class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("CovertGuard Pro")
        self.geometry("1000x680")
        self.minsize(800, 550)
        self.configure(bg=BG)
        self.page = None
        os.makedirs(ENCRYPTED_DIR, exist_ok=True)
        self._build()
        if not secret_key_exists():
            create_decryptor()
        self.show("dashboard")

    def _build(self):
        body = tk.Frame(self, bg=BG)
        body.pack(fill="both", expand=True)
        self._build_sidebar(body)
        content = tk.Frame(body, bg=BG)
        content.pack(side="left", fill="both", expand=True)
        self._build_pages(content)
        self._build_statusbar()

    def _build_sidebar(self, parent):
        sb = tk.Frame(parent, bg=BG_SIDE, width=190)
        sb.pack(side="left", fill="y")
        sb.pack_propagate(False)

        tk.Frame(sb, bg=BLUE, height=2).pack(fill="x")
        tk.Label(sb, text="CovertGuard Pro", bg=BG_SIDE, fg=BLUE,
                 font=F_TITLE, anchor="w", padx=12, pady=10).pack(fill="x")
        tk.Frame(sb, bg=BORDER, height=1).pack(fill="x", padx=12)

        self._nav = {}
        for name, label in [("dashboard", "  Dashboard"), ("hide", "  Hide Message"),
                             ("extract", "  Extract Message"), ("detect", "  Detect"),
                             ("about", "  About")]:
            b = tk.Label(sb, text=label, bg=BG_SIDE, fg=FG2, font=F_MED,
                         anchor="w", padx=12, pady=7, cursor="hand2")
            b.pack(fill="x")
            b.bind("<Button-1>", lambda e, n=name: self.show(n))
            b.bind("<Enter>", lambda e, w=b: w.configure(fg=FG))
            b.bind("<Leave>", lambda e, w=b: w.configure(
                fg=BLUE if self.page == w["text"].strip() else FG2))
            self._nav[name] = b

        tk.Frame(sb, bg=BG_SIDE).pack(fill="both", expand=True)
        tk.Frame(sb, bg=BORDER, height=1).pack(fill="x", padx=12)
        info = tk.Frame(sb, bg=BG_SIDE)
        info.pack(fill="x", padx=12, pady=8)
        for t in ["AES-256-CBC", "PBKDF2 100K", "HMAC-SHA256"]:
            tk.Label(info, text=t, bg=BG_SIDE, fg=FG3, font=F_SM, anchor="w").pack(fill="x")

    def _build_pages(self, parent):
        self._pages = {}
        for Cls in (DashboardPage, HidePage, ExtractPage, DetectPage, AboutPage):
            p = Cls(parent, self)
            p.place(x=0, y=0, relwidth=1, relheight=1)
            self._pages[Cls.key] = p

    def _build_statusbar(self):
        bar = tk.Frame(self, bg=BG_DARK, height=24)
        bar.pack(side="bottom", fill="x")
        bar.pack_propagate(False)
        tk.Frame(bar, bg=BORDER, height=1).pack(side="top", fill="x")
        self._status_var = tk.StringVar(value="Ready")
        tk.Label(bar, textvariable=self._status_var, bg=BG_DARK, fg=FG3,
                 font=F_SM, anchor="w", padx=10).pack(fill="both", expand=True)

    def show(self, name):
        if self.page and self.page in self._nav:
            self._nav[self.page].configure(bg=BG_SIDE, fg=FG2)
        self.page = name
        if name in self._nav:
            self._nav[name].configure(bg=BG_SIDE, fg=BLUE)
        self._pages[name].tkraise()
        if name == "dashboard":
            self._status_var.set("Ready")
            self._pages["dashboard"].refresh()

    def set_status(self, t):
        self._status_var.set(t)


# ── Dashboard ─────────────────────────────────────────────────────────

class MetricCard(tk.Frame):
    def __init__(self, parent, label, value="0", color=BLUE):
        super().__init__(parent, bg=BG_CARD, highlightthickness=1,
                         highlightbackground=BORDER)
        self.grid_columnconfigure(0, weight=1)
        self._value_var = tk.StringVar(value=value)
        tk.Frame(self, bg=color, height=2).grid(row=0, column=0, sticky="ew")
        tk.Label(self, text=label, bg=BG_CARD, fg=FG2, font=F_SM,
                 anchor="w", padx=10).grid(row=1, column=0, sticky="w", pady=(6, 1))
        tk.Label(self, textvariable=self._value_var, bg=BG_CARD, fg=FG,
                 font=F_STAT, anchor="w", padx=10).grid(row=2, column=0, sticky="w", pady=(0, 8))

    def set_value(self, v):
        self._value_var.set(str(v))


class DashboardPage(tk.Frame):
    key = "dashboard"
    def __init__(self, parent, app):
        super().__init__(parent, bg=BG)
        self.app = app
        self._build()

    def _build(self):
        main = tk.Frame(self, bg=BG)
        main.pack(fill="both", expand=True, padx=20, pady=16)

        tk.Label(main, text="Dashboard", bg=BG, fg=FG, font=F_HUGE).pack(anchor="w")
        tk.Frame(main, bg=BORDER, height=1).pack(fill="x", pady=(6, 12))

        metrics_row = tk.Frame(main, bg=BG)
        metrics_row.pack(fill="x", pady=(0, 12))
        metrics_row.grid_columnconfigure((0, 1, 2, 3), weight=1)

        self.mc_hidden = MetricCard(metrics_row, "Files Hidden", "0", BLUE)
        self.mc_hidden.grid(row=0, column=0, padx=(0, 6), sticky="nsew")
        self.mc_extracted = MetricCard(metrics_row, "Extracted", "0", GREEN)
        self.mc_extracted.grid(row=0, column=1, padx=3, sticky="nsew")
        self.mc_scans = MetricCard(metrics_row, "Scans", "0", AMBER)
        self.mc_scans.grid(row=0, column=2, padx=3, sticky="nsew")
        self.mc_threats = MetricCard(metrics_row, "Threats", "0", RED)
        self.mc_threats.grid(row=0, column=3, padx=(6, 0), sticky="nsew")

        self.status_label = tk.Label(main, text="No data yet. Hide a message or run a scan.",
                                     bg=BG, fg=FG3, font=F_SM, anchor="w")
        self.status_label.pack(fill="x", pady=(8, 0))

    def refresh(self):
        data = _load_stats()
        hidden = data.get("hidden", 0)
        extracted = data.get("extracted", 0)
        scans = data.get("scans", 0)
        threats = data.get("threats", 0)

        self.mc_hidden.set_value(hidden)
        self.mc_extracted.set_value(extracted)
        self.mc_scans.set_value(scans)
        self.mc_threats.set_value(threats)

        if hidden or extracted or scans:
            self.status_label.configure(
                text=f"Hidden: {hidden} | Extracted: {extracted} | Scans: {scans} | Threats: {threats}")
        else:
            self.status_label.configure(text="No data yet. Hide a message or run a scan.")



# ── Hide Page ─────────────────────────────────────────────────────────

class HidePage(tk.Frame):
    key = "hide"
    def __init__(self, parent, app):
        super().__init__(parent, bg=BG)
        self.app = app
        self.file_path = ""
        self._build()

    def _build(self):
        main = tk.Frame(self, bg=BG)
        main.pack(fill="both", expand=True, padx=24, pady=16)
        main.grid_columnconfigure(1, weight=1)
        main.grid_rowconfigure(4, weight=1)

        tk.Label(main, text="Hide Secret Message", bg=BG, fg=FG,
                 font=F_BIG).grid(row=0, column=0, columnspan=3, sticky="w")
        tk.Frame(main, bg=BORDER, height=1).grid(row=1, column=0, columnspan=3,
                                                   sticky="ew", pady=(4, 8))

        self.frow = FileEntry(main, "Carrier File")
        self.frow.grid(row=2, column=1, sticky="ew", pady=(0, 4))
        OutlineBtn(main, "Browse", cmd=self._bf, w=70, h=26).grid(
            row=2, column=2, padx=(6, 0), pady=(0, 4))

        self.fmt_label = tk.Label(main, text="", bg=BG, fg=BLUE_L, font=F_SM)
        self.fmt_label.grid(row=3, column=1, columnspan=2, sticky="w", pady=(0, 2))

        tk.Label(main, text="Secret Message", bg=BG, fg=FG2,
                 font=F_SM).grid(row=4, column=0, sticky="nw", padx=(0, 8), pady=(0, 2))
        self.msg_text = tk.Text(main, bg=BG_INPUT, fg=FG, insertbackground=FG,
                                font=F_REG, relief="flat", height=6, wrap="word",
                                bd=0, padx=8, pady=4, highlightthickness=1,
                                highlightbackground=BORDER, highlightcolor=BLUE_L,
                                selectbackground=BLUE, selectforeground="#fff")
        self.msg_text.grid(row=4, column=1, columnspan=2, sticky="nsew", pady=(0, 6))

        save_frame = tk.Frame(main, bg=BG)
        save_frame.grid(row=5, column=0, columnspan=3, sticky="ew", pady=(0, 6))
        save_frame.grid_columnconfigure(1, weight=1)

        tk.Label(save_frame, text="Folder", bg=BG, fg=FG2, font=F_SM,
                 anchor="w").grid(row=0, column=0, sticky="w", padx=(0, 8), pady=(0, 4))
        self.folder_var = tk.StringVar(value=ENCRYPTED_DIR)
        tk.Label(save_frame, textvariable=self.folder_var, bg=BG_INPUT, fg=FG2,
                 font=F_SM, anchor="w", padx=8, pady=3,
                 highlightthickness=1, highlightbackground=BORDER,
                 highlightcolor=BLUE_L).grid(row=0, column=1, sticky="ew", padx=(0, 6))
        OutlineBtn(save_frame, "Choose", cmd=self._choose_folder, w=70, h=26).grid(
            row=0, column=2)

        tk.Label(save_frame, text="File name", bg=BG, fg=FG2, font=F_SM,
                 anchor="w").grid(row=1, column=0, sticky="w", padx=(0, 8), pady=(4, 0))
        self.fname_var = tk.StringVar(value="")
        tk.Entry(save_frame, textvariable=self.fname_var, bg=BG_INPUT, fg=FG,
                 insertbackground=FG, font=F_SM, relief="flat",
                 highlightthickness=1, highlightbackground=BORDER,
                 highlightcolor=BLUE_L).grid(row=1, column=1, columnspan=2, sticky="ew",
                                             pady=(4, 0))

        bot = tk.Frame(main, bg=BG)
        bot.grid(row=6, column=1, columnspan=2, sticky="e", pady=(2, 0))
        self.go_btn = Btn(bot, "Hide Message", cmd=self._go)
        self.go_btn.pack()

    def _bf(self):
        p = filedialog.askopenfilename(filetypes=FTYPES, initialdir=HOME)
        if p:
            self.file_path = p
            n = os.path.basename(p)
            self.frow.var.set(n if len(n) < 45 else n[:42] + "...")
            self.fmt_label.configure(text=f"Format: {_fmt(p).upper()}")
            base = os.path.splitext(n)[0]
            self.fname_var.set(f"{base}_hidden.png")

    def _choose_folder(self):
        d = filedialog.askdirectory(initialdir=HOME, title="Choose output folder")
        if d:
            self.folder_var.set(d)

    def _go(self):
        if not self.file_path:
            messagebox.showwarning("Missing", "Select a carrier file.")
            return
        msg = self.msg_text.get("1.0", "end").strip()
        if not msg:
            messagebox.showwarning("Missing", "Enter a secret message.")
            return

        out_dir = self.folder_var.get().strip()
        os.makedirs(out_dir, exist_ok=True)
        fname = self.fname_var.get().strip()
        if not fname:
            fname = os.path.splitext(os.path.basename(self.file_path))[0] + "_hidden.png"
        if not os.path.splitext(fname)[1]:
            fname += ".png"
        out = os.path.join(out_dir, fname)

        self.go_btn.set_text("Hiding...")
        self.app.set_status("Encrypting and embedding...")

        def work():
            try:
                eng = KeyCryptoEngine.from_decryptor()
                enc = eng.encrypt(msg.encode("utf-8"))
                fmt = _fmt(self.file_path)
                if fmt == "image":
                    r = hide_in_image(self.file_path, enc, out)
                elif fmt == "audio":
                    hide_in_audio(self.file_path, enc, out); r = out
                elif fmt == "pdf":
                    hide_in_pdf(self.file_path, enc, out); r = out
                elif fmt == "video":
                    hide_in_video(self.file_path, enc, out); r = out
                elif fmt == "office":
                    e = os.path.splitext(self.file_path)[1].lower()
                    (hide_in_docx if e == ".docx" else hide_in_xlsx)(self.file_path, enc, out)
                    r = out
                else:
                    raise ValueError(f"Unsupported: {fmt}")
                stats = _load_stats()
                stats["hidden"] = stats.get("hidden", 0) + 1
                ft = stats.get("file_types", {})
                ft[fmt] = ft.get(fmt, 0) + 1
                stats["file_types"] = ft
                _save_stats(stats)
                self.after(0, lambda: self._ok(r))
            except Exception as ex:
                self.after(0, lambda e=str(ex): self._err(e))
        threading.Thread(target=work, daemon=True).start()

    def _ok(self, path):
        self.go_btn.set_text("Hide Message")
        self.app.set_status(f"Hidden: {os.path.basename(path)}")
        messagebox.showinfo("Success", f"Message hidden!\n\nSaved to:\n{path}")

    def _err(self, e):
        self.go_btn.set_text("Hide Message")
        self.app.set_status(f"Error: {e}")
        messagebox.showerror("Error", e)


# ── Extract Page ──────────────────────────────────────────────────────

class ExtractPage(tk.Frame):
    key = "extract"
    def __init__(self, parent, app):
        super().__init__(parent, bg=BG)
        self.app = app
        self.file_path = ""
        self._build()

    def _build(self):
        main = tk.Frame(self, bg=BG)
        main.pack(fill="both", expand=True, padx=24, pady=16)
        main.grid_columnconfigure(1, weight=1)
        main.grid_rowconfigure(4, weight=1)

        tk.Label(main, text="Extract Secret Message", bg=BG, fg=FG,
                 font=F_BIG).grid(row=0, column=0, columnspan=3, sticky="w")
        tk.Frame(main, bg=BORDER, height=1).grid(row=1, column=0, columnspan=3,
                                                   sticky="ew", pady=(4, 8))

        self.frow = FileEntry(main, "Stego File")
        self.frow.grid(row=2, column=1, sticky="ew", pady=(0, 4))
        OutlineBtn(main, "Browse", cmd=self._bf, w=70, h=26).grid(
            row=2, column=2, padx=(6, 0), pady=(0, 4))

        bot = tk.Frame(main, bg=BG)
        bot.grid(row=3, column=1, columnspan=2, sticky="ne", pady=(0, 4))
        self.go_btn = Btn(bot, "Extract Message", cmd=self._go)
        self.go_btn.pack()

        tk.Label(main, text="Decrypted Message", bg=BG, fg=FG2,
                 font=F_SM).grid(row=4, column=0, sticky="nw", padx=(0, 8), pady=(0, 2))
        self.result = tk.Text(main, bg=BG_INPUT, fg=FG, font=F_REG, relief="flat",
                              height=10, wrap="word", state="disabled", bd=0, padx=8,
                              pady=6, highlightthickness=1, highlightbackground=BORDER,
                              highlightcolor=BLUE_L)
        self.result.grid(row=4, column=1, columnspan=2, sticky="nsew")

    def _bf(self):
        p = filedialog.askopenfilename(filetypes=FTYPES, initialdir=HOME)
        if p:
            self.file_path = p
            n = os.path.basename(p)
            self.frow.var.set(n if len(n) < 45 else n[:42] + "...")

    def _go(self):
        if not self.file_path:
            messagebox.showwarning("Missing", "Select a file.")
            return
        self.go_btn.set_text("Extracting...")
        self.app.set_status("Extracting and decrypting...")

        def work():
            try:
                fmt = _fmt(self.file_path)
                if fmt == "image": d = extract_from_image(self.file_path)
                elif fmt == "audio": d = extract_from_audio(self.file_path)
                elif fmt == "pdf": d = extract_from_pdf(self.file_path)
                elif fmt == "video": d = extract_from_video(self.file_path)
                elif fmt == "office":
                    e = os.path.splitext(self.file_path)[1].lower()
                    d = (extract_from_docx if e == ".docx" else extract_from_xlsx)(self.file_path)
                else: raise ValueError(f"Unsupported: {fmt}")
                eng = KeyCryptoEngine.from_decryptor()
                msg = eng.decrypt(d).decode("utf-8")
                stats = _load_stats()
                stats["extracted"] = stats.get("extracted", 0) + 1
                _save_stats(stats)
                self.after(0, lambda: self._ok(msg))
            except Exception as ex:
                err = str(ex)
                if any(k in err.lower() for k in ("hmac", "padding", "aes", "decrypt",
                    "struct", "corrupted", "magic", "unsupported", "invalid png")):
                    err = "No hidden message found in this file."
                self.after(0, lambda e=err: self._err(e))
        threading.Thread(target=work, daemon=True).start()

    def _ok(self, msg):
        self.go_btn.set_text("Extract Message")
        self.result.config(state="normal")
        self.result.delete("1.0", "end")
        self.result.insert("1.0", msg)
        self.result.config(state="disabled")
        self.app.set_status("Message extracted")

    def _err(self, e):
        self.go_btn.set_text("Extract Message")
        self.app.set_status(f"Error: {e}")
        messagebox.showerror("Error", e)


# ── Detect Page ───────────────────────────────────────────────────────

class DetectPage(tk.Frame):
    key = "detect"
    def __init__(self, parent, app):
        super().__init__(parent, bg=BG)
        self.app = app
        self.scan_path = ""
        self._build()

    def _build(self):
        main = tk.Frame(self, bg=BG)
        main.pack(fill="both", expand=True, padx=24, pady=16)
        main.grid_columnconfigure(1, weight=1)
        main.grid_rowconfigure(4, weight=1)

        tk.Label(main, text="Detect Steganography", bg=BG, fg=FG,
                 font=F_BIG).grid(row=0, column=0, columnspan=4, sticky="w")
        tk.Frame(main, bg=BORDER, height=1).grid(row=1, column=0, columnspan=4,
                                                   sticky="ew", pady=(4, 8))

        self.path_var = tk.StringVar(value="No target selected")
        tk.Label(main, textvariable=self.path_var, bg=BG_INPUT, fg=FG2, font=F_SM,
                 anchor="w", padx=8, pady=3, highlightthickness=1,
                 highlightbackground=BORDER).grid(row=2, column=1, sticky="ew",
                                                  pady=(0, 4))
        OutlineBtn(main, "File", cmd=self._bf, w=55, h=26).grid(
            row=2, column=2, padx=(6, 3), pady=(0, 4))
        OutlineBtn(main, "Folder", cmd=self._bd, w=55, h=26).grid(
            row=2, column=3, pady=(0, 4))

        bot = tk.Frame(main, bg=BG)
        bot.grid(row=3, column=1, columnspan=3, sticky="ne", pady=(0, 4))
        self.go_btn = Btn(bot, "Scan", color=RED, cmd=self._go)
        self.go_btn.pack()

        tk.Label(main, text="Scan Results", bg=BG, fg=FG2,
                 font=F_SM).grid(row=4, column=0, sticky="nw", padx=(0, 8), pady=(0, 2))
        self.result = tk.Text(main, bg=BG_INPUT, fg=FG, font=F_REG, relief="flat",
                              height=12, wrap="word", state="disabled", bd=0, padx=8,
                              pady=6, highlightthickness=1, highlightbackground=BORDER,
                              highlightcolor=BLUE_L)
        self.result.grid(row=4, column=1, columnspan=3, sticky="nsew")

    def _bf(self):
        p = filedialog.askopenfilename(filetypes=FTYPES, initialdir=HOME)
        if p:
            self.scan_path = p
            n = os.path.basename(p)
            self.path_var.set(n if len(n) < 55 else n[:52] + "...")

    def _bd(self):
        d = filedialog.askdirectory(initialdir=HOME)
        if d:
            self.scan_path = d
            self.path_var.set(d if len(d) < 55 else "..." + d[-52:])

    def _go(self):
        if not self.scan_path:
            messagebox.showwarning("Missing", "Select a target.")
            return
        self.go_btn.set_text("Scanning...")
        self.app.set_status("Scanning...")

        def work():
            try:
                if os.path.isdir(self.scan_path):
                    res = scan_directory(self.scan_path)
                    sus = [r for r in res if r.get("is_suspicious")]
                    lines = [f"Scanned {len(res)} files", f"Suspicious: {len(sus)}", ""]
                    for r in sus:
                        lines.append(f"  {r['file']}  (entropy: {r.get('entropy', 'N/A')})")
                    txt = "\n".join(lines) if sus else lines[0] + "\n" + lines[1]
                    self._save_stats(len(res), len(sus))
                else:
                    r = detect_steganography(self.scan_path)
                    lines = [f"File: {r['file']}", f"Entropy: {r.get('entropy', 'N/A')}",
                             f"Suspicious: {r.get('is_suspicious', False)}"]
                    if "chi_square" in r: lines.append(f"Chi-Square: {r['chi_square']}")
                    if "lsb_analysis" in r: lines.append(f"LSB: {r['lsb_analysis'].get('imbalance','N/A')}")
                    txt = "\n".join(lines)
                    self._save_stats(1, 1 if r.get("is_suspicious") else 0)
                self.after(0, lambda: self._ok(txt))
            except Exception as ex:
                self.after(0, lambda e=str(ex): self._err(e))
        threading.Thread(target=work, daemon=True).start()

    def _ok(self, t):
        self.go_btn.set_text("Scan")
        self.result.config(state="normal")
        self.result.delete("1.0", "end")
        self.result.insert("1.0", t)
        self.result.config(state="disabled")
        self.app.set_status("Scan complete")

    def _err(self, e):
        self.go_btn.set_text("Scan")
        self.app.set_status(f"Error: {e}")
        messagebox.showerror("Error", e)

    def _save_stats(self, total, suspicious):
        stats = _load_stats()
        stats["scans"] = stats.get("scans", 0) + 1
        stats["threats"] = stats.get("threats", 0) + suspicious
        sr = stats.get("scan_results", {"clean": 0, "suspicious": 0})
        sr["clean"] = sr.get("clean", 0) + (total - suspicious)
        sr["suspicious"] = sr.get("suspicious", 0) + suspicious
        stats["scan_results"] = sr
        _save_stats(stats)


# ── About Page ────────────────────────────────────────────────────────

class AboutPage(tk.Frame):
    key = "about"
    def __init__(self, parent, app):
        super().__init__(parent, bg=BG)
        self.app = app
        self._build()

    def _build(self):
        main = tk.Frame(self, bg=BG)
        main.pack(fill="both", expand=True, padx=24, pady=20)

        tk.Label(main, text="About CovertGuard Pro", bg=BG, fg=FG,
                 font=F_BIG).pack(anchor="w")
        tk.Frame(main, bg=BORDER, height=1).pack(fill="x", pady=(6, 12))

        txt = tk.Text(main, bg=BG_CARD, fg=FG2, font=F_REG, relief="flat",
                      wrap="word", bd=0, padx=12, pady=12, highlightthickness=1,
                      highlightbackground=BORDER)
        txt.pack(fill="both", expand=True)
        txt.insert("1.0", (
            "CovertGuard Pro v1.0.0\n"
            "Encrypted Steganography Forensics Suite\n\n"
            "How It Works\n"
            "  1. Hide a secret message inside a file\n"
            "  2. Send the file via email or USB\n"
            "  3. Recipient runs decryptor.py\n"
            "  4. Message is extracted and decrypted\n\n"
            "Security\n"
            "  AES-256-CBC + PBKDF2 (100,000 iterations)\n"
            "  HMAC-SHA256 tamper detection\n"
            "  Secret key embedded in decryptor.py\n"
            "  Zero dependencies for recipient\n\n"
            "Supported Formats\n"
            "  Images:  PNG, JPG, BMP, GIF\n"
            "  Audio:   WAV\n"
            "  PDF:     PDF\n"
            "  Video:   MP4, AVI, MKV\n"
            "  Office:  DOCX, XLSX\n\n"
            "Note\n"
            "  Messaging apps re-encode images.\n"
            "  Use email or USB for stego files.\n"
            "  JPEG is auto-converted to PNG."
        ))
        txt.config(state="disabled")


def main():
    App().mainloop()


if __name__ == "__main__":
    main()
