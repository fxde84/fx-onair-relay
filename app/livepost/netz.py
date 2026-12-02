"""Gemeinsame HTTP-Hilfe (nur Python-Bordmittel)."""
import hashlib, json, os, pathlib, socket, urllib.error, urllib.parse, urllib.request, uuid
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

def datei_laden(url, ziel, max_bytes, fortschritt=None, timeout=60):
    """Große Datei in Stücken nach ziel laden (erst „.teil“, am Ende umbenennen). Rückgabe: SHA-256 (hex).
    fortschritt(geladen, gesamt) – gesamt 0, wenn der Server keine Länge nennt. HTTP-Fehler/zu groß -> RuntimeError, Netz -> Unklar."""
    ziel = pathlib.Path(ziel); ziel.parent.mkdir(parents=True, exist_ok=True); teil = ziel.with_name(ziel.name + ".teil")
    req = urllib.request.Request(url, headers={"User-Agent": UA}); h = hashlib.sha256(); n = 0
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            gesamt = int((r.headers or {}).get("Content-Length") or 0)
            if gesamt > max_bytes: raise RuntimeError("Datei zu groß.")
            with open(teil, "wb") as f:
                while True:
                    stueck = r.read(256 * 1024)
                    if not stueck: break
                    n += len(stueck)
                    if n > max_bytes: raise RuntimeError("Datei zu groß.")
                    h.update(stueck); f.write(stueck)
                    if fortschritt: fortschritt(n, gesamt)
        if gesamt and n != gesamt: raise RuntimeError("Download unvollständig.")
        os.replace(teil, ziel)
    except urllib.error.HTTPError as f:
        teil.unlink(missing_ok=True); raise RuntimeError(f"Download ging nicht (Status {f.code}).")
    except (urllib.error.URLError, socket.timeout, TimeoutError, ConnectionError) as f:
        teil.unlink(missing_ok=True); raise Unklar(f"Netzwerkfehler: {getattr(f, 'reason', f)}")
    except BaseException:
        teil.unlink(missing_ok=True); raise
    return h.hexdigest()

class _KeineWeiterleitung(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a, **k): return None          # Weiterleitungen prüft seite_holen() selbst
_EINZELN = urllib.request.build_opener(_KeineWeiterleitung)

def seite_holen(url, max_bytes, timeout, weiterleitungen, pruefen):
    """Eine fremde Seite lesend abrufen (Datenschutz-Seite des Nutzers): ohne Cookies und Anmeldung, Weiterleitungen
    einzeln geprüft (pruefen(url) -> url oder ValueError), höchstens max_bytes. Rückgabe (Status, bytes, letzte Adresse)."""
    for _ in range(weiterleitungen + 1):
        url = pruefen(url)
        req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "text/html,*/*;q=0.5"})
        # In den Tests ersetzt eine Attrappe urllib.request.urlopen (sitecustomize) – dann über sie, sonst ohne Auto-Weiterleitung.
        oeffnen = urllib.request.urlopen if getattr(urllib.request.urlopen, "__module__", "") != "urllib.request" else _EINZELN.open
        try:
            with oeffnen(req, timeout=timeout) as r:
                roh = r.read(max_bytes + 1)
                if len(roh) > max_bytes: raise RuntimeError("Die Seite ist zu groß (mehr als 2 MB).")
                return r.status, roh, url
        except urllib.error.HTTPError as f:
            ziel = (f.headers or {}).get("Location") if f.code in (301, 302, 303, 307, 308) else None
            if not ziel: return f.code, b"", url
            neu = urllib.parse.urljoin(url, ziel)
            try: pruefen(neu)
            except ValueError: raise RuntimeError("Die Seite leitet auf eine Adresse ohne https bzw. eine nicht erlaubte Adresse weiter.")
            url = neu
        except (urllib.error.URLError, socket.timeout, TimeoutError, ConnectionError) as f:
            raise Unklar(f"Netzwerkfehler: {getattr(f, 'reason', f)}")
    raise RuntimeError("Die Seite leitet zu oft weiter (mehr als 5 Mal).")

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
