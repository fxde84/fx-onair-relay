"""Update-Suche, „Herunterladen und installieren“, Versionsverlauf und „Neu in dieser Version“ (0.8.0).
Alles mit Attrappen: GitHub (sitecustomize, gh-release.json / gh-dateien), Installer (installer_attrappe.py)."""
import hashlib, json, os, pathlib, shutil, sys, tempfile, time
from hilfe import *
from playwright.sync_api import sync_playwright

TAG = "v9.9.9"
DL = f"https://github.com/fxde84/fx-onair-relay/releases/download/{TAG}/"
SETUP_BYTES = os.urandom(300 * 1024)
def release(tag=TAG, setup=True, summen=True, fremd=False, **extra):
    assets = []
    if setup: assets.append({"name": "FX-OnAir-Relay-Setup.exe", "size": len(SETUP_BYTES),
                             "browser_download_url": ("https://evil.example/x/" if fremd else DL) + "FX-OnAir-Relay-Setup.exe"})
    if summen: assets.append({"name": "SHA256SUMS.txt", "size": 100, "browser_download_url": DL + "SHA256SUMS.txt"})
    assets.append({"name": "FX-OnAir-Relay-portable.zip", "size": 10, "browser_download_url": DL + "FX-OnAir-Relay-portable.zip"})
    d = {"tag_name": tag, "html_url": f"https://github.com/fxde84/fx-onair-relay/releases/tag/{tag}", "draft": False, "prerelease": False,
         "body": "## Neu\n- Etwas Tolles <b>fett</b>", "assets": assets, **extra}
    (AUS / "gh-release.json").write_text(json.dumps(d), encoding="utf-8")
def dateien(summe=None, eintrag=True):
    g = AUS / "gh-dateien"; g.mkdir(parents=True, exist_ok=True)
    (g / "FX-OnAir-Relay-Setup.exe").write_bytes(SETUP_BYTES)
    s = summe or hashlib.sha256(SETUP_BYTES).hexdigest()
    (g / "SHA256SUMS.txt").write_text((f"{s}  FX-OnAir-Relay-Setup.exe\n" if eintrag else "") + f"{'0' * 64}  FX-OnAir-Relay-portable.zip\n")
def weg(*namen):
    for n in namen: (AUS / n).unlink(missing_ok=True)

# ================= Einzelteile (ohne laufende App) =================
os.environ["LP_DATEN"] = tempfile.mkdtemp(prefix="lp-upd-")
sys.path.insert(0, str(APP))
from livepost import einstellungen, pfade, updates as u

pruefe("tupel: v1.2.3 und 1.2.3", u.tupel("v1.2.3") == (1, 2, 3) and u.tupel("1.2.3") == (1, 2, 3))
pruefe("tupel: Vorabversion, zwei Stellen, Müll -> None", u.tupel("1.2.3-beta") is None and u.tupel("1.2") is None and u.tupel("") is None and u.tupel(None) is None)
pruefe("tupel vergleicht als Zahlen (0.10.0 > 0.9.9)", u.tupel("0.10.0") > u.tupel("0.9.9"))

