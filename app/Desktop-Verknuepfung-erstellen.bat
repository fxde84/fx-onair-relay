@echo off
rem Legt einmalig die Desktop-Verknuepfung "FX OnAir Relay" an (mit eigenem Symbol). Danach braucht es diese Datei nicht mehr.
chcp 65001 >nul
python "%~dp0FX-OnAir-Relay.pyw" --verknuepfung
echo.
pause
