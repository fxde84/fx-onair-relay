"""Twitch: Anmeldung per Gerätecode (Device Code Flow, öffentlicher Client – kein Client-Secret, kein eigener Server),
Live-Erkennung über EventSub per WebSocket (stream.online / stream.offline), Titel und Kategorie über die Helix-API.

Ablauf der Anmeldung: App holt einen Code → du gibst ihn auf twitch.tv/activate ein → App fragt nach, bis du zugestimmt hast →
Access-Token (ca. 4 h) + Refresh-Token (einmal verwendbar, bei öffentlichen Clients 30 Tage gültig) liegen im Tresor.
Die App braucht KEINE Rechte (Scopes): stream.online/offline und Kanal-Infos sind ohne Rechte lesbar.
Geprüft gegen dev.twitch.tv am 24.11.2026.
"""
import datetime, json, os, threading, time, urllib.parse
from . import einstellungen, netz, tresor, ws
from .protokoll import LOG

ID = "https://id.twitch.tv/oauth2"
HELIX = "https://api.twitch.tv/helix"
WS_URL = os.environ.get("LP_TWITCH_WS") or "wss://eventsub.wss.twitch.tv/ws?keepalive_timeout_seconds=30"
SCOPES = ""   # keine Rechte nötig
FORM = {"Content-Type": "application/x-www-form-urlencoded"}

class AnmeldungNoetig(RuntimeError):
    """Token weg oder Refresh-Token abgelaufen: Nutzer muss sich neu anmelden."""

def _form(d): return urllib.parse.urlencode(d).encode()
def _msg(a): return a.get("message") or a.get("error") or a

def client_id_pruefen(cid):
    cid = str(cid or "").strip()
    if not (20 <= len(cid) <= 40 and cid.isalnum()): raise ValueError("Die Client-ID besteht aus etwa 30 Buchstaben und Ziffern (dev.twitch.tv → Konsole → deine Anwendung).")
    return cid

# ---------- Anmeldung (Gerätecode) ----------
def geraet_start(cid):
    s, a, _ = netz.anfrage(f"{ID}/device", "POST", _form({"client_id": client_id_pruefen(cid), "scopes": SCOPES}), FORM)
    if s == 200 and a.get("device_code"): return a
    if s == 400 and "client" in str(_msg(a)).lower():
        raise RuntimeError(f"Twitch kennt diese Client-ID nicht oder sie ist nicht „Öffentlich“ (Public) – {_msg(a)}")
    raise RuntimeError(f"Twitch: Fehler {s} – {_msg(a)}")

def geraet_abholen(cid, device_code):
    """None = noch nicht bestätigt; sonst Token-Antwort. Wirft bei abgelaufenem/ungültigem Code."""
    s, a, _ = netz.anfrage(f"{ID}/token", "POST", _form({"client_id": cid, "scopes": SCOPES, "device_code": device_code,
                                                          "grant_type": "urn:ietf:params:oauth:grant-type:device_code"}), FORM)
    if s == 200 and a.get("access_token"): return a
    if s == 400 and "authorization_pending" in str(_msg(a)): return None
    if s == 400 and "slow_down" in str(_msg(a)): return "langsamer"
    raise RuntimeError(f"Twitch-Anmeldung: {_msg(a)}")

def pruefen(token):
    """/validate – Pflicht für Apps mit dauerhafter Anmeldung. Rückgabe dict (login, user_id, expires_in) oder None bei 401."""
    s, a, _ = netz.anfrage(f"{ID}/validate", kopf={"Authorization": f"OAuth {token}"})
    if s == 200 and a.get("user_id"): return a
    if s == 401: return None
    raise RuntimeError(f"Twitch: Prüfung fehlgeschlagen ({s}) – {_msg(a)}")

def widerrufen(cid, token):
    try: netz.anfrage(f"{ID}/revoke", "POST", _form({"client_id": cid, "token": token}), FORM)
    except netz.Unklar: pass

