"""Update-Suche (GitHub Releases) und Versionsverlauf (versionen.md).

Suchen: GET api.github.com/repos/<REPO>/releases/latest – nur lesen, ohne Anmeldung, einmal täglich (abschaltbar).
  Kein Release oder privates Repo = 404 = „noch keine Version veröffentlicht“. Fehler landen nur im Protokoll.
Installieren (nur die installierte .exe, nur auf Knopfdruck): Setup und SHA256SUMS.txt aus genau diesem Release laden,
  Prüfsumme vergleichen, Setup starten, App beenden. Downloads nur von github.com/<REPO>/releases/download/<tag>/.
  Portable Version und Python-Fassung: nur Link zur Download-Seite.
„Neu in dieser Version“: start_merken() merkt beim Start, ob die Version seit dem letzten Start gewechselt hat.
"""
import os, re, subprocess, sys, threading, time
from . import einstellungen, netz, pfade
from .protokoll import LOG

REPO = "fxde84/fxde84-live-posting"
API = f"https://api.github.com/repos/{REPO}/releases/latest"
SEITE = f"https://github.com/{REPO}/releases/latest"
SETUP, ZIP, SUMMEN = "FXDE84-Live-Posting-Setup.exe", "FXDE84-Live-Posting-portable.zip", "SHA256SUMS.txt"
MAX_SETUP = 300 * 1024 * 1024
VERLAUF = pfade.RESSOURCEN / "versionen.md"
ORDNER = pfade.DATEN / "update"          # heruntergeladener Installer (wird bei der täglichen Pflege gelöscht)

STAND = {"status": "", "zeit": "", "neu": "", "seite": SEITE, "notizen": "", "fehler": ""}   # status: ""/aktuell/keine/neu/fehler
LADEN = {"status": "", "text": "", "prozent": None}                                             # status: ""/laedt/startet/fehler
_DATEIEN = {}                     # Dateien des neuen Release: name -> url (nur intern)
_NEU_SEIT = [None]                # alte Version, wenn die App seit dem letzten Start aktualisiert wurde
_lock = threading.Lock()


def tupel(v):
    """„v1.2.3“ / „1.2.3“ -> (1, 2, 3); alles andere (auch Vorabversionen wie 1.2.3-beta) -> None."""
    m = re.fullmatch(r"v?(\d{1,4})\.(\d{1,4})\.(\d{1,4})", str(v or "").strip())
    return tuple(int(x) for x in m.groups()) if m else None

def art():
    """installiert (.exe mit Installer) / portabel (.exe aus der ZIP) / quelle (Python-Fassung)."""
    a = os.environ.get("LP_UPDATE_ART")            # nur für Tests
    if a in ("installiert", "portabel", "quelle"): return a
    if not pfade.GEFROREN: return "quelle"
    return "portabel" if pfade.PORTABEL else "installiert"

def an():
    return bool(einstellungen.lesen()["updates"]["pruefen"])


# ---------- Versionsverlauf ----------
_KOPF = re.compile(r"^##\s+(\d+\.\d+\.\d+)\s+[–-]\s+(\d{2}\.\d{2}\.\d{4})\s*$")
def verlauf_lesen(text=None):
    """versionen.md -> [{"version", "datum", "punkte": [...]}], neueste zuerst (Reihenfolge der Datei).
    Nur Überschriften „## x.y.z – TT.MM.JJJJ“ und Spiegelstriche „- …“ zählen; eingerückte Zeilen setzen den Punkt fort."""
    if text is None:
        try: text = VERLAUF.read_text(encoding="utf-8")
        except OSError: return []
    aus = []
    for z in text.splitlines():
        m = _KOPF.match(z)
        if m: aus.append({"version": m.group(1), "datum": m.group(2), "punkte": []}); continue
        if not aus: continue
        if z.startswith("- "): aus[-1]["punkte"].append(z[2:].strip())
        elif z.startswith("  ") and z.strip() and aus[-1]["punkte"]: aus[-1]["punkte"][-1] += " " + z.strip()
    return aus