V = u.verlauf_lesen()
pruefe("versionen.md: oberster Eintrag = Version der App", V and V[0]["version"] == pfade.VERSION, (V[:1], pfade.VERSION))
pruefe("versionen.md: neueste zuerst, keine doppelt", all(u.tupel(a["version"]) > u.tupel(b["version"]) for a, b in zip(V, V[1:])))
pruefe("versionen.md: jeder Eintrag mit Datum und mindestens einem Punkt", all(len(e["datum"]) == 10 and e["punkte"] for e in V))
VORHER = V[1]["version"]   # vorletzte Version (für „Neu in dieser Version“)
pruefe("versionen.md: reicht zurück bis 0.1.0 (mindestens 12 Versionen)", V[-1]["version"] == "0.1.0" and len(V) >= 12, [e["version"] for e in V])
pruefe("versionen.md: kein „GEHEIM“, keine persönlichen Bezüge", "GEHEIM" not in u.VERLAUF.read_text() and "Werkzeuge" not in u.VERLAUF.read_text())
t = "# Titel\nEinleitung\n- nicht vor der ersten Version\n## 1.0.0 – 01.01.2027\n- Erster Punkt\n  geht weiter\n\nText dazwischen\n- Zweiter\n## 0.9.0 - 31.12.2026\n- Alt\n## kaputt\n- zählt zu 0.9.0\n"
w = u.verlauf_lesen(t)
pruefe("Verlauf lesen: Fortsetzungszeile, Bindestrich statt Halbgeviertstrich, Fremdes ignoriert",
       w == [{"version": "1.0.0", "datum": "01.01.2027", "punkte": ["Erster Punkt geht weiter", "Zweiter"]},
             {"version": "0.9.0", "datum": "31.12.2026", "punkte": ["Alt", "zählt zu 0.9.0"]}], w)

H = "ab" * 32
pruefe("SHA256SUMS: Format von sha256sum", u.summe_fuer(f"{H}  FX-OnAir-Relay-Setup.exe\n", u.SETUP) == H)
pruefe("SHA256SUMS: „*name“ und Großbuchstaben", u.summe_fuer(f"{H.upper()} *FX-OnAir-Relay-Setup.exe", u.SETUP) == H)
pruefe("SHA256SUMS: fehlender Eintrag / ähnlicher Name -> None",
       u.summe_fuer(f"{H}  FX-OnAir-Relay-Setup.exe.bak\n{H}  x.zip", u.SETUP) is None and u.summe_fuer("", u.SETUP) is None)

os.environ.pop("LP_UPDATE_ART", None)
pruefe("art: Python-Fassung = „quelle“", u.art() == "quelle")
for a in ("installiert", "portabel"):
    os.environ["LP_UPDATE_ART"] = a; pruefe(f"art (Test-Schalter): {a}", u.art() == a)

# Neu in dieser Version
pruefe("Neuinstallation (keine Einstellungen): nichts anzeigen", not pfade.EINST.exists() and (u.start_merken() or True) and u.neu_seit_abholen() == [])
pruefe("… gemerkte Version gespeichert", einstellungen.lesen()["version_gesehen"] == pfade.VERSION)
u.start_merken(); pruefe("gleiche Version: nichts anzeigen", u.neu_seit_abholen() == [])
def nach_update(alt):
    einstellungen.aendern(lambda d: d.update(version_gesehen=alt)); u.start_merken(); return u.neu_seit_abholen()
pruefe("Update von der vorigen Version: nur die aktuelle", nach_update(VORHER) == [pfade.VERSION])
pruefe("… nur einmal je Start", u.neu_seit_abholen() == [])
# 0.16.1: die App zeigt höchstens die 20 neuesten Versionen (seit 0.16.1 liegen mehr als 20 zwischen 0.6.0 und jetzt)
pruefe("Update von 0.6.0: alle Versionen dazwischen, höchstens die 20 neuesten", nach_update("0.6.0") == [e["version"] for e in V if u.tupel(e["version"]) > (0, 6, 0)][:20])
pruefe("Update von vor 0.8.0 (keine gemerkte Version): nur die aktuelle", nach_update("") == [pfade.VERSION])
pruefe("ältere Version installiert (zurück): nichts", nach_update("9.9.9") == [])
pruefe("danach gilt die aktuelle Version als gesehen", einstellungen.lesen()["version_gesehen"] == pfade.VERSION)

