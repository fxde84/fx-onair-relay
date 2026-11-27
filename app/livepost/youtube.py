"""YouTube: Anmeldung per Gerätecode bei Google, Live-Erkennung durch Nachfragen, Titel des laufenden Streams.

- Jeder Nutzer legt ein eigenes Google-Cloud-Projekt an (Weg a): YouTube Data API v3 aktivieren, OAuth-Client vom Typ
  „Fernseher und Geräte mit begrenzter Eingabe“ (TVs and Limited Input devices) → Client-ID + Clientschlüssel.
- Recht (Scope): nur youtube.readonly (lesen). Die App kann nichts an deinem Kanal ändern.
- Abfrage: liveBroadcasts.list (broadcastStatus=active, broadcastType=all – „all“, damit auch „Jetzt streamen“ zählt).
  Kostet 1 Einheit, Tageskontingent 10.000 → jede Minute = 1.440 Einheiten am Tag.
- Projekt im Status „Testen“: Google lässt die Anmeldung nach 7 Tagen ablaufen. Darum in der Anleitung: „In Produktion“
  stellen (ohne Prüfung durch Google; beim Anmelden kommt dann der Hinweis „App nicht überprüft“ – bei der eigenen App normal).
- Private Streams werden absichtlich nicht gemeldet (sonst ginge ein privater Test-Link hinaus).
Geprüft gegen developers.google.com am 24.11.2026.
"""
import re, threading, time, urllib.parse
from . import abfrager, einstellungen, netz, protokoll, tresor
from .protokoll import LOG

OAUTH = "https://oauth2.googleapis.com"
API = "https://www.googleapis.com/youtube/v3"
SCOPE = "https://www.googleapis.com/auth/youtube.readonly"
GERAET_SEITE = "https://www.google.com/device"
FORM = {"Content-Type": "application/x-www-form-urlencoded"}

class AnmeldungNoetig(abfrager.Dauerhaft):
    """Nicht (mehr) angemeldet: unter Einrichtung neu anmelden."""

def _form(d): return urllib.parse.urlencode(d).encode()
def _text(a):
    e = a.get("error")
    if isinstance(e, dict): return e.get("message") or e.get("status") or str(e)
    return a.get("error_description") or e or a.get("roh") or str(a)[:200]
def _grund(a):
    e = a.get("error")
    if isinstance(e, dict): return ((e.get("errors") or [{}])[0].get("reason") or e.get("status") or "")
    return str(e or a.get("error_code") or "")

def client_id_pruefen(cid):
    cid = str(cid or "").strip()
    if not re.fullmatch(r"[0-9]+-[A-Za-z0-9_]+\.apps\.googleusercontent\.com", cid):
        raise ValueError("Die Client-ID endet auf „.apps.googleusercontent.com“ (Google Cloud → APIs und Dienste → Anmeldedaten).")
    return cid
def secret_pruefen(s):
    s = str(s or "").strip()
    if s and (len(s) < 10 or " " in s): raise ValueError("Der Clientschlüssel sieht nicht richtig aus (zu kurz oder mit Leerzeichen).")
    return s

# ---------- Anmeldung (Gerätecode) ----------
def geraet_start(cid):
    s, a, _ = netz.anfrage(f"{OAUTH}/device/code", "POST", _form({"client_id": cid, "scope": SCOPE}), FORM)
    if s == 200 and a.get("device_code"): return a
    g = _grund(a)
    if g in ("invalid_client", "unauthorized_client"):
        raise RuntimeError("Google kennt diese Client-ID nicht, oder der Client-Typ ist falsch – nötig ist „Fernseher und Geräte mit begrenzter Eingabe“.")
    if g == "invalid_scope": raise RuntimeError("Google lehnt das Recht „YouTube lesen“ ab – ist die YouTube Data API v3 im Projekt aktiviert?")
    if g == "rate_limit_exceeded": raise RuntimeError("Google: zu viele Anmeldeversuche – bitte in ein paar Minuten nochmal.")
    raise RuntimeError(f"Google: Fehler {s} – {_text(a)}")

