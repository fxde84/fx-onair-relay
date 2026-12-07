@echo off
rem FX OnAir Relay starten (ohne Konsolenfenster). Einmalig vorher: pip install -r requirements.txt
start "" pythonw "%~dp0FX-OnAir-Relay.pyw" %*
