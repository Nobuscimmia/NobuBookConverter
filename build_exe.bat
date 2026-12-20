@echo off
title NobuBookConverter - Builder

echo.
echo  ================================================
echo   NobuBookConverter v1.0 - Builder
echo   PDF CBZ EPUB JPG PNG WebP TIFF BMP
echo  ================================================
echo.

:: Controlla Python
where python >nul 2>&1
if errorlevel 1 (
    echo [ERRORE] Python non trovato!
    echo.
    echo Scarica Python da: https://www.python.org/downloads/
    echo IMPORTANTE: spunta "Add Python to PATH" durante l'installazione
    echo.
    start https://www.python.org/downloads/
    pause
    exit /b 1
)

python --version
echo.

:: Aggiorna pip
echo [1/5] Aggiornamento pip...
python -m pip install --upgrade pip --quiet
echo       fatto

:: PyMuPDF
echo [2/5] Installazione PyMuPDF...
python -m pip install PyMuPDF --quiet
if errorlevel 1 (
    echo       ATTENZIONE: PyMuPDF non installato, PDF sorgente potrebbe non funzionare
) else (
    echo       fatto
)

:: Pillow
echo [3/5] Installazione Pillow...
python -m pip install Pillow --quiet
if errorlevel 1 (
    echo [ERRORE] Pillow necessario! Installazione fallita.
    pause
    exit /b 1
)
echo       fatto

:: ebooklib
echo [4/5] Installazione ebooklib...
python -m pip install ebooklib --quiet
if errorlevel 1 (
    echo       ATTENZIONE: ebooklib non installato, EPUB potrebbe non funzionare
) else (
    echo       fatto
)

:: rarfile opzionale
python -m pip install rarfile --quiet >nul 2>&1

:: PyInstaller
echo [5/5] Installazione PyInstaller...
python -m pip install pyinstaller --quiet
if errorlevel 1 (
    echo [ERRORE] PyInstaller non installato!
    pause
    exit /b 1
)
echo       fatto
echo.

:: Cartelle build
if not exist "dist"  mkdir dist
if not exist "build" mkdir build

echo  ================================================
echo   Compilazione in corso... (1-3 minuti)
echo  ================================================
echo.

:: Compilazione con icona
if exist "nobu_icon.ico" (
    python -m PyInstaller --onefile --windowed --name "NobuBookConverter" --icon "nobu_icon.ico" --add-data "nobu_icon.ico;." --hidden-import "PIL._tkinter_finder" --hidden-import "PIL.Image" --hidden-import "PIL.ImageTk" --hidden-import "fitz" --hidden-import "ebooklib" --hidden-import "ebooklib.epub" --hidden-import "rarfile" --collect-all "ebooklib" --collect-all "fitz" converter_app.py
) else (
    python -m PyInstaller --onefile --windowed --name "NobuBookConverter" --hidden-import "PIL._tkinter_finder" --hidden-import "PIL.Image" --hidden-import "PIL.ImageTk" --hidden-import "fitz" --hidden-import "ebooklib" --hidden-import "ebooklib.epub" --hidden-import "rarfile" --collect-all "ebooklib" --collect-all "fitz" converter_app.py
)

if errorlevel 1 (
    echo.
    echo [ERRORE] Compilazione fallita!
    echo Controlla i messaggi di errore sopra.
    pause
    exit /b 1
)

:: Copia EXE
if exist "dist\NobuBookConverter.exe" (
    copy /Y "dist\NobuBookConverter.exe" "NobuBookConverter.exe" >nul
    echo.
    echo  ================================================
    echo   COMPLETATO!
    echo   File pronto: NobuBookConverter.exe
    echo  ================================================
    echo.
    echo Premi un tasto per aprire la cartella...
    pause >nul
    explorer /select,"%~dp0NobuBookConverter.exe"
) else (
    echo [ERRORE] EXE non trovato dopo la compilazione.
    pause
)