class Zugang:
    """Hält ein gültiges Access-Token bereit (prüft stündlich, erneuert bei Bedarf). Thread-sicher."""
    def __init__(self): self.lock = threading.Lock(); self.geprueft_um = 0
    def token(self, erzwingen=False):
        with self.lock:
            e = einstellungen.lesen()["twitch"]
            if not e.get("client_id"): raise AnmeldungNoetig("Twitch: keine Client-ID eingetragen.")
            z = tresor.lesen("twitch")
            if not z.get("access_token"): raise AnmeldungNoetig("Twitch: nicht angemeldet.")
            if not erzwingen and time.time() - self.geprueft_um < 3600: return z["access_token"]
            if not erzwingen:
                info = pruefen(z["access_token"])
                if info and int(info.get("expires_in") or 0) > 300:
                    self.geprueft_um = time.time(); return z["access_token"]
            return self._erneuern(e["client_id"], z)
    def _erneuern(self, cid, z):
        if not z.get("refresh_token"): raise AnmeldungNoetig("Twitch: Anmeldung abgelaufen – bitte neu anmelden.")
        s, a, _ = netz.anfrage(f"{ID}/token", "POST", _form({"grant_type": "refresh_token", "refresh_token": z["refresh_token"], "client_id": cid}), FORM)
        if s == 200 and a.get("access_token"):
            tresor.speichern("twitch", {"access_token": a["access_token"], "refresh_token": a.get("refresh_token") or z["refresh_token"]})
            self.geprueft_um = time.time(); LOG.schreiben("Twitch: Anmeldung erneuert.")
            return a["access_token"]
        if s in (400, 401):
            raise AnmeldungNoetig("Twitch: Anmeldung abgelaufen (Refresh-Token ungültig, z. B. nach 30 Tagen) – bitte unter Einrichtung neu anmelden.")
        raise RuntimeError(f"Twitch: Erneuern ging nicht ({s}) – {_msg(a)}")

ZUGANG = Zugang()

def helix(pfad, methode="GET", daten=None, zweiter=False):
    """Helix-Aufruf mit gültigem Token; bei 401 einmal erneuern und wiederholen."""
    cid = einstellungen.lesen()["twitch"]["client_id"]; tok = ZUGANG.token(erzwingen=zweiter)
    kopf = {"Authorization": f"Bearer {tok}", "Client-Id": cid}
    if daten is not None: kopf["Content-Type"] = "application/json"
    s, a, _ = netz.anfrage(HELIX + pfad, methode, json.dumps(daten).encode() if daten is not None else None, kopf)
    if s == 401 and not zweiter: return helix(pfad, methode, daten, zweiter=True)
    return s, a

def kanal(user_id):
    """Titel und Kategorie (auch außerhalb eines Streams: zuletzt gesetzte Werte)."""
    s, a = helix(f"/channels?broadcaster_id={urllib.parse.quote(str(user_id))}")
    d = (a.get("data") or [{}])[0] if s == 200 else None
    if d is None: raise RuntimeError(f"Twitch: Kanal-Infos nicht lesbar ({s}) – {_msg(a)}")
    return {"titel": d.get("title") or "", "spiel": d.get("game_name") or "", "login": d.get("broadcaster_login") or ""}

def stream(user_id):
    """Läuft gerade ein Stream? Rückgabe None oder {started_at, titel, spiel}."""
    s, a = helix(f"/streams?user_id={urllib.parse.quote(str(user_id))}")
    if s != 200: raise RuntimeError(f"Twitch: Stream-Stand nicht lesbar ({s}) – {_msg(a)}")
    d = (a.get("data") or [None])[0]
    if not d or d.get("type") != "live": return None
    return {"started_at": d.get("started_at"), "titel": d.get("title") or "", "spiel": d.get("game_name") or ""}

def sekunden_seit(iso):
    try: return max(0.0, (datetime.datetime.now(datetime.timezone.utc) - datetime.datetime.fromisoformat(str(iso).replace("Z", "+00:00"))).total_seconds())
    except (TypeError, ValueError): return 0.0

# ---------- Daten für Platzhalter (mit Zwischenspeicher) ----------
_cache = {"zeit": 0, "daten": None}
def daten(frisch=False):
    """{titel, spiel} von Twitch, wenn angemeldet und „Titel und Kategorie von Twitch“ an ist – sonst {}. Fehler -> {} (Vorlage nimmt die eigenen Werte)."""
    e = einstellungen.lesen()["twitch"]
    if not (e.get("an") and e.get("titel_spiel") and e.get("user_id")): return {}
    if not frisch and _cache["daten"] is not None and time.time() - _cache["zeit"] < 60: return dict(_cache["daten"])
    try:
        k = kanal(e["user_id"]); d = {"titel": k["titel"], "spiel": k["spiel"]}
    except (RuntimeError, AnmeldungNoetig, netz.Unklar, tresor.TresorFehler) as f:
        LOG.schreiben(f"Twitch: Titel/Kategorie nicht abrufbar ({f}) – es gelten die eigenen Werte.", "warn"); return {}
    _cache.update(zeit=time.time(), daten=d); return dict(d)

