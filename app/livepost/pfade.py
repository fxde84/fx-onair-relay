"""Wo die App ihre Dateien findet und ablegt.

Programmdateien (ui/): neben dem Programm bzw. im PyInstaller-Paket (sys._MEIPASS).
Daten (Einstellungen, Protokolle, Verlauf, Bilder, Stand):
  - Umgebungsvariable LP_DATEN (Tests)
  - Testprofil (LP_TESTPROFIL=1, „Testprofil-Start.bat“) -> Unterordner „_testprofil\\daten“ neben dem Programm
  - portable Version: Datei „portable.txt“ neben der .exe/.pyw -> Unterordner „daten“
  - sonst %APPDATA%\\FX OnAir Relay (unter Linux ~/.config/fx-onair-relay)
Bis 0.13.0 hieß die App „FXDE84 Live-Posting“ (ALT_NAME); umzug.py zieht Daten und Zugänge einmalig um.
Zugangsdaten liegen NICHT hier, sondern in der Windows-Anmeldeinformationsverwaltung (siehe tresor.py).
"""
import functools, os, pathlib, sys

NAME = "FX OnAir Relay"
ALT_NAME = "FXDE84 Live-Posting"                 # Name bis 0.13.0 (Umzug, siehe umzug.py)
SLUG, ALT_SLUG = "fx-onair-relay", "fxde84-live-posting"
VERSION = "0.21.2"
GEFROREN = bool(getattr(sys, "frozen", False))            # als .exe gebaut (PyInstaller/Nuitka)
PROGRAMM = pathlib.Path(sys.executable).resolve().parent if GEFROREN else pathlib.Path(__file__).resolve().parent.parent
# Testprofil: die App wie bei einem neuen Nutzer – eigener Datenordner, eigener Tresor-Name (tresor.py), eigener Port (start.py);
# Autostart, Desktop-Verknüpfung und Update-Installation sind gesperrt. Die echte Einrichtung bleibt unberührt.
TESTPROFIL = os.environ.get("LP_TESTPROFIL", "").strip() == "1"
ANZEIGE = NAME + (" – Testprofil" if TESTPROFIL else "")
TESTPROFIL_ORDNER = PROGRAMM / "_testprofil"
RESSOURCEN = pathlib.Path(getattr(sys, "_MEIPASS", PROGRAMM))
UI = RESSOURCEN / "ui"

def _daten():
    if os.environ.get("LP_DATEN"): return pathlib.Path(os.environ["LP_DATEN"])
    if TESTPROFIL: return TESTPROFIL_ORDNER / "daten"
    if (PROGRAMM / "portable.txt").is_file(): return PROGRAMM / "daten"
    if os.environ.get("APPDATA"): return pathlib.Path(os.environ["APPDATA"]) / NAME
    return pathlib.Path.home() / ".config" / SLUG

def _alt_daten():
    """Datenordner unter dem alten Namen – nur, wo er anders hieß (nicht bei Tests, Testprofil, portabel)."""
    if os.environ.get("LP_DATEN") or TESTPROFIL or (PROGRAMM / "portable.txt").is_file(): return None
    if os.environ.get("APPDATA"): return pathlib.Path(os.environ["APPDATA"]) / ALT_NAME
    return pathlib.Path.home() / ".config" / ALT_SLUG

DATEN = _daten()
ALT_DATEN = _alt_daten()
PORTABEL = DATEN == PROGRAMM / "daten"
EINST = DATEN / "einstellungen.json"
STAND = DATEN / "stand.json"                 # Stream-Sitzungen: was wann gepostet wurde (nur einmal pro Stream)
PROTOKOLLE = DATEN / "protokolle"            # je Tag eine Datei JJJJ-MM-TT.log
VERLAUF = DATEN / "verlauf.jsonl"            # je Zeile ein Ereignis
BILDER = DATEN / "bilder"                    # eigene Bilder je Plattform

@functools.lru_cache(maxsize=1)   # ändert sich während der Laufzeit nicht; zustand() fragt oft
def paket_familie():
    """Familienname des App-Pakets, wenn Python als App-Paket läuft (Microsoft-Store-Python), sonst None.
    Windows-Funktion GetCurrentPackageFamilyName: ohne Paket Fehler 15700, mit Paket erst „Puffer zu klein“ (122), dann 0."""
    if os.name != "nt": return None
    try:
        import ctypes
        f = ctypes.windll.kernel32.GetCurrentPackageFamilyName; n = ctypes.c_uint32(0)
        if f(ctypes.byref(n), None) != 122 or not n.value: return None
        puffer = ctypes.create_unicode_buffer(n.value)
        if f(ctypes.byref(n), puffer) != 0: return None
        return puffer.value or None
    except Exception: return None

def explorer_pfad(p, familie, umgebung=None):
    """Pfad, unter dem der Explorer den Ordner p findet. Läuft Python als App-Paket (familie gesetzt), leitet Windows
    Schreibzugriffe auf %APPDATA% bzw. %LOCALAPPDATA% in %LOCALAPPDATA%\\Packages\\<familie>\\LocalCache\\Roaming bzw. \\Local um.
    Python sieht den Ordner unter dem normalen Pfad, der Explorer (außerhalb des Pakets) nicht."""
    p = pathlib.Path(p); u = os.environ if umgebung is None else umgebung
    if not familie or not u.get("LOCALAPPDATA"): return p
    lokal = pathlib.Path(u["LOCALAPPDATA"]); paket = lokal / "Packages" / familie / "LocalCache"
    for var, unter in (("APPDATA", "Roaming"), ("LOCALAPPDATA", "Local")):
        if not u.get(var): continue
        try: rest = p.relative_to(pathlib.Path(u[var]))
        except ValueError: continue
        if var == "LOCALAPPDATA" and rest.parts[:1] == ("Packages",): return p   # schon der echte Pfad
        return paket / unter / rest
    return p

def fuer_explorer(p, umgebung=None):
    """Für Anzeige und „Ordner öffnen“: den Paket-Pfad, wenn es ihn gibt, sonst p (portable, Testprofil, .exe)."""
    ziel = explorer_pfad(p, paket_familie(), umgebung)
    try: return ziel if ziel != pathlib.Path(p) and ziel.is_dir() else pathlib.Path(p)
    except OSError: return pathlib.Path(p)

def anlegen():
    for p in (DATEN, PROTOKOLLE, BILDER): p.mkdir(parents=True, exist_ok=True)
