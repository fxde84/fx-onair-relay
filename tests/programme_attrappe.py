"""Attrappen für Streamlabs Desktop, Meld Studio und vMix (0.17.0) – Nachbau der Schnittstellen nach der Recherche
(doku/broadcast-software-erklaerung.md), unabhängig vom Client der App (Paket „websockets“ bzw. asyncio-TCP).

  Streamlabs  ws://127.0.0.1:<basis>/api/websocket   JSON-RPC: auth (Token aus $SL_TOKEN), getModel/streamingStatusChange (StreamingService)
  Meld        ws://127.0.0.1:<basis+1>               Qt WebChannel: init (3) → Antwort (10) mit „meld“, idle (4), propertyUpdate (2)
  vMix        tcp 127.0.0.1:<basis+2>                VERSION, XMLTEXT vmix/streaming, SUBSCRIBE ACTS → „ACTS OK Streaming 1/0“
Steuerung (HTTP):  http://127.0.0.1:<basis+3>/<programm>/<befehl>
  start | stop     Stream an/aus (mit Ereignis an alle Verbundenen; Streamlabs: starting→live bzw. ending→offline)
  aktiv            Stream gilt als laufend, ohne Ereignis (App startet mitten im Stream)
  trennen          alle Verbindungen schließen
  zu?an=1          neue Verbindungen ablehnen (Programm „aus“)
  stand            JSON: clients, aktiv, anfragen, fehlversuche
"""
import asyncio, json, os, sys, time, urllib.parse
import websockets

TOKEN = os.environ.get("SL_TOKEN", "")
Z = {p: {"aktiv": False, "seit": 0.0, "clients": set(), "zu": False, "anfragen": [], "fehlversuche": 0} for p in ("streamlabs", "meld", "vmix")}

# ---------------- Streamlabs
async def streamlabs(conn):
    z = Z["streamlabs"]
    if z["zu"]: await conn.close(1011); return
    if conn.request.path != "/api/websocket": await conn.close(1008, "falscher Pfad"); return
    angemeldet = False
    try:
        async for roh in conn:
            m = json.loads(roh); meth, res = m.get("method"), (m.get("params") or {}).get("resource")
            z["anfragen"].append(f"{res}.{meth}")
            if meth == "auth":
                ok = (m["params"].get("args") or [None])[0] == TOKEN
                if not ok: z["fehlversuche"] += 1; await conn.send(json.dumps({"jsonrpc": "2.0", "id": m["id"], "error": {"code": -32600, "message": "Invalid token"}})); continue
                angemeldet = True; await conn.send(json.dumps({"jsonrpc": "2.0", "id": m["id"], "result": True})); continue
            if not angemeldet: await conn.send(json.dumps({"jsonrpc": "2.0", "id": m["id"], "error": {"code": -32600, "message": "Unauthorized"}})); continue
            if res == "StreamingService" and meth == "getModel":
                st = "live" if z["aktiv"] else "offline"
                zeit = time.strftime("%Y-%m-%dT%H:%M:%S.000Z", time.gmtime(z["seit"] if z["aktiv"] else time.time()))
                await conn.send(json.dumps({"jsonrpc": "2.0", "id": m["id"], "result": {"streamingStatus": st, "streamingStatusTime": zeit, "recordingStatus": "offline"}}))
            elif res == "StreamingService" and meth == "streamingStatusChange":
                z["clients"].add(conn)
                await conn.send(json.dumps({"jsonrpc": "2.0", "id": m["id"], "result": {"_type": "SUBSCRIPTION", "resourceId": "StreamingService.streamingStatusChange", "emitter": "STREAM"}}))
            else: await conn.send(json.dumps({"jsonrpc": "2.0", "id": m["id"], "result": None}))
    except Exception: pass
    finally: z["clients"].discard(conn)

async def sl_senden(status):
    for c in list(Z["streamlabs"]["clients"]):
        try: await c.send(json.dumps({"jsonrpc": "2.0", "id": None, "result": {"_type": "EVENT", "resourceId": "StreamingService.streamingStatusChange", "emitter": "STREAM", "data": status}}))
        except Exception: pass

# ---------------- Meld (Qt WebChannel)
EIGENSCHAFTEN = ["version", "isStreaming", "isRecording", "session"]
async def meld(conn):
    z = Z["meld"]
    if z["zu"]: await conn.close(1011); return
    try:
        async for roh in conn:
            m = json.loads(roh); z["anfragen"].append(str(m.get("type")))
            if m.get("type") == 3:
                props = [[0, "version", [1, 0], 2], [1, "isStreaming", [1, 1], z["aktiv"]], [2, "isRecording", [1, 2], False],
                         [3, "session", [1, 3], {"items": {"A" * 32: {"type": "scene", "name": "Szene"}}}]]
                await conn.send(json.dumps({"type": 10, "id": m.get("id"), "data": {"meld": {"methods": [["toggleStream", 4]], "signals": [["isStreamingChanged", 1]],
                                                                                         "properties": props, "enums": {}}}}))
            elif m.get("type") == 4: z["clients"].add(conn)   # idle: bereit für die nächste Änderung
    except Exception: pass
    finally: z["clients"].discard(conn)

