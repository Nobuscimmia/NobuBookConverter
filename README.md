<div align="center">

<img src="docs/icon.png" width="110" alt="NobuBookConverter icon">

# NobuBookConverter

**Convert comics, illustrated books and images between PDF, CBZ, CBR, EPUB and the main image formats.**
One file or a whole folder, offline, in a single portable exe.

**English** · [Italiano](README.it.md)

[**⬇ Download for Windows**](../../releases/latest) · [How to use it](#how-to-use-it) · [Formats](#formats)

![Version](https://img.shields.io/badge/version-1.0.1-e94560)
![Python](https://img.shields.io/badge/Python-Tkinter-3776AB?logo=python&logoColor=white)
![Platform](https://img.shields.io/badge/platform-Windows%2010%2F11-444)
![Offline](https://img.shields.io/badge/works-offline-4ecca3)

<img src="docs/screenshots/done.png" width="700" alt="Three files converted to EPUB">

</div>

---

## What it is

A comic in PDF that your reader won't open, a folder of scans to turn into one book, a CBZ to send to someone who only has a PDF viewer: NobuBookConverter handles these in a few clicks. Everything happens on your PC, and the original files are not changed.

It works **page by page, with images**. That makes it right for comics, manga, scans and illustrated books. It is not meant for novels: see [Good to know](#good-to-know).

## Features

| | |
|---|---|
| 🔁 **Nine input formats, eight output formats** | See the table below. |
| 📁 **Batch conversion** | Add many files, even of different formats, or a whole folder with its subfolders. |
| 🖨️ **PDF resolution** | From 72 to 300 DPI when a PDF is turned into images. |
| 🎚️ **Quality** | From 10 to 100%, for JPG, WebP and the pages inside CBZ and EPUB. |
| 🔢 **Pages in the right order** | `page2` comes before `page10`, even without leading zeros. |
| 🛡️ **Safe originals** | If the result would have the same name and folder as the source, it is saved as `…_convertito`. |
| 📋 **Log** | Shows what was converted and what failed. One bad file does not stop the others. |

## Formats

| From | To |
|---|---|
| PDF | CBZ, EPUB, JPG, PNG, WebP, TIFF, BMP |
| CBZ | PDF, EPUB, JPG, PNG, WebP, TIFF, BMP |
| CBR * | PDF, CBZ, EPUB, JPG, PNG, WebP, TIFF, BMP |
| EPUB (with images) | PDF, CBZ, JPG, PNG |
| JPG, PNG, WebP, TIFF, BMP | PDF, CBZ, EPUB and the other image formats |

\* CBR also needs **UnRAR**, see [below](#if-something-goes-wrong).

## Download & install

1. Download **`NobuBookConverter.exe`** from the **[Releases](../../releases/latest)** page.
2. Put it wherever you like and open it. There is nothing to install and Python is not needed. The first seconds are slow because it unpacks itself.
3. It is not code-signed, so Windows may show *"Windows protected your PC"*: click **More info → Run anyway**.

## How to use it

The interface is in Italian.

1. Press **➕ Aggiungi file** (*Add files*) or **📁 Aggiungi cartella** (*Add folder*).
2. Choose the **Formato output** (*Output format*).
3. For PDFs set the **DPI**: 150 is fine for a screen, 200–300 for printing or small text, with larger files.
4. Set the **Qualità** (*Quality*): 90% is nearly identical to the original, 70% makes lighter files.
5. Choose the **Cartella output** (*Output folder*). It starts on your Desktop.
6. Press **▶ CONVERTI ADESSO** (*Convert now*).

<div align="center">
<img src="docs/screenshots/start.png" width="420" alt="The app at start"> <img src="docs/screenshots/files.png" width="420" alt="Three files ready to convert">
</div>

**Example: from PDF to CBZ for your comic reader.** Add the PDF, choose *CBZ*, leave 150 DPI and 90%, convert. You get a file with the same name ending in `.cbz`.

**From a book to single images.** Choose *JPG* or *PNG*: the app creates a folder named after the book, with the pages numbered `_0001`, `_0002`…

## Good to know

- **The text becomes an image.** A PDF converted to EPUB can be read, but you cannot search it, select it or change the font size.
- **From an EPUB only the images are taken.** A novel without pictures gives the error *Nessuna immagine estratta* (*No image extracted*).
- **Each image is converted on its own.** Ten JPGs turned into PDF give ten PDFs. To join them, put them in a ZIP, rename it to `.cbz` and convert that.
- An existing file with the same name in the output folder is replaced without asking.
- Very long books at high DPI use a lot of memory, because all the pages are loaded together.

## If something goes wrong

| Problem | What to do |
|---|---|
| A CBR does not open | Install [UnRAR](https://www.rarlab.com/rar_add.htm) and make sure `unrar.exe` is in the system PATH. |
| The result is blurry | Raise the DPI and the quality. |
| The file is too big | Lower the quality to 70% and the DPI to 120–150. |
| *Nessuna immagine estratta* | The archive or EPUB has no images inside. |

## Running from source

```powershell
pip install -r requirements.txt
python converter_app.py
```

`build_exe.bat` installs what is needed and creates the exe with PyInstaller. `run_direct.bat` starts the app without building it.

| File | What it does |
|---|---|
| `converter_app.py` | the whole app: conversion engine and interface |
| `NobuBookConverter.spec` | PyInstaller configuration |
| `ISTRUZIONI.txt` | short guide in Italian |

## Credits

[PyMuPDF](https://pymupdf.readthedocs.io) and [EbookLib](https://github.com/aerkalov/ebooklib) (AGPL-3.0), [Pillow](https://python-pillow.org), [rarfile](https://github.com/markokr/rarfile). Convert only works you have the right to use.

---

<div align="center">
<sub>© 2026 Nobuscimmia. All rights reserved.</sub>
</div>
