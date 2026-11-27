"""Live-Erkennung über OBS-WebSocket (Protokoll v5, in OBS ab Version 28 eingebaut, Standard-Port 4455).

OBS meldet „StreamStateChanged“ mit outputState OBS_WEBSOCKET_OUTPUT_STARTED / …_STOPPED – egal ob Twitch, YouTube oder Kick.
Beim Verbinden fragt die App „GetStreamStatus“ ab: Läuft der Stream schon, entscheidet ablauf.py, ob noch gepostet wird.
Die App steuert OBS nicht, sie hört nur zu (abonniert nur die Ereignis-Gruppe „Outputs“).
"""
import base64, hashlib, json, threading, time, uuid
from . import einstellungen, tresor, ws
from .protokoll import LOG

OUTPUTS = 1 << 6                        # EventSubscription::Outputs
FEHLER_CODES = {4009: "Das OBS-WebSocket-Passwort stimmt nicht.", 4010: "Diese OBS-Version spricht ein anderes Protokoll (OBS 28 oder neuer nötig).",
                4011: "OBS hat die Verbindung beendet."}

def auth_text(passwort, salt, challenge):
    geheim = base64.b64encode(hashlib.sha256((passwort + salt).encode()).digest()).decode()
    return base64.b64encode(hashlib.sha256((geheim + challenge).encode()).digest()).decode()

class ObsFehler(RuntimeError):
    def __init__(self, text, dauerhaft=False): super().__init__(text); self.dauerhaft = dauerhaft

def verbinden(host, port, passwort, timeout=8):
    """Verbindung + Anmeldung. Rückgabe (ws, hello-Daten). Wirft ObsFehler mit verständlichem Text."""
    try: w = ws.WebSocket(f"ws://{host}:{int(port)}", timeout=timeout)
    except ConnectionRefusedError:
        raise ObsFehler("OBS antwortet nicht. Läuft OBS? Ist in OBS unter Werkzeuge → WebSocket-Servereinstellungen der Server aktiviert?")
    except (OSError, ValueError) as e:
        raise ObsFehler(f"Keine Verbindung zu OBS ({host}:{port}): {e}")
    try:
        roh = w.recv(timeout)
        if roh is None: raise ObsFehler("OBS hat sich nicht gemeldet (keine Begrüßung).")
        hello = json.loads(roh)
        if hello.get("op") != 0: raise ObsFehler("Unerwartete Antwort – ist das wirklich der OBS-WebSocket-Port?")
        d = hello.get("d") or {}
        ident = {"rpcVersion": 1, "eventSubscriptions": OUTPUTS}
        if d.get("authentication"):
            if not passwort: raise ObsFehler("OBS verlangt ein Passwort. Bitte im Einrichtungs-Assistenten unter „OBS“ eintragen.", True)
            ident["authentication"] = auth_text(passwort, d["authentication"]["salt"], d["authentication"]["challenge"])
        w.send(json.dumps({"op": 1, "d": ident}))
        roh = w.recv(timeout)
        if roh is None: raise ObsFehler("OBS hat die Anmeldung nicht bestätigt.")
        if json.loads(roh).get("op") != 2: raise ObsFehler("OBS hat die Anmeldung nicht bestätigt.")
        return w, d
    except ws.Geschlossen as e:
        w.close()
        raise ObsFehler(FEHLER_CODES.get(e.code, f"OBS hat die Verbindung beendet (Code {e.code})."), e.code in (4009, 4010))
    except ObsFehler:
        w.close(); raise
    except (OSError, ValueError) as e:
        w.close(); raise ObsFehler(f"Fehler bei der Anmeldung an OBS: {e}")

def anfrage(w, typ, daten=None, timeout=8):
    rid = uuid.uuid4().hex
    w.send(json.dumps({"op": 6, "d": {"requestType": typ, "requestId": rid, **({"requestData": daten} if daten else {})}}))
    ende = time.time() + timeout; ereignisse = []
    while time.time() < ende:
        roh = w.recv(max(0.1, ende - time.time()))
        if roh is None: continue
        m = json.loads(roh)
        if m.get("op") == 7 and m["d"].get("requestId") == rid:
            st = m["d"].get("requestStatus") or {}
            if not st.get("result"): raise ObsFehler(f"OBS: {typ} ging nicht ({st.get('comment') or st.get('code')})")
            return m["d"].get("responseData") or {}, ereignisse
        if m.get("op") == 5: ereignisse.append(m["d"])
    raise ObsFehler(f"OBS hat auf {typ} nicht geantwortet.")