# ---------- Live-Erkennung (EventSub über WebSocket) ----------
class Waechter(threading.Thread):
    def __init__(self, melden):
        super().__init__(daemon=True, name="Twitch")
        self.melden = melden
        self.zustand = {"verbunden": False, "text": "nicht eingerichtet", "live": False, "dauerhaft": False}
        self.weck = threading.Event(); self.halt = False
    def neu_verbinden(self): self.zustand["dauerhaft"] = False; self.weck.set()
    def _setzen(self, **k): self.zustand.update(k)
    def _abonnieren(self, sid, uid):
        for typ in ("stream.online", "stream.offline"):
            s, a = helix("/eventsub/subscriptions", "POST", {"type": typ, "version": "1", "condition": {"broadcaster_user_id": uid},
                                                              "transport": {"method": "websocket", "session_id": sid}})
            if s not in (202, 409): raise RuntimeError(f"Twitch: Abo {typ} ging nicht ({s}) – {_msg(a)}")
    def _ein_lauf(self, e):
        uid = e["user_id"]; url = WS_URL; w = ws.WebSocket(url, timeout=15); alt = None
        try:
            welcome = json.loads(w.recv(15) or "{}")
            if welcome.get("metadata", {}).get("message_type") != "session_welcome": raise RuntimeError("Twitch: keine Begrüßung vom EventSub-Server")
            sess = welcome["payload"]["session"]; ka = int(sess.get("keepalive_timeout_seconds") or 30)
            self._abonnieren(sess["id"], uid)
            self._setzen(verbunden=True, text=f"verbunden mit Twitch ({e.get('login') or uid})", dauerhaft=False)
            LOG.schreiben(f"Twitch: Live-Erkennung verbunden ({e.get('login') or uid})", "ok")
            st = stream(uid)   # läuft schon?
            if st:
                self._setzen(live=True); self.melden("laeuft_schon", dauer=sekunden_seit(st["started_at"]), quelle="twitch")
            else: self._setzen(live=False)
            letzte = time.time(); lebt = time.time(); validiert = time.time()
            while not self.halt and not self.weck.is_set():
                roh = w.recv(1.0)
                if self.zustand["live"] and time.time() - lebt > 30: lebt = time.time(); self.melden("lebt", quelle="twitch")
                if time.time() - validiert > 3600: validiert = time.time(); ZUGANG.token()
                if roh is None:
                    if time.time() - letzte > ka + 5: raise ws.Geschlossen(4005, "kein Keepalive von Twitch")
                    continue
                letzte = time.time(); m = json.loads(roh); art = m.get("metadata", {}).get("message_type")
                if art == "notification":
                    typ = m["metadata"].get("subscription_type"); ev = m.get("payload", {}).get("event") or {}
                    if typ == "stream.online":
                        self._setzen(live=True); self.melden("start", dauer=sekunden_seit(ev.get("started_at")), quelle="twitch")
                    elif typ == "stream.offline":
                        self._setzen(live=False); self.melden("stop", quelle="twitch")
                elif art == "session_reconnect":
                    neu = ws.WebSocket(m["payload"]["session"]["reconnect_url"], timeout=15)
                    wm = json.loads(neu.recv(15) or "{}")
                    if wm.get("metadata", {}).get("message_type") != "session_welcome": neu.close(); raise RuntimeError("Twitch: Umzug ohne Begrüßung")
                    alt, w = w, neu; alt.close(); letzte = time.time()
                    LOG.schreiben("Twitch: Verbindung umgezogen (Twitch-Wartung), Abos bleiben.")
                elif art == "revocation":
                    raise AnmeldungNoetig(f"Twitch hat das Abo beendet ({m.get('payload', {}).get('subscription', {}).get('status')}) – bitte neu anmelden.")
        finally:
            w.close()
    def run(self):
        pause = 5
        while not self.halt:
            e = einstellungen.lesen()["twitch"]
            if not (e.get("an") and e.get("erkennung") and e.get("user_id") and e.get("client_id")):
                self._setzen(verbunden=False, live=False, text="aus" if e.get("user_id") else "nicht eingerichtet")
                self.weck.wait(5); self.weck.clear(); continue
            if self.zustand["dauerhaft"]: self.weck.wait(30); self.weck.clear(); continue
            try:
                self._ein_lauf(e); pause = 5
            except AnmeldungNoetig as f:
                self._setzen(verbunden=False, text=str(f), dauerhaft=True); LOG.schreiben(str(f), "fehler")
            except (ws.Geschlossen, OSError, ValueError, RuntimeError, netz.Unklar, tresor.TresorFehler) as f:
                if self.zustand["verbunden"] or self.zustand["text"] != str(f): LOG.schreiben(f"Twitch: {f} – neuer Versuch gleich.", "warn")
                self._setzen(verbunden=False, text=f"getrennt – neuer Versuch läuft ({f})")
            if self.weck.is_set(): self.weck.clear(); continue
            self.weck.wait(pause); self.weck.clear(); pause = min(60, pause * 2)
