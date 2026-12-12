"""Live-Erkennung über das Streaming-Programm (0.17.0) – OBS Studio, PRISM Live Studio, Streamlabs Desktop, Meld Studio, vMix.

Je Programm ein Adapter mit derselben Form: verbinden(host, port, geheim) → Verbindung mit
  stand()           → (live: bool, dauer_s: float)       Stand direkt nach dem Verbinden
  naechste(timeout) → Liste aus "start"/"stop"             wartet höchstens timeout Sekunden; wirft ws.Geschlossen/OSError bei Abbruch
  version()         → kurzer Text oder ""                  für „Verbindung testen“
  close()
Die App liest nur. Sie startet oder stoppt nie einen Stream, auch wenn die Schnittstelle es könnte.

Schnittstellen (Recherche: doku/broadcast-software-erklaerung.md):
  OBS / PRISM   obs-websocket v5, ws://host:4455, Passwort (PRISM baut auf OBS auf)
  Streamlabs    JSON-RPC über WebSocket, ws://host:59650/api/websocket, Token (Einstellungen → Mobil → Verbindungen zu Dritten; ältere Fassungen: Remote Control)
  Meld          Qt WebChannel über WebSocket, ws://host:13376, ohne Passwort. Auf demselben PC ohne Einstellung (127.0.0.1, am 12.12.2026 geprüft);
                „Allow remote connections“ öffnet Meld fürs ganze Netzwerk und ist nur nötig, wenn Meld auf einem anderen PC läuft.
  vMix          TCP-Textschnittstelle, host:8099, ohne Passwort (XMLTEXT vmix/streaming, SUBSCRIBE ACTS)
"""
import json, socket, threading, time
from . import einstellungen, tresor, ws, obs
from .protokoll import LOG

# 0.21.4: Wege in den Menüs, am 11.12.2026 am PC geprüft (Streamlabs Desktop deutsch, Meld Studio englisch)
SL_WEG = "Einstellungen → Mobil → Verbindungen zu Dritten → „Verbindungen von Drittanbietern zulassen“ (ältere Fassungen: Remote Control)"
MELD_WEG = "Datei → Einstellungen → Erweitert (File → Preferences → Advanced), Bereich „WebChannel Server“"

# kurz: Name in Protokoll und Übersicht; geheim: Feld im Tresor (Tresor-Name = Programm-Kennung)
PROGRAMME = {
    "obs": {"name": "OBS Studio", "kurz": "OBS", "port": 4455, "geheim": "passwort"},
    "prism": {"name": "PRISM Live Studio", "kurz": "PRISM", "port": 4455, "geheim": "passwort"},
    "streamlabs": {"name": "Streamlabs Desktop", "kurz": "Streamlabs", "port": 59650, "geheim": "token"},
    "meld": {"name": "Meld Studio", "kurz": "Meld", "port": 13376, "geheim": None},
    "vmix": {"name": "vMix", "kurz": "vMix", "port": 8099, "geheim": None},
}

class ProgrammFehler(RuntimeError):
    def __init__(self, text, dauerhaft=False): super().__init__(text); self.dauerhaft = dauerhaft

def art(e):
    """Gewähltes Programm: Einstellung programm.art, sonst die Antwort auf „Womit gehst du live?“, sonst OBS."""
    a = (e.get("programm") or {}).get("art") or ""
    if a in PROGRAMME: return a
    antwort = ((e.get("tutorial") or {}).get("antworten") or {}).get("programm")
    return antwort if antwort in PROGRAMME else "obs"

def wahl(e):
    """Was der Nutzer gewählt hat (0.21.2): eine Kennung aus PROGRAMME, „offen“ (noch nichts gewählt – z. B. „Weiß ich nicht“)
    oder „kanal“ (kein Programm, Erkennung nur über Twitch, YouTube oder Kick). art() bleibt für die Verbindung zuständig und
    nimmt ohne Wahl weiter OBS an; wahl() sagt Oberfläche und Tutorial, ob überhaupt etwas gewählt ist."""
    a = (e.get("programm") or {}).get("art") or ""
    if a in PROGRAMME: return a
    antwort = ((e.get("tutorial") or {}).get("antworten") or {}).get("programm")
    if antwort in PROGRAMME: return antwort
    if eingerichtet(e, "obs"): return "obs"       # schon eingerichtet = gewählt, auch bei „Weiß ich nicht“
    return "offen" if antwort in (None, "", "weiss-nicht") else "kanal"

