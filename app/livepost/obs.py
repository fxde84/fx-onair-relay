"""OBS-WebSocket (Protokoll v5, in OBS ab Version 28 eingebaut, Standard-Port 4455): Anmeldung und Anfragen.
Der Wächter steht seit 0.17.0 in programme.py (gilt für OBS, PRISM, Streamlabs, Meld, vMix).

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
