"""Helfer für alle Tests: App starten/stoppen, API aufrufen, OBS-Attrappe steuern, Netz-Mitschrift lesen, prüfen."""
import json, os, pathlib, signal, subprocess, sys, time, urllib.request

T = pathlib.Path(os.environ.get("LP_TEST", "/tmp/lp-test")); APP = T / "app"; AUS = T / "aus"; DATEN = T / "daten"
HIER = pathlib.Path(__file__).resolve().parent
PORT, OBS_PORT, EINZEL = 8791, 4466, 42184
UMGEBUNG = {**os.environ, "LP_DATEN": str(DATEN), "LP_AUS": str(AUS), "LP_EINZEL_PORT": str(EINZEL), "PYTHONPATH": str(HIER / "attrappen_py"), "LP_WINREG": "winreg_attrappe", "LP_POWERSHELL": str(HIER / "attrappen_py" / "powershell_attrappe.py"), "LP_TWITCH_WS": "ws://127.0.0.1:4468/ws?keepalive_timeout_seconds=10", "LP_ABFRAGE_SEK": "1", "PYTHONUTF8": "1"}

n = [0]
def pruefe(name, bed, info=""):
    n[0] += 1; print(("OK   " if bed else "FEHL ") + name + (f"  [{info}]" if info and not bed else ""), flush=True); assert bed, name
def fertig(): print(f"\n{n[0]} Prüfungen bestanden")

# ---------- App ----------
def app_starten(*extra):
    (DATEN / "letzte-adresse.txt").unlink(missing_ok=True)
    p = subprocess.Popen([sys.executable, str(APP / "FX-OnAir-Relay.pyw"), "--browser", "--port", str(PORT), "--kein-browser", *extra],
                         env=UMGEBUNG, stdout=open(AUS / "app.log", "a"), stderr=subprocess.STDOUT, start_new_session=True)
    for _ in range(100):
        if (DATEN / "letzte-adresse.txt").is_file():
            try: api("zustand"); return p
            except Exception: pass
        time.sleep(0.1)
    raise SystemExit("App startet nicht – siehe aus/app.log")
def app_stoppen():
    subprocess.run(["pkill", "-f", "FX-OnAir-Relay.pyw"], check=False); time.sleep(0.6)
def adresse():
    a = (DATEN / "letzte-adresse.txt").read_text(); return a.split("/index.html#schluessel=")
def api(name, *a, roh=False):
    basis, schl = adresse()
    r = urllib.request.Request(basis + "/api/" + name, data=json.dumps(list(a)).encode(), headers={"X-Schluessel": schl, "Content-Type": "application/json"})
    j = json.loads(urllib.request.urlopen(r, timeout=20).read())
    if roh: return j
    if not j["ok"]: raise RuntimeError(j["fehler"])
    return j["wert"]
def api_fehler(name, *a):
    j = api(name, *a, roh=True); return None if j["ok"] else j["fehler"]
def warten_aufgabe():
    for _ in range(300):
        s = api("aufgabe_status")
        if not s["laeuft"]: return s
        time.sleep(0.1)
    raise SystemExit("Aufgabe hängt")
def warten_bis(f, sek=10, schritt=0.1):
    ende = time.time() + sek
    while time.time() < ende:
        try:
            w = f()
            if w: return w
        except Exception: pass
        time.sleep(schritt)
    return None
def log(): return [z["t"] for z in api("protokoll", 0)]

# ---------- OBS-Attrappe ----------
def twitch(befehl):
    return json.loads(urllib.request.urlopen(f"http://127.0.0.1:4469/{befehl}", timeout=5).read())
TWITCH_CID = "abcdefghijklmnopqrstuvwxyz0123"
YT_CID = "123456789012-abcdefghijklmnop.apps.googleusercontent.com"; YT_SECRET = "GOCSPX-GEHEIM-yt-secret"
KICK_CID = "01KICKTESTCLIENT00000001"; KICK_SECRET = "kick-GEHEIM-secret-abcdefgh"

def obs(befehl):
    return json.loads(urllib.request.urlopen(f"http://127.0.0.1:{OBS_PORT + 1}/{befehl}", timeout=5).read())

# ---------- Attrappe Streamlabs / Meld / vMix (0.17.0, programme_attrappe.py) ----------
PROG_BASIS = 4470
PROG_PORT = {"streamlabs": PROG_BASIS, "meld": PROG_BASIS + 1, "vmix": PROG_BASIS + 2}
SL_TOKEN = "sl-GEHEIM-token-abcdef123456"
def prog(p, befehl):
    return json.loads(urllib.request.urlopen(f"http://127.0.0.1:{PROG_BASIS + 3}/{p}/{befehl}", timeout=5).read())

# ---------- Netz ----------
def netz():
    try: return (AUS / "netz.log").read_text(encoding="utf-8").splitlines()
    except OSError: return []
def netz_leeren(): (AUS / "netz.log").write_text("")
def schalter(name, an=True):
    p = AUS / name
    if an: p.write_text("1")
    else: p.unlink(missing_ok=True)

