@echo off
rem FXDE84 Live-Posting starten (ohne Konsolenfenster). Einmalig vorher: pip install -r requirements.txt
start "" pythonw "%~dp0FXDE84-Live-Posting.pyw" %*