# Suchen (GitHub-Attrappe)
for n in ("gh-release.json", "gh-500", "netz-weg"): weg(n)
pruefe("kein Release (privates Repo, 404) -> „keine“", u.pruefen()["status"] == "keine")
schalter("gh-500"); r = u.pruefen(); schalter("gh-500", False)
pruefe("Server-Fehler -> „fehler“ mit Status", r["status"] == "fehler" and "500" in r["fehler"], r)
schalter("netz-weg"); r = u.pruefen(); schalter("netz-weg", False)
pruefe("kein Netz -> „fehler“ (still)", r["status"] == "fehler" and "nicht erreichbar" in r["fehler"], r)
release("v" + pfade.VERSION); pruefe("gleiche Version -> „aktuell“", u.pruefen()["status"] == "aktuell")
release("v0.7.9"); pruefe("ältere Version -> „aktuell“", u.pruefen()["status"] == "aktuell")
release(prerelease=True); pruefe("Vorabversion zählt nicht -> „aktuell“", u.pruefen()["status"] == "aktuell")
release("v9.9.9-beta"); pruefe("unbekannte Versionsangabe -> „fehler“", u.pruefen()["status"] == "fehler")
os.environ["LP_UPDATE_ART"] = "installiert"; release(); r = u.pruefen()
pruefe("neuere Version -> „neu“ 9.9.9 mit Seite und Notizen", r["status"] == "neu" and r["neu"] == "9.9.9" and r["seite"].endswith("/releases/tag/v9.9.9") and "Etwas Tolles" in r["notizen"], r)
pruefe("installierte Version: „Herunterladen und installieren“ möglich", r["installieren"])
os.environ["LP_UPDATE_ART"] = "portabel"; pruefe("portable Version: nur Download-Seite", not u.status_fuer_ui()["installieren"])
os.environ["LP_UPDATE_ART"] = "installiert"
release(fremd=True); pruefe("Installer von fremder Adresse wird nicht angenommen", not u.pruefen()["installieren"])
release(summen=False); pruefe("ohne SHA256SUMS.txt kein automatisches Installieren", not u.pruefen()["installieren"])
release(html_url="https://evil.example/release"); r = u.pruefen()
pruefe("fremde Release-Seite -> Standard-Seite", r["seite"] == u.SEITE, r["seite"])
release(); u.pruefen(); weg("gh-release.json"); u.pruefen()
pruefe("Release wieder weg -> „keine“, keine alten Daten", u.STAND["neu"] == "" and u.STAND["notizen"] == "" and not u.status_fuer_ui()["installieren"])
dateien(); z = pathlib.Path(os.environ["LP_DATEN"]) / "dl" / "setup.exe"
try: u.netz.datei_laden(DL + "FX-OnAir-Relay-Setup.exe", z, max_bytes=1000); zu_gross = False
except RuntimeError as f: zu_gross = "zu groß" in str(f)
pruefe("Download größer als erlaubt: Abbruch, keine Reste", zu_gross and not list(z.parent.glob("*")))
pruefe("Download: Prüfsumme wird beim Laden berechnet", u.netz.datei_laden(DL + "FX-OnAir-Relay-Setup.exe", z, 10**6) == hashlib.sha256(SETUP_BYTES).hexdigest() and z.read_bytes() == SETUP_BYTES)
shutil.rmtree(AUS / "gh-dateien")
os.environ.pop("LP_UPDATE_ART", None)

