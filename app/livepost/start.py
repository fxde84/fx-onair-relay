"""Start der App: eigenes Fenster (pywebview) oder – ohne pywebview bzw. mit --browser – als Seite im Browser.

Optionen: --versteckt   ohne Fenster starten (Autostart; nur Symbol neben der Uhr)
          --testprofil-zuruecksetzen   nur mit LP_TESTPROFIL=1: Testprofil löschen (Ordner _testprofil + Test-Tresor)
          --browser     Browser-Modus erzwingen (Tests), --port <n> fester Port, --kein-browser öffnet keinen Tab
Es läuft immer nur EINE Instanz (sonst würde doppelt gepostet). Ein zweiter Start holt die laufende nach vorn.
"""
import http.server, io, json, os, secrets, socket, sys, threading, time, webbrowser
from . import ablauf, api as api_mod, einstellungen, hinweis, kick, pfade, programme, protokoll, quellen, tray as tray_mod, twitch, umzug, updates, videos, youtube
from .protokoll import LOG

ARG = sys.argv[1:]
EINZEL_PORT = int(os.environ.get("LP_EINZEL_PORT") or (42085 if pfade.TESTPROFIL else 42084))   # Testprofil läuft neben der echten App
GRUSS, ANTWORT = b"FX-OnAir-Relay: zeigen\n", b"FX-OnAir-Relay: ok\n"
NEU_ANTWORT = b"FX-OnAir-Relay: neu\n"   # Antwort auf den Gruß der alten App (bis 0.13.0): „hier läuft schon die neue“

class LogStrom(io.TextIOBase):   # print() und Fehlermeldungen landen im Protokoll (pythonw hat keine Konsole)
    def __init__(self): self.puffer = ""
    def write(self, s):
        self.puffer += s
        while "\n" in self.puffer:
            z, self.puffer = self.puffer.split("\n", 1)
            if z.strip(): LOG.schreiben(z)
        return len(s)
    def flush(self):
        if self.puffer.strip(): LOG.schreiben(self.puffer)
        self.puffer = ""

API = None
SCHLUESSEL = secrets.token_urlsafe(24); HOST = [""]; ADRESSE = [""]
FENSTER = [None]; DARF_ZU = [False]

class Handler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k): super().__init__(*a, directory=str(pfade.UI), **k)
    def log_message(self, *a): pass
    def end_headers(self): self.send_header("Cache-Control", "no-store"); super().end_headers()
    def do_GET(self):
        if self.headers.get("Host") != HOST[0]: self.send_error(403); return
        super().do_GET()
    def do_POST(self):
        if self.headers.get("Host") != HOST[0] or not secrets.compare_digest(self.headers.get("X-Schluessel") or "", SCHLUESSEL) or not self.path.startswith("/api/"):
            self.send_error(403); return
        name = self.path[5:]; laenge = int(self.headers.get("Content-Length") or 0)
        try: args = json.loads(self.rfile.read(laenge) or b"[]") if laenge else []
        except ValueError: self.send_error(400); return
        f = getattr(API, name, None)
        if not f or name.startswith("_") or not callable(f): self.send_error(404); return
        try: erg = {"ok": True, "wert": f(*args)}
        except Exception as e: erg = {"ok": False, "fehler": protokoll.verbergen(str(e))}
        daten = json.dumps(erg, ensure_ascii=False, default=str).encode("utf-8")
        self.send_response(200); self.send_header("Content-Type", "application/json; charset=utf-8"); self.send_header("Content-Length", str(len(daten)))
        self.end_headers(); self.wfile.write(daten)

def server_starten():
    port = int(ARG[ARG.index("--port") + 1]) if "--port" in ARG else 0
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", port), Handler)
    HOST[0] = f"127.0.0.1:{srv.server_address[1]}"
    ADRESSE[0] = f"http://{HOST[0]}/index.html#schluessel={SCHLUESSEL}"
    (pfade.DATEN / "letzte-adresse.txt").write_text(ADRESSE[0], encoding="utf-8")
    threading.Thread(target=srv.serve_forever, daemon=True, name="HTTP").start()
    return srv

