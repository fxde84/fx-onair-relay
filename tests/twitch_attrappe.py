"""Twitch-EventSub-Attrappe (WebSocket, mit dem Paket „websockets“): ws://127.0.0.1:4468/ws?keepalive_timeout_seconds=N
Teilt sich den Zustand mit der HTTP-Attrappe (attrappen_py/sitecustomize.py) über Dateien in $LP_AUS:
  twitch-sitzungen.json  aktive Session-IDs (schreibt diese Datei)     twitch-abos.json  Abos (schreibt die HTTP-Attrappe beim POST)
  twitch-live            Startzeit des laufenden Streams (für GET /helix/streams)
Steuerung: http://127.0.0.1:4469/<befehl>
  online | offline | umzug (session_reconnect) | stumm?an=1 (keine Keepalives) | trennen | stand
"""
import asyncio, datetime, json, os, pathlib, sys, urllib.parse, uuid
import websockets

AUS = pathlib.Path(os.environ.get("LP_AUS", "/tmp/lp-test/aus"))
VERB = {}            # session_id -> Verbindung
Z = {"stumm": False, "verbindungen": 0, "umzuege": 0}

def lesen(n, std):
    try: return json.loads((AUS / n).read_text())
    except (OSError, ValueError): return std
def schreiben(n, d): (AUS / n).write_text(json.dumps(d))
def jetzt(): return datetime.datetime.now(datetime.timezone.utc).isoformat().replace("+00:00", "Z")
def meta(art, typ=None):
    m = {"message_id": uuid.uuid4().hex, "message_type": art, "message_timestamp": jetzt()}
    if typ: m.update(subscription_type=typ, subscription_version="1")
    return m

async def verbindung(conn):
    pfad = conn.request.path if hasattr(conn, "request") else conn.path
    q = dict(urllib.parse.parse_qsl(urllib.parse.urlsplit(pfad).query)); ka = int(q.get("keepalive_timeout_seconds", 10))
    sid = "sitzung-" + uuid.uuid4().hex[:8]; VERB[sid] = conn; Z["verbindungen"] += 1
    if q.get("von"):   # Umzug: Abos der alten Sitzung übernehmen
        abos = lesen("twitch-abos.json", []); abos += [{**a, "session_id": sid} for a in abos if a["session_id"] == q["von"]]; schreiben("twitch-abos.json", abos)
    schreiben("twitch-sitzungen.json", list(VERB))
    await conn.send(json.dumps({"metadata": meta("session_welcome"), "payload": {"session": {"id": sid, "status": "connected", "keepalive_timeout_seconds": ka, "reconnect_url": None, "connected_at": jetzt()}}}))
    try:
        while True:
            try:
                await asyncio.wait_for(conn.recv(), ka)
                await conn.close(4001, "Client sent inbound traffic"); return   # Twitch verbietet Nachrichten vom Client
            except asyncio.TimeoutError:
                if not Z["stumm"]: await conn.send(json.dumps({"metadata": meta("session_keepalive"), "payload": {}}))
    except websockets.ConnectionClosed: pass
    finally:
        VERB.pop(sid, None); schreiben("twitch-sitzungen.json", list(VERB))

async def melden(typ, ereignis):
    abos = lesen("twitch-abos.json", [])
    for sid, conn in list(VERB.items()):
        for a in abos:
            if a["session_id"] == sid and a["type"] == typ:
                await conn.send(json.dumps({"metadata": meta("notification", typ), "payload": {"subscription": a, "event": ereignis}}))

async def steuerung(reader, writer):
    zeile = (await reader.readline()).decode()
    while (await reader.readline()) not in (b"\r\n", b"\n", b""): pass
    u = urllib.parse.urlsplit(zeile.split(" ")[1]); q = dict(urllib.parse.parse_qsl(u.query)); b = u.path.strip("/")
    basis = {"broadcaster_user_id": "424242", "broadcaster_user_login": "fxde84", "broadcaster_user_name": "FXDE84"}
    if b == "online":
        start = jetzt(); (AUS / "twitch-live").write_text(start)
        await melden("stream.online", {**basis, "id": "s1", "type": "live", "started_at": start})
    elif b == "offline":
        (AUS / "twitch-live").unlink(missing_ok=True); await melden("stream.offline", basis)
    elif b == "umzug":
        for sid, conn in list(VERB.items()):
            Z["umzuege"] += 1
            await conn.send(json.dumps({"metadata": meta("session_reconnect"), "payload": {"session": {"id": sid, "status": "reconnecting",
                "reconnect_url": f"ws://127.0.0.1:{PORT}/ws?keepalive_timeout_seconds=10&von={sid}"}}}))
    elif b == "stumm": Z["stumm"] = q.get("an") == "1"
    elif b == "trennen":
        for c in list(VERB.values()):
            try: await c.close(4006)
            except Exception: pass
    stand = {"sitzungen": list(VERB), "verbindungen": Z["verbindungen"], "umzuege": Z["umzuege"], "abos": lesen("twitch-abos.json", [])}
    daten = json.dumps(stand).encode()
    writer.write(b"HTTP/1.1 200 OK\r\nContent-Type: application/json\r\nContent-Length: " + str(len(daten)).encode() + b"\r\nConnection: close\r\n\r\n" + daten)
    await writer.drain(); writer.close()

PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 4468
async def main():
    async with websockets.serve(verbindung, "127.0.0.1", PORT):
        srv = await asyncio.start_server(steuerung, "127.0.0.1", PORT + 1)
        print("Twitch-Attrappe bereit", flush=True)
        async with srv: await srv.serve_forever()
asyncio.run(main())
