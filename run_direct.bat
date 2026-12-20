@echo off
chcp 65001 > nul
:: Avvia l'app direttamente con Python (senza compilare)
:: Utile per testare prima di creare il .exe

where python >nul 2>&1
if errorlevel 1 (
    echo Python non trovato! Installa Python da https://www.python.org
    pause
    exit /b 1
)

echo Avvio NobuBookConverter...
pythonw converter_app.py
if errorlevel 1 (
    python converter_app.py
)
