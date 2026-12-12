"""0.17.0: Live-Erkennung über weitere Streaming-Programme – Streamlabs Desktop, Meld Studio, vMix (programme_attrappe.py)
und PRISM Live Studio (obs-websocket, OBS-Attrappe). Wahl des Programms, Einrichtung (Token/Test), Start/Ende, „läuft schon“,
Abbruch im Stream ohne Doppelpost, falscher Token, Programm aus, nur lesen (nie steuern), Antwort der Einstiegsfrage."""
import time
from hilfe import *

def z(): return api("zustand")
def sitzung(): return z()["sitzung"] or {}
def posts(): return [l for l in netz() if l.startswith("DISCORD POST")]
def discord_an():
    api("zugang_speichern", "discord", {"webhook": HOOK}); api("zugang_testen", "discord"); warten_aufgabe(); api("plattform_schalten", "discord", True)
def waehlen(p, **mehr):
    teil = {"programm": {"art": p}, "wartezeit": 1, "stream": {"kanal": "FXDE84", "titel": "Testtitel", "spiel": "Testspiel",
            "links": {"twitch": "https://twitch.tv/fxde84"}, "plattformen": ["twitch"], "hauptlink": "twitch"}}
    if p in PROG_PORT: teil[p] = {"host": "127.0.0.1", "port": PROG_PORT[p]}
    teil.update(mehr); return api("einstellungen_speichern", teil)
def testen():
    api("zugang_testen", "obs"); return warten_aufgabe()
def verbunden(sek=15): return warten_bis(lambda: z()["obs"]["verbunden"], sek)
def zeilen(wort): return [t for t in log() if t.startswith(wort)]

# ================= Auswahl =================
frisch()
s = z()
pruefe("Standard: OBS Studio, Liste mit fünf Programmen", s["programm"]["art"] == "obs" and [p for p, _ in s["programm"]["liste"]] == ["obs", "prism", "streamlabs", "meld", "vmix"], s["programm"])
pruefe("unbekanntes Programm abgelehnt", "Unbekanntes Programm" in (api_fehler("einstellungen_speichern", {"programm": {"art": "xsplit"}}) or ""))
api("tutorial_antworten", {"programm": "streamlabs", "streamen": ["twitch"], "posten": ["discord"]}, "start")
s = z(); st = api("tutorial_stand")
pruefe("Antwort „Streamlabs“ in der Einstiegsfrage → Streamlabs ist gewählt (ohne eigene Wahl)", s["programm"]["art"] == "streamlabs" and s["programm"]["gewaehlt"] == "" and s["programm"]["geheim"] == "token")
pruefe("… Karte „Programm verbinden“ (Kennung obs) und Zeile in der Übersicht", "obs" in st["karten"] and "obs" in s["anzeigen"]["quellen"], (st["karten"], s["anzeigen"]))
api("tutorial_antworten", {"programm": "xsplit", "streamen": ["twitch"], "posten": ["discord"]}, "start")
pruefe("XSplit (ohne Schnittstelle) → bleibt OBS als Standard, keine Programm-Karte", z()["programm"]["art"] == "obs" and "obs" not in api("tutorial_stand")["karten"])

# ================= Programm-Wahl: gewählt, offen, nur über den Kanal (0.21.2) =================
def wahl(): return z()["programm"]["wahl"]
def antw(): return api("tutorial_stand")["antworten"]
def schritte_obs():
    b = next((p for p in api("tutorial_stand")["plan"] if p["id"] == "obs"), None)
    return [x["id"] for x in b["schritte"]] if b else []
def kpw(): return api("kontrollpunkte_stand")["programm:gewaehlt"]
WN = {"programm": "weiss-nicht", "streamen": ["twitch"], "posten": ["discord"]}

frisch()
s = z()
pruefe("frisch: Programm-Wahl „offen“, für die Verbindung gilt weiter OBS", s["programm"]["wahl"] == "offen" and s["programm"]["art"] == "obs", s["programm"])
api("tutorial_antworten", WN, "start"); s = z(); st = api("tutorial_stand")
pruefe("„Weiß ich nicht“: Wahl bleibt „offen“, Karte und Zeile in der Übersicht sind da",
       s["programm"]["wahl"] == "offen" and "obs" in st["karten"] and "obs" in s["anzeigen"]["quellen"], (s["programm"], st["karten"]))