def start_merken():
    """Beim Start: Version merken. Gab es schon Einstellungen und war die gemerkte Version eine andere, wird
    „Neu in dieser Version“ einmal angezeigt (Neuinstallation: nein)."""
    schon_da = pfade.EINST.is_file()
    alt = einstellungen.lesen().get("version_gesehen", "")
    if alt == pfade.VERSION: return
    einstellungen.aendern(lambda d: d.update(version_gesehen=pfade.VERSION))
    if schon_da:
        _NEU_SEIT[0] = alt
        LOG.schreiben(f"Aktualisiert auf Version {pfade.VERSION}" + (f" (vorher {alt})." if alt else "."), "ok")

def neu_seit_abholen():
    """Versionen für „Neu in dieser Version“ (nur einmal je Start). Ohne bekannte alte Version: nur die aktuelle."""
    alt, _NEU_SEIT[0] = _NEU_SEIT[0], None
    if alt is None: return []
    jetzt, vorher = tupel(pfade.VERSION), tupel(alt)
    if not vorher: return [pfade.VERSION]
    if vorher > jetzt: return []
    return [e["version"] for e in verlauf_lesen() if vorher < tupel(e["version"]) <= jetzt][:20]


# ---------- Suchen ----------
def _setzen(status, **k):
    with _lock:
        STAND.update({"status": status, "zeit": time.strftime("%d.%m.%Y %H:%M"), "fehler": "", **k})
        if status != "neu": STAND.update(neu="", notizen="", seite=SEITE); _DATEIEN.clear()
    return status_fuer_ui()

def pruefen():
    """Fragt GitHub nach der neuesten Version. Netz- und Serverfehler landen nur im Protokoll."""
    try: st, j, _ = netz.anfrage(API, kopf={"Accept": "application/vnd.github+json"}, timeout=20)
    except netz.Unklar as f:
        LOG.schreiben(f"Update-Suche: GitHub nicht erreichbar ({f}).", "warn"); return _setzen("fehler", fehler="GitHub nicht erreichbar.")
    if st == 404: return _setzen("keine")
    if st != 200 or not isinstance(j, dict):
        LOG.schreiben(f"Update-Suche: GitHub antwortet mit Status {st}.", "warn"); return _setzen("fehler", fehler=f"GitHub antwortet mit Status {st}.")
    if j.get("draft") or j.get("prerelease"): return _setzen("aktuell")   # Vorabversionen zählen nicht (liefert „latest“ ohnehin nicht)
    tag = str(j.get("tag_name") or ""); v = tupel(tag)
    if not v:
        LOG.schreiben(f"Update-Suche: unbekannte Versionsangabe „{tag[:40]}“.", "warn"); return _setzen("fehler", fehler="Unbekannte Versionsangabe bei GitHub.")
    if v <= tupel(pfade.VERSION): return _setzen("aktuell")
    neu = ".".join(map(str, v))
    seite = str(j.get("html_url") or "")
    if not seite.startswith(f"https://github.com/{REPO}/releases/tag/"): seite = SEITE
    praefix = f"https://github.com/{REPO}/releases/download/{tag}/"
    dateien = {}
    for a in j.get("assets") or []:
        if isinstance(a, dict) and a.get("name") in (SETUP, ZIP, SUMMEN) and a.get("browser_download_url") == praefix + a["name"]:
            dateien[a["name"]] = a["browser_download_url"]
    schon = STAND["status"] == "neu" and STAND["neu"] == neu
    _setzen("neu", neu=neu, seite=seite, notizen=str(j.get("body") or "")[:20000])
    with _lock: _DATEIEN.clear(); _DATEIEN.update(dateien)
    if not schon: LOG.schreiben(f"Update verfügbar: Version {neu} (installiert: {pfade.VERSION}). Klick auf die Versionsnummer rechts oben.", "ok")
    return status_fuer_ui()

def status_fuer_ui():
    with _lock:
        return {**STAND, "version": pfade.VERSION, "art": art(), "an": an(), "laden": dict(LADEN),
                "installieren": not pfade.TESTPROFIL and art() == "installiert" and STAND["status"] == "neu" and SETUP in _DATEIEN and SUMMEN in _DATEIEN}


