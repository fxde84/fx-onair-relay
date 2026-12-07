"""Umzug 0.14.0: „FXDE84 Live-Posting“ heißt jetzt „FX OnAir Relay“. Beim ersten Start werden Datenordner, Tresor-Einträge,
Autostart und Desktop-Verknüpfung einmalig umgezogen. Läuft die alte App noch, startet die neue nicht (sonst doppelte Posts)."""
import json, os, pathlib, shutil, socket, subprocess, sys, tempfile, threading
from hilfe import *

KOPIE = pathlib.Path(tempfile.mkdtemp(prefix="lp-umzug-")); shutil.copytree(APP, KOPIE / "app", ignore=shutil.ignore_patterns("__pycache__", "_testprofil"))
BASIS = {k: v for k, v in UMGEBUNG.items() if k not in ("LP_DATEN", "LP_EINZEL_PORT", "LP_TESTPROFIL")}
ALT, NEU = "FXDE84 Live-Posting", "FX OnAir Relay"

def umgebung(name, test=False):
    wurzel = KOPIE / name; (wurzel / "aus").mkdir(parents=True, exist_ok=True)
    env = {**BASIS, "APPDATA": str(wurzel / "appdata"), "LP_AUS": str(wurzel / "aus"), "LP_EINZEL_PORT": "42391"}
    if test: env["LP_TESTPROFIL"] = "1"
    return wurzel, env

def py(code, env):
    r = subprocess.run([sys.executable, "-c", "import sys, json; sys.path.insert(0, sys.argv[1]);\n" + code, str(KOPIE / "app")],
                       env=env, capture_output=True, text=True, timeout=60)
    if r.returncode: raise SystemExit("Unterprozess-Fehler:\n" + r.stderr[-2000:])
    return json.loads(r.stdout.strip().splitlines()[-1])

UMZUG = "from livepost import umzug; b = umzug.daten_umziehen(); b += umzug.rest_umziehen(); print(json.dumps(b))"
def tresor(w): return json.loads((w / "aus" / "tresor.json").read_text(encoding="utf-8")) if (w / "aus" / "tresor.json").exists() else {}

# ---------- 1. Namen ----------
w, env = umgebung("namen")
n = py("from livepost import pfade, tresor, autostart, verknuepfung; print(json.dumps([pfade.NAME, pfade.ALT_NAME, str(pfade.DATEN), str(pfade.ALT_DATEN), tresor.DIENST, tresor.ALT_DIENST, autostart.NAME, verknuepfung.NAME]))", env)
pruefe("Name ist „FX OnAir Relay“, alter Name bekannt", n[0] == NEU and n[1] == ALT, n[:2])
pruefe("Datenordner %APPDATA%\\FX OnAir Relay, alter %APPDATA%\\FXDE84 Live-Posting", n[2] == str(w / "appdata" / NEU) and n[3] == str(w / "appdata" / ALT), n[2:4])
pruefe("Tresor-Dienst neu/alt", n[4] == NEU and n[5] == ALT, n[4:6])
pruefe("Autostart-Wert und Verknüpfung heißen „FX OnAir Relay“", n[6] == NEU and n[7] == NEU, n[6:])
n = py("from livepost import pfade, tresor; print(json.dumps([pfade.ANZEIGE, tresor.DIENST, tresor.ALT_DIENST, pfade.ALT_DATEN]))", umgebung("namen-test", test=True)[1])
pruefe("Testprofil: „FX OnAir Relay – Testprofil“, Tresor „(Test)“ neu/alt, kein alter Datenordner",
       n == [NEU + " – Testprofil", NEU + " (Test)", ALT + " (Test)", None], n)
pruefe("Tests (LP_DATEN): kein alter Datenordner", py("from livepost import pfade; print(json.dumps(str(pfade.ALT_DATEN)))", {**env, "LP_DATEN": str(w / "x")}) == "None")