api("tutorial_antworten", {**WN, "programm": "streamlabs"}, "start")
pruefe("Antwort Streamlabs: Wahl „streamlabs“", wahl() == "streamlabs", z()["programm"])
api("tutorial_antworten", {**WN, "programm": "xsplit"}, "start"); s = z()
pruefe("Antwort XSplit: Wahl „kanal“, keine Karte, keine Zeile in der Übersicht",
       s["programm"]["wahl"] == "kanal" and "obs" not in api("tutorial_stand")["karten"] and "obs" not in s["anzeigen"]["quellen"], s["programm"])
api("tutorial_antworten", WN, "start"); api("zugang_speichern", "obs", {"passwort": OBS_PW})
pruefe("„Weiß ich nicht“, aber OBS-Passwort schon gespeichert: gilt als gewählt (OBS)", wahl() == "obs", z()["programm"])

# Kontrollpunkt programm:gewaehlt (für den Tutorial-Schritt „Welches Programm hast du?“)
frisch()
pruefe("Kontrollpunkt programm:gewaehlt: frisch offen, gehört zur Karte „Programm verbinden“",
       not kpw()["erledigt"] and kpw()["text"] == "" and api("tutorial_inhalt")["kp_karte"].get("programm:gewaehlt") == "obs", kpw())
api("tutorial_antworten", WN, "start")
pruefe("… bei „Weiß ich nicht“ weiter offen", not kpw()["erledigt"], kpw())
api("tutorial_antworten", {**WN, "programm": "streamlabs"}, "start")
pruefe("… Streamlabs gewählt: erledigt, Text nennt das Programm", kpw()["erledigt"] and "Streamlabs Desktop" in kpw()["text"], kpw())
api("tutorial_antworten", {**WN, "programm": "xsplit"}, "start")
pruefe("… XSplit: erledigt, Text „nur über deinen Kanal“", kpw()["erledigt"] and kpw()["text"] == "nur über deinen Kanal", kpw())

# programm_waehlen: Auswahl in der Karte, solange noch nichts gewählt ist
frisch(); api("tutorial_antworten", WN, "start")
st = api("programm_waehlen", "meld"); s = z()
pruefe("Karte: Meld gewählt → Wahl, Einstellung und Antwort „meld“, Karte bleibt",
       s["programm"]["wahl"] == "meld" and s["programm"]["gewaehlt"] == "meld" and st["antworten"]["programm"] == "meld" and "obs" in st["karten"], (s["programm"], st["antworten"]))
pruefe("… das Tutorial zeigt die Meld-Schritte, keinen OBS-Schritt",
       {"meld-fernsteuerung", "meld-in-app"} <= set(schritte_obs()) and not {"obs-websocket", "obs-in-app"} & set(schritte_obs()), schritte_obs())
frisch(); api("tutorial_antworten", WN, "start")
kennt = any(a == "kanal" for a, _ in next(f for f in api("tutorial_inhalt")["fragen"] if f["id"] == "programm")["antworten"])
st = api("programm_waehlen", "kanal"); s = z()
pruefe("Karte: „Nur über Kanal“ → Wahl „kanal“, keine eigene Programm-Einstellung, Antwort gespeichert",
       s["programm"]["wahl"] == "kanal" and s["programm"]["gewaehlt"] == "" and st["antworten"]["programm"] == ("kanal" if kennt else "anderes"), (s["programm"], st["antworten"]))
pruefe("… Karte und Zeile in der Übersicht sind weg, Kontrollpunkt erledigt",
       "obs" not in st["karten"] and "obs" not in s["anzeigen"]["quellen"] and kpw()["erledigt"], (st["karten"], s["anzeigen"]))
if not kennt:   # Antwort „kanal“ steht noch nicht in einstieg.md (Tutorial-Chat): in der Testkopie nachstellen
    ein = APP / "tutorial" / "einstieg.md"; original = ein.read_text(encoding="utf-8")
    try:
        ein.write_text(original.replace("- weiss-nicht: Weiß ich nicht\n", "- kanal: Nur über meinen Kanal\n- weiss-nicht: Weiß ich nicht\n", 1), encoding="utf-8")
        frisch(); api("tutorial_antworten", WN, "start"); st = api("programm_waehlen", "kanal")
        pruefe("kennt die Einstiegsfrage die Antwort „kanal“, wird genau sie gespeichert (nachgestellt)",
               st["antworten"]["programm"] == "kanal" and wahl() == "kanal" and "obs" not in st["karten"], st["antworten"])
    finally:
        ein.write_text(original, encoding="utf-8")
