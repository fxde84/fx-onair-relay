"""Autostart mit Windows: Eintrag unter HKEY_CURRENT_USER\\…\\Run (kein Adminrecht nötig). Startet versteckt (nur Symbol neben der Uhr)."""
import importlib, os, sys
from . import pfade

SCHLUESSEL = r"Software\Microsoft\Windows\CurrentVersion\Run"
NAME, ALT_NAME = pfade.NAME, pfade.ALT_NAME   # Registry-Wert; bis 0.13.0 „FXDE84 Live-Posting“

def _winreg():
    if os.name == "nt":
        import winreg
        return winreg
    if os.environ.get("LP_WINREG"):   # nur Tests: Attrappe statt Registry
        return importlib.import_module(os.environ["LP_WINREG"])
    return None

def befehl():
    from .verknuepfung import startziel   # dieselbe Startlogik wie die Desktop-Verknüpfung
    ziel, args = startziel()
    return f'"{ziel}" {args + " " if args else ""}--versteckt'

def moeglich(): return not pfade.TESTPROFIL and _winreg() is not None   # Testprofil: echten Autostart-Eintrag nie anfassen

def stand():
    wr = _winreg()
    if not wr or pfade.TESTPROFIL: return False
    try:
        with wr.OpenKey(wr.HKEY_CURRENT_USER, SCHLUESSEL) as k: return bool(wr.QueryValueEx(k, NAME)[0])
    except OSError: return False

def setzen(an):
    if pfade.TESTPROFIL: raise RuntimeError("Autostart: Im Testprofil gesperrt – das würde deine echte Einrichtung ändern.")
    wr = _winreg()
    if not wr: raise RuntimeError("Autostart gibt es nur unter Windows.")
    with wr.OpenKey(wr.HKEY_CURRENT_USER, SCHLUESSEL, 0, wr.KEY_SET_VALUE) as k:
        if an: wr.SetValueEx(k, NAME, 0, wr.REG_SZ, befehl())
        else:
            try: wr.DeleteValue(k, NAME)
            except FileNotFoundError: pass
    return stand()

def umziehen():
    """Umzug 0.14.0: Gab es den alten Eintrag, wird er durch den neuen ersetzt (neue Startdatei). True = umgestellt."""
    wr = _winreg()
    if not wr or pfade.TESTPROFIL: return False
    try:
        with wr.OpenKey(wr.HKEY_CURRENT_USER, SCHLUESSEL) as k: alt = wr.QueryValueEx(k, ALT_NAME)[0]
    except OSError: return False
    with wr.OpenKey(wr.HKEY_CURRENT_USER, SCHLUESSEL, 0, wr.KEY_SET_VALUE) as k:
        if alt: wr.SetValueEx(k, NAME, 0, wr.REG_SZ, befehl())
        try: wr.DeleteValue(k, ALT_NAME)
        except FileNotFoundError: pass
    return bool(alt)
