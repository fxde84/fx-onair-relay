"""OBS-Attrappe: spricht obs-websocket v5 (Hello/Identify/Identified, Requests, StreamStateChanged) – mit dem Paket „websockets“,
also unabhängig vom Client der App.  WebSocket: ws://127.0.0.1:4466 (Passwort aus $OBS_PW, leer = ohne Anmeldung)
Steuerung (HTTP, für die Tests):  http://127.0.0.1:4467/<befehl>
  start            Stream starten (Ereignis STARTING + STARTED an alle verbundenen Clients)
  stop             Stream beenden (STOPPING + STOPPED)
  aktiv?dauer=S    Stream gilt als laufend seit S Sekunden, ohne Ereignis (für „App startet mitten im Stream“)
  trennen          alle Verbindungen hart schließen
  beenden          ExitStarted senden und schließen (OBS wird beendet)
  passwort?pw=X    Passwort ändern
  zu?an=1          neue Verbindungen ablehnen (OBS „aus“)
  stand            JSON: clients, angemeldet, aktiv, fehlversuche, requests
"""
import asyncio, base64, hashlib, json, os, secrets, sys, time, urllib.parse
import websockets

ZUSTAND = {"pw": os.environ.get("OBS_PW", ""), "aktiv": False, "seit": 0.0, "clients": set(), "angemeldet": 0, "fehlversuche": 0, "requests": [], "zu": False}

def auth(pw, salt, ch):
    g = base64.b64encode(hashlib.sha256((pw + salt).encode()).digest()).decode()
    return base64.b64encode(hashlib.sha256((g + ch).encode()).digest()).decode()

async def senden_alle(d):
    for c in list(ZUSTAND["clients"]):
        try: await c.send(json.dumps({"op": 5, "d": d}))
        except Exception: pass

async def obs(conn):
    if ZUSTAND["zu"]: await conn.close(1011, "zu"); return
    salt, ch = secrets.token_urlsafe(16), secrets.token_urlsafe(16)
    hello = {"obsWebSocketVersion": "5.5.2", "rpcVersion": 1}
    if ZUSTAND["pw"]: hello["authentication"] = {"salt": salt, "challenge": ch}
    await conn.send(json.dumps({"op": 0, "d": hello}))
    try:
        m = json.loads(await asyncio.wait_for(conn.recv(), 5))
        if m.get("op") != 1: await conn.close(4007, "Identify erwartet"); return
        if ZUSTAND["pw"] and m["d"].get("authentication") != auth(ZUSTAND["pw"], salt, ch):
            ZUSTAND["fehlversuche"] += 1; await conn.close(4009, "Authentication failed."); return
        await conn.send(json.dumps({"op": 2, "d": {"negotiatedRpcVersion": 1}}))
        ZUSTAND["clients"].add(conn); ZUSTAND["angemeldet"] += 1
        async for roh in conn:
            m = json.loads(roh)
            if m.get("op") != 6: continue
            d = m["d"]; ZUSTAND["requests"].append(d["requestType"]); antwort = {}
            if d["requestType"] == "GetStreamStatus":
                antwort = {"outputActive": ZUSTAND["aktiv"], "outputDuration": int((time.time() - ZUSTAND["seit"]) * 1000) if ZUSTAND["aktiv"] else 0}
            elif d["requestType"] == "GetVersion": antwort = {"obsVersion": "31.0.0", "obsWebSocketVersion": "5.5.2"}
            await conn.send(json.dumps({"op": 7, "d": {"requestType": d["requestType"], "requestId": d["requestId"], "requestStatus": {"result": True, "code": 100}, "responseData": antwort}}))
    except Exception: pass
    finally: ZUSTAND["clients"].discard(conn)

async def steuerung(reader, writer):
    zeile = (await reader.readline()).decode()
    while (await reader.readline()) not in (b"\r\n", b"\n", b""): pass
    u = urllib.parse.urlsplit(zeile.split(" ")[1]); q = dict(urllib.parse.parse_qsl(u.query)); b = u.path.strip("/")
    if b == "start":
        ZUSTAND["aktiv"], ZUSTAND["seit"] = True, time.time()
        await senden_alle({"eventType": "StreamStateChanged", "eventIntent": 64, "eventData": {"outputActive": False, "outputState": "OBS_WEBSOCKET_OUTPUT_STARTING"}})
        await senden_alle({"eventType": "StreamStateChanged", "eventIntent": 64, "eventData": {"outputActive": True, "outputState": "OBS_WEBSOCKET_OUTPUT_STARTED"}})
    elif b == "stop":
        ZUSTAND["aktiv"] = False
        await senden_alle({"eventType": "StreamStateChanged", "eventIntent": 64, "eventData": {"outputActive": False, "outputState": "OBS_WEBSOCKET_OUTPUT_STOPPING"}})
        await senden_alle({"eventType": "StreamStateChanged", "eventIntent": 64, "eventData": {"outputActive": False, "outputState": "OBS_WEBSOCKET_OUTPUT_STOPPED"}})
    elif b == "aktiv": ZUSTAND["aktiv"], ZUSTAND["seit"] = True, time.time() - float(q.get("dauer", 0))
    elif b == "aus": ZUSTAND["aktiv"] = False
    elif b in ("trennen", "beenden"):
        if b == "beenden": await senden_alle({"eventType": "ExitStarted", "eventIntent": 1})
        for c in list(ZUSTAND["clients"]):
            try: await c.close(1001)
            except Exception: pass
    elif b == "passwort": ZUSTAND["pw"] = q.get("pw", "")
    elif b == "zu": ZUSTAND["zu"] = q.get("an") == "1"
    stand = {"clients": len(ZUSTAND["clients"]), "angemeldet": ZUSTAND["angemeldet"], "aktiv": ZUSTAND["aktiv"], "fehlversuche": ZUSTAND["fehlversuche"], "requests": ZUSTAND["requests"][-20:]}
    daten = json.dumps(stand).encode()
    writer.write(b"HTTP/1.1 200 OK\r\nContent-Type: application/json\r\nContent-Length: " + str(len(daten)).encode() + b"\r\nConnection: close\r\n\r\n" + daten)
    await writer.drain(); writer.close()

async def main():
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 4466
    async with websockets.serve(obs, "127.0.0.1", port):
        srv = await asyncio.start_server(steuerung, "127.0.0.1", port + 1)
        print("OBS-Attrappe bereit", flush=True)
        async with srv: await srv.serve_forever()

asyncio.run(main())
