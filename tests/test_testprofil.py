"""Testprofil (0.11.2): Mit LP_TESTPROFIL=1 startet die App wie bei einem neuen Nutzer – eigener Datenordner (app/_testprofil/daten),
eigener Tresor-Name, eigener Port; Autostart, Desktop-Verknüpfung und Update-Installation sind gesperrt. Zurücksetzen löscht nur das Testprofil."""
import json, os, pathlib, shutil, socket, subprocess, sys, tempfile
from hilfe import *
from playwright.sync_api import sync_playwright

KOPIE = pathlib.Path(tempfile.mkdtemp(prefix="lp-testprofil-")); shutil.copytree(APP, KOPIE / "app", ignore=shutil.ignore_patterns("__pycache__", "_testprofil"))
APPDATA = KOPIE / "appdata"; TAUS = KOPIE / "aus"; TAUS.mkdir()
BASIS = {k: v for k, v in UMGEBUNG.items() if k not in ("LP_DATEN", "LP_EINZEL_PORT", "LP_TESTPROFIL")}
BASIS.update({"APPDATA": str(APPDATA), "LP_AUS": str(TAUS)})

def py(code, test=True, **mehr):
    env = {**BASIS, **({"LP_TESTPROFIL": "1"} if test else {}), **mehr}
    r = subprocess.run([sys.executable, "-c", "import sys; sys.path.insert(0, sys.argv[1]);\n" + code, str(KOPIE / "app")],
                       env=env, capture_output=True, text=True, timeout=60)
    if r.returncode: raise SystemExit("Unterprozess-Fehler:\n" + r.stderr[-1500:])
    return json.loads(r.stdout.strip().splitlines()[-1])

# 1. Pfade, Tresor-Name, Port
ZEIG = "from livepost import pfade, tresor, start; import json; print(json.dumps([str(pfade.DATEN), pfade.TESTPROFIL, pfade.ANZEIGE, tresor.DIENST, start.EINZEL_PORT, pfade.PORTABEL]))"
d, t, anz, dienst, port, portabel = py(ZEIG, test=False)
pruefe("normal: Daten unter %APPDATA%", d == str(APPDATA / "FXDE84 Live-Posting"), d)
pruefe("normal: kein Testprofil, Name und Tresor wie bisher", (t, anz, dienst) == (False, "FXDE84 Live-Posting", "FXDE84 Live-Posting"), (t, anz, dienst))
pruefe("normal: Port 42084", port == 42084, port)
d, t, anz, dienst, port, portabel = py(ZEIG)
pruefe("Testprofil: Daten in app/_testprofil/daten", d == str(KOPIE / "app" / "_testprofil" / "daten"), d)
pruefe("Testprofil: erkannt und im Namen gekennzeichnet", t is True and anz == "FXDE84 Live-Posting – Testprofil", anz)
pruefe("Testprofil: eigener Tresor-Name", dienst == "FXDE84 Live-Posting (Test)", dienst)
pruefe("Testprofil: eigener Port 42085", port == 42085, port)
pruefe("Testprofil gilt nicht als portable Version", portabel is False)
pruefe("LP_DATEN (Tests) hat Vorrang vor dem Testprofil", py(ZEIG, LP_DATEN=str(KOPIE / "x"))[0] == str(KOPIE / "x"))
pruefe("LP_EINZEL_PORT hat Vorrang vor dem Testprofil", py(ZEIG, LP_EINZEL_PORT="42999")[4] == 42999)
for wert in ("0", "", "nein"):
    pruefe(f"LP_TESTPROFIL={wert!r} schaltet das Testprofil nicht ein", py(ZEIG, test=False, LP_TESTPROFIL=wert)[1] is False)

