"""Doppelstart-Schutz: zweiter Start holt die laufende App nach vorn; die App antwortet NICHT auf den Gruß der Werkzeuge-App;
belegt ein fremdes Programm den Port (falsche Antwort oder keine), startet die App trotzdem."""
import socket, subprocess, sys, threading, time
from hilfe import *

def senden(port, gruss, warte=3):
    with socket.create_connection(("127.0.0.1", port), timeout=2) as c:
        c.settimeout(warte); c.sendall(gruss)
        try: return c.recv(64)
        except socket.timeout: return None

frisch()
# 1. Zweiter Start
p2 = subprocess.Popen([sys.executable, str(APP / "FXDE84-Live-Posting.pyw"), "--browser", "--kein-browser"], env=UMGEBUNG,
                      stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
try: rc = p2.wait(10)
except subprocess.TimeoutExpired: p2.kill(); rc = None
pruefe("zweiter Start beendet sich sofort wieder", rc == 0, rc)
pruefe("erste App meldet: Fenster nach vorn geholt", warten_bis(lambda: any("läuft schon" in t for t in log()), 5))
pruefe("erste App läuft weiter", api("zustand")["version"])

# 2. Gruß der Werkzeuge-App wird nicht beantwortet
n_vorher = sum("läuft schon" in t for t in log())
for g in (b"FXDE84-Werkzeuge: zeigen\n", b"FXDE84-Live-Posting: zeigen", b"irgendwas\n"):
    pruefe(f"kein „ok“ auf fremden/unvollständigen Gruß {g[:28]!r}", senden(EINZEL, g, 1.5) in (None, b""))
pruefe("fremder Gruß holt kein Fenster nach vorn", sum("läuft schon" in t for t in log()) == n_vorher)
pruefe("richtiger Gruß bekommt „ok“", senden(EINZEL, b"FXDE84-Live-Posting: zeigen\n") == b"FXDE84-Live-Posting: ok\n")
for port in (42002, 42102, 42001):
    try: socket.create_connection(("127.0.0.1", port), timeout=1).close(); belegt = True
    except OSError: belegt = False
    pruefe(f"Live-Posting belegt Port {port} nicht", not belegt)

# 3. Nachahmer auf dem Port
def nachahmer(antwort):
    s = socket.socket(); s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    for _ in range(50):   # der vorige Nachahmer gibt den Port erst kurz nach close() frei
        try: s.bind(("127.0.0.1", EINZEL)); break
        except OSError: time.sleep(0.2)
    s.listen(4)
    def lauf():
        while True:
            try: c, _ = s.accept()
            except OSError: return
            with c:
                try:
                    c.recv(64)
                    if antwort: c.sendall(antwort)
                    else: time.sleep(4)
                except OSError: pass
    threading.Thread(target=lauf, daemon=True).start(); return s
for name, antwort in (("antwortet mit Werkzeuge-„ok“", b"FXDE84-Werkzeuge: ok\n"), ("schweigt", None)):
    app_stoppen(); s = nachahmer(antwort)
    try:
        app_starten()
        pruefe(f"Port belegt, Nachahmer {name}: App startet trotzdem", api("zustand")["version"])
        pruefe(f"… und schreibt einen Hinweis ins Protokoll ({name})", any("anderen Programm" in t for t in log()))
    finally:
        app_stoppen()
        try: s.shutdown(socket.SHUT_RDWR)
        except OSError: pass
        s.close()
fertig()