# ---------- 2. Datenordner ----------
w, env = umgebung("daten")
alt = w / "appdata" / ALT; (alt / "bilder").mkdir(parents=True); (alt / "protokolle").mkdir()
(alt / "einstellungen.json").write_text(json.dumps({"wartezeit": 77, "discord_ziele": {"1": {"name": "Haupt"}, "4": {"name": "Clips"}, "25": {"name": "Weit"}}}), encoding="utf-8")
(alt / "bilder" / "discord.png").write_bytes(b"PNG-INHALT"); (alt / "verlauf.jsonl").write_text('{"art":"post"}\n', encoding="utf-8")
(alt / "protokolle" / "2026-12-06.log").write_text("alt\n", encoding="utf-8")
b = py(UMZUG, env); neu = w / "appdata" / NEU
pruefe("Daten: Einstellungen, Bilder, Verlauf und Protokolle kopiert", json.loads((neu / "einstellungen.json").read_text())["wartezeit"] == 77
       and (neu / "bilder" / "discord.png").read_bytes() == b"PNG-INHALT" and (neu / "verlauf.jsonl").is_file() and (neu / "protokolle" / "2026-12-06.log").is_file())
pruefe("Daten: alter Ordner bleibt als Sicherung", (alt / "einstellungen.json").is_file() and (alt / "bilder" / "discord.png").is_file())
pruefe("Daten: Bericht nennt den Umzug", any("Datenordner" in z for z in b), b)
pruefe("Daten: Vermerk umzug.json im neuen Ordner", json.loads((neu / "umzug.json").read_text()).get("daten") is True)
(alt / "einstellungen.json").write_text(json.dumps({"wartezeit": 5}), encoding="utf-8")
b2 = py(UMZUG, env)
pruefe("Daten: zweiter Start zieht nicht noch einmal um", json.loads((neu / "einstellungen.json").read_text())["wartezeit"] == 77 and not b2, b2)

w, env = umgebung("daten-vorhanden")
alt = w / "appdata" / ALT; alt.mkdir(parents=True); (alt / "einstellungen.json").write_text(json.dumps({"wartezeit": 11}), encoding="utf-8")
neu = w / "appdata" / NEU; neu.mkdir(parents=True); (neu / "einstellungen.json").write_text(json.dumps({"wartezeit": 22}), encoding="utf-8")
py(UMZUG, env)
pruefe("Daten: vorhandene neue Einstellungen werden nie überschrieben", json.loads((neu / "einstellungen.json").read_text())["wartezeit"] == 22)

w, env = umgebung("daten-protokoll-schon-da")
alt = w / "appdata" / ALT; (alt / "protokolle").mkdir(parents=True); (alt / "einstellungen.json").write_text(json.dumps({"wartezeit": 33}), encoding="utf-8")
(alt / "protokolle" / "heute.log").write_text("ALT\n", encoding="utf-8")
neu = w / "appdata" / NEU; (neu / "protokolle").mkdir(parents=True); (neu / "protokolle" / "heute.log").write_text("NEU\n", encoding="utf-8")
py(UMZUG, env)
pruefe("Daten: neuer Ordner nur mit Protokoll (z. B. Meldung vom Start) → trotzdem umgezogen, Datei im neuen Ordner bleibt",
       json.loads((neu / "einstellungen.json").read_text())["wartezeit"] == 33 and (neu / "protokolle" / "heute.log").read_text() == "NEU\n")

w, env = umgebung("ohne-alt")
b = py(UMZUG, env)
pruefe("Neuer Nutzer (kein alter Ordner, kein alter Tresor): nichts zu tun, kein Bericht", b == [] and not (w / "appdata" / NEU / "einstellungen.json").exists(), b)