# 2. Zugangsdaten landen im Test-Tresor, der echte bleibt unsichtbar
(TAUS / "tresor.json").write_text(json.dumps({"FXDE84 Live-Posting|discord.webhook": "https://echt"}), encoding="utf-8")
w = py("from livepost import tresor; import json; tresor.speichern('kick', {'client_secret': 'neu'}); print(json.dumps([tresor.webhook_da('1'), tresor.lesen('discord')['webhook']]))")
pruefe("Testprofil sieht den echten Discord-Webhook nicht", w == [False, ""], w)
tr = json.loads((TAUS / "tresor.json").read_text(encoding="utf-8"))
pruefe("Speichern im Testprofil schreibt unter „FXDE84 Live-Posting (Test)“", tr.get("FXDE84 Live-Posting (Test)|kick.client_secret") == "neu", tr)
pruefe("echter Tresor-Eintrag bleibt unverändert", tr.get("FXDE84 Live-Posting|discord.webhook") == "https://echt")

# 3. Sperren: Autostart, Desktop-Verknüpfung, Update installieren
SPERR = """from livepost import autostart, verknuepfung, updates; import json
def fehler(f, *a):
    try: f(*a); return ""
    except Exception as e: return str(e)
print(json.dumps([autostart.moeglich(), verknuepfung.moeglich(), fehler(autostart.setzen, True), fehler(verknuepfung.erstellen),
                  updates.status_fuer_ui()["installieren"], fehler(updates.installieren, lambda: None)]))"""
a_m, v_m, a_f, v_f, u_i, u_f = py(SPERR, LP_UPDATE_ART="installiert")
pruefe("Testprofil: Autostart gesperrt", a_m is False and "Testprofil" in a_f, a_f)
pruefe("Testprofil: Desktop-Verknüpfung gesperrt", v_m is False and "Testprofil" in v_f, v_f)
pruefe("Testprofil: Update wird nicht angeboten und nicht installiert", u_i is False and "Testprofil" in u_f, u_f)
pruefe("Testprofil: Registry-Attrappe blieb leer", not (TAUS / "registry.json").exists() or "FXDE84" not in (TAUS / "registry.json").read_text())
pruefe("normal ist Autostart möglich (Gegenprobe, eigene Registry-Attrappe)", py(SPERR, test=False, LP_AUS=str(KOPIE / "aus-normal"))[0] is True)

# 4. Zurücksetzen
def zuruecksetzen(test=True, **mehr):
    env = {**BASIS, **({"LP_TESTPROFIL": "1"} if test else {}), **mehr}
    return subprocess.run([sys.executable, str(KOPIE / "app" / "FXDE84-Live-Posting.pyw"), "--testprofil-zuruecksetzen"], env=env,
                          capture_output=True, text=True, timeout=60)
TP = KOPIE / "app" / "_testprofil"
def vorbereiten():
    (TP / "daten").mkdir(parents=True, exist_ok=True)
    (TP / "daten" / "einstellungen.json").write_text(json.dumps({"discord_ziele": {"1": {"name": "a"}, "3": {"name": "b"}, "35": {"name": "c"}}}), encoding="utf-8")
    (TAUS / "tresor.json").write_text(json.dumps({
        "FXDE84 Live-Posting|discord.webhook": "echt1", "FXDE84 Live-Posting|discord.webhook-3": "echt3", "FXDE84 Live-Posting|x.api_key": "echtx",
        "FXDE84 Live-Posting (Test)|discord.webhook": "t1", "FXDE84 Live-Posting (Test)|discord.webhook-3": "t3",
        "FXDE84 Live-Posting (Test)|discord.webhook-35": "t35", "FXDE84 Live-Posting (Test)|discord.webhook-7": "t7",
        "FXDE84 Live-Posting (Test)|x.api_key": "tx", "FXDE84 Live-Posting (Test)|obs.passwort": "to"}), encoding="utf-8")
