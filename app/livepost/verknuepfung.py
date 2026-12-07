"""Desktop-Verknüpfung „FXDE84 Live-Posting“ mit eigenem Symbol (live-posting.ico).

Windows legt Verknüpfungen (.lnk) über das COM-Objekt WScript.Shell an; die App ruft dafür PowerShell auf.
Die Werte gehen als Umgebungsvariablen an PowerShell (keine Anführungszeichen-Probleme bei Leerzeichen im Pfad).
Der Desktop-Ordner kommt von Windows selbst ([Environment]::GetFolderPath('Desktop')) – klappt auch, wenn OneDrive den Desktop verschoben hat.
"""
import os, subprocess, sys
from . import pfade

NAME = "FXDE84 Live-Posting"
SYMBOL = pfade.RESSOURCEN / "live-posting.ico"
PS = ("[Console]::OutputEncoding = [Text.Encoding]::UTF8; "   # Pfad mit Umlauten sauber zurück
      "$ziel = Join-Path ([Environment]::GetFolderPath('Desktop')) ($env:LP_NAME + '.lnk'); "
      "$s = (New-Object -ComObject WScript.Shell).CreateShortcut($ziel); "
      "$s.TargetPath = $env:LP_ZIEL; $s.Arguments = $env:LP_ARG; $s.WorkingDirectory = $env:LP_ORDNER; "
      "$s.IconLocation = $env:LP_SYMBOL; $s.Description = 'Postet automatisch, wenn du live gehst'; $s.Save(); Write-Output $ziel")

def startziel():
    """(Programm, Argumente) zum Starten ohne Konsolenfenster – dieselbe Logik wie beim Autostart."""
    if pfade.GEFROREN: return sys.executable, ""
    py = sys.executable
    if py.lower().endswith("python.exe"): py = py[:-10] + "pythonw.exe"
    return py, f'"{pfade.PROGRAMM / "FXDE84-Live-Posting.pyw"}"'

def _powershell():
    if os.environ.get("LP_POWERSHELL"): return [sys.executable, os.environ["LP_POWERSHELL"]]   # nur Tests: Attrappe
    if os.name == "nt": return ["powershell", "-NoProfile", "-NonInteractive", "-ExecutionPolicy", "Bypass", "-Command"]
    return None

def moeglich(): return not pfade.TESTPROFIL and _powershell() is not None   # Testprofil: echte Verknüpfung nie überschreiben

def erstellen():
    """Legt die Verknüpfung auf dem Desktop an (überschreibt eine vorhandene). Rückgabe: Pfad der .lnk-Datei."""
    if pfade.TESTPROFIL: raise RuntimeError("Desktop-Verknüpfung: Im Testprofil gesperrt – das würde deine echte Einrichtung ändern.")
    ps = _powershell()
    if not ps: raise RuntimeError("Desktop-Verknüpfungen gibt es nur unter Windows.")
    ziel, args = startziel()
    env = {**os.environ, "LP_NAME": NAME, "LP_ZIEL": ziel, "LP_ARG": args, "LP_ORDNER": str(pfade.PROGRAMM),
           "LP_SYMBOL": str(SYMBOL) if SYMBOL.is_file() else ziel}
    r = subprocess.run(ps + [PS], env=env, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=60,
                       creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    pfad = (r.stdout or "").strip().splitlines()[-1:] or [""]
    if r.returncode != 0 or not pfad[0]:
        raise RuntimeError("Verknüpfung ließ sich nicht anlegen: " + ((r.stderr or r.stdout or "").strip()[:300] or f"Fehlercode {r.returncode}"))
    return pfad[0]