def geraet_abholen(cid, secret, device_code):
    """None = noch nicht bestätigt, „langsamer“ = Google bittet um längere Abstände, sonst die Token-Antwort."""
    s, a, _ = netz.anfrage(f"{OAUTH}/token", "POST", _form({"client_id": cid, "client_secret": secret, "device_code": device_code,
                                                          "grant_type": "urn:ietf:params:oauth:grant-type:device_code"}), FORM)
    if s == 200 and a.get("access_token"): return a
    g = _grund(a)
    if g == "authorization_pending": return None
    if g == "slow_down": return "langsamer"
    if g == "access_denied": raise RuntimeError("Anmeldung bei Google abgelehnt (auf der Google-Seite „Abbrechen“ gewählt?).")
    if g in ("expired_token", "invalid_grant"): raise RuntimeError("Der Code ist abgelaufen – bitte nochmal „Mit YouTube anmelden“.")
    if g == "invalid_client": raise RuntimeError("Clientschlüssel falsch, oder der Client-Typ ist nicht „Fernseher und Geräte mit begrenzter Eingabe“.")
    if g == "org_internal": raise RuntimeError("Das Google-Projekt ist nur für eine Organisation freigegeben – Zielgruppe auf „Extern“ stellen.")
    raise RuntimeError(f"Google-Anmeldung: {_text(a)}")

def widerrufen(token):
    try: netz.anfrage(f"{OAUTH}/revoke", "POST", _form({"token": token}), FORM)
    except netz.Unklar: pass

class Zugang:
    """Hält ein gültiges Access-Token bereit (ca. 1 Stunde gültig, wird mit dem Refresh-Token erneuert). Thread-sicher."""
    def __init__(self): self.lock = threading.Lock(); self.bis = 0
    def gesetzt(self, expires_in): self.bis = time.time() + int(expires_in or 3600)
    def token(self, erzwingen=False):
        with self.lock:
            e = einstellungen.lesen()["youtube"]
            if not e.get("client_id"): raise AnmeldungNoetig("YouTube: keine Client-ID eingetragen.")
            z = tresor.lesen("youtube")
            if not z.get("refresh_token"): raise AnmeldungNoetig("YouTube: nicht angemeldet.")
            if not erzwingen and z.get("access_token") and time.time() < self.bis - 120: return z["access_token"]
            s, a, _ = netz.anfrage(f"{OAUTH}/token", "POST", _form({"grant_type": "refresh_token", "refresh_token": z["refresh_token"],
                                                                  "client_id": e["client_id"], "client_secret": z.get("client_secret", "")}), FORM)
            if s == 200 and a.get("access_token"):
                tresor.speichern("youtube", {"access_token": a["access_token"], "refresh_token": a.get("refresh_token", "")})
                self.gesetzt(a.get("expires_in")); return a["access_token"]
            if s in (400, 401) and _grund(a) in ("invalid_grant", "invalid_client", "unauthorized_client"):
                raise AnmeldungNoetig("YouTube: Anmeldung abgelaufen oder widerrufen – bitte unter Einrichtung neu anmelden. "
                                      "(Steht dein Google-Projekt noch auf „Testen“, läuft sie nach 7 Tagen ab – siehe Anleitung.)")
            raise RuntimeError(f"YouTube: Erneuern der Anmeldung ging nicht ({s}) – {_text(a)}")

ZUGANG = Zugang()

def aufruf(pfad, zweiter=False, leer_bei_404=False):
    tok = ZUGANG.token(erzwingen=zweiter)
    s, a, _ = netz.anfrage(API + pfad, kopf={"Authorization": f"Bearer {tok}", "Accept": "application/json"})
    if s == 200: return a
    if s == 401 and not zweiter: return aufruf(pfad, zweiter=True, leer_bei_404=leer_bei_404)
    g = _grund(a)
    if s == 404 and leer_bei_404: return {"items": [], "fehlt": g or "notFound"}
    if g in ("quotaExceeded", "dailyLimitExceeded", "rateLimitExceeded", "userRateLimitExceeded"):
        raise abfrager.Pause("YouTube: Kontingent der API verbraucht – nächster Versuch in 30 Minuten (Abstand in der Einrichtung größer stellen).", 1800)
    if g in ("accessNotConfigured", "SERVICE_DISABLED") or "has not been used" in str(_text(a)):
        raise abfrager.Dauerhaft("YouTube: Die „YouTube Data API v3“ ist in deinem Google-Projekt nicht aktiviert – aktivieren, dann „Testen“.")
    if s == 401 or g in ("insufficientPermissions", "forbidden"): raise AnmeldungNoetig(f"YouTube: keine Berechtigung ({_text(a)}) – bitte neu anmelden.")
    raise RuntimeError(f"YouTube: Fehler {s} – {_text(a)}")