def geheim_da(a):
    f = PROGRAMME[a]["geheim"]
    return bool(f and tresor.stand(a)["felder"].get(f))

def geheim(a):
    f = PROGRAMME[a]["geheim"]
    return tresor.lesen(a).get(f, "") if f else ""

def eingerichtet(e, a=None):
    """Eingerichtet = Passwort/Token gespeichert oder „Verbindung testen“ hat geklappt (Programme ohne Passwort: nur der Test).
    Vorher verbindet sich die App nicht (0.16.1) – sonst meldet sich ein fremdes Programm auf diesem PC."""
    a = a or art(e)
    return bool(e[a].get("geprueft")) or geheim_da(a)

def _abgelehnt(kurz, wo):
    return ProgrammFehler(f"{kurz} antwortet nicht. Läuft {kurz}? {wo}")

# ---------------------------------------------------------------- OBS / PRISM
class _ObsV:
    def __init__(self, a, host, port, pw):
        self.kurz = PROGRAMME[a]["kurz"]
        try: self.w, self.hello = obs.verbinden(host, port, pw)
        except obs.ObsFehler as f: raise ProgrammFehler(str(f).replace("OBS", self.kurz), f.dauerhaft)
        self.warte = []
    def stand(self):
        try: d, ev = obs.anfrage(self.w, "GetStreamStatus")
        except obs.ObsFehler as f: raise ProgrammFehler(str(f).replace("OBS", self.kurz))
        self.warte.extend(ev)
        return bool(d.get("outputActive")), int(d.get("outputDuration") or 0) / 1000
    def version(self):
        v, ev = obs.anfrage(self.w, "GetVersion"); self.warte.extend(ev)
        return f"(OBS {v.get('obsVersion', '?')}, WebSocket {v.get('obsWebSocketVersion', '?')})"
    def naechste(self, timeout):
        roh = [json.dumps({"op": 5, "d": d}) for d in self.warte]; self.warte = []
        if not roh:
            r = self.w.recv(timeout)
            if r is not None: roh = [r]
        aus = []
        for r in roh:
            m = json.loads(r)
            if m.get("op") != 5: continue
            typ, daten = m["d"].get("eventType"), m["d"].get("eventData") or {}
            if typ == "StreamStateChanged":
                st = daten.get("outputState")
                if st == "OBS_WEBSOCKET_OUTPUT_STARTED": aus.append("start")
                elif st == "OBS_WEBSOCKET_OUTPUT_STOPPED": aus.append("stop")
            elif typ == "ExitStarted":
                LOG.schreiben(f"{self.kurz} wird beendet.")
                raise ws.Geschlossen(1001, f"{self.kurz} beendet")
        return aus
    def close(self): self.w.close()