def oeffnen():
    w = FENSTER[0]
    if w:
        try: w.show(); w.restore(); w.on_top = True; w.on_top = False
        except Exception as f: LOG.schreiben(f"Fenster ließ sich nicht öffnen: {f}", "warn")
    elif ADRESSE[0]: webbrowser.open(ADRESSE[0])

def freier_port():
    """Freier Port vom Betriebssystem (Windows: 49152–65535) – kollidiert nie mit festen Ports anderer Apps (42001, 42002, 42102 …)."""
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0)); return s.getsockname()[1]

def einzelinstanz():
    """True: diese Instanz läuft. False: es läuft schon eine (die wurde nach vorn geholt).
    Eigener Port 42084 und eigener Gruß – nie die der Werkzeuge-App (42002/42102, „FXDE84-Werkzeuge: …“).
    Die alte App „FXDE84 Live-Posting“ (bis 0.13.0) prüft main() vorher (umzug.alte_app_laeuft).
    Nur die exakt passende Antwort heißt „läuft schon“; alles andere (fremdes Programm, keine Antwort) = trotzdem starten."""
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    if hasattr(socket, "SO_EXCLUSIVEADDRUSE"): s.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
    try: s.bind(("127.0.0.1", EINZEL_PORT)); s.listen(4)
    except OSError:
        s.close()
        try:
            with socket.create_connection(("127.0.0.1", EINZEL_PORT), timeout=2) as c:
                c.settimeout(3); c.sendall(GRUSS)
                if c.recv(64) == ANTWORT: return False
        except OSError: pass
        LOG.schreiben(f"Port {EINZEL_PORT} gehört einem anderen Programm – Schutz vor Doppelstart nicht aktiv.", "warn")
        return True
    def lauschen():
        while True:
            try:
                c, _ = s.accept()
                with c:
                    c.settimeout(2)
                    g = c.recv(64)
                    if g == GRUSS: c.sendall(ANTWORT); LOG.schreiben("Die App läuft schon – Fenster nach vorn geholt."); oeffnen()
                    elif g == umzug.ALT_GRUSS: c.sendall(NEU_ANTWORT)
            except OSError: time.sleep(0.2)
    threading.Thread(target=lauschen, daemon=True).start()
    return True

def fenster_schliessen(fenster, darf_zu, in_leiste, beschaeftigt):
    """Entscheidet beim Klick auf ✕: True = Fenster darf zu, False = bleibt.
    Ausblenden (Symbol neben der Uhr) geschieht in einem eigenen Thread, NICHT im Schließ-Ereignis selbst: pywebview unter
    Windows hängt sonst (pywebview-Fehler #1103) – danach blieb das Fenster beim Zurückholen grau."""
    if darf_zu: return True
    if in_leiste:
        threading.Thread(target=fenster.hide, daemon=True, name="Fenster-ausblenden").start()
        LOG.schreiben("Fenster geschlossen – die App läuft im Hintergrund weiter (Symbol neben der Uhr)."); return False
    if beschaeftigt:
        LOG.schreiben("Bitte warten: Es wird gerade gepostet. Danach lässt sich das Fenster schließen.", "warn"); return False
    return True

def windows_hell():
    """True, wenn Windows für Apps den hellen Modus nutzt (Einstellungen → Personalisierung → Farben)."""
    if os.name != "nt": return False
    try:
        import winreg
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Windows\CurrentVersion\Themes\Personalize") as k:
            return winreg.QueryValueEx(k, "AppsUseLightTheme")[0] == 1
    except OSError: return False

def grundfarbe():
    """Farbe des Fensters, bevor die Oberfläche geladen ist – passend zu Hell/Dunkel (App-Hintergrund der Farbtabelle)."""
    try: thema = einstellungen.lesen()["fenster"].get("thema", "system")
    except Exception: thema = "system"
    return "#f2f6f5" if thema == "hell" or (thema == "system" and windows_hell()) else "#101417"

def meldung_fenster(text):
    """Kurze Windows-Meldung (vor dem Start der Oberfläche, z. B. „alte Version läuft noch“). Außerhalb von Windows nichts."""
    if os.name != "nt": return
    try:
        import ctypes
        ctypes.windll.user32.MessageBoxW(0, text, pfade.NAME, 0x40 | 0x10000)   # Info-Symbol, im Vordergrund
    except Exception: pass

