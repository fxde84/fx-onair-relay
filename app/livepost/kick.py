"""Kick: offizielle API (api.kick.com/public/v1) mit App-Token – Client-ID + Client-Secret einer eigenen Kick-App, keine Anmeldung mit deinem Kick-Konto.

- App-Token über „Client Credentials“ (id.kick.com/oauth/token). Damit lassen sich nur öffentliche Daten lesen – genau das reicht:
  /channels?slug=<kanal> liefert Live-Zustand, Startzeit, Titel und Kategorie.
- Kick meldet Live-Starts nur per Webhook an einen öffentlichen Server – den hat die App nicht (Weg a). Darum: regelmäßig nachfragen.
- Das Client-Secret liegt in der Windows-Anmeldeinformationsverwaltung, das App-Token nur im Arbeitsspeicher.
Stand der Kick-API: 24.11.2026 (docs.kick.com).
"""
import re, threading, time, urllib.parse
from . import abfrager, einstellungen, netz, protokoll, tresor
from .protokoll import LOG

TOKEN_URL = "https://id.kick.com/oauth/token"
API = "https://api.kick.com/public/v1"
FORM = {"Content-Type": "application/x-www-form-urlencoded"}

class ZugangFalsch(abfrager.Dauerhaft):
    """Client-ID/Secret fehlen oder werden abgelehnt: in der Einrichtung korrigieren."""

def _text(a):
    return a.get("message") or a.get("error_description") or a.get("error") or a.get("roh") or str(a)[:200]

def client_id_pruefen(cid):
    cid = str(cid or "").strip()
    if not re.fullmatch(r"[A-Za-z0-9_\-]{10,80}", cid): raise ValueError("Die Client-ID besteht aus Buchstaben und Ziffern (kick.com → Einstellungen → Entwickler → deine App).")
    return cid
def secret_pruefen(s):
    s = str(s or "").strip()
    if s and (len(s) < 10 or " " in s): raise ValueError("Das Client-Secret sieht nicht richtig aus (zu kurz oder mit Leerzeichen).")
    return s
def slug_pruefen(s):
    """Kanalname oder Link (kick.com/name) → name, klein geschrieben."""
    s = str(s or "").strip()
    m = re.match(r"^(?:https?://)?(?:www\.)?kick\.com/([^/?#\s]+)", s, re.I)
    if m: s = m.group(1)
    s = s.lower().lstrip("@")
    if not re.fullmatch(r"[a-z0-9_\-]{2,40}", s): raise ValueError("Kick-Kanal: nur der Name wie in kick.com/<name>, z. B. fxde84.")
    return s

class Token:
    """App-Token im Arbeitsspeicher (ca. 2 Stunden gültig), wird bei Bedarf neu geholt. Thread-sicher."""
    def __init__(self): self.lock = threading.Lock(); self.wert = ""; self.bis = 0
    def vergessen(self):
        with self.lock: self.wert = ""; self.bis = 0
    def holen(self, erzwingen=False):
        with self.lock:
            if not erzwingen and self.wert and time.time() < self.bis - 120: return self.wert
            cid = einstellungen.lesen()["kick"].get("client_id"); sec = tresor.lesen("kick").get("client_secret")
            if not (cid and sec): raise ZugangFalsch("Kick: Client-ID oder Client-Secret fehlt – bitte in der Einrichtung eintragen.")
            s, a, _ = netz.anfrage(TOKEN_URL, "POST", urllib.parse.urlencode({"grant_type": "client_credentials", "client_id": cid, "client_secret": sec}).encode(), FORM)
            if s == 200 and a.get("access_token"):
                protokoll.geheim_merken(a["access_token"])
                self.wert = a["access_token"]; self.bis = time.time() + int(a.get("expires_in") or 3600); return self.wert
            if s in (400, 401, 403): raise ZugangFalsch(f"Kick lehnt Client-ID/Client-Secret ab ({_text(a)}) – bitte prüfen (kick.com → Einstellungen → Entwickler).")
            raise RuntimeError(f"Kick: Anmeldung der App ging nicht ({s}) – {_text(a)}")

TOKEN = Token()

def aufruf(pfad, zweiter=False):
    tok = TOKEN.holen(erzwingen=zweiter)
    s, a, _ = netz.anfrage(API + pfad, kopf={"Authorization": f"Bearer {tok}", "Accept": "application/json"})
    if s == 200: return a
    if s == 401 and not zweiter: return aufruf(pfad, zweiter=True)
    if s == 401: raise ZugangFalsch(f"Kick: App-Token wird nicht angenommen ({_text(a)}).")
    if s == 429: raise abfrager.Pause("Kick: zu viele Anfragen – kurze Pause (2 Min.).", 120)
    raise RuntimeError(f"Kick: Fehler {s} – {_text(a)}")

def kanal(slug):
    """{slug, user_id, titel, spiel, live, start} – Titel/Kategorie sind auch außerhalb eines Streams die zuletzt gesetzten."""
    a = aufruf("/channels?slug=" + urllib.parse.quote(slug))
    d = (a.get("data") or [None])[0]
    if not d: raise RuntimeError(f"Kick: Kanal „{slug}“ nicht gefunden – Schreibweise wie in kick.com/<name>?")
    st = d.get("stream") or {}
    return {"slug": d.get("slug") or slug, "user_id": str(d.get("broadcaster_user_id") or ""), "titel": d.get("stream_title") or "",
            "spiel": (d.get("category") or {}).get("name") or "", "live": bool(st.get("is_live")), "start": st.get("start_time") or ""}

# ---------- Daten für Platzhalter (mit Zwischenspeicher) ----------
_cache = {"zeit": 0, "daten": None}
def daten(frisch=False):
    """{titel, spiel} von Kick, wenn eingerichtet und „Titel und Kategorie von Kick“ an ist – sonst {}."""
    e = einstellungen.lesen()["kick"]
    if not (e.get("an") and e.get("titel_spiel") and e.get("slug") and e.get("client_id")): return {}
    if not frisch and _cache["daten"] is not None and time.time() - _cache["zeit"] < 60: return dict(_cache["daten"])
    try:
        k = kanal(e["slug"]); d = {"titel": k["titel"], "spiel": k["spiel"]}
    except (RuntimeError, netz.Unklar, tresor.TresorFehler) as f:
        LOG.schreiben(f"Kick: Titel/Kategorie nicht abrufbar ({f}) – es gelten die anderen Werte.", "warn"); return {}
    _cache.update(zeit=time.time(), daten=d); return dict(d)

# ---------- Live-Erkennung ----------
class Waechter(abfrager.Abfrager):
    quelle, anzeige = "kick", "Kick"
    def eingerichtet(self, e): return bool(e.get("client_id") and e.get("slug"))
    def konto(self, e): return e.get("slug", "")
    def abfragen(self, e):
        k = kanal(e["slug"])
        _cache.update(zeit=time.time(), daten={"titel": k["titel"], "spiel": k["spiel"]})
        return {"start": k["start"], "titel": k["titel"]} if k["live"] else None
