<div align="center">

<img src="docs/icon.png" width="110" alt="Icona di NobuBookConverter">

# NobuBookConverter

**Converti fumetti, libri illustrati e immagini tra PDF, CBZ, CBR, EPUB e i principali formati di immagine.**
Un file o una cartella intera, senza internet, in un solo exe portatile.

[English](README.md) · **Italiano**

[**⬇ Scarica per Windows**](../../releases/latest) · [Come si usa](#come-si-usa) · [Formati](#formati)

![Versione](https://img.shields.io/badge/versione-1.0.1-e94560)
![Python](https://img.shields.io/badge/Python-Tkinter-3776AB?logo=python&logoColor=white)
![Piattaforma](https://img.shields.io/badge/piattaforma-Windows%2010%2F11-444)
![Offline](https://img.shields.io/badge/funziona-offline-4ecca3)

<img src="docs/screenshots/done.png" width="700" alt="Tre file convertiti in EPUB">

</div>

---

## Cos'è

Un fumetto in PDF che il tuo lettore non apre, una cartella di scansioni da trasformare in un libro, un CBZ da mandare a chi ha solo un lettore PDF: NobuBookConverter risolve in pochi clic. Succede tutto sul tuo PC e i file originali non vengono modificati.

Lavora **pagina per pagina, con le immagini**. Per questo va bene per fumetti, manga, scansioni e libri illustrati. Non è pensato per i romanzi: vedi [Da sapere](#da-sapere).

## Cosa sa fare

| | |
|---|---|
| 🔁 **Nove formati in ingresso, otto in uscita** | Vedi la tabella qui sotto. |
| 📁 **Conversione in blocco** | Aggiungi tanti file, anche di formati diversi, o una cartella intera con le sue sottocartelle. |
| 🖨️ **Risoluzione dei PDF** | Da 72 a 300 DPI quando un PDF diventa immagini. |
| 🎚️ **Qualità** | Da 10 a 100%, per JPG, WebP e le pagine dentro CBZ ed EPUB. |
| 🔢 **Pagine nell'ordine giusto** | `pagina2` viene prima di `pagina10`, anche senza gli zeri davanti. |
| 🛡️ **Originali al sicuro** | Se il risultato avesse lo stesso nome e la stessa cartella del file di partenza, viene salvato come `…_convertito`. |
| 📋 **Log** | Mostra cosa è stato convertito e cosa no. Un file rovinato non ferma gli altri. |

## Formati

| Da | A |
|---|---|
| PDF | CBZ, EPUB, JPG, PNG, WebP, TIFF, BMP |
| CBZ | PDF, EPUB, JPG, PNG, WebP, TIFF, BMP |
| CBR * | PDF, CBZ, EPUB, JPG, PNG, WebP, TIFF, BMP |
| EPUB (con immagini) | PDF, CBZ, JPG, PNG |
| JPG, PNG, WebP, TIFF, BMP | PDF, CBZ, EPUB e gli altri formati di immagine |

\* Per i CBR serve anche **UnRAR**, vedi [sotto](#se-qualcosa-non-va).

## Scaricare e installare

1. Scarica **`NobuBookConverter.exe`** dalla pagina **[Releases](../../releases/latest)**.
2. Mettilo dove vuoi e aprilo. Non c'è niente da installare e non serve Python. I primi secondi è lento perché si scompatta da sé.
3. Non ha la firma digitale, quindi Windows può mostrare *«PC protetto da Windows»*: clicca **Ulteriori informazioni → Esegui comunque**.

## Come si usa

1. Premi **➕ Aggiungi file** o **📁 Aggiungi cartella**.
2. Scegli il **Formato output**.
3. Per i PDF imposta i **DPI**: 150 va bene per lo schermo, 200–300 per la stampa o i testi piccoli, con file più grandi.
4. Imposta la **Qualità**: 90% è quasi identica all'originale, 70% fa file più leggeri.
5. Scegli la **Cartella output**. All'inizio è il Desktop.
6. Premi **▶ CONVERTI ADESSO**.

<div align="center">
<img src="docs/screenshots/start.png" width="420" alt="L'app appena aperta"> <img src="docs/screenshots/files.png" width="420" alt="Tre file pronti da convertire">
</div>

**Esempio: da PDF a CBZ per il lettore di fumetti.** Aggiungi il PDF, scegli *CBZ*, lascia 150 DPI e 90%, converti. Ottieni un file con lo stesso nome che finisce in `.cbz`.

**Da un libro alle singole immagini.** Scegli *JPG* o *PNG*: l'app crea una cartella col nome del libro e le pagine numerate `_0001`, `_0002`…

## Da sapere

- **Il testo diventa immagine.** Un PDF convertito in EPUB si legge, ma non puoi cercare, selezionare o cambiare la grandezza dei caratteri.
- **Da un EPUB vengono prese solo le immagini.** Un romanzo senza figure dà l'errore *Nessuna immagine estratta*.
- **Ogni immagine viene convertita da sola.** Dieci JPG in PDF danno dieci PDF. Per unirle mettile in uno ZIP, rinominalo in `.cbz` e converti quello.
- Se nella cartella di output c'è già un file con lo stesso nome, viene sostituito senza chiedere.
- I libri molto lunghi ad alti DPI usano parecchia memoria, perché tutte le pagine vengono caricate insieme.

## Se qualcosa non va

| Problema | Cosa fare |
|---|---|
| Un CBR non si apre | Installa [UnRAR](https://www.rarlab.com/rar_add.htm) e controlla che `unrar.exe` sia nel PATH di sistema. |
| Il risultato è sfocato | Alza i DPI e la qualità. |
| Il file è troppo grande | Abbassa la qualità al 70% e i DPI a 120–150. |
| *Nessuna immagine estratta* | L'archivio o l'EPUB non contiene immagini. |

## Avviare dal sorgente

```powershell
pip install -r requirements.txt
python converter_app.py
```

`build_exe.bat` installa quello che serve e crea l'exe con PyInstaller. `run_direct.bat` avvia l'app senza compilarla.

| File | Cosa fa |
|---|---|
| `converter_app.py` | tutta l'app: motore di conversione e interfaccia |
| `NobuBookConverter.spec` | configurazione di PyInstaller |
| `ISTRUZIONI.txt` | guida breve |

## Crediti

[PyMuPDF](https://pymupdf.readthedocs.io) ed [EbookLib](https://github.com/aerkalov/ebooklib) (AGPL-3.0), [Pillow](https://python-pillow.org), [rarfile](https://github.com/markokr/rarfile). Converti solo opere che hai il diritto di usare.

---

<div align="center">
<sub>© 2026 Nobuscimmia. Tutti i diritti riservati.</sub>
</div>