def testprofil_zuruecksetzen():
    """Löscht das Testprofil: alle Einträge des Test-Tresors und den Ordner _testprofil. Rückgabe (Fehlercode, Text).
    Nie im normalen Profil, nie solange die Test-App läuft. Echte Daten und der echte Tresor bleiben unberührt."""
    import shutil
    from . import tresor
    if not pfade.TESTPROFIL or not tresor.DIENST.endswith(" (Test)"):
        return 2, "Zurücksetzen geht nur im Testprofil (bitte „Testprofil-zuruecksetzen.bat“ benutzen)."
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        try: s.bind(("127.0.0.1", EINZEL_PORT))
        except OSError: return 1, "Das Testprofil läuft noch. Bitte die Test-App beenden (Symbol neben der Uhr → Beenden) und dann noch einmal."
    ziele = set(map(str, range(1, 21)))
    try: ziele |= {z for z in json.loads((pfade.EINST).read_text(encoding="utf-8")).get("discord_ziele", {}) if str(z).isdigit()}
    except (OSError, ValueError, AttributeError): pass
    try:
        for p in tresor.FELDER: tresor.loeschen(p)
        for z in ziele: tresor.webhook_loeschen(z)
        kr = tresor._kr()   # Reste unter dem alten Test-Namen (bis 0.13.0)
        for n in [f"{p}.{f}" for p, fs in tresor.FELDER.items() for f in fs] + [f"discord.webhook-{z}" for z in ziele if z != "1"]:
            try: kr.delete_password(tresor.ALT_DIENST, n)
            except Exception: pass
    except tresor.TresorFehler as f: return 1, f"Fehler: {f}"
    ordner = pfade.TESTPROFIL_ORDNER
    if ordner.name == "_testprofil" and ordner.is_dir(): shutil.rmtree(ordner)
    return 0, "Testprofil zurückgesetzt. Beim nächsten Start von „Testprofil-Start.bat“ siehst du die App wie ein neuer Nutzer."