# ---------------------------------------------------------------- Streamlabs Desktop
class _StreamlabsV:
    """JSON-RPC 2.0. Erst auth mit dem Token, dann StreamingService.getModel und das Abo streamingStatusChange.
    streamingStatus: offline | starting | live | ending | reconnecting – nur live/offline zählen."""
    def __init__(self, a, host, port, token):
        try: self.w = ws.WebSocket(f"ws://{host}:{int(port)}/api/websocket", timeout=8)
        except ConnectionRefusedError:
            raise _abgelehnt("Streamlabs", f"Ist unter {SL_WEG} die Verbindung erlaubt?")
        except (OSError, ValueError) as e: raise ProgrammFehler(f"Keine Verbindung zu Streamlabs ({host}:{port}): {e}")
        self.n, self.warte, self.live = 0, [], False
        try:
            if not token: raise ProgrammFehler(f"Streamlabs braucht den API-Token. Er steht unter {SL_WEG}, sobald der Schalter an ist.", True)
            antwort = self._rpc("auth", "TcpServerService", [token])
            if "error" in antwort or antwort.get("result") is False:
                raise ProgrammFehler(f"Streamlabs hat den Token abgelehnt. Bitte den API-Token unter {SL_WEG} neu kopieren.", True)
            self.modell = (self._rpc("getModel", "StreamingService").get("result") or {})
            self._rpc("streamingStatusChange", "StreamingService")
        except ProgrammFehler: self.w.close(); raise
        except ws.Geschlossen: self.w.close(); raise ProgrammFehler("Streamlabs hat die Verbindung beendet.")
    def _rpc(self, methode, ressource, args=None, timeout=8):
        self.n += 1; nr = self.n
        self.w.send(json.dumps({"jsonrpc": "2.0", "id": nr, "method": methode, "params": {"resource": ressource, "args": args or []}}))
        ende = time.time() + timeout
        while time.time() < ende:
            roh = self.w.recv(max(0.1, ende - time.time()))
            if roh is None: continue
            for zeile in roh.splitlines():
                if not zeile.strip(): continue
                m = json.loads(zeile)
                if m.get("id") == nr: return m
                self.warte.append(m)
        raise ProgrammFehler(f"Streamlabs hat auf {methode} nicht geantwortet.")
    @staticmethod
    def _status(daten):
        if isinstance(daten, dict): return daten.get("streamingStatus")
        return daten if isinstance(daten, str) else None
    def stand(self):
        self.live = self.modell.get("streamingStatus") in ("live", "reconnecting")
        dauer = 0
        if self.live and self.modell.get("streamingStatusTime"):
            try:
                from datetime import datetime
                t = datetime.fromisoformat(str(self.modell["streamingStatusTime"]).replace("Z", "+00:00")).timestamp()
                dauer = max(0, time.time() - t)
            except ValueError: pass
        return self.live, dauer
    def version(self): return ""
    def naechste(self, timeout):
        msgs = self.warte; self.warte = []
        if not msgs:
            roh = self.w.recv(timeout)
            if roh is not None: msgs = [json.loads(z) for z in roh.splitlines() if z.strip()]
        aus = []
        for m in msgs:
            r = m.get("result") if isinstance(m.get("result"), dict) else {}
            if r.get("_type") != "EVENT" or not str(r.get("resourceId", "")).endswith("streamingStatusChange"): continue
            st = self._status(r.get("data"))
            if st == "live" and not self.live: self.live = True; aus.append("start")
            elif st == "offline" and self.live: self.live = False; aus.append("stop")
        return aus
    def close(self): self.w.close()

# ---------------------------------------------------------------- Meld Studio
class _MeldV:
    """Qt WebChannel: init (Typ 3) → Antwort (Typ 10) mit dem Objekt „meld“ und seinen Eigenschaften [index, name, signal, wert].
    Danach „idle“ (Typ 4); Meld schickt Änderungen als propertyUpdate (Typ 2), nach jeder Meldung wieder „idle“."""
    INIT, IDLE, UPDATE, ANTWORT = 3, 4, 2, 10
    def __init__(self, a, host, port, _):
        try: self.w = ws.WebSocket(f"ws://{host}:{int(port)}", timeout=8)
        except ConnectionRefusedError:
            raise ProgrammFehler("Meld antwortet nicht. Läuft Meld Studio? Auf demselben PC muss in Meld nichts eingeschaltet werden. "
                                  f"Nur wenn Meld auf einem anderen PC läuft: dort unter {MELD_WEG} „Allow remote connections“ einschalten "
                                  "– das öffnet Meld für das ganze Netzwerk, ohne Passwort.")
        except (OSError, ValueError) as e: raise ProgrammFehler(f"Keine Verbindung zu Meld ({host}:{port}): {e}")
        try:
            self.w.send(json.dumps({"type": self.INIT, "id": 0}))
            ende, obj = time.time() + 8, None
            while time.time() < ende and obj is None:
                roh = self.w.recv(max(0.1, ende - time.time()))
                if roh is None: continue
                m = json.loads(roh)
                if m.get("type") == self.ANTWORT and m.get("id") == 0: obj = (m.get("data") or {}).get("meld")
            if obj is None: raise ProgrammFehler("Meld hat nicht wie erwartet geantwortet – ist das wirklich der Port von Meld Studio?")
            props = {p[1]: (p[0], p[3]) for p in obj.get("properties", []) if isinstance(p, list) and len(p) >= 4}
            if "isStreaming" not in props: raise ProgrammFehler("Meld meldet keinen Stream-Zustand (isStreaming fehlt). Bitte Meld Studio aktualisieren.")
            self.idx, self.live = props["isStreaming"][0], bool(props["isStreaming"][1])
            self.ver = props.get("version", (None, None))[1]
            self.w.send(json.dumps({"type": self.IDLE}))
        except ProgrammFehler: self.w.close(); raise
        except ws.Geschlossen: self.w.close(); raise ProgrammFehler("Meld hat die Verbindung beendet.")
    def stand(self): return self.live, 0
    def version(self): return f"(API {self.ver})" if self.ver else ""
    def naechste(self, timeout):
        roh = self.w.recv(timeout)
        if roh is None: return []
        m = json.loads(roh); aus = []
        if m.get("type") == self.UPDATE:
            for d in m.get("data") or []:
                if d.get("object") != "meld": continue
                p = d.get("properties") or {}
                if str(self.idx) in p or self.idx in p:
                    neu = bool(p.get(str(self.idx), p.get(self.idx)))
                    if neu != self.live: self.live = neu; aus.append("start" if neu else "stop")
            self.w.send(json.dumps({"type": self.IDLE}))
        return aus
    def close(self): self.w.close()