# ---------- 3. Tresor ----------
w, env = umgebung("tresor")
alt = w / "appdata" / ALT; alt.mkdir(parents=True)
(alt / "einstellungen.json").write_text(json.dumps({"discord_ziele": {"1": {}, "4": {}, "25": {}}}), encoding="utf-8")
ALTE = {f"{ALT}|discord.webhook": "hook1-GEHEIM", f"{ALT}|discord.webhook-4": "hook4-GEHEIM", f"{ALT}|discord.webhook-25": "hook25-GEHEIM",
        f"{ALT}|discord.webhook-7": "hook7-GEHEIM", f"{ALT}|x.api_key": "xk-GEHEIM", f"{ALT}|youtube.refresh_token": "yt-GEHEIM",
        f"{ALT}|obs.passwort": "obs-GEHEIM", f"{NEU}|kick.client_secret": "kick-neu-GEHEIM", f"{ALT}|kick.client_secret": "kick-alt-GEHEIM",
        f"{ALT} (Test)|x.api_key": "test-GEHEIM"}
(w / "aus" / "tresor.json").write_text(json.dumps(ALTE), encoding="utf-8")
b = py(UMZUG, env); tr = tresor(w)
pruefe("Tresor: alle Felder unter „FX OnAir Relay“", tr.get(f"{NEU}|x.api_key") == "xk-GEHEIM" and tr.get(f"{NEU}|youtube.refresh_token") == "yt-GEHEIM"
       and tr.get(f"{NEU}|obs.passwort") == "obs-GEHEIM", tr)
pruefe("Tresor: Discord-Kanäle 1, 4, 7 (1–20) und 25 (aus den Einstellungen)", [tr.get(f"{NEU}|discord.webhook" + s) for s in ("", "-4", "-7", "-25")]
       == ["hook1-GEHEIM", "hook4-GEHEIM", "hook7-GEHEIM", "hook25-GEHEIM"], tr)
pruefe("Tresor: vorhandener neuer Eintrag wird nicht überschrieben", tr.get(f"{NEU}|kick.client_secret") == "kick-neu-GEHEIM")
pruefe("Tresor: alte Einträge nach geprüftem Umzug gelöscht", not [k for k in tr if k.startswith(ALT + "|")], [k for k in tr if k.startswith(ALT + "|")])
pruefe("Tresor: Test-Tresor bleibt im normalen Profil unberührt", tr.get(f"{ALT} (Test)|x.api_key") == "test-GEHEIM" and f"{NEU} (Test)|x.api_key" not in tr)
pruefe("Tresor: Bericht zählt, nennt keine Werte", any("Zugänge" in z and "7 übernommen" in z and "1 schon vorhanden" in z for z in b) and "GEHEIM" not in json.dumps(b), b)
pruefe("Tresor: Vermerk", json.loads((w / "appdata" / NEU / "umzug.json").read_text()).get("tresor") is True)

w, env = umgebung("tresor-test", test=True)
(w / "aus" / "tresor.json").write_text(json.dumps({f"{ALT} (Test)|x.api_key": "t-GEHEIM", f"{ALT}|x.api_key": "echt-GEHEIM"}), encoding="utf-8")
py(UMZUG, env); tr = tresor(w)
pruefe("Testprofil: Test-Tresor zieht um, echter bleibt unberührt", tr == {f"{NEU} (Test)|x.api_key": "t-GEHEIM", f"{ALT}|x.api_key": "echt-GEHEIM"}, tr)

w, env = umgebung("tresor-kaputt")
(w / "aus" / "tresor.json").write_text(json.dumps({f"{ALT}|x.api_key": "xk-GEHEIM"}), encoding="utf-8"); (w / "aus" / "tresor-kaputt").write_text("")
b = py(UMZUG, env)
pruefe("Tresor nicht lesbar: Hinweis, kein Vermerk (nächster Start versucht es wieder)", any("nicht" in z for z in b)
       and not json.loads((w / "appdata" / NEU / "umzug.json").read_text() if (w / "appdata" / NEU / "umzug.json").exists() else "{}").get("tresor"), b)
(w / "aus" / "tresor-kaputt").unlink(); py(UMZUG, env); tr = tresor(w)
pruefe("… beim nächsten Start klappt es", tr == {f"{NEU}|x.api_key": "xk-GEHEIM"}, tr)