vorbereiten()
r = zuruecksetzen(test=False)
pruefe("ohne Testprofil-Schalter verweigert das Zurücksetzen", r.returncode != 0 and TP.is_dir() and "Testprofil" in (r.stdout + r.stderr), r.stdout + r.stderr)
s = socket.socket(); s.bind(("127.0.0.1", 42995)); s.listen(1)
r = zuruecksetzen(LP_EINZEL_PORT="42995")
s.close()
pruefe("läuft das Testprofil noch, wird nichts gelöscht", r.returncode != 0 and TP.is_dir() and "läuft" in r.stdout, r.stdout + r.stderr)
pruefe("…auch der Test-Tresor bleibt dann", "FXDE84 Live-Posting (Test)|x.api_key" in json.loads((TAUS / "tresor.json").read_text()))
r = zuruecksetzen(LP_EINZEL_PORT="42996")
tr = json.loads((TAUS / "tresor.json").read_text(encoding="utf-8"))
pruefe("Zurücksetzen klappt und meldet es", r.returncode == 0 and "zurückgesetzt" in r.stdout, r.stdout + r.stderr)
pruefe("Ordner _testprofil ist weg", not TP.exists())
pruefe("alle Einträge des Test-Tresors sind weg (auch Kanäle 3, 7, 35)", not [k for k in tr if k.startswith("FXDE84 Live-Posting (Test)|")], tr)
pruefe("echte Tresor-Einträge sind unberührt", {k: v for k, v in tr.items()} == {"FXDE84 Live-Posting|discord.webhook": "echt1",
       "FXDE84 Live-Posting|discord.webhook-3": "echt3", "FXDE84 Live-Posting|x.api_key": "echtx"}, tr)
pruefe("echter Datenordner wurde nicht angelegt oder berührt", not APPDATA.exists())
r = zuruecksetzen(LP_EINZEL_PORT="42996")
pruefe("zweimal Zurücksetzen (schon leer) ist kein Fehler", r.returncode == 0, r.stdout + r.stderr)

# 5. Laufende App im Testprofil: Zustand und Oberfläche
UMGEBUNG["LP_TESTPROFIL"] = "1"; frisch()
z = api("zustand")
pruefe("Zustand meldet das Testprofil", z.get("testprofil") is True and z["autostart_moeglich"] is False and z["autostart"] is False and z["verknuepfung_moeglich"] is False, z.get("testprofil"))
pruefe("Protokoll nennt beim Start das Testprofil", any("Testprofil" in t for t in log()))
basis, schl = adresse(); URL = f"{basis}/index.html#schluessel={schl}"
with sync_playwright() as pw:
    b = pw.chromium.launch(args=["--no-proxy-server"]); s = b.new_page(viewport={"width": 1280, "height": 900})
    s.goto(URL); s.wait_for_timeout(1500); popup_zu(s)
    pruefe("Kopf zeigt die Marke „Testprofil“", s.is_visible("#kopf-testprofil") and s.inner_text("#kopf-testprofil") == "Testprofil")
    pruefe("Fenstertitel nennt das Testprofil", "Testprofil" in s.title(), s.title())
    s.click('[data-seite="einstellungen"]'); s.wait_for_timeout(300)
    pruefe("Einstellungen erklären die Sperren", "Testprofil" in s.inner_text("#es-info") and "gesperrt" in s.inner_text("#es-info"), s.inner_text("#es-info"))
    pruefe("Kopfzeile bleibt einzeilig bei 1280 px", s.evaluate("document.querySelector('.kopf').getBoundingClientRect().height") < 80)
    UMGEBUNG.pop("LP_TESTPROFIL"); frisch(); basis, schl = adresse()
    s = b.new_page(viewport={"width": 1280, "height": 900})   # neue Seite: goto mit nur anderem #-Teil lädt nicht neu
    s.goto(f"{basis}/index.html#schluessel={schl}"); s.wait_for_timeout(1500)
    pruefe("normal: keine Testprofil-Marke", not s.is_visible("#kopf-testprofil"))
    pruefe("normal: Titel ohne Testprofil", "Testprofil" not in s.title())
    b.close()
app_stoppen(); shutil.rmtree(KOPIE, ignore_errors=True)
fertig()