# ================= Laufende App =================
UMGEBUNG["LP_UPDATE_ART"] = "installiert"; UMGEBUNG["LP_UPDATE_STARTER"] = str(HIER / "attrappen_py" / "installer_attrappe.py")
p = frisch()
v = api("versionen")
pruefe("API versionen: Version, Verlauf, nach Neuinstallation nichts „neu“", v["version"] == pfade.VERSION and len(v["eintraege"]) == len(V) and v["neu"] == [], v["neu"])
pruefe("Zustand enthält den Update-Stand", api("zustand")["update"] == {"status": "", "neu": "", "laden": ""})
pruefe("Standard: tägliche Suche an", api("einstellungen")["updates"]["pruefen"] is True)
api("einstellungen_speichern", {"updates": {"pruefen": False}}); netz_leeren()
r = api("taeglich_pflegen")
pruefe("Suche aus: Pflege fragt GitHub nicht", r["update"] == "aus" and not any("GITHUB" in z for z in netz()), (r, netz()))
api("einstellungen_speichern", {"updates": {"pruefen": True}}); netz_leeren()
r = api("taeglich_pflegen")
pruefe("Suche an: Pflege fragt GitHub (kein Release -> „keine“)", r["update"] == "keine" and any("GITHUB GET api.github.com/repos/fxde84/fx-onair-relay/releases/latest" in z for z in netz()), (r, netz()))
release(); dateien()
r = api("update_pruefen")
pruefe("„Jetzt suchen“ findet 9.9.9, installierbar", r["status"] == "neu" and r["neu"] == "9.9.9" and r["installieren"], r)
pruefe("Zustand: Update 9.9.9 (für die Marke oben)", api("zustand")["update"]["status"] == "neu" and api("zustand")["update"]["neu"] == "9.9.9")
pruefe("Protokoll: „Update verfügbar: Version 9.9.9“", any("Update verfügbar: Version 9.9.9" in z for z in log()))
api("update_pruefen"); pruefe("zweite Suche: kein zweiter Protokolleintrag", sum("Update verfügbar" in z for z in log()) == 1)
netz_leeren(); api("update_seite_oeffnen")
pruefe("Download-Seite öffnet die Release-Seite im Browser", any("BROWSER github.com/fxde84/fx-onair-relay/releases/tag/v9.9.9" in z for z in netz()), netz())

def installieren_und_warten():
    api("update_installieren")
    return warten_bis(lambda: (lambda s: s if s["laden"]["status"] in ("fehler", "startet") else None)(api("update_status")), 15)
dateien(summe="cd" * 32); s = installieren_und_warten()
pruefe("falsche Prüfsumme: Abbruch mit Meldung", s and "Prüfsumme stimmt nicht" in s["laden"]["text"], s)
pruefe("… Installer nicht gestartet, Datei verworfen", not (AUS / "installer.txt").exists() and not list((DATEN / "update").glob("*")))
dateien(eintrag=False); s = installieren_und_warten()
pruefe("SHA256SUMS ohne Eintrag für den Installer: Abbruch", s and "fehlt der Eintrag" in s["laden"]["text"], s)
dateien(); schalter("gh-dl-404"); s = installieren_und_warten(); schalter("gh-dl-404", False)
pruefe("Download nicht gefunden: Abbruch mit Status", s and "404" in s["laden"]["text"] and not (AUS / "installer.txt").exists(), s)
pruefe("Fehler stehen im Protokoll", any("Update: Die Prüfsumme stimmt nicht" in z for z in log()))

# nicht während eines Streams
api("einstellungen_speichern", {"obs": {"host": "127.0.0.1", "port": OBS_PORT}}); api("zugang_speichern", "obs", {"passwort": OBS_PW})
pruefe("OBS verbunden", warten_bis(lambda: api("zustand")["obs"]["verbunden"], 15)); obs("start")
pruefe("Stream läuft (OBS)", warten_bis(lambda: api("zustand")["obs"].get("live"), 10))
f = api_fehler("update_installieren")
pruefe("während eines Streams: kein Update", f and "läuft ein Stream" in f, f)
obs("stop"); warten_bis(lambda: not api("zustand")["obs"].get("live"), 10)
s = api("update_status"); pruefe("… nichts geladen", s["laden"]["status"] == "fehler" and not (AUS / "installer.txt").exists())

UMGEBUNG["LP_UPDATE_ART"] = "portabel"; app_stoppen(); p = app_starten(); api("update_pruefen")
f = api_fehler("update_installieren")
pruefe("portable Version: Installieren abgelehnt, Hinweis auf Download-Seite", f and "installierten Version" in f, f)
UMGEBUNG["LP_UPDATE_ART"] = "installiert"; app_stoppen(); p = app_starten(); api("update_pruefen")

