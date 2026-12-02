"""YouTube: Anmeldung im Browser bei Google, Live-Erkennung durch Nachfragen, Titel des laufenden Streams.

- Jeder Nutzer legt ein eigenes Google-Projekt an (Weg a): YouTube Data API v3 aktivieren, Zielgruppe „Extern“ und
  „In Produktion“, Client-Typ „Desktopanwendung“ → Client-ID + Clientschlüssel. Beim Anmelden zeigt Google die Warnseite
  „nicht überprüft“ (normal bei der eigenen App). Der „persönliche Modus“ von Google scheitert bei Brand-Kanälen
  (403 client_user_mismatch, am PC geprüft 02.12.2026) und wird darum nicht empfohlen.
- Anmeldung (ab 0.7.0): OAuth 2.0 für Desktop-Apps – Browser öffnet die Google-Seite, Google schickt den Browser danach an
  http://127.0.0.1:<freier Port>/ zurück, dort wartet die App kurz (nur auf diesem PC erreichbar). PKCE (S256) und ein
  Zufallswert „state“ schützen die Anmeldung. Der frühere Gerätecode-Weg (Client-Typ „Fernseher“) ist entfernt; bestehende
  Anmeldungen laufen weiter, neu anmelden geht nur mit einem Client vom Typ „Desktopanwendung“.
- Recht (Scope): nur youtube.readonly (lesen). Die App kann nichts an deinem Kanal ändern.
- Abfrage: liveBroadcasts.list (broadcastStatus=active, broadcastType=all – „all“, damit auch „Jetzt streamen“ zählt).
  Kostet 1 Einheit, Tageskontingent 10.000 → jede Minute = 1.440 Einheiten am Tag.
- Zielgruppe „Extern“ im Status „Testen“: Google lässt die Anmeldung nach 7 Tagen ablaufen – darum „In Produktion“.
- Private Streams werden absichtlich nicht gemeldet (sonst ginge ein privater Test-Link hinaus).
Geprüft gegen developers.google.com / support.google.com am 24.11. und 01.12.2026.
"""
import base64, hashlib, html, http.server, os, re, secrets, threading, time, urllib.parse
from . import abfrager, einstellungen, netz, protokoll, tresor
from .protokoll import LOG

OAUTH = "https://oauth2.googleapis.com"
API = "https://www.googleapis.com/youtube/v3"
SCOPE = "https://www.googleapis.com/auth/youtube.readonly"
AUTH = "https://accounts.google.com/o/oauth2/v2/auth"
WARTEN_SEK = int(os.environ.get("LP_YT_ANMELDUNG_SEK", "600"))   # so lange wartet die App auf die Bestätigung im Browser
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
        raise ValueError("Die Client-ID endet auf „.apps.googleusercontent.com“ (Google Auth Platform → Clients).")
    return cid
def secret_pruefen(s):
    s = str(s or "").strip()
    if s and (len(s) < 10 or " " in s): raise ValueError("Der Clientschlüssel sieht nicht richtig aus (zu kurz oder mit Leerzeichen).")
    return s

# ---------- Anmeldung im Browser (OAuth 2.0 für Desktop-Apps: Loopback + PKCE) ----------
SEITE = """<!doctype html><html lang="de"><meta charset="utf-8"><title>FXDE84 Live-Posting</title>
<body style="font-family:Segoe UI,Arial,sans-serif;background:#1b1d23;color:#eee;padding:40px"><h2>FXDE84 Live-Posting</h2><p>{text}</p></body></html>"""

def token_holen(cid, secret, code, verifier, redirect):
    s, a, _ = netz.anfrage(f"{OAUTH}/token", "POST", _form({"client_id": cid, "client_secret": secret, "code": code, "code_verifier": verifier,
                                                          "grant_type": "authorization_code", "redirect_uri": redirect}), FORM)
    if s == 200 and a.get("access_token"): return a
    g = _grund(a)
    if g in ("invalid_client", "unauthorized_client"): raise RuntimeError("Google: Clientschlüssel falsch, oder der Client ist nicht vom Typ „Desktopanwendung“.")
    if g == "invalid_grant": raise RuntimeError("Google: Die Bestätigung war ungültig oder zu alt – bitte nochmal „Im Browser anmelden“.")
    if g == "org_internal": raise RuntimeError("Das Google-Projekt ist nur für eine Organisation freigegeben – Zielgruppe prüfen.")
    raise RuntimeError(f"Google-Anmeldung: Fehler {s} – {_text(a)}")