# ---------------------------------------------------------------- vMix
class _VmixV:
    """TCP-Textschnittstelle (Zeilen mit \\r\\n). XMLTEXT vmix/streaming → „XMLTEXT OK True“; SUBSCRIBE ACTS → „ACTS OK Streaming 1/0“."""
    def __init__(self, a, host, port, _):
        try: self.s = socket.create_connection((host, int(port)), timeout=8)
        except ConnectionRefusedError: raise _abgelehnt("vMix", "Die TCP-Schnittstelle (Port 8099) ist bei laufendem vMix immer an.")
        except (OSError, ValueError) as e: raise ProgrammFehler(f"Keine Verbindung zu vMix ({host}:{port}): {e}")
        self.puffer, self.warte = b"", []
        try:
            self.ver = self._frage("VERSION")
            st = self._frage("XMLTEXT vmix/streaming")
            self.live = st.strip().lower() == "true"
            self._frage("SUBSCRIBE ACTS", antwort="SUBSCRIBE")
        except ProgrammFehler: self.close(); raise
    def _zeile(self, timeout):
        ende = time.time() + timeout
        while b"\r\n" not in self.puffer:
            rest = ende - time.time()
            if rest <= 0: return None
            self.s.settimeout(rest)
            try: stueck = self.s.recv(4096)
            except socket.timeout: return None
            if not stueck: raise ws.Geschlossen(None, "vMix hat die Verbindung beendet")
            self.puffer += stueck
        z, self.puffer = self.puffer.split(b"\r\n", 1)
        return z.decode("utf-8", "replace")
    def _frage(self, befehl, antwort=None, timeout=8):
        self.s.sendall((befehl + "\r\n").encode()); kopf = antwort or befehl.split()[0]
        ende = time.time() + timeout
        while time.time() < ende:
            z = self._zeile(max(0.1, ende - time.time()))
            if z is None: continue
            teile = z.split(" ", 2)
            if teile[0] == kopf:
                if len(teile) > 1 and teile[1] == "ER": raise ProgrammFehler(f"vMix: {befehl} ging nicht ({teile[2] if len(teile) > 2 else ''})")
                return teile[2] if len(teile) > 2 else ""
            self.warte.append(z)
        raise ProgrammFehler(f"vMix hat auf {befehl} nicht geantwortet.")
    def stand(self): return self.live, 0
    def version(self): return self.ver
    def naechste(self, timeout):
        zeilen = self.warte; self.warte = []
        if not zeilen:
            z = self._zeile(timeout)
            if z is not None: zeilen = [z]
        aus = []
        for z in zeilen:
            t = z.split()
            if len(t) >= 4 and t[0] == "ACTS" and t[1] == "OK" and t[2] == "Streaming":
                neu = t[-1] not in ("0", "False", "false")
                if neu != self.live: self.live = neu; aus.append("start" if neu else "stop")
        return aus
    def close(self):
        try: self.s.close()
        except OSError: pass

ADAPTER = {"obs": _ObsV, "prism": _ObsV, "streamlabs": _StreamlabsV, "meld": _MeldV, "vmix": _VmixV}

def verbinden(a, host, port, geheim_wert):
    return ADAPTER[a](a, host, port, geheim_wert)

def testen(a, host, port, geheim_wert):
    """„Verbindung testen“: verbinden, Stand lesen, wieder trennen. Rückgabe Text (z. B. „OBS Studio … – Stream ist aus“)."""
    v = verbinden(a, host, port, geheim_wert)
    try:
        live, _ = v.stand()
        ver = v.version()
        return f"{PROGRAMME[a]['name']}{' ' + ver if ver else ''} – Stream {'läuft gerade' if live else 'ist aus'}"
    finally: v.close()