frisch(); api("tutorial_antworten", WN, "start")
pruefe("programm_waehlen: unbekannter Wert abgelehnt, nichts geändert",
       "Unbekanntes Programm" in (api_fehler("programm_waehlen", "xsplit") or "") and wahl() == "offen" and antw()["programm"] == "weiss-nicht", z()["programm"])
frisch()
st = api("programm_waehlen", "prism")
pruefe("programm_waehlen ohne beantwortete Fragen: Wahl „prism“, Antwort vorgemerkt", wahl() == "prism" and st["antworten"].get("programm") == "prism", st["antworten"])

# Karte und Antwort sagen dasselbe: Wechsel in den Einstellungen zieht die Antwort mit
frisch(); api("tutorial_antworten", {**WN, "programm": "obs"}, "start")
api("einstellungen_speichern", {"programm": {"art": "streamlabs"}})
pruefe("Auswahl wechselt von OBS auf Streamlabs: Antwort wechselt mit, das Tutorial zeigt Streamlabs",
       antw()["programm"] == "streamlabs" and "streamlabs-in-app" in schritte_obs() and "obs-in-app" not in schritte_obs(), (antw(), schritte_obs()))
frisch(); api("einstellungen_speichern", {"programm": {"art": "vmix"}})
pruefe("ohne beantwortete Fragen legt das Speichern der Einstellungen keine Antwort an", "programm" not in antw(), antw())

# ================= Streamlabs =================
frisch(); discord_an(); waehlen("streamlabs"); time.sleep(6)
s = z()
pruefe("Streamlabs ohne Token: nicht eingerichtet, keine Verbindung, nichts im Protokoll", s["obs"]["text"] == "nicht eingerichtet" and not zeilen("Streamlabs")
       and prog("streamlabs", "stand")["anfragen"] == [], s["obs"])
pruefe("Token zu kurz abgelehnt", "Token sieht nicht richtig aus" in (api_fehler("zugang_speichern", "obs", {"token": "abc"}) or ""))
api("zugang_speichern", "obs", {"token": "falsch-GEHEIM-token-000000"})
pruefe("falscher Token: dauerhafter Fehler mit Hinweis, kein Dauerfeuer", warten_bis(lambda: "abgelehnt" in z()["obs"]["text"], 15) and z()["obs"]["dauerhaft"], z()["obs"])
time.sleep(4); pruefe("… nur ein Versuch, eine Protokollzeile", prog("streamlabs", "stand")["fehlversuche"] == 1 and len([t for t in zeilen("Streamlabs") if "abgelehnt" in t]) == 1)
api("zugang_speichern", "obs", {"token": SL_TOKEN})
pruefe("richtiger Token → verbunden mit Streamlabs", verbunden() and "verbunden mit Streamlabs" in z()["obs"]["text"] and z()["obs"]["name"] == "Streamlabs Desktop", z()["obs"])
pruefe("Token im Tresor, nicht in den Daten der App", SL_TOKEN in (AUS / "tresor.json").read_text() and not geheim_suchen() and z()["obs_passwort"], geheim_suchen())
a = testen()
pruefe("„Verbindung testen“: Name und Stand", a["ok"] and "Streamlabs Desktop – Stream ist aus" in a["text"] and z()["obs_geprueft"], a)
netz_leeren(); prog("streamlabs", "start")
pruefe("Live-Start erkannt (live, nicht schon bei „starting“)", warten_bis(lambda: sitzung().get("status") in ("wartet", "gepostet"), 8) and z()["obs"]["live"], sitzung())
pruefe("… nach der Wartezeit gepostet", warten_bis(lambda: sitzung().get("status") == "gepostet", 10) and len(posts()) == 1, posts())
prog("streamlabs", "trennen")
pruefe("Abbruch der Verbindung im Stream → neu verbunden", warten_bis(lambda: z()["obs"]["verbunden"] and z()["obs"]["live"], 20), z()["obs"])
time.sleep(2); pruefe("… kein zweiter Post", len(posts()) == 1, posts())
prog("streamlabs", "stop")
pruefe("Stream-Ende erkannt", warten_bis(lambda: not z()["obs"]["live"] and sitzung().get("ende") is not None, 8), sitzung())
anfr = prog("streamlabs", "stand")["anfragen"]
pruefe("Streamlabs: nur auth, getModel und Abo – nie steuern", set(anfr) <= {"TcpServerService.auth", "StreamingService.getModel", "StreamingService.streamingStatusChange"}, anfr)

