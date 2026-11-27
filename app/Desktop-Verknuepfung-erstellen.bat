@echo off
rem Legt einmalig die Desktop-Verknuepfung "FXDE84 Live-Posting" an (mit eigenem Symbol). Danach braucht es diese Datei nicht mehr.
chcp 65001 >nul
python "%~dp0FXDE84-Live-Posting.pyw" --verknuepfung
echo.
pause