# ---------- Herunterladen und installieren ----------
def summe_fuer(text, name):
    """SHA256SUMS.txt (Format von sha256sum: „<64 hex>  <name>“, auch „*<name>“) -> Prüfsumme in Kleinbuchstaben oder None."""
    for z in text.splitlines():
        m = re.fullmatch(r"\s*([0-9a-fA-F]{64})\s+\*?(.+?)\s*", z)
        if m and m.group(2) == name: return m.group(1).lower()
    return None

def installieren(beenden):
    """Startet Download + Prüfung + Installer im Hintergrund. beenden(): beendet die App, sobald der Installer läuft."""
    with _lock:
        if pfade.TESTPROFIL: raise ValueError("Update installieren: Im Testprofil gesperrt – das würde deine echte App ändern. Bitte in der normalen App installieren.")
        if LADEN["status"] in ("laedt", "startet"): raise ValueError("Das Update wird schon geladen.")
        if art() != "installiert":
            raise ValueError("Automatisch installieren geht nur mit der installierten Version. Bitte die Download-Seite öffnen.")
        if STAND["status"] != "neu" or SETUP not in _DATEIEN or SUMMEN not in _DATEIEN:
            raise ValueError("Für diese Version gibt es keinen Installer zum Herunterladen. Bitte die Download-Seite öffnen.")
        urls = dict(_DATEIEN); neu = STAND["neu"]
        LADEN.update(status="laedt", text="Lade die Prüfsummen …", prozent=None)
    threading.Thread(target=_laden, args=(urls, neu, beenden), daemon=True, name="Update").start()
    return status_fuer_ui()

def _laden(urls, neu, beenden):
    ziel = ORDNER / SETUP
    try:
        st, roh = netz.herunterladen(urls[SUMMEN], max_bytes=64 * 1024)
        if st != 200: raise RuntimeError(f"Die Prüfsummen ließen sich nicht laden (Status {st}).")
        soll = summe_fuer(roh.decode("utf-8", "replace"), SETUP)
        if not soll: raise RuntimeError(f"In {SUMMEN} fehlt der Eintrag für {SETUP}.")
        LADEN.update(text="Lade den Installer …", prozent=0)
        def fortschritt(n, gesamt): LADEN.update(prozent=min(99, n * 100 // gesamt) if gesamt else None, text=f"Lade den Installer … {n // (1024 * 1024)} MB")
        ist = netz.datei_laden(urls[SETUP], ziel, MAX_SETUP, fortschritt)
        if ist != soll:
            ziel.unlink(missing_ok=True)
            raise RuntimeError("Die Prüfsumme stimmt nicht – der Download wurde verworfen. Bitte später nochmal oder über die Download-Seite.")
        LOG.schreiben(f"Update {neu}: Installer geladen, Prüfsumme stimmt. Installer startet, die App beendet sich.", "ok")
        LADEN.update(status="startet", text="Prüfsumme stimmt. Der Installer startet, die App beendet sich gleich.", prozent=100)
        _starten(ziel)
        time.sleep(2)    # Oberfläche kann den Text noch zeigen
        beenden()
    except (RuntimeError, OSError, netz.Unklar) as f:
        LADEN.update(status="fehler", text=str(f), prozent=None); LOG.schreiben(f"Update: {f}", "fehler")

def _starten(pfad):
    s = os.environ.get("LP_UPDATE_STARTER")        # nur für Tests: Attrappe statt echtem Installer
    if s: subprocess.Popen([sys.executable, s, str(pfad)], start_new_session=True); return
    if not hasattr(os, "startfile"): raise RuntimeError("Den Installer starten kann die App nur unter Windows.")
    os.startfile(str(pfad))   # ShellExecute: Windows fragt nach Administratorrechten, falls der Installer sie braucht

def aufraeumen():
    """Alten Installer löschen (bei der täglichen Pflege; das Update ist dann längst installiert oder verworfen)."""
    if LADEN["status"] in ("laedt", "startet") or not ORDNER.is_dir(): return 0
    n = 0
    for p in ORDNER.iterdir():
        try:
            if p.is_file(): p.unlink(); n += 1
        except OSError: pass
    return n