# ---------- Grundzustand für einen Test ----------
OBS_PW = "obs-GEHEIM-passwort"
HOOK = "https://discord.com/api/webhooks/123456789/hook-GEHEIM-abcdefghijkl"
X = {"api_key": "xk-GEHEIM-0001", "api_secret": "xs-GEHEIM-0002", "access_token": "xt-GEHEIM-0003", "access_secret": "xa-GEHEIM-0004"}
def alles_einrichten(wartezeit=1):
    """OBS, Discord, X eintragen, testen, einschalten; Stream-Daten setzen."""
    api("einstellungen_speichern", {"wartezeit": wartezeit, "obs": {"host": "127.0.0.1", "port": OBS_PORT},
        "stream": {"kanal": "FXDE84", "titel": "Testtitel", "spiel": "Testspiel", "links": {"twitch": "https://twitch.tv/fxde84"}, "plattformen": ["twitch"], "hauptlink": "twitch"}})
    api("zugang_speichern", "obs", {"passwort": OBS_PW}); api("zugang_testen", "obs"); warten_aufgabe()
    api("zugang_speichern", "discord", {"webhook": HOOK}); api("zugang_testen", "discord"); warten_aufgabe()
    api("zugang_speichern", "x", X); api("zugang_testen", "x"); warten_aufgabe()
    api("plattform_schalten", "discord", True); api("plattform_schalten", "x", True)
    return warten_bis(lambda: api("zustand")["obs"]["verbunden"], 15)

def geheim_suchen():
    """Sucht „GEHEIM“ in allen Daten der App (nicht im Tresor der Attrappe). Rückgabe Liste der Fundstellen."""
    funde = []
    for p in DATEN.rglob("*"):
        if p.is_file() and b"GEHEIM" in p.read_bytes(): funde.append(str(p.relative_to(DATEN)))
    return funde

def frisch(*extra):
    """Sauberer Ausgangszustand: App aus, Daten und Mitschriften weg (OBS-Attrappe läuft weiter), App an."""
    import shutil
    app_stoppen()
    shutil.rmtree(DATEN, ignore_errors=True); DATEN.mkdir(parents=True)
    for p in AUS.iterdir():
        if p.name not in ("obs.log", "app.log", "twitch.log", "programme.log"): p.unlink() if p.is_file() else shutil.rmtree(p)
    try: obs("aus"); obs(f"passwort?pw={OBS_PW}"); obs("zu?an=0")
    except Exception: pass
    try: twitch("stumm?an=0")
    except Exception: pass
    for p in PROG_PORT:
        try: prog(p, "aus"); prog(p, "zu?an=0"); prog(p, "trennen")
        except Exception: pass
    return app_starten(*extra)


# ---------- Oberfläche: Einrichtung mit Karten (Lightbox) und Tutorial (0.9.0) ----------
ALLE_ANTWORTEN = {"programm": "obs", "streamen": ["twitch", "youtube", "kick"], "posten": ["discord", "x", "facebook", "instagram"]}
def popup_zu(s):
    """Willkommen/Einstiegs-Assistent (seit 0.15.0, ersetzt das Fragen-Pop-up) mit „Überspringen“ schließen, falls er offen ist."""
    if s.is_visible("#assistent"):
        s.click("#as-ueberspringen"); s.wait_for_selector("#assistent", state="hidden"); s.wait_for_timeout(200)
def karte(s, name):
    """Karte der Einrichtung öffnen (Lightbox links). Wechselt auf „Einrichtung“, schließt Pop-up und andere Karte."""
    popup_zu(s)
    if not s.is_visible("#s-einrichtung"):
        s.click('[data-seite="einrichtung"]'); s.wait_for_timeout(300)
    if s.is_visible(f'#ei-lb-inhalt > [data-schritt="{name}"]'): return
    if not s.is_visible(f'#ei-schritte > [data-schritt="{name}"]') and not api("tutorial_stand")["start_fertig"]:
        # 0.13.0: ohne beantwortete Einstiegsfragen zeigt die Einrichtung nur Eingerichtetes → für Tests alle Plattformen wählen
        api("tutorial_antworten", ALLE_ANTWORTEN, "start"); s.reload(); s.wait_for_timeout(1500)
        popup_zu(s)
        if not s.is_visible("#s-einrichtung"): s.click('[data-seite="einrichtung"]'); s.wait_for_timeout(300)
    if s.is_visible("#ei-lightbox"): s.click("#ei-lb-x")
    s.click(f'#ei-schritte > [data-schritt="{name}"] .schritt-kopf')
    s.wait_for_selector(f'#ei-lb-inhalt > [data-schritt="{name}"]')
def test_klicken(s, p, timeout=15000):
    """Klickt „Testen“ beim Zugang p und wartet, bis der Klick fertig ist: Das Ergebnisfeld hat dann „ok“ oder „fehler“.
    Nicht auf „getestet“ im Stand warten: Den setzt auch die Zustandsabfrage alle 2 s, sobald der Test eingetragen ist –
    die Aufgabe läuft dann noch, das Ergebnisfeld zeigt noch „Teste …“ und ein weiterer Test würde abgelehnt (12.12.2026)."""
    s.click(f'[data-testen="{p}"]')
    s.wait_for_function(f"/\\b(ok|fehler)\\b/.test(document.querySelector('#ei-{p}-ergebnis').className)", timeout=timeout)
def karte_zu(s):
    if s.is_visible("#ei-lightbox"): s.click("#ei-lb-x"); s.wait_for_selector("#ei-lightbox", state="hidden")
