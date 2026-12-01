"""Wo die App ihre Dateien findet und ablegt.

Programmdateien (ui/): neben dem Programm bzw. im PyInstaller-Paket (sys._MEIPASS).
Daten (Einstellungen, Protokolle, Verlauf, Bilder, Stand):
  - Umgebungsvariable LP_DATEN (Tests)
  - portable Version: Datei „portable.txt“ neben der .exe/.pyw -> Unterordner „daten“
  - sonst %APPDATA%\\FXDE84 Live-Posting (unter Linux ~/.config/fxde84-live-posting)
Zugangsdaten liegen NICHT hier, sondern in der Windows-Anmeldeinformationsverwaltung (siehe tresor.py).
"""
import os, pathlib, sys

NAME = "FXDE84 Live-Posting"
VERSION = "0.7.0"
GEFROREN = bool(getattr(sys, "frozen", False))            # als .exe gebaut (PyInstaller/Nuitka)
PROGRAMM = pathlib.Path(sys.executable).resolve().parent if GEFROREN else pathlib.Path(__file__).resolve().parent.parent
RESSOURCEN = pathlib.Path(getattr(sys, "_MEIPASS", PROGRAMM))
UI = RESSOURCEN / "ui"

def _daten():
    if os.environ.get("LP_DATEN"): return pathlib.Path(os.environ["LP_DATEN"])
    if (PROGRAMM / "portable.txt").is_file(): return PROGRAMM / "daten"
    if os.environ.get("APPDATA"): return pathlib.Path(os.environ["APPDATA"]) / NAME
    return pathlib.Path.home() / ".config" / "fxde84-live-posting"

DATEN = _daten()
PORTABEL = DATEN == PROGRAMM / "daten"
EINST = DATEN / "einstellungen.json"
STAND = DATEN / "stand.json"                 # Stream-Sitzungen: was wann gepostet wurde (nur einmal pro Stream)
PROTOKOLLE = DATEN / "protokolle"            # je Tag eine Datei JJJJ-MM-TT.log
VERLAUF = DATEN / "verlauf.jsonl"            # je Zeile ein Ereignis
BILDER = DATEN / "bilder"                    # eigene Bilder je Plattform

def anlegen():
    for p in (DATEN, PROTOKOLLE, BILDER): p.mkdir(parents=True, exist_ok=True)
