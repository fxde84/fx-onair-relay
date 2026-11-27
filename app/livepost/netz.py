"""Gemeinsame HTTP-Hilfe (nur Python-Bordmittel)."""
import json, socket, urllib.error, urllib.request, uuid
from . import pfade

UA = f"FXDE84-Live-Posting/{pfade.VERSION}"

class Unklar(RuntimeError):
    """Netzwerkfehler beim Senden: vielleicht angekommen, vielleicht nicht – nicht blind wiederholen."""

def anfrage(url, methode="GET", daten=None, kopf=None, timeout=30):
    """Rückgabe (Status, JSON-dict, Kopfzeilen). Netzwerkfehler -> Unklar."""
    req = urllib.request.Request(url, data=daten, method=methode, headers={"User-Agent": UA, **(kopf or {})})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            roh = r.read()
            return r.status, (json.loads(roh) if roh.strip() else {}), dict(r.headers or {})
    except urllib.error.HTTPError as f:
        try: roh = f.read()
        except Exception: roh = b""
        try: j = json.loads(roh) if roh.strip() else {}
        except ValueError: j = {"roh": roh[:300].decode("utf-8", "replace")}
        return f.code, j if isinstance(j, dict) else {"daten": j}, dict(f.headers or {})
    except (urllib.error.URLError, socket.timeout, TimeoutError, ConnectionError, OSError) as f:
        raise Unklar(f"Netzwerkfehler: {getattr(f, 'reason', f)}")

def herunterladen(url, max_bytes=8 * 1024 * 1024, timeout=30):
    """Rohdaten laden (z. B. Vorschaubild). Rückgabe (Status, bytes). Netzwerkfehler -> Unklar."""
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            roh = r.read(max_bytes + 1)
            if len(roh) > max_bytes: raise RuntimeError("Datei zu groß.")
            return r.status, roh
    except urllib.error.HTTPError as f: return f.code, b""
    except (urllib.error.URLError, socket.timeout, TimeoutError, ConnectionError, OSError) as f:
        raise Unklar(f"Netzwerkfehler: {getattr(f, 'reason', f)}")

def mehrteilig(felder, dateien, json_felder=("payload_json",)):
    """multipart/form-data. felder: {name: text}, dateien: [(feldname, dateiname, bytes, typ)]. Rückgabe (daten, content-type).
    Felder in json_felder bekommen „Content-Type: application/json“ (Discord), alle anderen sind einfacher Text (Meta)."""
    grenze = "----lp" + uuid.uuid4().hex
    teile = []
    for k, v in felder.items():
        typ = "Content-Type: application/json\r\n" if k in json_felder else ""
        teile.append(f'--{grenze}\r\nContent-Disposition: form-data; name="{k}"\r\n{typ}\r\n'.encode() + str(v).encode() + b"\r\n")
    for feld, name, inhalt, typ in dateien:
        teile.append(f'--{grenze}\r\nContent-Disposition: form-data; name="{feld}"; filename="{name}"\r\nContent-Type: {typ}\r\n\r\n'.encode() + inhalt + b"\r\n")
    teile.append(f"--{grenze}--\r\n".encode())
    return b"".join(teile), f"multipart/form-data; boundary={grenze}"
