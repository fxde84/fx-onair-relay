"""Protokoll (Zeile für Zeile, je Tag eine Datei) und Verlauf (Ereignisse als JSON-Zeilen).

Sicherheitsnetz: Webhook-Adressen, Token-Parameter und alle Werte, die aus dem Tresor gelesen wurden,
werden vor dem Schreiben durch „[verborgen]“ ersetzt – auch wenn ein Fehlertext sie enthält.
"""
import json, os, re, threading, time
from . import pfade

MUSTER = re.compile(r"https://(?:\w+\.)?(?:discord|discordapp)\.com/api/webhooks/\S+"
                    r"|(?i:access_token|client_secret|api_key|token|oauth_signature|oauth_token|oauth_consumer_key)=\"?[^\s&\"',]+"
                    r"|(?i:bearer|oauth)\s+[A-Za-z0-9._~+/=%\-\",: ]{8,}")
_bekannt = set()
_bekannt_lock = threading.Lock()

def geheim_merken(*werte):
    """Werte aus dem Tresor: tauchen sie irgendwo auf, werden sie verborgen (mind. 6 Zeichen, sonst zu viele Fehltreffer)."""
    with _bekannt_lock:
        for w in werte:
            if w and len(str(w)) >= 6: _bekannt.add(str(w))

def verbergen(text):
    t = MUSTER.sub("[verborgen]", str(text))
    with _bekannt_lock: werte = sorted(_bekannt, key=len, reverse=True)
    for w in werte:
        if w in t: t = t.replace(w, "[verborgen]")
    return t

class Protokoll:
    def __init__(self): self.zeilen, self.lock, self.nr = [], threading.Lock(), 0
    def schreiben(self, text, art="info"):
        with self.lock:
            datei = []
            for z in verbergen(text).rstrip("\n").split("\n"):
                uhr = time.strftime("%H:%M:%S")
                self.zeilen.append({"n": self.nr, "t": z, "a": art, "z": uhr}); self.nr += 1
                datei.append(f"{uhr} [{art}] {z}")
            del self.zeilen[:-5000]
            try:
                pfade.PROTOKOLLE.mkdir(parents=True, exist_ok=True)
                with open(pfade.PROTOKOLLE / (time.strftime("%Y-%m-%d") + ".log"), "a", encoding="utf-8") as f: f.write("\n".join(datei) + "\n")
            except OSError: pass
    def seit(self, n):
        with self.lock: return [z for z in self.zeilen if z["n"] >= n]
    def leeren(self):
        with self.lock: self.zeilen.clear()   # Nummern laufen weiter, damit die Oberfläche nichts doppelt zeigt

LOG = Protokoll()

_verlauf_lock = threading.Lock()
def verlauf(art, text, ok=True, **mehr):
    """art: start, stop, post, test, einstellung, fehler …"""
    z = {"zeit": time.strftime("%Y-%m-%dT%H:%M:%S"), "art": art, "text": verbergen(text), "ok": bool(ok)}
    for k, v in mehr.items(): z[k] = verbergen(v) if isinstance(v, str) else v
    try:
        with _verlauf_lock, open(pfade.VERLAUF, "a", encoding="utf-8") as f: f.write(json.dumps(z, ensure_ascii=False) + "\n")
    except OSError: pass

def verlauf_lesen(n=300):
    try: zeilen = pfade.VERLAUF.read_text(encoding="utf-8").splitlines()[-int(n):]
    except (OSError, ValueError): return []
    aus = []
    for z in reversed(zeilen):
        try: aus.append(json.loads(z))
        except ValueError: pass
    return aus

AUFBEWAHRUNG_TAGE = 30   # Protokoll, Verlauf und YouTube-Daten (YouTube-Richtlinie III.E.4: höchstens 30 Tage)

def aufraeumen(tage=AUFBEWAHRUNG_TAGE):
    """Protokoll-Dateien und Verlauf-Einträge, die älter als `tage` sind, löschen. Rückgabe: (Dateien, Verlauf-Einträge)."""
    grenze = time.time() - tage * 86400; dateien = eintraege = 0
    try:
        for p in pfade.PROTOKOLLE.glob("*.log"):
            if p.stat().st_mtime < grenze: p.unlink(); dateien += 1
    except OSError: pass
    ab = time.strftime("%Y-%m-%dT%H:%M:%S", time.localtime(grenze))
    with _verlauf_lock:
        try: zeilen = pfade.VERLAUF.read_text(encoding="utf-8").splitlines()
        except (OSError, ValueError): zeilen = []
        bleibt = []
        for z in zeilen:
            try:
                if str(json.loads(z).get("zeit", "")) >= ab: bleibt.append(z)
            except (ValueError, AttributeError): pass   # kaputte Zeile = weg
        eintraege = len(zeilen) - len(bleibt)
        if eintraege:
            try:
                tmp = pfade.VERLAUF.with_suffix(".tmp"); tmp.write_text("".join(z + "\n" for z in bleibt), encoding="utf-8"); os.replace(tmp, pfade.VERLAUF)
            except OSError: pass
    return dateien, eintraege

def alles_loeschen():
    """Knopf „Verlauf und Protokoll löschen“ (Einstellungen): Verlauf, alle Protokoll-Dateien und das Protokoll im Fenster."""
    with _verlauf_lock:
        try: pfade.VERLAUF.unlink(missing_ok=True)
        except OSError: pass
    with LOG.lock:
        try:
            for p in pfade.PROTOKOLLE.glob("*.log"): p.unlink()
        except OSError: pass
    LOG.leeren()