# App startet mitten im Stream
frisch(); discord_an(); waehlen("streamlabs"); api("zugang_speichern", "obs", {"token": SL_TOKEN}); verbunden()
app_stoppen(); prog("streamlabs", "aktiv?dauer=30"); netz_leeren(); app_starten()
pruefe("läuft schon beim Verbinden (30 s) → wird erkannt und gepostet", warten_bis(lambda: sitzung().get("status") == "gepostet", 20) and len(posts()) == 1, sitzung())

# ================= Meld =================
frisch(); discord_an(); waehlen("meld"); time.sleep(6)
pruefe("Meld ohne Test: nicht eingerichtet, keine Verbindung", z()["obs"]["text"] == "nicht eingerichtet" and prog("meld", "stand")["anfragen"] == [] and z()["programm"]["geheim"] is None)
pruefe("Meld braucht kein Passwort (Speichern abgelehnt)", "braucht kein Passwort" in (api_fehler("zugang_speichern", "obs", {"passwort": "x"}) or ""))
a = testen()
pruefe("Meld testen: Name, API-Version, Stand", a["ok"] and "Meld Studio (API 2) – Stream ist aus" in a["text"], a)
pruefe("nach dem Test verbunden mit Meld", verbunden() and "verbunden mit Meld" in z()["obs"]["text"])
netz_leeren(); prog("meld", "start")
pruefe("Meld: Live-Start über propertyUpdate erkannt und gepostet", warten_bis(lambda: sitzung().get("status") == "gepostet", 12) and len(posts()) == 1, sitzung())
prog("meld", "stop")
pruefe("Meld: Ende erkannt (wieder „idle“ nach jeder Meldung)", warten_bis(lambda: not z()["obs"]["live"], 8))
prog("meld", "start"); time.sleep(1.5)
pruefe("Meld: zweite Meldung kommt an (Neustart im Fenster, kein zweiter Post)", z()["obs"]["live"] and len(posts()) == 1)
prog("meld", "stop")
anfr = prog("meld", "stand")["anfragen"]
pruefe("Meld: nur init und idle – nie steuern", set(anfr) <= {"3", "4"}, anfr)

# ================= vMix =================
frisch(); discord_an(); waehlen("vmix")
a = testen()
pruefe("vMix testen: Version und Stand", a["ok"] and "vMix 27.0.0.49 – Stream ist aus" in a["text"], a)
pruefe("vMix verbunden", verbunden() and "verbunden mit vMix" in z()["obs"]["text"])
netz_leeren(); prog("vmix", "start")
pruefe("vMix: „ACTS OK Streaming 1“ → gepostet (Recording-Zeile wird ignoriert)", warten_bis(lambda: sitzung().get("status") == "gepostet", 12) and len(posts()) == 1, sitzung())
prog("vmix", "stop")
pruefe("vMix: „ACTS OK Streaming 0“ → Ende", warten_bis(lambda: not z()["obs"]["live"], 8))
anfr = prog("vmix", "stand")["anfragen"]
pruefe("vMix: nur VERSION, XMLTEXT, SUBSCRIBE – nie steuern", set(anfr) <= {"VERSION", "XMLTEXT vmix/streaming", "SUBSCRIBE ACTS"}, anfr)
prog("vmix", "trennen")
pruefe("vMix getrennt → neu verbunden", warten_bis(lambda: z()["obs"]["verbunden"], 20) and any("vMix: Verbindung getrennt" in t for t in log()))

# ================= PRISM (obs-websocket) =================
frisch(); waehlen("prism", prism={"host": "127.0.0.1", "port": OBS_PORT})
pruefe("PRISM: Passwort-Feld wie OBS", z()["programm"]["geheim"] == "passwort" and z()["programm"]["port"] == OBS_PORT)
api("zugang_speichern", "obs", {"passwort": OBS_PW})
pruefe("PRISM: verbunden (eigener Tresor-Eintrag)", verbunden() and "verbunden mit PRISM" in z()["obs"]["text"] and OBS_PW in (AUS / "tresor.json").read_text())
a = testen()
pruefe("PRISM testen: Name und OBS-Version", a["ok"] and a["text"].startswith("Zugang funktioniert – PRISM Live Studio (OBS 31.0.0"), a)
pruefe("PRISM-Zeilen im Protokoll heißen „PRISM“", any(t.startswith("PRISM: verbunden") for t in log()))