async def meld_senden():
    for c in list(Z["meld"]["clients"]):
        Z["meld"]["clients"].discard(c)   # nach jeder Meldung erst wieder „idle“ abwarten (wie Qt)
        try: await c.send(json.dumps({"type": 2, "data": [{"object": "meld", "signals": {"1": []}, "properties": {"1": Z["meld"]["aktiv"]}}]}))
        except Exception: pass

# ---------------- vMix (TCP)
async def vmix(reader, writer):
    z = Z["vmix"]
    if z["zu"]: writer.close(); return
    abo = False
    try:
        while True:
            zeile = await reader.readline()
            if not zeile: break
            b = zeile.decode().strip(); z["anfragen"].append(b)
            if b == "VERSION": writer.write(b"VERSION OK 27.0.0.49\r\n")
            elif b == "XMLTEXT vmix/streaming": writer.write(f"XMLTEXT OK {'True' if z['aktiv'] else 'False'}\r\n".encode())
            elif b.startswith("XMLTEXT"): writer.write(b"XMLTEXT ER Not found\r\n")
            elif b == "SUBSCRIBE ACTS": abo = True; z["clients"].add(writer); writer.write(b"SUBSCRIBE OK ACTS\r\n")
            elif b == "QUIT": writer.write(b"QUIT OK Bye\r\n"); break
            else: writer.write(f"{b.split()[0] if b else 'X'} ER Unknown command\r\n".encode())
            await writer.drain()
    except Exception: pass
    finally:
        z["clients"].discard(writer)
        try: writer.close()
        except Exception: pass

async def vmix_senden(wert):
    for w in list(Z["vmix"]["clients"]):
        try: w.write(f"ACTS OK Recording 0\r\nACTS OK Streaming {wert}\r\n".encode()); await w.drain()
        except Exception: pass

# ---------------- Steuerung
async def steuerung(reader, writer):
    zeile = (await reader.readline()).decode()
    while (await reader.readline()) not in (b"\r\n", b"\n", b""): pass
    u = urllib.parse.urlsplit(zeile.split(" ")[1]); q = dict(urllib.parse.parse_qsl(u.query))
    teile = u.path.strip("/").split("/"); p, b = (teile + [""])[:2]
    if p in Z:
        z = Z[p]
        if b == "start":
            z["aktiv"], z["seit"] = True, time.time()
            if p == "streamlabs": await sl_senden("starting"); await sl_senden("live")
            elif p == "meld": await meld_senden()
            else: await vmix_senden(1)
        elif b == "stop":
            z["aktiv"] = False
            if p == "streamlabs": await sl_senden("ending"); await sl_senden("offline")
            elif p == "meld": await meld_senden()
            else: await vmix_senden(0)
        elif b == "aktiv": z["aktiv"], z["seit"] = True, time.time() - float(q.get("dauer", 0))
        elif b == "aus": z["aktiv"] = False
        elif b == "trennen":
            for c in list(z["clients"]):
                try:
                    if p == "vmix": c.close()
                    else: await c.close(1001)
                except Exception: pass
            z["clients"].clear()
        elif b == "zu": z["zu"] = q.get("an") == "1"
        stand = {"clients": len(z["clients"]), "aktiv": z["aktiv"], "anfragen": z["anfragen"][-30:], "fehlversuche": z["fehlversuche"]}
    else: stand = {"fehler": "unbekannt"}
    daten = json.dumps(stand).encode()
    writer.write(b"HTTP/1.1 200 OK\r\nContent-Type: application/json\r\nContent-Length: " + str(len(daten)).encode() + b"\r\nConnection: close\r\n\r\n" + daten)
    await writer.drain(); writer.close()

async def main():
    basis = int(sys.argv[1]) if len(sys.argv) > 1 else 4470
    async with websockets.serve(streamlabs, "127.0.0.1", basis), websockets.serve(meld, "127.0.0.1", basis + 1, max_size=None):
        v = await asyncio.start_server(vmix, "127.0.0.1", basis + 2)
        s = await asyncio.start_server(steuerung, "127.0.0.1", basis + 3)
        print("Programme-Attrappe bereit", flush=True)
        async with v, s: await asyncio.gather(v.serve_forever(), s.serve_forever())

asyncio.run(main())