# erfolgreich: Installer startet, App beendet sich
dateien(); api("update_installieren")
pruefe("Installer-Attrappe gestartet", warten_bis(lambda: (AUS / "installer.txt").exists(), 15))
zeilen = (AUS / "installer.txt").read_text().splitlines()
pruefe("… mit der geladenen Datei aus dem Daten-Ordner, Prüfsumme stimmt",
       zeilen[0] == str(DATEN / "update" / "FX-OnAir-Relay-Setup.exe") and zeilen[1] == hashlib.sha256(SETUP_BYTES).hexdigest(), zeilen)
pruefe("App beendet sich danach von selbst", warten_bis(lambda: p.poll() is not None, 10))
pruefe("Protokoll-Datei: Installer geladen, Prüfsumme stimmt",
       any("Prüfsumme stimmt" in q.read_text(encoding="utf-8") for q in (DATEN / "protokolle").glob("*.log")))

# Neustart: alter Installer wird aufgeräumt; „Neu in dieser Version“ nach einem Update
e = json.loads((DATEN / "einstellungen.json").read_text(encoding="utf-8")); e["version_gesehen"] = VORHER
(DATEN / "einstellungen.json").write_text(json.dumps(e), encoding="utf-8"); weg("gh-release.json", "installer.txt")
p = app_starten()
r = api("taeglich_pflegen"); pruefe("Pflege löscht den alten Installer", r["installer"] == 1 and not list((DATEN / "update").glob("*")), r)
pruefe("Protokoll: „Aktualisiert auf Version … (vorher …)“", any(f"Aktualisiert auf Version {pfade.VERSION} (vorher {VORHER})" in z for z in log()))