def einmal_testen(host, port, passwort):
    """Für den Assistenten: verbinden, anmelden, Version und Stream-Stand abfragen. Rückgabe Text."""
    w, hello = verbinden(host, port, passwort)
    try:
        v, _ = anfrage(w, "GetVersion")
        s, _ = anfrage(w, "GetStreamStatus")
        return f"OBS {v.get('obsVersion', '?')}, WebSocket {v.get('obsWebSocketVersion', '?')} – Stream {'läuft gerade' if s.get('outputActive') else 'ist aus'}"
    finally: w.close()

class Waechter(threading.Thread):
    """Hält die Verbindung zu OBS, meldet Start/Stop an ablauf. Verbindet bei Fehlern alle 5–30 s neu."""
    def __init__(self, melden):
        super().__init__(daemon=True, name="OBS")
        self.melden = melden                       # melden(art, **daten): art = "start" | "stop" | "laeuft_schon"
        self.zustand = {"verbunden": False, "text": "noch nicht verbunden", "seit": None, "live": False, "dauerhaft": False}
        self.weck = threading.Event(); self.halt = False; self.w = None
    def neu_verbinden(self):
        self.zustand["dauerhaft"] = False
        self.weck.set()   # die Schleife merkt es binnen 1 s, schließt selbst und verbindet neu
    def _setzen(self, **k): self.zustand.update(k)
    def run(self):
        pause = 5
        while not self.halt:
            e = einstellungen.lesen()["obs"]
            if not e.get("an"):
                self._setzen(verbunden=False, text="ausgeschaltet (Einstellungen)", live=False); self.weck.wait(5); self.weck.clear(); continue
            if self.zustand["dauerhaft"]:
                self.weck.wait(30); self.weck.clear(); continue      # falsches Passwort: erst nach Änderung neu versuchen
            try:
                pw = tresor.lesen("obs").get("passwort", "")
                self.w, _ = verbinden(e["host"], e["port"], pw)
                daten, ereignisse = anfrage(self.w, "GetStreamStatus")
                self._setzen(verbunden=True, text=f"verbunden mit OBS ({e['host']}:{e['port']})", seit=time.time(), dauerhaft=False)
                LOG.schreiben(f"OBS: verbunden ({e['host']}:{e['port']})", "ok"); pause = 5
                if daten.get("outputActive"):
                    self._setzen(live=True)
                    self.melden("laeuft_schon", dauer=int(daten.get("outputDuration") or 0) / 1000)
                else: self._setzen(live=False)
                for d in ereignisse: self._ereignis(d)
                lebt = time.time()
                while not self.halt:
                    roh = self.w.recv(1.0)
                    if self.zustand["live"] and time.time() - lebt > 30: lebt = time.time(); self.melden("lebt")
                    if roh is None:
                        if self.weck.is_set(): break
                        continue
                    m = json.loads(roh)
                    if m.get("op") == 5: self._ereignis(m["d"])
            except tresor.TresorFehler as f:
                self._setzen(verbunden=False, text=str(f)); LOG.schreiben(f"OBS: {f}", "fehler")
            except ObsFehler as f:
                war = self.zustand["text"]
                self._setzen(verbunden=False, text=str(f), dauerhaft=f.dauerhaft)
                if war != str(f): LOG.schreiben(f"OBS: {f}", "warn")
            except (ws.Geschlossen, OSError, ValueError) as f:
                if self.zustand["verbunden"]: LOG.schreiben(f"OBS: Verbindung getrennt ({f}). Neuer Versuch gleich.", "warn")
                self._setzen(verbunden=False, text="Verbindung zu OBS getrennt – neuer Versuch läuft")
            finally:
                if self.w:
                    try: self.w.close()
                    except Exception: pass
                    self.w = None
            if self.zustand["live"]:   # Verbindung weg, während der Stream lief: als „getrennt“ melden (zählt als mögliches Ende)
                self._setzen(live=False); self.melden("getrennt")
            if self.weck.is_set(): self.weck.clear(); continue
            self.weck.wait(pause); self.weck.clear(); pause = min(30, pause + 5)
    def _ereignis(self, d):
        typ, daten = d.get("eventType"), d.get("eventData") or {}
        if typ == "StreamStateChanged":
            st = daten.get("outputState")
            if st == "OBS_WEBSOCKET_OUTPUT_STARTED":
                self._setzen(live=True); self.melden("start")
            elif st == "OBS_WEBSOCKET_OUTPUT_STOPPED":
                self._setzen(live=False); self.melden("stop")
        elif typ == "ExitStarted":
            LOG.schreiben("OBS wird beendet.")
            raise ws.Geschlossen(1001, "OBS beendet")