class Waechter(threading.Thread):
    """Hält die Verbindung zum gewählten Programm, meldet Start/Stop an ablauf (Quelle „obs“ = das Programm).
    Verbindet bei Fehlern alle 5–30 s neu; Programmwechsel oder neue Einstellungen über neu_verbinden()."""
    def __init__(self, melden):
        super().__init__(daemon=True, name="Programm")
        self.melden = melden   # melden(art, **daten): "start" | "stop" | "laeuft_schon" | "getrennt" | "lebt"
        self.zustand = {"verbunden": False, "text": "noch nicht verbunden", "seit": None, "live": False, "dauerhaft": False,
                        "programm": "obs", "name": PROGRAMME["obs"]["name"], "kurz": "OBS"}
        self.weck = threading.Event(); self.halt = False; self.v = None
    def neu_verbinden(self):
        self.zustand["dauerhaft"] = False
        self.weck.set()   # die Schleife merkt es binnen 1 s, schließt selbst und verbindet neu
    def _setzen(self, **k): self.zustand.update(k)
    def run(self):
        pause = 5
        while not self.halt:
            E = einstellungen.lesen(); a = art(E); P = PROGRAMME[a]; e = E[a]; kurz = P["kurz"]
            if a != self.zustand["programm"]: self._setzen(programm=a, name=P["name"], kurz=kurz, dauerhaft=False)
            if not E["obs"].get("an"):
                self._setzen(verbunden=False, text="ausgeschaltet (Einstellungen)", live=False); self.weck.wait(5); self.weck.clear(); continue
            if not eingerichtet(E, a):
                self._setzen(verbunden=False, text="nicht eingerichtet", live=False, dauerhaft=False); self.weck.wait(5); self.weck.clear(); continue
            if self.zustand["dauerhaft"]:
                self.weck.wait(30); self.weck.clear(); continue      # z. B. falsches Passwort/Token: erst nach Änderung neu versuchen
            try:
                self.v = verbinden(a, e["host"], e["port"], geheim(a))
                live, dauer = self.v.stand()
                self._setzen(verbunden=True, text=f"verbunden mit {kurz} ({e['host']}:{e['port']})", seit=time.time(), dauerhaft=False)
                LOG.schreiben(f"{kurz}: verbunden ({e['host']}:{e['port']})", "ok"); pause = 5
                if live: self._setzen(live=True); self.melden("laeuft_schon", dauer=dauer)
                else: self._setzen(live=False)
                lebt = time.time()
                while not self.halt:
                    ereignisse = self.v.naechste(1.0)
                    if self.zustand["live"] and time.time() - lebt > 30: lebt = time.time(); self.melden("lebt")
                    for ev in ereignisse:
                        if ev == "start" and not self.zustand["live"]: self._setzen(live=True); self.melden("start")
                        elif ev == "stop" and self.zustand["live"]: self._setzen(live=False); self.melden("stop")
                    if not ereignisse and self.weck.is_set(): break
            except tresor.TresorFehler as f:
                self._setzen(verbunden=False, text=str(f)); LOG.schreiben(f"{kurz}: {f}", "fehler")
            except ProgrammFehler as f:
                war = self.zustand["text"]
                self._setzen(verbunden=False, text=str(f), dauerhaft=f.dauerhaft)
                if war != str(f): LOG.schreiben(f"{kurz}: {f}", "warn")
            except (ws.Geschlossen, OSError, ValueError) as f:
                if self.zustand["verbunden"]: LOG.schreiben(f"{kurz}: Verbindung getrennt ({f}). Neuer Versuch gleich.", "warn")
                self._setzen(verbunden=False, text=f"Verbindung zu {kurz} getrennt – neuer Versuch läuft")
            finally:
                if self.v:
                    try: self.v.close()
                    except Exception: pass
                    self.v = None
            if self.zustand["live"]:   # Verbindung weg, während der Stream lief: als „getrennt“ melden (zählt als mögliches Ende)
                self._setzen(live=False); self.melden("getrennt")
            if self.weck.is_set(): self.weck.clear(); continue
            self.weck.wait(pause); self.weck.clear(); pause = min(30, pause + 5)