def main():
    global API
    if "--testprofil-zuruecksetzen" in ARG:   # Testprofil-zuruecksetzen.bat: nur löschen, App nicht starten
        rc, text = testprofil_zuruecksetzen(); print(text, file=sys.__stdout__ or sys.stdout); sys.exit(rc)
    if "--verknuepfung" not in ARG and umzug.alte_app_laeuft(EINZEL_PORT):   # alte App (bis 0.13.0) läuft: nicht starten, nichts umziehen
        text = umzug.meldung_alte_app(); print(text, file=sys.__stdout__ or sys.stdout); meldung_fenster(text); return
    bericht = umzug.daten_umziehen()   # vor allem anderen: nichts darf den neuen Datenordner vorher mit Standardwerten füllen
    pfade.anlegen()
    if sys.stdout is None or "--browser" in ARG or not sys.stdout.isatty(): sys.stdout = sys.stderr = LogStrom()
    if "--verknuepfung" in ARG:   # Desktop-Verknüpfung-erstellen.bat: nur Verknüpfung anlegen, App nicht starten
        from . import verknuepfung
        try: pfad = verknuepfung.erstellen(); text = f"Desktop-Verknüpfung angelegt: {pfad}"
        except Exception as f: text = f"Fehler: {f}"
        LOG.schreiben(text, "fehler" if text.startswith("Fehler") else "ok"); print(text, file=sys.__stdout__ or sys.stdout); return
    if not einzelinstanz(): return
    try: bericht += umzug.rest_umziehen()
    except Exception as f: bericht.append(f"Umzug auf den neuen Namen: {f}")
    for z in bericht:
        LOG.schreiben(z, "warn" if " nicht" in z or "ging nicht" in z else "ok"); protokoll.verlauf("einstellung", "Umzug: " + z)
    protokoll.aufraeumen()
    try: updates.start_merken()
    except Exception as f: LOG.schreiben(f"Version merken: {f}", "warn")
    webview = None
    if "--browser" not in ARG:
        try: import webview
        except ImportError: LOG.schreiben("pywebview fehlt – die App öffnet sich im Browser. Für ein eigenes Fenster: pip install pywebview", "warn")
    LOG.schreiben(f"{pfade.NAME} {pfade.VERSION} gestartet · Daten: {pfade.DATEN}{' (portabel)' if pfade.PORTABEL else ''}"
                  + (" · Testprofil: eigene Daten und Zugänge, Autostart/Verknüpfung/Update gesperrt" if pfade.TESTPROFIL else ""))
    lauf = ablauf.Ablauf(); waechter = programme.Waechter(lauf.melden); tw = twitch.Waechter(lauf.melden)
    yt = youtube.Waechter(lauf.melden); kk = kick.Waechter(lauf.melden)
    stream_quellen = {"twitch": tw, "youtube": yt, "kick": kk}
    lauf.obs_verbunden = lambda: bool(waechter.zustand.get("verbunden"))
    lauf.zusatz_daten = quellen.daten
    lauf.weitere_live = lambda quelle: [q for q, w in stream_quellen.items() if q != quelle and w.zustand.get("live")]
    def beenden():
        if api_mod.laeuft() or lauf.post_lock.locked():
            LOG.schreiben("Bitte kurz warten: Es wird gerade gepostet bzw. getestet. Danach beenden.", "warn"); return
        DARF_ZU[0] = True
        if FENSTER[0]:
            try: FENSTER[0].destroy()
            except Exception: os._exit(0)
        else: os._exit(0)
    tray = tray_mod.Tray(oeffnen, beenden, lambda: waechter.zustand.get("live") or any(w.zustand.get("live") for w in stream_quellen.values()))
    api_mod.K.ablauf, api_mod.K.waechter, api_mod.K.tray, api_mod.K.twitch = lauf, waechter, tray, tw
    api_mod.K.beenden = beenden
    vid = videos.Videos(); vid.stream_ids = lambda: set(yt.ids)
    api_mod.K.youtube, api_mod.K.kick, api_mod.K.videos = yt, kk, vid
    API = api_mod.Api()
    hinweis.zeigen = tray.melden   # Windows-Benachrichtigung über das Symbol neben der Uhr (0.12.0)
    waechter.start(); tw.start(); yt.start(); kk.start(); vid.start(); tray.starten()
    lauf.ende_nachholen()          # Discord-Nachricht nach dem Stream-Ende ändern, falls die App dabei zu war
    def pflege():   # beim Start und dann alle 24 Stunden: alte Daten löschen, YouTube-Kanalname auffrischen, nach Updates suchen
        time.sleep(30)
        while True:
            try: API.taeglich_pflegen()
            except Exception as f: LOG.schreiben(f"Tägliche Pflege: {f}", "warn")
            time.sleep(24 * 3600)
    threading.Thread(target=pflege, daemon=True, name="Pflege").start()
    versteckt = "--versteckt" in ARG
    if webview:
        fenster = webview.create_window(pfade.ANZEIGE, str(pfade.UI / "index.html"), js_api=API, width=1180, height=820, min_size=(900, 600),
                                        background_color=grundfarbe(), hidden=versteckt)
        FENSTER[0] = fenster
        def schliessen():
            return fenster_schliessen(fenster, darf_zu=DARF_ZU[0], in_leiste=tray.da and einstellungen.lesen()["fenster"]["in_leiste"],
                                      beschaeftigt=api_mod.laeuft() or lauf.post_lock.locked())
        try: fenster.events.closing += schliessen
        except Exception: pass
        symbol = pfade.RESSOURCEN / "fx-onair-relay.ico"
        extra = {"icon": str(symbol)} if symbol.is_file() else {}
        # Eigener freier Port vom Betriebssystem (nie 42001): Mit private_mode=False ohne http_port nähme pywebview immer
        # Port 42001 – den benutzt auch die Werkzeuge-App; lief diese App im Hintergrund, öffnete sich sonst im
        # Werkzeuge-Fenster diese Oberfläche. private_mode=True: die App speichert nichts im Browser-Speicher.
        webview.start(http_server=True, http_port=freier_port(), private_mode=True, **extra)
        tray.stoppen()
        while lauf.post_lock.locked() or api_mod.laeuft(): time.sleep(0.5)
        os._exit(0)
    server_starten()
    LOG.schreiben("Oberfläche im Browser: " + ADRESSE[0].split("#")[0])
    if "--kein-browser" not in ARG and not versteckt: webbrowser.open(ADRESSE[0])
    try:
        while True: time.sleep(3600)
    except KeyboardInterrupt: pass
