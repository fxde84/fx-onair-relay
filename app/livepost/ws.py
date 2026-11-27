"""Kleiner WebSocket-Client (RFC 6455) ohne Fremdpakete – für OBS (ws://) und später Twitch EventSub (wss://).

Nur Text-Nachrichten. Ping wird automatisch mit Pong beantwortet. recv(timeout) liefert None, wenn nichts kam.
"""
import base64, hashlib, os, select, socket, ssl, struct, urllib.parse

GUID = "258EAFA5-E914-47DA-95CA-C5AB0DC85B11"

class Geschlossen(ConnectionError):
    def __init__(self, code=None, grund=""):
        super().__init__(f"WebSocket geschlossen ({code}{': ' + grund if grund else ''})"); self.code, self.grund = code, grund

class WebSocket:
    def __init__(self, url, timeout=10, protokoll=None):
        u = urllib.parse.urlsplit(url)
        if u.scheme not in ("ws", "wss"): raise ValueError("Adresse muss mit ws:// oder wss:// beginnen")
        port = u.port or (443 if u.scheme == "wss" else 80)
        roh = socket.create_connection((u.hostname, port), timeout=timeout)
        if u.scheme == "wss":
            roh = ssl.create_default_context().wrap_socket(roh, server_hostname=u.hostname)
        self.s, self.puffer, self.zu = roh, b"", False
        schl = base64.b64encode(os.urandom(16)).decode()
        pfad = (u.path or "/") + (("?" + u.query) if u.query else "")
        kopf = [f"GET {pfad} HTTP/1.1", f"Host: {u.hostname}:{port}", "Upgrade: websocket", "Connection: Upgrade",
                f"Sec-WebSocket-Key: {schl}", "Sec-WebSocket-Version: 13", "User-Agent: FXDE84-Live-Posting"]
        if protokoll: kopf.append(f"Sec-WebSocket-Protocol: {protokoll}")
        self.s.sendall(("\r\n".join(kopf) + "\r\n\r\n").encode())
        antwort = b""
        while b"\r\n\r\n" not in antwort:
            stueck = self.s.recv(4096)
            if not stueck: raise ConnectionError("Server hat die Verbindung beim Aufbau beendet")
            antwort += stueck
            if len(antwort) > 65536: raise ConnectionError("Antwort beim Verbindungsaufbau zu groß")
        kopfteil, self.puffer = antwort.split(b"\r\n\r\n", 1)
        zeilen = kopfteil.decode("latin-1").split("\r\n")
        if " 101 " not in zeilen[0] + " ": raise ConnectionError(f"Kein WebSocket-Server: {zeilen[0]}")
        felder = {z.split(":", 1)[0].strip().lower(): z.split(":", 1)[1].strip() for z in zeilen[1:] if ":" in z}
        soll = base64.b64encode(hashlib.sha1((schl + GUID).encode()).digest()).decode()
        if felder.get("sec-websocket-accept") != soll: raise ConnectionError("WebSocket-Handshake ungültig")
        self.s.settimeout(30)

    # ---------- senden ----------
    def _rahmen(self, op, daten):
        kopf = bytes([0x80 | op])
        n = len(daten)
        if n < 126: kopf += bytes([0x80 | n])
        elif n < 65536: kopf += bytes([0x80 | 126]) + struct.pack("!H", n)
        else: kopf += bytes([0x80 | 127]) + struct.pack("!Q", n)
        maske = os.urandom(4)
        self.s.sendall(kopf + maske + bytes(b ^ maske[i % 4] for i, b in enumerate(daten)))
    def send(self, text): self._rahmen(0x1, text.encode("utf-8"))

    # ---------- empfangen ----------
    def _bereit(self, timeout):
        if self.puffer: return True
        if isinstance(self.s, ssl.SSLSocket) and self.s.pending(): return True
        r, _, _ = select.select([self.s], [], [], timeout)
        return bool(r)
    def _lesen(self, n):
        while len(self.puffer) < n:
            stueck = self.s.recv(max(4096, n - len(self.puffer)))
            if not stueck: self.zu = True; raise Geschlossen(1006, "Verbindung abgebrochen")
            self.puffer += stueck
        d, self.puffer = self.puffer[:n], self.puffer[n:]
        return d
    def recv(self, timeout=None):
        """Nächste Text-Nachricht oder None (Zeit abgelaufen). Wirft Geschlossen."""
        teile, art = [], None
        while True:
            if not teile and timeout is not None and not self._bereit(timeout): return None
            b1, b2 = self._lesen(2)
            fin, op, maskiert, n = b1 & 0x80, b1 & 0x0F, b2 & 0x80, b2 & 0x7F
            if n == 126: n = struct.unpack("!H", self._lesen(2))[0]
            elif n == 127: n = struct.unpack("!Q", self._lesen(8))[0]
            maske = self._lesen(4) if maskiert else None
            daten = self._lesen(n)
            if maske: daten = bytes(b ^ maske[i % 4] for i, b in enumerate(daten))
            if op == 0x9: self._rahmen(0xA, daten); continue          # Ping -> Pong
            if op == 0xA: continue
            if op == 0x8:
                code = struct.unpack("!H", daten[:2])[0] if len(daten) >= 2 else None
                grund = daten[2:].decode("utf-8", "replace")
                try: self._rahmen(0x8, daten[:2])
                except OSError: pass
                self.zu = True; raise Geschlossen(code, grund)
            if op in (0x1, 0x2): art, teile = op, [daten]
            elif op == 0x0: teile.append(daten)
            if fin and teile:
                d = b"".join(teile)
                return d.decode("utf-8", "replace") if art == 0x1 else d

    def close(self, code=1000):
        if not self.zu:
            try: self._rahmen(0x8, struct.pack("!H", code))
            except OSError: pass
        self.zu = True
        try: self.s.close()
        except OSError: pass
