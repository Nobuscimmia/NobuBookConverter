#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
╔══════════════════════════════════════════════════════════╗
║          NobuBookConverter v1.0  by nobu                 ║
║   PDF · CBZ · CBR · EPUB · JPG · PNG · WebP · TIFF · BMP║
╚══════════════════════════════════════════════════════════╝
Dipendenze: PyMuPDF, Pillow, ebooklib, (rarfile opzionale)
"""

import os, re, sys, io, zipfile, threading, tempfile, shutil, time
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from pathlib import Path
from typing import List, Callable, Optional, Tuple

# ─── Import opzionali ────────────────────────────────────────────────────────
try:
    import fitz                          # PyMuPDF
    HAS_FITZ = True
except ImportError:
    HAS_FITZ = False

try:
    from PIL import Image
    HAS_PIL = True
except ImportError:
    HAS_PIL = False

try:
    from ebooklib import epub as ep
    import ebooklib
    HAS_EPUB = True
except ImportError:
    HAS_EPUB = False

try:
    import rarfile
    HAS_RAR = True
except ImportError:
    HAS_RAR = False

# ─── Colori tema scuro ────────────────────────────────────────────────────────
BG        = "#1a1a2e"
BG2       = "#16213e"
BG3       = "#0f3460"
ACCENT    = "#e94560"
ACCENT2   = "#533483"
FG        = "#eaeaea"
FG2       = "#a0a0b0"
BTN_BG    = "#e94560"
BTN_FG    = "#ffffff"
SUCCESS   = "#4ecca3"
WARNING   = "#f5a623"
ENTRY_BG  = "#0d2137"
FONT_MAIN = ("Segoe UI", 10)
FONT_H1   = ("Segoe UI", 14, "bold")
FONT_H2   = ("Segoe UI", 11, "bold")
FONT_MONO = ("Consolas", 9)

# ─── Mappa formati ───────────────────────────────────────────────────────────
SOURCE_FORMATS = {
    "PDF":  [".pdf"],
    "CBZ":  [".cbz"],
    "CBR":  [".cbr"],
    "EPUB": [".epub"],
    "JPG":  [".jpg", ".jpeg"],
    "PNG":  [".png"],
    "WebP": [".webp"],
    "TIFF": [".tif", ".tiff"],
    "BMP":  [".bmp"],
}

OUTPUT_MAP = {
    "PDF":  ["JPG", "PNG", "WebP", "TIFF", "BMP", "CBZ", "EPUB"],
    "CBZ":  ["PDF", "JPG", "PNG", "WebP", "TIFF", "BMP", "EPUB"],
    "CBR":  ["PDF", "CBZ", "JPG", "PNG", "WebP", "TIFF", "BMP", "EPUB"],
    "EPUB": ["PDF", "CBZ", "JPG", "PNG"],
    "JPG":  ["PDF", "CBZ", "EPUB", "PNG", "WebP", "TIFF", "BMP"],
    "PNG":  ["PDF", "CBZ", "EPUB", "JPG", "WebP", "TIFF", "BMP"],
    "WebP": ["PDF", "CBZ", "EPUB", "JPG", "PNG", "TIFF", "BMP"],
    "TIFF": ["PDF", "CBZ", "EPUB", "JPG", "PNG", "WebP", "BMP"],
    "BMP":  ["PDF", "CBZ", "EPUB", "JPG", "PNG", "WebP", "TIFF"],
}

EXT_TO_FMT = {}
for fmt, exts in SOURCE_FORMATS.items():
    for e in exts:
        EXT_TO_FMT[e] = fmt

PIL_FMT = {
    "JPG": "JPEG", "PNG": "PNG", "WebP": "WEBP",
    "TIFF": "TIFF", "BMP": "BMP",
}

# ═══════════════════════════════════════════════════════════════════════════════
#  MOTORE DI CONVERSIONE
# ═══════════════════════════════════════════════════════════════════════════════

def natural_key(name: str):
    """Ordina page2 prima di page10."""
    return [int(p) if p.isdigit() else p.lower() for p in re.split(r"(\d+)", name)]


def free_path(out_path: str, src_path: str) -> str:
    """Se il risultato cadrebbe sul file di partenza, cambia nome per non sovrascriverlo."""
    if os.path.normcase(os.path.abspath(out_path)) != os.path.normcase(os.path.abspath(src_path)):
        return out_path
    root, ext = os.path.splitext(out_path)
    return f"{root}_convertito{ext}"


def detect_format(path: str) -> Optional[str]:
    ext = Path(path).suffix.lower()
    return EXT_TO_FMT.get(ext)


def pdf_to_pil_images(pdf_path: str, dpi: int = 150) -> List[Image.Image]:
    """Renderizza ogni pagina PDF come immagine PIL."""
    if not HAS_FITZ:
        raise RuntimeError("PyMuPDF non installato. Esegui: pip install PyMuPDF")
    doc = fitz.open(pdf_path)
    images = []
    scale = dpi / 72.0
    mat = fitz.Matrix(scale, scale)
    for page in doc:
        pix = page.get_pixmap(matrix=mat, alpha=False)
        img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
        images.append(img)
    doc.close()
    return images


def pil_images_to_pdf(images: List[Image.Image], out_path: str) -> None:
    """Salva lista di immagini PIL come PDF multipagina."""
    if not images:
        raise ValueError("Nessuna immagine da convertire.")
    if not HAS_PIL:
        raise RuntimeError("Pillow non installato.")
    rgb_imgs = [img.convert("RGB") for img in images]
    rgb_imgs[0].save(
        out_path, save_all=True,
        append_images=rgb_imgs[1:], resolution=150
    )


def pil_images_to_cbz(images: List[Image.Image], out_path: str,
                       img_fmt: str = "JPG", quality: int = 90) -> None:
    """Impacchetta immagini PIL in un file CBZ (ZIP con immagini)."""
    pil_name = PIL_FMT.get(img_fmt, "JPEG")
    ext = ".jpg" if img_fmt == "JPG" else f".{img_fmt.lower()}"
    with zipfile.ZipFile(out_path, "w", zipfile.ZIP_DEFLATED) as zf:
        for i, img in enumerate(images):
            buf = io.BytesIO()
            if pil_name == "JPEG":
                conv = img.convert("RGB")
                conv.save(buf, format="JPEG", quality=quality)
            elif pil_name == "WEBP":
                conv = img.convert("RGB")
                conv.save(buf, format="WEBP", quality=quality)
            else:
                img.save(buf, format=pil_name)
            zf.writestr(f"page_{i+1:04d}{ext}", buf.getvalue())


def pil_images_to_epub(images: List[Image.Image], out_path: str,
                        title: str = "Converted Book",
                        img_fmt: str = "JPG", quality: int = 90) -> None:
    """Crea un EPUB image-based (comic book style)."""
    if not HAS_EPUB:
        raise RuntimeError("ebooklib non installato. Esegui: pip install ebooklib")
    pil_name = PIL_FMT.get(img_fmt, "JPEG")
    ext = ".jpg" if img_fmt == "JPG" else f".{img_fmt.lower()}"
    mime = "image/jpeg" if img_fmt == "JPG" else f"image/{img_fmt.lower()}"

    book = ep.EpubBook()
    book.set_title(title)
    book.set_language("it")
    book.add_author("Universal Converter")

    css_content = (
        "body{margin:0;padding:0;background:#000;}"
        "img{display:block;max-width:100%;max-height:100vh;"
        "height:auto;margin:0 auto;}"
    )
    css = ep.EpubItem(uid="style", file_name="style.css",
                      media_type="text/css", content=css_content.encode())
    book.add_item(css)

    chapters = []
    for i, img in enumerate(images):
        buf = io.BytesIO()
        if pil_name == "JPEG":
            img.convert("RGB").save(buf, format="JPEG", quality=quality)
        elif pil_name == "WEBP":
            img.convert("RGB").save(buf, format="WEBP", quality=quality)
        else:
            img.save(buf, format=pil_name)

        img_item = ep.EpubItem(
            uid=f"img{i}", file_name=f"images/page_{i+1:04d}{ext}",
            media_type=mime, content=buf.getvalue()
        )
        book.add_item(img_item)

        html_content = (
            f"<?xml version='1.0' encoding='utf-8'?>"
            f"<!DOCTYPE html>"
            f"<html xmlns='http://www.w3.org/1999/xhtml'>"
            f"<head><title>Page {i+1}</title>"
            f"<link rel='stylesheet' type='text/css' href='../style.css'/>"
            f"</head><body>"
            f"<img src='../images/page_{i+1:04d}{ext}' alt='Page {i+1}'/>"
            f"</body></html>"
        )
        ch = ep.EpubHtml(title=f"Page {i+1}",
                         file_name=f"pages/page_{i+1:04d}.xhtml", lang="it")
        ch.content = html_content.encode()
        ch.add_item(css)
        book.add_item(ch)
        chapters.append(ch)

    book.toc = tuple(ep.Link(c.file_name, c.title, c.id) for c in chapters)
    book.add_item(ep.EpubNcx())
    book.add_item(ep.EpubNav())
    book.spine = ["nav"] + chapters
    ep.write_epub(out_path, book)


def cbz_to_pil_images(cbz_path: str) -> List[Image.Image]:
    """Estrae immagini da un file CBZ ordinandole per nome."""
    if not HAS_PIL:
        raise RuntimeError("Pillow non installato.")
    images = []
    with zipfile.ZipFile(cbz_path, "r") as zf:
        names = sorted([n for n in zf.namelist()
                        if Path(n).suffix.lower() in
                        (".jpg", ".jpeg", ".png", ".webp", ".bmp", ".tif", ".tiff")],
                       key=natural_key)
        for name in names:
            data = zf.read(name)
            img = Image.open(io.BytesIO(data))
            img.load()
            images.append(img.copy())
    return images


def cbr_to_pil_images(cbr_path: str) -> List[Image.Image]:
    """Estrae immagini da un file CBR (RAR)."""
    if not HAS_RAR:
        raise RuntimeError(
            "rarfile non installato. Esegui: pip install rarfile\n"
            "Richiede anche unrar installato nel sistema.")
    if not HAS_PIL:
        raise RuntimeError("Pillow non installato.")
    images = []
    with rarfile.RarFile(cbr_path) as rf:
        names = sorted([n for n in rf.namelist()
                        if Path(n).suffix.lower() in
                        (".jpg", ".jpeg", ".png", ".webp", ".bmp")],
                       key=natural_key)
        for name in names:
            data = rf.read(name)
            img = Image.open(io.BytesIO(data))
            img.load()
            images.append(img.copy())
    return images


def epub_to_pil_images(epub_path: str) -> List[Image.Image]:
    """Estrae le immagini da un EPUB in ordine alfabetico."""
    if not HAS_EPUB:
        raise RuntimeError("ebooklib non installato. Esegui: pip install ebooklib")
    if not HAS_PIL:
        raise RuntimeError("Pillow non installato.")
    book = ep.read_epub(epub_path)
    images = []
    items = list(book.get_items_of_type(ebooklib.ITEM_IMAGE))
    items.sort(key=lambda x: natural_key(x.file_name))
    for item in items:
        try:
            img = Image.open(io.BytesIO(item.content))
            img.load()
            images.append(img.copy())
        except Exception:
            pass
    return images


def save_images_to_folder(images: List[Image.Image], out_dir: str,
                           fmt: str, quality: int, base_name: str) -> None:
    """Salva immagini PIL in una cartella con numerazione."""
    pil_name = PIL_FMT.get(fmt, "JPEG")
    ext = ".jpg" if fmt == "JPG" else f".{fmt.lower()}"
    os.makedirs(out_dir, exist_ok=True)
    for i, img in enumerate(images):
        out = os.path.join(out_dir, f"{base_name}_{i+1:04d}{ext}")
        if pil_name == "JPEG":
            img.convert("RGB").save(out, format="JPEG", quality=quality)
        elif pil_name == "WEBP":
            img.convert("RGB").save(out, format="WEBP", quality=quality)
        else:
            img.save(out, format=pil_name)


# ═══════════════════════════════════════════════════════════════════════════════
#  DISPATCHER PRINCIPALE
# ═══════════════════════════════════════════════════════════════════════════════

def convert(src_path: str, out_fmt: str, out_dir: str,
            dpi: int, quality: int,
            progress_cb: Callable[[int, str], None]) -> str:
    """
    Converte un file nel formato richiesto.
    Ritorna il percorso del file/cartella di output.
    """
    src = Path(src_path)
    src_fmt = detect_format(src_path)
    if not src_fmt:
        raise ValueError(f"Formato sorgente non riconosciuto: {src.suffix}")

    base = src.stem
    progress_cb(5, f"Rilevato: {src_fmt} → {out_fmt}")

    # ── Fase 1: carica immagini intermedie ──────────────────────────────────
    images: List[Image.Image] = []

    if src_fmt == "PDF":
        progress_cb(15, "Rendering PDF…")
        images = pdf_to_pil_images(src_path, dpi)
    elif src_fmt == "CBZ":
        progress_cb(15, "Estrazione CBZ…")
        images = cbz_to_pil_images(src_path)
    elif src_fmt == "CBR":
        progress_cb(15, "Estrazione CBR…")
        images = cbr_to_pil_images(src_path)
    elif src_fmt == "EPUB":
        progress_cb(15, "Estrazione EPUB…")
        images = epub_to_pil_images(src_path)
    elif src_fmt in PIL_FMT:
        progress_cb(15, "Caricamento immagine…")
        images = [Image.open(src_path)]
    else:
        raise ValueError(f"Formato sorgente non gestito: {src_fmt}")

    if not images:
        raise ValueError("Nessuna immagine estratta dal file sorgente.")

    progress_cb(40, f"{len(images)} pagine caricate.")
    os.makedirs(out_dir, exist_ok=True)

    # ── Fase 2: output ──────────────────────────────────────────────────────
    if out_fmt == "PDF":
        out_path = free_path(os.path.join(out_dir, f"{base}.pdf"), src_path)
        progress_cb(60, "Creazione PDF…")
        pil_images_to_pdf(images, out_path)
        progress_cb(100, "✅ PDF creato!")
        return out_path

    elif out_fmt == "CBZ":
        out_path = free_path(os.path.join(out_dir, f"{base}.cbz"), src_path)
        progress_cb(60, "Creazione CBZ…")
        pil_images_to_cbz(images, out_path, img_fmt="JPG", quality=quality)
        progress_cb(100, "✅ CBZ creato!")
        return out_path

    elif out_fmt == "EPUB":
        out_path = free_path(os.path.join(out_dir, f"{base}.epub"), src_path)
        progress_cb(60, "Creazione EPUB…")
        pil_images_to_epub(images, out_path, title=base,
                           img_fmt="JPG", quality=quality)
        progress_cb(100, "✅ EPUB creato!")
        return out_path

    elif out_fmt in PIL_FMT:
        if len(images) == 1:
            ext = ".jpg" if out_fmt == "JPG" else f".{out_fmt.lower()}"
            out_path = free_path(os.path.join(out_dir, f"{base}{ext}"), src_path)
            progress_cb(60, f"Salvataggio {out_fmt}…")
            pil_name = PIL_FMT[out_fmt]
            if pil_name == "JPEG":
                images[0].convert("RGB").save(out_path, format="JPEG", quality=quality)
            elif pil_name == "WEBP":
                images[0].convert("RGB").save(out_path, format="WEBP", quality=quality)
            else:
                images[0].save(out_path, format=pil_name)
            progress_cb(100, f"✅ {out_fmt} salvato!")
            return out_path
        else:
            folder = os.path.join(out_dir, base)
            progress_cb(60, f"Salvataggio {len(images)} immagini…")
            save_images_to_folder(images, folder, out_fmt, quality, base)
            progress_cb(100, f"✅ {len(images)} immagini salvate!")
            return folder

    else:
        raise ValueError(f"Formato di output non supportato: {out_fmt}")


# ═══════════════════════════════════════════════════════════════════════════════
#  INTERFACCIA GRAFICA
# ═══════════════════════════════════════════════════════════════════════════════

class ConverterApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("NobuBookConverter — PDF · CBZ · EPUB · Immagini")
        self.geometry("820x700")
        self.minsize(700, 580)
        self.configure(bg=BG)

        # Carica l'icona (funziona sia come .py che come .exe PyInstaller)
        try:
            base_dir = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
            ico_path = os.path.join(base_dir, "nobu_icon.ico")
            if os.path.exists(ico_path):
                self.iconbitmap(ico_path)
        except Exception:
            pass

        # Stato
        self.files: List[str] = []
        self.out_fmt    = tk.StringVar(value="CBZ")
        self.dpi        = tk.IntVar(value=150)
        self.quality    = tk.IntVar(value=90)
        self.out_dir    = tk.StringVar(
            value=str(Path.home() / "Desktop"))
        self.progress   = tk.DoubleVar(value=0.0)
        self.status_msg = tk.StringVar(value="Pronto.")
        self.converting = False

        self._style_ttk()
        self._build_ui()
        self._check_deps()

    def _style_ttk(self):
        s = ttk.Style(self)
        s.theme_use("clam")
        s.configure("Conv.Horizontal.TProgressbar",
                     troughcolor=BG2, background=ACCENT,
                     bordercolor=BG2, lightcolor=ACCENT, darkcolor=ACCENT2)
        s.configure("TCombobox",
                     fieldbackground=ENTRY_BG, background=ENTRY_BG,
                     foreground=FG, arrowcolor=ACCENT, selectbackground=BG3)
        s.map("TCombobox", fieldbackground=[("readonly", ENTRY_BG)],
              foreground=[("readonly", FG)])
        s.configure("TScrollbar", background=BG3, troughcolor=BG2,
                     arrowcolor=FG2, bordercolor=BG2)

    # ── Build UI ─────────────────────────────────────────────────────────────
    def _build_ui(self):
        # Header
        hdr = tk.Frame(self, bg=BG3, height=64)
        hdr.pack(fill="x")
        hdr.pack_propagate(False)
        tk.Label(hdr, text="📚  NobuBookConverter",
                 font=("Segoe UI", 16, "bold"), fg=ACCENT, bg=BG3
                 ).pack(side="left", padx=20, pady=12)
        tk.Label(hdr,
                 text="PDF · CBZ · CBR · EPUB · JPG · PNG · WebP · TIFF · BMP",
                 font=("Segoe UI", 9), fg=FG2, bg=BG3
                 ).pack(side="right", padx=20)

        body = tk.Frame(self, bg=BG)
        body.pack(fill="both", expand=True, padx=18, pady=10)

        self._build_dropzone(body)
        self._build_settings(body)
        self._build_outdir(body)
        self._build_progress(body)
        self._build_log(body)

        self.btn_convert = tk.Button(
            body, text="▶  CONVERTI ADESSO",
            font=("Segoe UI", 12, "bold"),
            bg=BTN_BG, fg=BTN_FG,
            activebackground=ACCENT2, activeforeground=BTN_FG,
            relief="flat", bd=0, cursor="hand2",
            padx=30, pady=10,
            command=self._start_conversion
        )
        self.btn_convert.pack(pady=(6, 4))

        # Footer
        tk.Label(self,
                 text="NobuBookConverter v1.0.1  •  by nobu  •  PDF·CBZ·EPUB·Immagini",
                 font=("Segoe UI", 8), fg=FG2, bg=BG
                 ).pack(pady=(0, 4))

    def _build_dropzone(self, parent):
        frm = tk.LabelFrame(parent, text="  📂  File sorgente  ",
                             font=FONT_H2, fg=ACCENT, bg=BG,
                             bd=2, relief="groove", labelanchor="nw")
        frm.pack(fill="x", pady=(0, 8))

        inner = tk.Frame(frm, bg=BG)
        inner.pack(fill="x", padx=10, pady=8)

        self.lbl_files = tk.Label(
            inner,
            text="Nessun file selezionato.\nClicca 'Aggiungi file' o 'Aggiungi cartella'.",
            font=FONT_MAIN, fg=FG2, bg=ENTRY_BG,
            height=4, justify="center",
            relief="flat", bd=1, padx=10
        )
        self.lbl_files.pack(side="left", fill="x", expand=True, padx=(0, 10))

        btn_col = tk.Frame(inner, bg=BG)
        btn_col.pack(side="right")
        self._mk_btn(btn_col, "➕  Aggiungi file",     self._add_files).pack(fill="x", pady=2)
        self._mk_btn(btn_col, "📁  Aggiungi cartella", self._add_folder).pack(fill="x", pady=2)
        self._mk_btn(btn_col, "🗑  Svuota lista",      self._clear_files, bg=BG3).pack(fill="x", pady=2)

    def _build_settings(self, parent):
        frm = tk.LabelFrame(parent, text="  ⚙  Impostazioni  ",
                             font=FONT_H2, fg=ACCENT, bg=BG,
                             bd=2, relief="groove", labelanchor="nw")
        frm.pack(fill="x", pady=(0, 8))

        row = tk.Frame(frm, bg=BG)
        row.pack(fill="x", padx=12, pady=8)

        def lbl(txt, col):
            tk.Label(row, text=txt, font=FONT_MAIN, fg=FG, bg=BG
                     ).grid(row=0, column=col, sticky="w", padx=(0, 6))

        lbl("Formato output:", 0)
        self.fmt_combo = ttk.Combobox(
            row, textvariable=self.out_fmt,
            values=["PDF", "CBZ", "EPUB", "JPG", "PNG", "WebP", "TIFF", "BMP"],
            state="readonly", width=9
        )
        self.fmt_combo.grid(row=0, column=1, sticky="w", padx=(0, 24))

        lbl("DPI (PDF):", 2)
        ttk.Combobox(row, textvariable=self.dpi,
                     values=[72, 96, 120, 150, 200, 300],
                     state="readonly", width=6
                     ).grid(row=0, column=3, sticky="w", padx=(0, 24))

        lbl("Qualità:", 4)
        self.lbl_q = tk.Label(row, text="90 %", font=FONT_MAIN,
                               fg=SUCCESS, bg=BG, width=6, anchor="w")
        self.lbl_q.grid(row=0, column=6, sticky="w")
        ttk.Scale(row, from_=10, to=100, variable=self.quality,
                  orient="horizontal", length=110,
                  command=lambda v: self.lbl_q.config(
                      text=f"{int(float(v))} %")
                  ).grid(row=0, column=5, sticky="w", padx=(0, 4))

        row.columnconfigure(7, weight=1)

        self.lbl_depwarn = tk.Label(frm, text="", font=("Segoe UI", 9),
                                     fg=WARNING, bg=BG)
        self.lbl_depwarn.pack(anchor="w", padx=12, pady=(0, 6))

    def _build_outdir(self, parent):
        frm = tk.Frame(parent, bg=BG)
        frm.pack(fill="x", pady=(0, 8))
        tk.Label(frm, text="📂 Cartella output:", font=FONT_MAIN,
                 fg=FG, bg=BG).pack(side="left", padx=(0, 8))
        tk.Entry(frm, textvariable=self.out_dir, font=FONT_MAIN,
                 bg=ENTRY_BG, fg=FG, insertbackground=FG,
                 relief="flat", bd=1).pack(side="left", fill="x", expand=True)
        self._mk_btn(frm, "Sfoglia…", self._browse_outdir
                     ).pack(side="left", padx=(8, 0))

    def _build_progress(self, parent):
        frm = tk.Frame(parent, bg=BG)
        frm.pack(fill="x", pady=(0, 6))
        self.pbar = ttk.Progressbar(
            frm, variable=self.progress, maximum=100,
            style="Conv.Horizontal.TProgressbar"
        )
        self.pbar.pack(side="left", fill="x", expand=True, padx=(0, 10))
        tk.Label(frm, textvariable=self.status_msg, font=FONT_MAIN,
                 fg=FG2, bg=BG, width=22, anchor="w").pack(side="left")

    def _build_log(self, parent):
        frm = tk.LabelFrame(parent, text="  📋  Log  ",
                             font=FONT_H2, fg=ACCENT, bg=BG,
                             bd=2, relief="groove", labelanchor="nw")
        frm.pack(fill="both", expand=True, pady=(0, 8))
        self.log = tk.Text(
            frm, height=7, font=FONT_MONO,
            bg=ENTRY_BG, fg=FG, insertbackground=FG,
            relief="flat", bd=0, state="disabled", wrap="word"
        )
        sb = ttk.Scrollbar(frm, command=self.log.yview)
        self.log.configure(yscrollcommand=sb.set)
        sb.pack(side="right", fill="y", padx=(0, 2), pady=4)
        self.log.pack(fill="both", expand=True, padx=6, pady=5)
        self.log.tag_configure("ok",   foreground=SUCCESS)
        self.log.tag_configure("err",  foreground=ACCENT)
        self.log.tag_configure("info", foreground=FG2)
        self.log.tag_configure("head", foreground=FG, font=FONT_MONO + ("bold",))

    # ── Helpers ──────────────────────────────────────────────────────────────
    def _mk_btn(self, parent, text, cmd, bg=BTN_BG, fg=BTN_FG):
        return tk.Button(
            parent, text=text, command=cmd,
            bg=bg, fg=fg,
            activebackground=ACCENT2, activeforeground=fg,
            font=FONT_MAIN, relief="flat", bd=0,
            cursor="hand2", padx=12, pady=5
        )

    def _log(self, msg: str, tag: str = "info"):
        def _do():
            self.log.configure(state="normal")
            self.log.insert("end", msg + "\n", tag)
            self.log.see("end")
            self.log.configure(state="disabled")
        self.after(0, _do)

    def _check_deps(self):
        missing = []
        if not HAS_FITZ:  missing.append("PyMuPDF")
        if not HAS_PIL:   missing.append("Pillow")
        if not HAS_EPUB:  missing.append("ebooklib")
        if missing:
            msg = "⚠  Librerie mancanti: " + ", ".join(missing)
            self.lbl_depwarn.config(text=msg)
            self._log(msg, "err")
            self._log("   → Esegui build_exe.bat per installare tutto automaticamente.", "info")
        else:
            self._log("✅ Tutte le librerie rilevate correttamente.", "ok")
        if not HAS_RAR:
            self._log("ℹ  rarfile non trovato — supporto CBR disabilitato.", "info")

    def _update_file_label(self):
        n = len(self.files)
        if n == 0:
            self.lbl_files.config(
                text="Nessun file selezionato.\n"
                     "Clicca 'Aggiungi file' o 'Aggiungi cartella'.")
        elif n == 1:
            self.lbl_files.config(text=f"1 file:\n{Path(self.files[0]).name}")
        else:
            names = "\n".join(Path(f).name for f in self.files[:3])
            extra = f"\n… e altri {n-3}" if n > 3 else ""
            self.lbl_files.config(text=f"{n} file selezionati:\n{names}{extra}")

    # ── File management ──────────────────────────────────────────────────────
    def _add_files(self):
        types = [
            ("Tutti i formati supportati",
             "*.pdf *.cbz *.cbr *.epub *.jpg *.jpeg "
             "*.png *.webp *.tif *.tiff *.bmp"),
            ("PDF", "*.pdf"), ("CBZ", "*.cbz"), ("CBR", "*.cbr"),
            ("EPUB", "*.epub"),
            ("Immagini", "*.jpg *.jpeg *.png *.webp *.bmp *.tif *.tiff"),
            ("Tutti i file", "*.*"),
        ]
        paths = filedialog.askopenfilenames(title="Seleziona file sorgenti",
                                            filetypes=types)
        added = 0
        for p in paths:
            if p not in self.files:
                self.files.append(p)
                added += 1
        self._update_file_label()
        if added:
            self._log(f"Aggiunti {added} file.", "info")

    def _add_folder(self):
        folder = filedialog.askdirectory(title="Seleziona cartella sorgente")
        if not folder:
            return
        exts = {e for exts in SOURCE_FORMATS.values() for e in exts}
        count = 0
        for root, _, files in os.walk(folder):
            for f in sorted(files):
                if Path(f).suffix.lower() in exts:
                    full = os.path.join(root, f)
                    if full not in self.files:
                        self.files.append(full)
                        count += 1
        self._update_file_label()
        self._log(f"Aggiunti {count} file dalla cartella.", "info")

    def _clear_files(self):
        self.files.clear()
        self._update_file_label()
        self._log("Lista file svuotata.", "info")

    def _browse_outdir(self):
        d = filedialog.askdirectory(title="Seleziona cartella di output")
        if d:
            self.out_dir.set(d)

    # ── Conversione ──────────────────────────────────────────────────────────
    def _start_conversion(self):
        if self.converting:
            return
        if not self.files:
            messagebox.showwarning(
                "Nessun file",
                "Seleziona almeno un file da convertire.")
            return
        out_fmt = self.out_fmt.get()
        out_dir = self.out_dir.get()
        dpi     = self.dpi.get()
        quality = self.quality.get()

        self.converting = True
        self.btn_convert.config(state="disabled",
                                text="⏳  Conversione in corso…")
        self.progress.set(0)
        self.status_msg.set("Avvio…")

        def worker():
            total = len(self.files)
            ok = err = 0
            self._log(
                f"\n{'═'*55}\n"
                f"  Conversione: {total} file → {out_fmt}\n"
                f"  Output: {out_dir}\n"
                f"{'═'*55}", "head")

            for idx, fpath in enumerate(self.files):
                def cb(pct, msg, i=idx):
                    overall = (i / total) * 100 + (pct / total)
                    self.after(0, lambda: self.progress.set(overall))
                    self.after(0, lambda m=msg[:28]: self.status_msg.set(m))

                try:
                    fname = Path(fpath).name
                    self._log(f"\n▶ [{idx+1}/{total}] {fname} → {out_fmt}", "info")
                    result = convert(fpath, out_fmt, out_dir, dpi, quality, cb)
                    rname = Path(result).name
                    self._log(f"   ✅  → {rname}", "ok")
                    ok += 1
                except Exception as e:
                    self._log(f"   ❌  Errore: {e}", "err")
                    err += 1

            self.after(0, lambda: self.progress.set(100))
            self.after(0, lambda: self.status_msg.set(
                "✅ Completato!" if err == 0 else f"⚠ {err} errori"))

            tag = "ok" if err == 0 else "err"
            self._log(
                f"\n{'─'*55}\n"
                f"  ✅ Completati: {ok}   ❌ Errori: {err}\n"
                f"{'─'*55}", tag)

            if ok > 0:
                self.after(0, lambda: messagebox.showinfo(
                    "Conversione completata",
                    f"✅ {ok} file convertiti con successo!\n\n"
                    f"📂 Cartella output:\n{out_dir}"
                ))
            self.converting = False
            self.after(0, lambda: self.btn_convert.config(
                state="normal", text="▶  CONVERTI ADESSO"))

        threading.Thread(target=worker, daemon=True).start()


# ─── Entry point ─────────────────────────────────────────────────────────────
if __name__ == "__main__":
    # Su Windows, nasconde la console se eseguito come .exe
    if sys.platform == "win32":
        try:
            import ctypes
            ctypes.windll.kernel32.FreeConsole()
        except Exception:
            pass
    app = ConverterApp()
    app.mainloop()
