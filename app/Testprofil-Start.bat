@echo off
rem FX OnAir Relay als TESTPROFIL starten: so sieht die App fuer einen neuen Nutzer aus.
rem Eigener Datenordner (_testprofil) und eigene Zugangsdaten - deine echte Einrichtung bleibt unberuehrt.
rem Laeuft auch neben der normalen App. Autostart, Desktop-Verknuepfung und Update-Installation sind gesperrt.
rem Wieder auf "neu" setzen: Testprofil-zuruecksetzen.bat
set LP_TESTPROFIL=1
start "" pythonw "%~dp0FX-OnAir-Relay.pyw" %*
