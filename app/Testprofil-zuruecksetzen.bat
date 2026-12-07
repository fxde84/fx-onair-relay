@echo off
rem Testprofil loeschen: Ordner _testprofil und die Test-Zugangsdaten. Die echte Einrichtung bleibt unberuehrt.
chcp 65001 >nul
set LP_TESTPROFIL=1
set PYTHONUTF8=1
python "%~dp0FXDE84-Live-Posting.pyw" --testprofil-zuruecksetzen
echo.
pause