def kanal_info():
    a = aufruf("/channels?part=snippet&mine=true")
    it = (a.get("items") or [None])[0]
    if not it: raise RuntimeError("Zu diesem Google-Konto gibt es keinen YouTube-Kanal – bei der Anmeldung das richtige Konto bzw. den Kanal wählen.")
    sn = it.get("snippet") or {}
    return {"id": it.get("id", ""), "name": sn.get("title", ""), "handle": sn.get("customUrl", "")}

def live():
    """Laufender öffentlicher/nicht gelisteter Stream deines Kanals: {id, titel, start, link, privat} oder None."""
    a = aufruf("/liveBroadcasts?part=snippet,status&broadcastStatus=active&broadcastType=all&maxResults=5")
    for it in a.get("items") or []:
        st = it.get("status") or {}; sn = it.get("snippet") or {}
        if st.get("lifeCycleStatus") not in ("live", "liveStarting"): continue
        return {"id": it.get("id", ""), "titel": sn.get("title", ""), "start": sn.get("actualStartTime") or "",
                "link": f"https://www.youtube.com/watch?v={it.get('id', '')}", "privat": st.get("privacyStatus") == "private"}
    return None

def kanal_link(handle, kanal_id):
    """Link, der immer zum aktuellen Stream führt (YouTube leitet /live weiter)."""
    if handle: return f"https://www.youtube.com/{handle if handle.startswith('@') else '@' + handle}/live"
    return f"https://www.youtube.com/channel/{kanal_id}/live" if kanal_id else ""

# ---------- Daten für Platzhalter (mit Zwischenspeicher) ----------
_cache = {"zeit": 0, "daten": None}
def daten(frisch=False):
    """{titel} des laufenden YouTube-Streams, wenn angemeldet und „Titel von YouTube“ an ist – sonst {} (es gelten andere Quellen bzw. deine Werte)."""
    e = einstellungen.lesen()["youtube"]
    if not (e.get("an") and e.get("titel") and e.get("kanal_id")): return {}
    if not frisch and _cache["daten"] is not None and time.time() - _cache["zeit"] < 60: return dict(_cache["daten"])
    try:
        l = live(); d = {"titel": l["titel"]} if l and not l["privat"] else {}
    except (RuntimeError, netz.Unklar, tresor.TresorFehler) as f:
        LOG.schreiben(f"YouTube: Titel nicht abrufbar ({f}) – es gelten die anderen Werte.", "warn"); return {}
    _cache.update(zeit=time.time(), daten=d); return dict(d)

# ---------- Live-Erkennung ----------
class Waechter(abfrager.Abfrager):
    quelle, anzeige = "youtube", "YouTube"
    ids = []   # Video-IDs der zuletzt gesehenen eigenen Streams
    def eingerichtet(self, e): return bool(e.get("client_id") and e.get("kanal_id"))
    def konto(self, e): return e.get("handle") or e.get("kanal_name") or e.get("kanal_id", "")
    def abfragen(self, e):
        l = live()
        if l and l.get("id") and l["id"] not in self.ids: self.ids = (self.ids + [l["id"]])[-20:]   # für videos.py: Stream ≠ Premiere
        _cache.update(zeit=time.time(), daten={"titel": l["titel"]} if l and not l["privat"] else {})   # Ende = Titel sofort vergessen
        if l and l["privat"]:
            if not getattr(self, "privat", False): LOG.schreiben("YouTube: privater Stream läuft – wird absichtlich nicht als Live-Start gemeldet.", "warn")
            self.privat = True; return None
        self.privat = False
        return l