# ================= Wechsel und Fehler =================
frisch(); waehlen("vmix", vmix={"port": 1})
a = testen()
pruefe("Programm läuft nicht → verständlicher Fehler", not a["ok"] and "vMix antwortet nicht" in a.get("text", "") + str(a.get("fehler", "")), a)
pruefe("… nicht eingerichtet, keine Verbindungsversuche", z()["obs"]["text"] == "nicht eingerichtet" and not z()["obs_geprueft"])
waehlen("obs", obs={"host": "127.0.0.1", "port": OBS_PORT}); api("zugang_speichern", "obs", {"passwort": OBS_PW})
pruefe("Wechsel zurück zu OBS → verbunden mit OBS", verbunden() and "verbunden mit OBS" in z()["obs"]["text"] and z()["obs"]["programm"] == "obs")
waehlen("meld"); time.sleep(3)
pruefe("Wechsel zu Meld (noch nicht getestet) → OBS-Verbindung beendet, nicht eingerichtet", warten_bis(lambda: z()["obs"]["text"] == "nicht eingerichtet", 10) and z()["obs"]["programm"] == "meld")
pruefe("„GEHEIM“ nirgends in den Daten der App", not geheim_suchen(), geheim_suchen())

# ================= Oberfläche: Karte „Programm verbinden“ =================
from playwright.sync_api import sync_playwright
frisch(); api("tutorial_antworten", {"programm": "streamlabs", "streamen": ["twitch"], "posten": ["discord"]}, "start")
api("einstellungen_speichern", {"streamlabs": {"port": PROG_PORT["streamlabs"]}, "meld": {"port": PROG_PORT["meld"]}})
fehler = []
with sync_playwright() as pw:
    b = pw.chromium.launch(args=["--no-proxy-server"]); s = b.new_page(viewport={"width": 1280, "height": 900})
    s.on("pageerror", lambda e: fehler.append(str(e)))
    basis, schl = adresse(); s.goto(f"{basis}/index.html#schluessel={schl}"); s.wait_for_timeout(1500)
    karte(s, "obs")
    k = '#ei-lb-inhalt > [data-schritt="obs"]'
    pruefe("UI: Karte heißt „Programm verbinden“, Auswahl mit fünf Programmen, Streamlabs gewählt (Einstiegsfrage)",
           "Programm verbinden" in s.inner_text(k + " h2") and s.locator("#ei-programm option").count() == 5 and s.input_value("#ei-programm") == "streamlabs")
    sichtbar_ol = s.evaluate("""() => [...document.querySelectorAll('#ei-lb-inhalt ol[data-programm]')].filter(o => !o.hidden).map(o => o.dataset.programm)""")
    sl_ol = s.text_content('ol[data-programm="streamlabs"]')
    pruefe("UI: Streamlabs – Feld „API-Token“, nur die Streamlabs-Kurzfassung (Mobil → Verbindungen zu Dritten, alter Name „Remote Control“), Port der Attrappe",
           s.inner_text("#ei-obs-geheim-name") == "API-Token" and sichtbar_ol == ["streamlabs"] and all(w in sl_ol for w in ("Mobil", "Verbindungen zu Dritten", "Drittanbietern zulassen", "Remote Control"))
           and s.input_value("#ei-obs-port") == str(PROG_PORT["streamlabs"]), (sichtbar_ol, s.input_value("#ei-obs-port")))
    s.fill("#ei-obs-passwort", SL_TOKEN); s.click(k + ' [data-speichern="obs"]'); s.wait_for_timeout(400)
    pruefe("UI: Token gespeichert, Feld wieder leer, App verbindet sich", s.input_value("#ei-obs-passwort") == "" and verbunden())
    s.click('[data-testen="obs"]'); s.wait_for_function("document.querySelector('#ei-obs-ergebnis').textContent.includes('Streamlabs Desktop')", timeout=15000)
    pruefe("UI: „Verbindung testen“ zeigt „Streamlabs Desktop – Stream ist aus“", "Stream ist aus" in s.inner_text("#ei-obs-ergebnis"))
    s.select_option("#ei-programm", "meld"); s.wait_for_timeout(800)
    pruefe("UI: Meld gewählt – kein Passwortfeld, Hinweis „kein Passwort“, Port 13376-Attrappe", s.is_hidden("#ei-obs-geheim-feld") and s.is_hidden("#ei-obs-loeschen")
           and "kein Passwort" in s.inner_text("#ei-programm-hinweis") and s.input_value("#ei-obs-port") == str(PROG_PORT["meld"]) and z()["programm"]["art"] == "meld"
           and "13376" in s.text_content('ol[data-programm="meld"]') and "nichts einschalten" in s.text_content('ol[data-programm="meld"]').lower()
           and all(w in s.text_content('ol[data-programm="meld"]') for w in ("anderen PC", "File → Preferences → Advanced", "Allow remote connections", "ganze Netzwerk")))
    s.click('[data-testen="obs"]'); s.wait_for_function("document.querySelector('#ei-obs-ergebnis').textContent.includes('Meld Studio')", timeout=15000)
    karte_zu(s); s.click('[data-seite="uebersicht"]'); warten_bis(lambda: z()["obs"]["verbunden"], 15); s.wait_for_timeout(2500)
    pruefe("UI: Übersicht – Zeile heißt „Meld“, verbunden", s.inner_text("#ue-obs-zeile b") == "Meld" and "verbunden mit Meld" in (s.get_attribute("#ue-obs-zeile", "title") or ""))
    # XSplit (ohne Schnittstelle), OBS aber eingerichtet → Karte bleibt, mit Hinweis auf die Erkennung über den Kanal
    api("tutorial_antworten", {"programm": "xsplit", "streamen": ["twitch"], "posten": ["discord"]}, "start"); api("einstellungen_speichern", {"programm": {"art": ""}})
    api("zugang_speichern", "obs", {"passwort": OBS_PW})
    s.reload(); s.wait_for_timeout(1500); karte(s, "obs")
    pruefe("UI: XSplit gewählt → OBS in der Auswahl, Hinweis „über Twitch, YouTube oder Kick“", s.input_value("#ei-programm") == "obs"
           and "über Twitch, YouTube oder Kick" in s.inner_text("#ei-programm-hinweis"), s.inner_text("#ei-programm-hinweis"))
    b.close()