# ---------- 4. Autostart und Desktop-Verknüpfung ----------
w, env = umgebung("autostart")
REG = r"HKCU\Software\Microsoft\Windows\CurrentVersion\Run"
(w / "aus" / "registry.json").write_text(json.dumps({REG: {ALT: r'"C:\py\pythonw.exe" "D:\x\FXDE84-Live-Posting.pyw" --versteckt', "Anderes": "x"}}), encoding="utf-8")
(w / "aus" / "alte-verknuepfung").write_text("")
b = py(UMZUG, env); reg = json.loads((w / "aus" / "registry.json").read_text())[REG]
pruefe("Autostart: alter Eintrag weg, neuer zeigt auf FX-OnAir-Relay.pyw (versteckt), fremde Einträge bleiben",
       ALT not in reg and reg.get(NEU, "").endswith('FX-OnAir-Relay.pyw" --versteckt') and reg.get("Anderes") == "x", reg)
v = json.loads((w / "aus" / "verknuepfung.json").read_text())
pruefe("Verknüpfung: neue „FX OnAir Relay“ mit neuem Symbol, alte wird entfernt", v["LP_NAME"] == NEU and v["LP_ALT_NAME"] == ALT
       and v["LP_SYMBOL"].endswith("fx-onair-relay.ico") and v["LP_ARG"].endswith('FX-OnAir-Relay.pyw"'), v)
pruefe("Bericht nennt Autostart und Verknüpfung", any("Autostart" in z for z in b) and any("Verknüpfung" in z for z in b), b)

w, env = umgebung("ohne-autostart")
py(UMZUG, env)
pruefe("Ohne alten Autostart wird keiner angelegt, ohne alte Verknüpfung keine neue",
       NEU not in json.dumps(json.loads((w / "aus" / "registry.json").read_text()) if (w / "aus" / "registry.json").exists() else {})
       and not (w / "aus" / "verknuepfung.json").exists())

w, env = umgebung("autostart-test", test=True)
(w / "aus" / "registry.json").write_text(json.dumps({REG: {ALT: "alt"}}), encoding="utf-8"); (w / "aus" / "alte-verknuepfung").write_text("")
py(UMZUG, env)
pruefe("Testprofil: Autostart und Verknüpfung werden nicht angefasst", json.loads((w / "aus" / "registry.json").read_text()) == {REG: {ALT: "alt"}}
       and not (w / "aus" / "verknuepfung.json").exists())

# ---------- 5. Alte App läuft noch ----------
def alte_app(port, antwort=b"FXDE84-Live-Posting: ok\n"):
    s = socket.socket(); s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1); s.bind(("127.0.0.1", port)); s.listen(2)
    def los():
        try:
            c, _ = s.accept()
            with c:
                if c.recv(64) == b"FXDE84-Live-Posting: zeigen\n": c.sendall(antwort)
        except OSError: pass
    threading.Thread(target=los, daemon=True).start(); return s

w, env = umgebung("alte-app"); env["LP_EINZEL_PORT"] = "42392"
alt = w / "appdata" / ALT; alt.mkdir(parents=True); (alt / "einstellungen.json").write_text("{}", encoding="utf-8")
s = alte_app(42392)
r = subprocess.run([sys.executable, str(KOPIE / "app" / "FX-OnAir-Relay.pyw"), "--browser", "--kein-browser"], env=env, capture_output=True, text=True, timeout=30)
s.close()
pruefe("Alte App läuft: neue startet nicht und sagt warum", r.returncode == 0 and "FXDE84 Live-Posting" in r.stdout + r.stderr and "beenden" in r.stdout + r.stderr, (r.returncode, r.stdout[-300:], r.stderr[-300:]))
pruefe("… und hat noch nichts umgezogen", not (w / "appdata" / NEU / "einstellungen.json").exists())
pruefe("Gruß des Doppelstart-Schutzes ist neu", py("from livepost import start; print(json.dumps(start.GRUSS.decode()))", env) == "FX-OnAir-Relay: zeigen\n")

fertig()