# ================= Oberfläche =================
basis, schl = adresse(); URL = f"{basis}/index.html#schluessel={schl}"; fehler = []
with sync_playwright() as pw:
    b = pw.chromium.launch(args=["--no-proxy-server"]); s = b.new_page(viewport={"width": 1280, "height": 900})
    s.on("console", lambda m: fehler.append(m.text) if m.type == "error" else None)
    s.on("pageerror", lambda e: fehler.append(str(e)))
    s.goto(URL); s.wait_for_selector("#versionen:not([hidden])", timeout=8000)
    pruefe("nach dem Update öffnet sich „Versionen“ von selbst", True)
    pruefe("… mit Hinweis „auf Version 0.8.0 aktualisiert“", f"auf Version {pfade.VERSION} aktualisiert" in s.inner_text("#vs-neu-hinweis"))
    pruefe("… die neue Version ist aufgeklappt und markiert, ältere zu",
           s.eval_on_selector_all("#vs-liste details", "l => l.map(d => [d.open, d.classList.contains('neu')])") == [[True, True]] + [[False, False]] * (len(V) - 1))
    pruefe("… Stand: auf GitHub noch keine Version", "noch keine Version veröffentlicht" in s.inner_text("#vs-update"), s.inner_text("#vs-update"))
    s.keyboard.press("Escape"); s.wait_for_timeout(200)
    pruefe("Esc schließt das Fenster", s.is_hidden("#versionen"))
    pruefe("Version steht oben: v0.8.0, ohne Update-Marke", s.inner_text("#kopf-version-text") == f"v{pfade.VERSION}" and s.is_hidden("#kopf-update"))
    s.reload(); s.wait_for_timeout(1500)
    pruefe("beim nächsten Laden öffnet es sich nicht noch einmal", s.is_hidden("#versionen"))
    popup_zu(s)   # Fragen-Pop-up der Einrichtung (seit 0.9.0) wegklicken

    release(); dateien()
    s.click("#kopf-version"); s.wait_for_selector("#versionen:not([hidden])")
    pruefe("Klick auf die Version öffnet „Versionen“, neueste aufgeklappt", s.eval_on_selector("#vs-liste details", "d => d.open") and len(s.query_selector_all("#vs-liste details")) == len(V))
    pruefe("Versionsverlauf zeigt die Punkte", "Herunterladen und installieren" in s.text_content("#vs-liste") and "Erste Version" in s.text_content("#vs-liste"))
    s.click("#vs-pruefen"); s.wait_for_selector("#vs-installieren", timeout=8000)
    pruefe("„Jetzt suchen“: neue Version 9.9.9 mit Notizen als Text", "Neue Version 9.9.9" in s.inner_text("#vs-update") and "<b>fett</b>" in s.inner_text(".vs-notizen"))
    pruefe("… keine HTML-Einschleusung aus den Notizen", s.query_selector(".vs-notizen b") is None)
    s.click("#vs-x"); s.wait_for_timeout(2500)
    pruefe("Update-Marke oben erscheint", s.is_visible("#kopf-update") and "9.9.9" in s.get_attribute("#kopf-version", "title"))
    s.click("#kopf-version"); s.wait_for_selector("#versionen:not([hidden])")
    s.mouse.click(5, 5); s.wait_for_timeout(200)
    pruefe("Klick neben das Fenster schließt es", s.is_hidden("#versionen"))

    # Einstellungen
    s.click('[data-seite="einstellungen"]'); s.wait_for_timeout(500)
    pruefe("Einstellungen: Haken „nach Updates suchen“ gesetzt", s.is_checked("#es-updates"))
    s.uncheck("#es-updates"); s.click("#es-speichern"); s.wait_for_timeout(600)
    pruefe("… ausschalten wird gespeichert", api("einstellungen")["updates"]["pruefen"] is False)
    s.click("#es-versionen"); s.wait_for_selector("#versionen:not([hidden])")
    pruefe("Knopf „Versionen und Updates“ öffnet das Fenster, Hinweis „Suche ist aus“", "tägliche Suche ist aus" in s.inner_text("#vs-update"))
    api("einstellungen_speichern", {"updates": {"pruefen": True}})

    # Installieren über die Oberfläche: Rückfrage liegt über dem Fenster
    s.click("#vs-installieren"); s.wait_for_selector("#dialog:not([hidden])")
    pruefe("Installieren fragt nach (Rückfrage sichtbar über dem Fenster)", "Prüfsumme" in s.inner_text("#dl-text") and s.is_visible("#dl-ja"))
    s.click("#dl-nein"); s.wait_for_timeout(300)
    pruefe("Abbrechen: nichts geladen", not (AUS / "installer.txt").exists() and api("update_status")["laden"]["status"] == "")
    s.click("#vs-installieren"); s.wait_for_selector("#dialog:not([hidden])"); s.click("#dl-ja")
    s.wait_for_function("document.querySelector('#vs-laden') && document.querySelector('#vs-laden').textContent.includes('Installer startet')", timeout=10000)
    pruefe("Fenster zeigt „Prüfsumme stimmt. Der Installer startet …“", True)
    pruefe("Knöpfe gesperrt, solange es läuft", s.is_disabled("#vs-pruefen") and s.is_disabled("#vs-installieren"))
    pruefe("Installer-Attrappe gestartet (über die Oberfläche)", warten_bis(lambda: (AUS / "installer.txt").exists(), 10))
    pruefe("„GEHEIM“ steht nirgends im Fenster", "GEHEIM" not in s.content())
    fehler_vorher = [x for x in fehler if "Verbindung zur App" not in x and "Failed to fetch" not in x and "ERR_CONNECTION" not in x]
    b.close()
pruefe("keine Fehler in der Browser-Konsole (außer nach dem Beenden der App)", not fehler_vorher, fehler_vorher)
pruefe("App hat sich nach dem Installer-Start beendet", warten_bis(lambda: p.poll() is not None, 10))
pruefe("„GEHEIM“ in keiner Datei der App", not geheim_suchen(), geheim_suchen())
app_stoppen()
fertig()