pruefe("UI: keine Skriptfehler", not fehler, fehler)

# ================= Wege in den Meldungen (0.21.4, am PC geprüft vom Tutorial-Chat am 11.12.) =================
import socket, sys
sys.path.insert(0, str(APP)); from livepost import programme as PG
def meldung(a, port, geheim):
    try: PG.testen(a, "127.0.0.1", port, geheim); return ""
    except PG.ProgrammFehler as f: return str(f)
with socket.socket() as so: so.bind(("127.0.0.1", 0)); FREI = so.getsockname()[1]   # Port, an dem nichts läuft
SL_NEU = ("Einstellungen → Mobil → Verbindungen zu Dritten", "Verbindungen von Drittanbietern zulassen", "ältere Fassungen: Remote Control")
for fall, kern, m in (("Streamlabs läuft nicht", "antwortet nicht", meldung("streamlabs", FREI, SL_TOKEN)),
                      ("Streamlabs ohne Token", "braucht den API-Token", meldung("streamlabs", PROG_PORT["streamlabs"], "")),
                      ("Streamlabs, Token abgelehnt", "Token abgelehnt", meldung("streamlabs", PROG_PORT["streamlabs"], "falsch-GEHEIM-token-000000"))):
    pruefe(f"Meldung „{fall}“ ({kern}) nennt den neuen Weg (Mobil → Verbindungen zu Dritten) und den alten Namen", kern in m and all(w in m for w in SL_NEU), m)
m = meldung("meld", FREI, None)
pruefe("Meldung „Meld läuft nicht“: zuerst „Läuft Meld Studio?“, Schalter nur für Meld auf einem anderen PC (am PC geprüft am 12.12.: geht ohne)",
       "Läuft Meld Studio?" in m and "anderen PC" in m and "ganze Netzwerk" in m and "File → Preferences → Advanced" in m and "Allow remote connections" in m
       and m.index("Läuft Meld Studio?") < m.index("Allow remote connections"), m)
pruefe("keine Meldung nennt „Remote Control“ als einzigen Weg mehr", "Einstellungen → Remote Control" not in open(APP / "livepost" / "programme.py", encoding="utf-8").read())
app_stoppen(); fertig()
