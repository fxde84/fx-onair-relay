"""Protokoll (Zeile für Zeile, je Tag eine Datei) und Verlauf (Ereignisse als JSON-Zeilen).

Sicherheitsnetz: Webhook-Adressen, Token-Parameter und alle Werte, die aus dem Tresor gelesen wurden,
werden vor dem Schreiben durch „[verborgen]“ ersetzt – auch wenn ein Fehlertext sie enthält.
"""
import json, re, threading, time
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

def aufraeumen(tage=60):
    try:
        for p in pfade.PROTOKOLLE.glob("*.log"):
            if time.time() - p.stat().st_mtime > tage * 86400: p.unlink()
    except OSError: pass