class BrowserAnmeldung:
    """Eine laufende Anmeldung: kleiner Empfänger auf 127.0.0.1 (nur dieser PC), der Googles Rücksprung annimmt.
    fertig(antwort) wird mit der Token-Antwort aufgerufen und liefert den Text für die Browserseite; Fehler → fehler(text)."""
    def __init__(self, cid, secret, fertig, fehler):
        self.cid, self.secret, self.fertig, self.fehler = cid, secret, fertig, fehler
        self.verifier = secrets.token_urlsafe(64)   # 86 Zeichen (erlaubt: 43–128)
        challenge = base64.urlsafe_b64encode(hashlib.sha256(self.verifier.encode()).digest()).rstrip(b"=").decode()
        self.state = secrets.token_urlsafe(24); self.erledigt = False; anm = self
        class Empfang(http.server.BaseHTTPRequestHandler):
            def log_message(self, *a): pass      # nichts auf die Konsole (die Adresse enthält den Einmal-Code)
            def do_GET(self):
                u = urllib.parse.urlsplit(self.path); q = dict(urllib.parse.parse_qsl(u.query))
                if u.path != "/" or not ("code" in q or "error" in q): return self._seite(404, "Hier gibt es nichts.")
                if anm.erledigt: return self._seite(200, "Diese Anmeldung ist schon abgeschlossen. Du kannst das Fenster schließen.")
                if not secrets.compare_digest(q.get("state", ""), anm.state):
                    return self._seite(400, "Diese Antwort gehört nicht zu der Anmeldung, die die App gestartet hat. Bitte in der App nochmal „Im Browser anmelden“.")
                anm.erledigt = True
                if "error" in q:
                    t = ("Anmeldung abgelehnt (auf der Google-Seite abgebrochen)." if q["error"] == "access_denied" else f"Google meldet einen Fehler: {q['error']}")
                    anm.fehler(t); self._seite(200, t + " Du kannst das Fenster schließen."); return anm.schliessen()
                try:
                    r = token_holen(anm.cid, anm.secret, q["code"], anm.verifier, anm.redirect)
                    text = anm.fertig(r)
                    self._seite(200, f"✔ {text} Du kannst dieses Fenster schließen und zur App zurückkehren.")
                except Exception as f:
                    anm.fehler(str(f)); self._seite(200, f"✖ {f}")
                anm.schliessen()
            def _seite(self, code, text):
                d = SEITE.format(text=html.escape(text)).encode()
                self.send_response(code); self.send_header("Content-Type", "text/html; charset=utf-8"); self.send_header("Content-Length", str(len(d)))
                self.send_header("Cache-Control", "no-store"); self.end_headers(); self.wfile.write(d)
        self.server = http.server.HTTPServer(("127.0.0.1", 0), Empfang)
        self.redirect = f"http://127.0.0.1:{self.server.server_address[1]}/"
        self.adresse = AUTH + "?" + urllib.parse.urlencode({"client_id": cid, "redirect_uri": self.redirect, "response_type": "code", "scope": SCOPE,
                                                            "code_challenge": challenge, "code_challenge_method": "S256", "state": self.state,
                                                            "access_type": "offline", "prompt": "consent"})
        self.ende = time.time() + WARTEN_SEK
        threading.Thread(target=self.server.serve_forever, kwargs={"poll_interval": 0.3}, daemon=True, name="YouTube-Anmeldung").start()
        threading.Thread(target=self._wache, daemon=True, name="YouTube-Anmeldung-Zeit").start()
    def _wache(self):
        while not self.erledigt and time.time() < self.ende: time.sleep(0.5)
        if not self.erledigt:
            self.erledigt = True; self.fehler("Keine Bestätigung im Browser – die Anmeldung ist abgelaufen. Bitte nochmal „Im Browser anmelden“.", abgelaufen=True)
            self.schliessen()
    def schliessen(self):
        self.erledigt = True
        threading.Thread(target=self._zu, daemon=True).start()   # nicht im Empfangs-Thread selbst warten
    def _zu(self):
        try: self.server.shutdown(); self.server.server_close()
        except Exception: pass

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
                                      "(Steht dein Google-Projekt noch auf „Testen“, läuft sie nach 7 Tagen ab – unter „Zielgruppe“ auf „In Produktion“ stellen.)")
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
