"""Einzelteile ohne laufende App: Platzhalter, X-Länge und Kürzen, Verbergen von Geheimnissen, OBS-Anmeldung, Prüfungen."""
import os, pathlib, sys, tempfile
os.environ["LP_DATEN"] = tempfile.mkdtemp(prefix="lp-einheit-")
sys.path.insert(0, str(pathlib.Path(os.environ.get("LP_TEST", "/tmp/lp-test")) / "app"))
from hilfe import pruefe, fertig
from livepost import bilder, discord, einstellungen, obs, protokoll, vorlagen as v

S = {"kanal": "FXDE84", "titel": "Icons bauen", "spiel": "Just Chatting", "plattformen": ["twitch", "youtube"],
     "links": {"twitch": "https://twitch.tv/fxde84", "youtube": "https://youtube.com/@fxde84", "kick": ""}, "hauptlink": "twitch"}
w = v.werte(S)
pruefe("{plattform} zählt auf: „Twitch und YouTube“", w["plattform"] == "Twitch und YouTube", w["plattform"])
pruefe("drei Plattformen: „Twitch, YouTube und Kick“", v.aufzaehlen(["Twitch", "YouTube", "Kick"]) == "Twitch, YouTube und Kick")
pruefe("{link} = Hauptlink", w["link"] == "https://twitch.tv/fxde84")
w2 = v.werte({**S, "hauptlink": "kick"})
pruefe("Hauptlink leer: {link} nimmt den nächsten vorhandenen", w2["link"] == "https://twitch.tv/fxde84", w2["link"])
t, unb, leer = v.fuellen("{kanal} ist live: {titel}\n🎮 {spiel}\n👉 {link}", w)
pruefe("Platzhalter gefüllt", t == "FXDE84 ist live: Icons bauen\n🎮 Just Chatting\n👉 https://twitch.tv/fxde84", t)
t, unb, leer = v.fuellen("Live!\n🎮 {spiel}\n{titel} – {spiel}\n{link}", {**w, "spiel": ""})
pruefe("leere Zeile mit nur Emoji fällt weg, Trenner am Ende auch", t == "Live!\nIcons bauen\nhttps://twitch.tv/fxde84", repr(t))
pruefe("leere Platzhalter werden gemeldet", leer == ["spiel"])
t, unb, leer = v.fuellen("Hallo {gibtsnicht}", w)
pruefe("unbekannter Platzhalter bleibt stehen und wird gemeldet", t == "Hallo {gibtsnicht}" and unb == ["gibtsnicht"])
pruefe("{datum} im deutschen Format", len(w["datum"]) == 10 and w["datum"][2] == ".")
# X kürzen: langer Text ohne Leerzeichen darf nicht hängen (Fehler bis 0.10.1: „…“ wurde endlos ab- und wieder angehängt)
import signal
def _zu_lange(*_): raise TimeoutError("x_kuerzen hängt")
signal.signal(signal.SIGALRM, _zu_lange); signal.alarm(5)
try: _xk = v.x_kuerzen("a" * 300); _xh = None
except TimeoutError as f: _xk, _xh = ("", False), str(f)
finally: signal.alarm(0)
pruefe("X kürzen: 300 Zeichen ohne Leerzeichen → gekürzt, endet mit „…“, passt", _xh is None and _xk[1] and _xk[0].endswith("…") and v.x_laenge(_xk[0]) <= 280, _xh or (len(_xk[0]), _xk[0][-3:]))
_xk2 = v.x_kuerzen("b" * 300 + " https://twitch.tv/fxde84")
pruefe("X kürzen: ohne Leerzeichen vor dem Link – Link bleibt, passt", _xk2[0].endswith("https://twitch.tv/fxde84") and v.x_laenge(_xk2[0]) <= 280, _xk2[0][-40:])
# Textvarianten (0.11.0)
import random
pruefe("Varianten: leere fallen weg", v.varianten("A", ["", " ", "B"]) == ["A", "B"], v.varianten("A", ["", " ", "B"]))
pruefe("Varianten: ohne Liste nur der Haupttext", v.varianten("A", None) == ["A"])
pruefe("Varianten: höchstens 5", len(v.varianten("A", ["x"] * 9)) == 5 and v.MAX_VARIANTEN == 5)
pruefe("Variante wählen: bei einer immer 1", v.variante_waehlen(1, 1) == 1 and v.variante_waehlen(1, None) == 1)
_r = random.Random(1); _z = [v.variante_waehlen(3, 2, _r) for _ in range(200)]
pruefe("Variante wählen: nie die zuletzt benutzte, alle anderen kommen vor", 2 not in _z and {1, 3} <= set(_z), sorted(set(_z)))
pruefe("Variante wählen: gemerkte Nummer außerhalb zählt nicht", all(v.variante_waehlen(2, 7) in (1, 2) for _ in range(20)))
_m = einstellungen._mischen(einstellungen.STANDARD, {"plattformen": {"discord": {"text": "alt"}}})
pruefe("alte Einstellungen ohne Varianten: text bleibt, varianten leer, emoji/zuletzt_variante da",
       _m["plattformen"]["discord"]["text"] == "alt" and _m["plattformen"]["discord"]["varianten"] == [] and _m["meldungen"]["video"]["varianten"]["x"] == []
       and _m["zuletzt_variante"] == {} and _m["emoji"] == {"zuletzt": [], "hautfarbe": 0})
pruefe("drei Leerzeilen werden zu einer", v.fuellen("a\n\n\n\nb", w)[0] == "a\n\nb")

# X
pruefe("X: Link zählt 23", v.x_laenge("abc https://sehr-lange-adresse.example/" + "x" * 80) == 4 + 23)
pruefe("X: Emoji zählt 2", v.x_laenge("🔴") == 2 and v.x_laenge("🔴️") == 2)
lang = "Wort " * 70 + "https://twitch.tv/fxde84"
r = v.bauen("x", lang, w)
pruefe("X: zu langer Text wird auf 280 gekürzt", r["laenge"] <= 280 and r["gekuerzt"], r["laenge"])
pruefe("X: Link bleibt beim Kürzen erhalten", r["text"].endswith("https://twitch.tv/fxde84"), r["text"][-40:])
pruefe("X: Kürzung mit „…“ markiert", "…" in r["text"])
pruefe("X: Hinweis zur Kürzung", any("gekürzt" in h for h in r["hinweise"]))
pruefe("X: Kosten mit Link 0,20 $", v.bauen("x", "a https://x.y", w)["kosten"] == 0.20)
pruefe("X: Kosten ohne Link 0,015 $", v.bauen("x", "nur Text", w)["kosten"] == 0.015)
r = v.bauen("discord", "x" * 2100, w)
pruefe("Discord: über 2000 Zeichen gibt Hinweis", any("Zu lang" in h for h in r["hinweise"]))
pruefe("leerer Text gibt Hinweis", any("leer" in h for h in v.bauen("discord", "{spiel}", {**w, "spiel": ""})["hinweise"]))

# Verbergen
protokoll.geheim_merken("mein-GEHEIM-wert-123")
pruefe("bekannter Tresor-Wert wird verborgen", "GEHEIM" not in protokoll.verbergen("Fehler mit mein-GEHEIM-wert-123 drin"))
pruefe("Webhook-Adresse wird verborgen", "GEHEIM" not in protokoll.verbergen("x https://discord.com/api/webhooks/1/abc-GEHEIM y"))
pruefe("OAuth-Kopf wird verborgen", "GEHEIM" not in protokoll.verbergen('Authorization: OAuth oauth_consumer_key="k-GEHEIM", oauth_signature="s-GEHEIM"'))
pruefe("access_token=… wird verborgen", "GEHEIM" not in protokoll.verbergen("?access_token=EAA-GEHEIM&x=1"))

# OBS-Anmeldung (Formel aus der obs-websocket-Doku: base64(sha256(base64(sha256(pw+salt)) + challenge)))
import base64, hashlib
g = base64.b64encode(hashlib.sha256(b"pwsalt").digest()).decode()
soll = base64.b64encode(hashlib.sha256((g + "ch").encode()).digest()).decode()
pruefe("OBS-Anmeldetext nach Doku", obs.auth_text("pw", "salt", "ch") == soll)

# Discord-Prüfungen
for u in ("https://discord.com/api/webhooks/1/abc", "https://discordapp.com/api/webhooks/1/abc?wait=true"):
    pruefe(f"Webhook-Adresse ok: {u[:30]}…", discord.adresse_pruefen(u).startswith("https://"))
for u in ("http://discord.com/api/webhooks/1/abc", "https://evil.example/api/webhooks/1/a", "https://discord.com/api/webhooks/1", ""):
    try: discord.adresse_pruefen(u); ok = False
    except ValueError: ok = True
    pruefe(f"falsche Webhook-Adresse abgelehnt: {u or '(leer)'}", ok)
pruefe("Rollen-ID aus <@&123>", discord.rolle_pruefen("<@&123>") == "123")
try: discord.rolle_pruefen("abc"); ok = False
except ValueError: ok = True
pruefe("Rollen-ID mit Buchstaben abgelehnt", ok)

# Bilder
pruefe("PNG erkannt", bilder.art(b"\x89PNG\r\n\x1a\n...")[0] == "png")
pruefe("WEBP erkannt", bilder.art(b"RIFF1234WEBPVP8 ")[0] == "webp")
pruefe("Text ist kein Bild", bilder.art(b"hallo") is None)
pruefe("Pfad im Bildnamen wird nicht geladen", bilder.laden("../einstellungen.json") is None and bilder.laden("a/b.png") is None)

# Einstellungen: kaputte Werte werden durch Standardwerte ersetzt
m = einstellungen._mischen(einstellungen.STANDARD, {"wartezeit": "abc", "obs": "kaputt", "plattformen": {"x": {"an": "ja", "text": 5}}, "neu": 1})
pruefe("kaputte Zahl -> Standard", m["wartezeit"] == 60)
pruefe("kaputter Block -> Standard", m["obs"]["port"] == 4455)
pruefe("bool wird bool, falscher Typ -> Standard", m["plattformen"]["x"]["an"] is True and m["plattformen"]["x"]["text"] == einstellungen.STANDARD["plattformen"]["x"]["text"])
pruefe("unbekannte Felder bleiben erhalten", m["neu"] == 1)
# Fenster: nie pywebviews festen Port 42001 (private_mode=False ohne http_port) – den benutzt die Werkzeuge-App
quelle = (pathlib.Path(os.environ.get("LP_TEST", "/tmp/lp-test")) / "app" / "livepost" / "start.py").read_text(encoding="utf-8")
aufruf = [z for z in quelle.splitlines() if "webview.start(" in z]
pruefe("pywebview startet mit eigenem freien Port (http_port=freier_port(), private_mode=True), nicht auf 42001",
       len(aufruf) == 1 and "http_port=freier_port()" in aufruf[0] and "private_mode=True" in aufruf[0], aufruf)
sys.argv = ["x"]
from livepost import start
pruefe("freier_port(): Port vom Betriebssystem, nie 42001/42002/42102", all(start.freier_port() not in (42001, 42002, 42102) for _ in range(20)))
pruefe("Doppelstart-Schutz: eigener Port und Gruß, nicht die der Werkzeuge-App",
       start.EINZEL_PORT not in (42001, 42002, 42102) and b"Live-Posting" in start.GRUSS and b"Werkzeuge" not in start.GRUSS + start.ANTWORT)
# Fenster schließen → in den Hintergrund: hide() NICHT im Schließ-Ereignis selbst (pywebview-Fehler #1103 unter Windows:
# Ausblenden während des Schließvorgangs bringt die App zum Hängen, danach bleibt das Fenster grau)
import threading as _th, time as _t
class _Fenster:
    def __init__(self): self.versteckt_in = None; self.fertig = _th.Event()
    def hide(self): self.versteckt_in = _th.current_thread(); self.fertig.set()
_f = _Fenster(); _hier = _th.current_thread()
_erg = start.fenster_schliessen(_f, darf_zu=False, in_leiste=True, beschaeftigt=False) if hasattr(start, "fenster_schliessen") else None
_f.fertig.wait(2)
pruefe("Schließen mit Symbol neben der Uhr: Fenster bleibt (False), ausgeblendet in eigenem Thread, nicht im Schließ-Ereignis",
       _erg is False and _f.versteckt_in is not None and _f.versteckt_in is not _hier, (_erg, _f.versteckt_in))
_g = _Fenster()
pruefe("Schließen ohne Hintergrund: Fenster darf zu (True), nichts ausgeblendet", start.fenster_schliessen(_g, darf_zu=False, in_leiste=False, beschaeftigt=False) is True
       and _g.versteckt_in is None if hasattr(start, "fenster_schliessen") else False)
pruefe("Schließen während gepostet wird: bleibt offen (False)", hasattr(start, "fenster_schliessen") and start.fenster_schliessen(_Fenster(), darf_zu=False, in_leiste=False, beschaeftigt=True) is False)
pruefe("Beenden über das Symbol: darf immer zu (True)", hasattr(start, "fenster_schliessen") and start.fenster_schliessen(_Fenster(), darf_zu=True, in_leiste=True, beschaeftigt=True) is True)

# MVP 3b: YouTube/Kick-Hilfen (ohne Netz)
from livepost import abfrager, kick, youtube
pruefe("Startzeit „0001-01-01“ (Kick offline) oder kaputt = 0 Sekunden, nicht „seit 2000 Jahren“",
       abfrager.sekunden_seit("0001-01-01T00:00:00Z") == 0 and abfrager.sekunden_seit("quatsch") == 0 and abfrager.sekunden_seit(None) == 0)
pruefe("Abstand der Abfragen wird auf 30–600 s begrenzt", abfrager.GRENZEN == (30, 600) and abfrager.intervall({"intervall": 99999}) in (600, abfrager.TEST_SEK))
pruefe("Kick-Kanal aus Link, @name oder Großschreibung", kick.slug_pruefen("https://kick.com/FXDE84?x=1") == "fxde84" and kick.slug_pruefen("@Fxde84") == "fxde84")
try: kick.slug_pruefen("kick.com/"); ok = False
except ValueError: ok = True
pruefe("leerer Kick-Kanal abgelehnt", ok)
pruefe("YouTube-Link führt immer zum aktuellen Stream (…/live)", youtube.kanal_link("@fxde84", "UC1") == "https://www.youtube.com/@fxde84/live"
       and youtube.kanal_link("fxde84", "UC1") == "https://www.youtube.com/@fxde84/live" and youtube.kanal_link("", "UC1") == "https://www.youtube.com/channel/UC1/live")
pruefe("YouTube: nur Lese-Recht", youtube.SCOPE == "https://www.googleapis.com/auth/youtube.readonly")
pruefe("Einstellungen haben YouTube/Kick mit Standardwerten (alles aus)", not einstellungen.STANDARD["youtube"]["an"] and not einstellungen.STANDARD["kick"]["an"]
       and einstellungen.STANDARD["youtube"]["intervall"] == 60)

# 0.6.0: Premieren – häufiger nachfragen rund um den geplanten Start
import datetime, time as _t
from livepost import videos
abfrager.TEST_SEK = 0; videos.abfrager.TEST_SEK = 0
def _iso(sek): return datetime.datetime.fromtimestamp(_t.time() + sek, datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
vd = videos.Videos(); E = {"youtube": {"video_intervall": 300}}
def _mit(geplant): vd.stand["premieren"] = {"p": {"titel": "x", "geplant": geplant, "seit": _t.time()}}; return vd.wartezeit(E)
pruefe("Premiere: keine geplant → normaler Abstand (300 s)", _mit("") == 300)
pruefe("Premiere in 2 Tagen → normaler Abstand", _mit(_iso(2 * 86400)) == 300)
w = _mit(_iso(200))
pruefe("Premiere in 200 s → nächste Abfrage kurz nach dem Start (≈ 215 s)", 205 <= w <= 216, w)
pruefe("Premiere in 40 s bzw. seit 5 Min. fällig → jede Minute", _mit(_iso(40)) == 60 and _mit(_iso(-300)) == 60)
pruefe("Premiere seit über 30 Min. fällig → wieder normaler Abstand", _mit(_iso(-3600)) == 300)
pruefe("nie öfter als alle 30 s", _mit(_iso(5)) >= 30)
pruefe("Meldungsarten: Premiere ist eigene Art mit Standard alles aus", einstellungen.ARTEN["premiere"] == "Premiere" and "premiere" in einstellungen.VIDEO_ARTEN
       and not any(einstellungen.STANDARD["meldungen"]["premiere"]["plattformen"].values()))

# 0.6.2: abgebrochener Test-Stream, danach echter Stream (Wunsch 17)
import json
from livepost import ablauf as ab
einstellungen.aendern(lambda d: d.update(wartezeit=60, neustart_fenster=20))
A = ab.Ablauf(); A.alle_posten = lambda *a, **k: None
A.live_start("obs", 0); A.live_stop("Stream beendet"); test_id = A.sitzung()["id"]
pruefe("Test-Stream vor der Wartezeit beendet: abgebrochen", A.sitzung()["status"] == "abgebrochen")
A.live_start("youtube", dauer=_t.time() - A.stand["sitzung"]["start"] - 1)   # YouTube meldet den ALTEN Stream verspätet
s = A.sitzung()
pruefe("Verspätete Meldung des alten Streams: dieselbe Sitzung, läuft, noch nichts gepostet („Jetzt posten“ möglich)",
       s["id"] == test_id and s["status"] == "abgebrochen" and s["ende"] is None, s)
pruefe("… Protokoll weist auf „Jetzt posten“ hin", any("Jetzt posten" in z["t"] for z in protokoll.LOG.seit(0)))
A.live_stop("Stream beendet")
A.obs_verbunden = lambda: True; vorher = json.dumps(A.stand)
A.live_start("twitch", dauer=_t.time() - A.stand["sitzung"]["start"] - 1)
pruefe("OBS verbunden: verspätete Twitch-Meldung des beendeten Test-Streams ändert nichts", json.dumps(A.stand) == vorher)
A.obs_verbunden = lambda: False; _t.sleep(1.1)
A.live_start("obs", 0); s = A.sitzung()
pruefe("Echter Stream nach dem abgebrochenen Test (im Neustart-Fenster): NEUER Stream, Wartezeit läuft", s["id"] != test_id and s["status"] == "wartet" and A.timer is not None, s)
pruefe("… der Test-Stream liegt bei den alten Sitzungen", A.stand["alte"][0]["id"] == test_id)
pruefe("… Protokoll: „gilt als neuer Stream“", any("gilt als neuer Stream" in z["t"] for z in protokoll.LOG.seit(0)))
A.live_stop("Stream beendet")
_alt = A.stand["sitzung"]; _alt.update(status="gepostet"); A.live_start("obs", 0)
pruefe("Gepostete Sitzung + Neustart im Fenster: weiter derselbe Stream (kein Doppelpost)", A.sitzung()["id"] == _alt["id"] and A.sitzung()["status"] == "gepostet")
if A.timer: A.timer.cancel()

# 0.6.2: „Alles pausieren“ merkt Einzelpausen (Wunsch 18)
einstellungen.aendern(lambda d: [d["plattformen"][p].update(pause=(p == "x")) for p in einstellungen.PLATTFORMEN])
pruefe("Alles pausieren gibt nichts zurück und pausiert alle", einstellungen.alles_pausieren(True) == [] and all(einstellungen.lesen()["plattformen"][p]["pause"] for p in einstellungen.PLATTFORMEN))
pruefe("Aufheben: X bleibt pausiert (war vorher einzeln pausiert)", einstellungen.alles_pausieren(False) == ["x"]
       and [p for p in einstellungen.PLATTFORMEN if einstellungen.lesen()["plattformen"][p]["pause"]] == ["x"])
pruefe("Merkliste danach leer", einstellungen.lesen()["pause_vorher"] == [])

# 0.7.0: YouTube-Anmeldung im Browser – Empfänger auf 127.0.0.1, Ablauf ohne Bestätigung
import socket, urllib.error, urllib.request
from livepost import youtube as yt
yt.WARTEN_SEK = 1.5; erg = {}
anm = yt.BrowserAnmeldung("1-a.apps.googleusercontent.com", "x" * 12, lambda r: "ok", lambda t, abgelaufen=False: erg.update(t=t, ab=abgelaufen))
port = anm.server.server_address[1]; _oh = urllib.request.build_opener(urllib.request.ProxyHandler({}))
def _hol(pfad):
    try: r = _oh.open(f"http://127.0.0.1:{port}{pfad}", timeout=5); return r.status
    except urllib.error.HTTPError as f: return f.code
pruefe("Empfänger lauscht nur auf 127.0.0.1, Rücksprung-Adresse passt", anm.server.server_address[0] == "127.0.0.1" and anm.redirect == f"http://127.0.0.1:{port}/")
pruefe("Adresse: Google-Anmeldeseite mit PKCE S256", anm.adresse.startswith(yt.AUTH + "?") and "code_challenge_method=S256" in anm.adresse and "client_secret" not in anm.adresse)
pruefe("andere Pfade (z. B. favicon) → 404, nichts passiert", _hol("/favicon.ico") == 404 and not erg)
pruefe("Antwort mit falschem state → 400, Anmeldung läuft weiter", _hol("/?code=x&state=falsch") == 400 and not erg and not anm.erledigt)
_t.sleep(2.5)
def _offen(p):
    try: socket.create_connection(("127.0.0.1", p), timeout=1).close(); return True
    except OSError: return False
pruefe("ohne Bestätigung: nach der Wartezeit „abgelaufen“, Empfänger geschlossen", erg.get("ab") is True and "abgelaufen" in erg.get("t", "") and not _offen(port), erg)
# 0.7.2: Aufbewahrung 30 Tage (Protokoll, Verlauf, gemerkte Videos)
import time as _tt, pathlib as _pl
from livepost import pfade as _pf, videos as _vd
_pf.anlegen(); _pf.PROTOKOLLE.mkdir(parents=True, exist_ok=True)
alt_log = _pf.PROTOKOLLE / "2000-01-01.log"; alt_log.write_text("alt\n"); os.utime(alt_log, (_tt.time() - 40 * 86400,) * 2)
jung_log = _pf.PROTOKOLLE / "2099-01-01.log"; jung_log.write_text("jung\n")
_alt = _tt.strftime("%Y-%m-%dT%H:%M:%S", _tt.localtime(_tt.time() - 31 * 86400)); _jung = _tt.strftime("%Y-%m-%dT%H:%M:%S")
_pf.VERLAUF.write_text(json.dumps({"zeit": _alt, "art": "video", "text": "alt"}) + "\nkaputt\n" + json.dumps({"zeit": _jung, "art": "video", "text": "jung"}) + "\n", encoding="utf-8")
d, e = protokoll.aufraeumen()
pruefe("Aufräumen: Protokoll-Datei älter als 30 Tage weg, junge bleibt", d == 1 and not alt_log.exists() and jung_log.exists())
pruefe("Aufräumen: Verlauf-Einträge älter als 30 Tage (und kaputte Zeilen) weg", e == 2 and [x["text"] for x in protokoll.verlauf_lesen()] == ["jung"])
(_pf.DATEN / "videos.json").write_text(json.dumps({"kanal_id": "UC1", "bekannt": ["a", "b"], "videos": [{"id": "a", "zeit": "01.01.2000 10:00"}, {"id": "b", "zeit": _tt.strftime("%d.%m.%Y %H:%M")}],
                                                   "premieren": {"p": {"seit": _tt.time() - 40 * 86400}}}), encoding="utf-8")
V = _vd.Videos()
pruefe("alte videos.json (ohne „gesehen“): IDs gelten ab jetzt als gesehen", set(V.stand["gesehen"]) == {"a", "b"} and all(_tt.time() - t < 60 for t in V.stand["gesehen"].values()))
V.stand["gesehen"]["a"] = _tt.time() - 31 * 86400
n = V.aufraeumen()
pruefe("Videos aufräumen: ID „a“ (30 Tage nicht geliefert), alter Listeneintrag und alte Premiere weg", n == 3 and V.stand["bekannt"] == ["b"]
       and [x["id"] for x in V.stand["videos"]] == ["b"] and V.stand["premieren"] == {}, V.stand)
pruefe("… und gespeichert", json.loads((_pf.DATEN / "videos.json").read_text())["bekannt"] == ["b"])
V.vergessen(); pruefe("„vergessen“: Datei weg, nichts gemerkt", not (_pf.DATEN / "videos.json").exists() and V.stand["bekannt"] == [])
# 0.12.0: „Daten-Ordner öffnen“ unter Microsoft-Store-Python (App-Paket): Windows leitet %APPDATA% in den Paket-Ordner um,
# der Explorer sieht nur den echten Pfad. Die App zeigt und öffnet deshalb den Paket-Pfad.
_U = {"APPDATA": "/u/fx/AppData/Roaming", "LOCALAPPDATA": "/u/fx/AppData/Local"}
_FAM = "PythonSoftwareFoundation.Python.3.13_qbz5n2kfra8p0"
_ep = _pf.explorer_pfad(_pl.Path("/u/fx/AppData/Roaming/FXDE84 Live-Posting/protokolle"), _FAM, _U)
pruefe("Explorer-Pfad: Roaming im App-Paket → …\\Packages\\<Familie>\\LocalCache\\Roaming",
       _ep == _pl.Path(f"/u/fx/AppData/Local/Packages/{_FAM}/LocalCache/Roaming/FXDE84 Live-Posting/protokolle"), _ep)
pruefe("Explorer-Pfad: Local im App-Paket → …\\LocalCache\\Local",
       _pf.explorer_pfad(_pl.Path("/u/fx/AppData/Local/x"), _FAM, _U) == _pl.Path(f"/u/fx/AppData/Local/Packages/{_FAM}/LocalCache/Local/x"))
pruefe("Explorer-Pfad: ohne App-Paket unverändert", _pf.explorer_pfad(_pl.Path("/u/fx/AppData/Roaming/FXDE84 Live-Posting"), None, _U) == _pl.Path("/u/fx/AppData/Roaming/FXDE84 Live-Posting"))
pruefe("Explorer-Pfad: portable/Testprofil (nicht unter AppData) unverändert", _pf.explorer_pfad(_pl.Path("/d/app/daten"), _FAM, _U) == _pl.Path("/d/app/daten"))
pruefe("Explorer-Pfad: schon im Packages-Ordner unverändert",
       _pf.explorer_pfad(_pl.Path(f"/u/fx/AppData/Local/Packages/{_FAM}/LocalCache/Roaming/a"), _FAM, _U) == _pl.Path(f"/u/fx/AppData/Local/Packages/{_FAM}/LocalCache/Roaming/a"))
pruefe("Paket-Familie unter Linux: keine", _pf.paket_familie() is None)
_wurzel = _pl.Path(tempfile.mkdtemp(prefix="lp-paket-")); _U2 = {"APPDATA": str(_wurzel / "Roaming"), "LOCALAPPDATA": str(_wurzel / "Local")}
_echt = _wurzel / "Local" / "Packages" / _FAM / "LocalCache" / "Roaming" / "FXDE84 Live-Posting"
_alt_fam = _pf.paket_familie; _pf.paket_familie = lambda: _FAM
try:
    _ziel = _wurzel / "Roaming" / "FXDE84 Live-Posting"
    pruefe("fuer_explorer: Paket-Pfad fehlt → bisheriger Pfad", _pf.fuer_explorer(_ziel, _U2) == _ziel)
    _echt.mkdir(parents=True)
    pruefe("fuer_explorer: Paket-Pfad vorhanden → Paket-Pfad", _pf.fuer_explorer(_ziel, _U2) == _echt)
    from livepost import api as _am
    _geoeffnet = []; _am.os.startfile = lambda p: _geoeffnet.append(p)
    _alt_d = _pf.DATEN; _pf.DATEN = _ziel; _ziel.mkdir(parents=True)
    _alt_env = dict(os.environ); os.environ.update(_U2)
    try: _r = _am.Api().ordner_oeffnen("daten")
    finally: os.environ.clear(); os.environ.update(_alt_env); _pf.DATEN = _alt_d; del _am.os.startfile
    pruefe("„Daten-Ordner öffnen“ öffnet im App-Paket den Paket-Pfad", _r.get("ok") and _geoeffnet == [str(_echt)], (_r, _geoeffnet))
finally: _pf.paket_familie = _alt_fam
# 0.12.0: Discord als Karte (Embed) und Ändern der Nachricht nach dem Stream-Ende
from livepost import netz as _nz
_W = {**v.werte(S), "kanal": "FXDE84", "titel": "Icons bauen", "spiel": "Just Chatting", "link": "https://twitch.tv/fxde84", "plattform": "Twitch"}
# 0.13.0: Embed-Nachrichten – frei gestaltbar; Standard = die Karte aus 0.12.0
_Wt = {**_W, "text": "Text der Vorlage"}
_nb = discord.nachricht_bauen(discord.standard("live"), _Wt, "live", bild_name="bild.png"); _k = _nb["embeds"][0]
pruefe("Standard-Embed: Titel = Stream-Titel, Link, {text}, violett", _k["title"] == "Icons bauen" and _k["url"] == "https://twitch.tv/fxde84"
       and _k["description"] == "Text der Vorlage" and _k["color"] == discord.FARBE, _k)
pruefe("Standard-Embed: Feld Kategorie, eigenes Bild als Anhang, Fußzeile „Live auf Twitch“, Zeitstempel", _k["fields"] == [{"name": "Kategorie", "value": "Just Chatting", "inline": True}]
       and _k["image"] == {"url": "attachment://bild.png"} and _k["footer"] == {"text": "Live auf Twitch"} and _k["timestamp"].endswith("Z"), _k)
_k2 = discord.nachricht_bauen(discord.standard("live"), {**_Wt, "spiel": "", "titel": "", "plattform": "", "link": "javascript:x", "text": "x" * 5000}, "live")["embeds"][0]
pruefe("leere Platzhalter: Feld, Titel, Fußzeile fallen weg; unsicherer Link weg; Beschreibung auf 4096 gekürzt; ohne eigenes Bild kein Bild",
       "fields" not in _k2 and "title" not in _k2 and "url" not in _k2 and "footer" not in _k2 and len(_k2["description"]) == 4096 and "image" not in _k2, {k: str(v)[:40] for k, v in _k2.items()})
_kv = discord.nachricht_bauen(discord.standard("video"), {**_Wt, "titel": "Neues Video"}, "video", vorschaubild_url="https://i.ytimg.com/vi/abc/hqdefault.jpg")["embeds"][0]
pruefe("Standard Video: Vorschaubild des Videos als großes Bild, Fußzeile „Neues Video“", _kv["image"] == {"url": "https://i.ytimg.com/vi/abc/hqdefault.jpg"} and _kv["footer"]["text"] == "Neues Video", _kv)
_N = {"inhalt": "Hey {kanal}!", "name": "{kanal} Bot", "avatar": "https://x.example/a.png",
      "embeds": [{"farbe": "#ff8800", "autor": {"name": "{kanal}", "url": "{link}", "bild": {"quelle": "url", "url": "https://x.example/{kanal}.png"}},
                  "titel": "t" * 400, "url": "{link}", "beschreibung": "{text}", "felder": [{"name": "Spiel", "wert": "{spiel}", "inline": False}, {"name": "", "wert": "ohne Name", "inline": True},
                  {"name": "leer", "wert": "{beschreibung}", "inline": True}],
                  "vorschaubild": {"quelle": "eigenes", "url": ""}, "bild": {"quelle": "url", "url": "ftp://nein"}, "fuss": {"text": "Fuß {datum}", "bild": {"quelle": "url", "url": "https://x.example/f.png"}},
                  "zeitstempel": False},
                 {"farbe": "", "autor": {"name": "", "url": "", "bild": {"quelle": "keins", "url": ""}}, "titel": "", "url": "", "beschreibung": "", "felder": [],
                  "vorschaubild": {"quelle": "keins", "url": ""}, "bild": {"quelle": "keins", "url": ""}, "fuss": {"text": "", "bild": {"quelle": "keins", "url": ""}}, "zeitstempel": False}],
      "knoepfe": [{"text": "Zum Stream", "url": "{link}"}, {"text": "", "url": "https://x.example"}, {"text": "Kaputt", "url": "javascript:alert(1)"}]}
_nn = discord.nachricht_bauen(discord.nachricht_pruefen(_N), {**_Wt, "beschreibung": ""}, "live", bild_name="bild.png"); _e = _nn["embeds"][0]
pruefe("eigenes Design: Text über den Embeds, Absender-Name und -Bild mit Platzhaltern", _nn["inhalt"] == "Hey FXDE84!" and _nn["username"] == "FXDE84 Bot" and _nn["avatar_url"] == "https://x.example/a.png", _nn)
pruefe("eigenes Design: Autor mit Link und Bild, Farbe, Titel auf 256 gekürzt mit Hinweis", _e["author"] == {"name": "FXDE84", "url": "https://twitch.tv/fxde84", "icon_url": "https://x.example/FXDE84.png"}
       and _e["color"] == 0xFF8800 and len(_e["title"]) == 256 and any("Titel" in h for h in _nn["hinweise"]), (_e, _nn["hinweise"]))
pruefe("eigenes Design: Felder – leerer Wert fällt weg, leerer Name wird unsichtbar ersetzt, nebeneinander", _e["fields"] == [{"name": "Spiel", "value": "Just Chatting", "inline": False},
       {"name": "\u200b", "value": "ohne Name", "inline": True}], _e["fields"])
pruefe("eigenes Design: Vorschaubild = eigenes Bild, großes Bild mit ftp-Adresse fällt weg (Hinweis), Fußzeile mit Bild, kein Zeitstempel",
       _e["thumbnail"] == {"url": "attachment://bild.png"} and "image" not in _e and _e["footer"]["icon_url"] == "https://x.example/f.png" and "timestamp" not in _e
       and any("Adresse" in h for h in _nn["hinweise"]), (_e, _nn["hinweise"]))
pruefe("leeres zweites Embed fällt weg", len(_nn["embeds"]) == 1)
pruefe("Link-Buttons: nur gültige mit Beschriftung, als Komponente (Typ 1/2, Stil 5)", _nn["components"] == [{"type": 1, "components": [{"type": 2, "style": 5, "label": "Zum Stream", "url": "https://twitch.tv/fxde84"}]}], _nn["components"])
pruefe("nutzt eigenes Bild erkannt", discord.nutzt_eigenes(_N) and not discord.nutzt_eigenes(discord.standard("video")) and discord.nutzt_eigenes(discord.standard("live")))
_vs = discord.nachricht_bauen(discord.standard("video"), _Wt, "video", vorschau=True)["embeds"][0]
_vl = discord.nachricht_bauen(discord.standard("live"), _Wt, "live", vorschau=True)["embeds"][0]
pruefe("Vorschau: Bildplätze als Marken (Beispielbild/eigenes Bild)", _vs["image"]["url"] == "lp:vorschaubild" and _vl["image"]["url"] == "lp:eigenes", (_vs.get("image"), _vl.get("image")))
_viel = discord.nachricht_pruefen({"embeds": [{"beschreibung": "a" * 4000}] * 3})
_nv = discord.nachricht_bauen(_viel, _Wt, "live")
pruefe("zusammen höchstens 6000 Zeichen je Nachricht (wird gekürzt, Hinweis)", sum(len(e.get("description", "")) for e in _nv["embeds"]) <= 6000 and any("6000" in h for h in _nv["hinweise"]), _nv["hinweise"])
def _fehler(n):
    try: discord.nachricht_pruefen(n); return None
    except ValueError as f: return str(f)
pruefe("prüfen: höchstens 10 Embeds, 25 Felder, 5 Buttons; Farbe und Bildquelle geprüft", _fehler({"embeds": [{}] * 11}) and _fehler({"embeds": [{"felder": [{}] * 26}]})
       and _fehler({"embeds": [{}], "knoepfe": [{}] * 6}) and _fehler({"embeds": [{"farbe": "rot"}]}) and _fehler({"embeds": [{"bild": {"quelle": "datei"}}]})
       and _fehler("kaputt") and _fehler(None) is not None)
_p = discord.nachricht_pruefen({"embeds": [{"titel": "x"}]})
pruefe("prüfen ergänzt fehlende Teile mit Standardwerten", _p["embeds"][0]["felder"] == [] and _p["embeds"][0]["bild"] == {"quelle": "keins", "url": ""} and _p["knoepfe"] == [] and _p["inhalt"] == "")
_en = discord.standard_ende(discord.standard("live"))
pruefe("Nach dem Stream: Standard = Kopie des Live-Designs, grau, Fußzeile „Stream beendet“", _en["embeds"][0]["farbe"] == "#80848e" and _en["embeds"][0]["fuss"]["text"] == "Stream beendet"
       and _en["embeds"][0]["titel"] == discord.standard("live")["embeds"][0]["titel"])
_gesendet = []
def _anfrage(url, methode="GET", daten=None, kopf=None, timeout=30):
    _gesendet.append((url, methode, daten, kopf))
    if methode == "PATCH": return 200, {"id": url.rsplit("/", 1)[-1]}, {}
    return 200, {"id": "555", "attachments": [{"url": "https://cdn.discordapp.com/attachments/1/2/bild.png"}], "embeds": [{"image": {"url": "https://cdn.discordapp.com/attachments/1/2/bild.png"}}]}, {}
_alt_anf = _nz.anfrage; _nz.anfrage = _anfrage
try:
    _info = {}
    _id = discord.senden("https://discord.com/api/webhooks/1/GEHEIM", "Hallo", "123", ("bild.png", b"\x89PNG" + b"0" * 10, "image/png"), nachricht=_nb, info=_info)
    _url, _m, _d, _kf = _gesendet[-1]
    _pl = json.loads(_d.split(b'name="payload_json"', 1)[1].split(b"\r\n\r\n", 1)[1].split(b"\r\n--", 1)[0])
    pruefe("Senden mit Karte: Ping steht außerhalb der Karte, Text in der Karte, Rolle erlaubt", _id == "555" and _pl["content"] == "<@&123>"
           and _pl["embeds"][0]["description"] == "Text der Vorlage" and _pl["allowed_mentions"] == {"parse": [], "roles": ["123"]}, _pl)
    pruefe("… Adresse des Anhangs für später gemerkt", _info.get("anhang_url") == "https://cdn.discordapp.com/attachments/1/2/bild.png", _info)
    discord.senden("https://discord.com/api/webhooks/1/GEHEIM", "Hallo", "", None, nachricht=discord.nachricht_bauen(discord.standard("live"), {**_W, "text": "Hallo"}, "live"))
    _pl2 = json.loads(_gesendet[-1][2])
    pruefe("Senden mit Karte ohne Ping: kein Text außerhalb", _pl2["content"] == "" and _pl2["embeds"][0]["description"] == "Hallo", _pl2)
    discord.senden("https://discord.com/api/webhooks/1/GEHEIM?thread_id=9", "Hallo", "123", None, nachricht=_nn)
    _url, _m, _d, _kf = _gesendet[-1]; _pl5 = json.loads(_d)
    pruefe("Senden eigenes Design: Ping + Text über den Embeds, Absender, Buttons mit with_components=true", _pl5["content"] == "<@&123>\nHey FXDE84!" and _pl5["username"] == "FXDE84 Bot"
           and _pl5["avatar_url"] == "https://x.example/a.png" and _pl5["components"] == _nn["components"] and "with_components=true" in _url and "wait=true" in _url, (_url, _pl5))
    discord.aendern("https://discord.com/api/webhooks/1/GEHEIM?x=1", "555", "war live")
    _url, _m, _d, _kf = _gesendet[-1]; _pl3 = json.loads(_d)
    pruefe("Ändern: PATCH an …/messages/<id>, Text neu, keine Pings", _m == "PATCH" and _url == "https://discord.com/api/webhooks/1/GEHEIM/messages/555"
           and _pl3 == {"content": "war live", "allowed_mentions": {"parse": []}}, (_url, _pl3))
    discord.aendern("https://discord.com/api/webhooks/1/GEHEIM", "555", "war live", nachricht={"inhalt": "", "embeds": [{"title": "t", "description": "war live"}], "components": [], "hinweise": []})
    _pl4 = json.loads(_gesendet[-1][2])
    pruefe("Ändern mit Embeds: Text außerhalb leer (Ping weg), Embeds neu, Buttons weg", _pl4["content"] == "" and _pl4["embeds"] == [{"title": "t", "description": "war live"}]
           and _pl4["components"] == [] and "with_components=true" in _gesendet[-1][0], _pl4)
    def _anf404(*a, **k): return 404, {"message": "Unknown Message"}, {}
    _nz.anfrage = _anf404
    try: discord.aendern("https://discord.com/api/webhooks/1/GEHEIM", "555", "x"); _f = None
    except RuntimeError as f: _f = str(f)
    pruefe("Ändern: gelöschte Nachricht → verständlicher Fehler", _f and "gelöscht" in _f, _f)
finally: _nz.anfrage = _alt_anf
pruefe("Dauer: 45 Min. / 2 Std. 15 Min. / unter einer Minute", discord.dauer_text(45 * 60) == "45 Min." and discord.dauer_text(2 * 3600 + 15 * 60 + 20) == "2 Std. 15 Min."
       and discord.dauer_text(20) == "unter einer Minute" and discord.dauer_text(3600) == "1 Std.")
_m = einstellungen._mischen(einstellungen.STANDARD, {})
pruefe("neue Einstellungen: Karte aus, Ende-Ändern aus mit Standardtext, Benachrichtigung bei Fehlern an",
       _m["plattformen"]["discord"]["karte"] is False and _m["plattformen"]["discord"]["ende_aendern"] is False and "{kanal}" in _m["plattformen"]["discord"]["ende_text"]
       and all(_m["meldungen"][a]["karte"] is False for a in einstellungen.VIDEO_ARTEN) and _m["benachrichtigung"] == {"fehler": True, "erfolg": False})
# 0.12.0: Windows-Benachrichtigung (eine je Post-Runde)
from livepost import hinweis as _hw, tray as _tr
_E = einstellungen._mischen(einstellungen.STANDARD, {})
_r = _hw.bauen("Live-Start", {"discord": {"s": "ok"}, "x": {"s": "fehler"}, "facebook": {"s": "unklar"}}, _E)
pruefe("Benachrichtigung: Titel und Text nennen die Probleme in Plattform-Reihenfolge und was geklappt hat",
       _r == ("Live-Start: bitte nachsehen", "X: Fehler · Facebook: unklar – bitte nachsehen · gepostet: Discord"), _r)
pruefe("Benachrichtigung: alles gepostet → keine (Standard)", _hw.bauen("Live-Start", {"discord": {"s": "ok"}}, _E) is None)
pruefe("Benachrichtigung: Pause und kein Zugang", _hw.bauen("x", {"discord": {"s": "pause"}}, _E) is None and "kein Zugang" in _hw.bauen("x", {"x": {"s": "ohne_zugang"}}, _E)[1])
_E2 = einstellungen._mischen(einstellungen.STANDARD, {"benachrichtigung": {"fehler": False, "erfolg": True}})
pruefe("Benachrichtigung: nur bei Erfolg eingestellt", _hw.bauen("Live-Start", {"x": {"s": "fehler"}}, _E2) is None
       and _hw.bauen("Live-Start", {"discord": {"s": "ok"}, "x": {"s": "ok"}}, _E2) == ("Live-Start: gepostet", "Discord, X"))
class _Icon:
    HAS_NOTIFICATION = True
    def __init__(self): self.n = []
    def remove_notification(self): self.n.append("weg")
    def notify(self, text, titel): self.n.append((titel, text))
_t = _tr.Tray.__new__(_tr.Tray); _t.da = True; _t.icon = _Icon()
pruefe("Symbol: alte Meldung weg, neue gezeigt", _t.melden("T", "Text") is True and _t.icon.n == ["weg", ("T", "Text")], _t.icon.n)
_t.da = False; pruefe("ohne Symbol: False (dann Hinweis im Protokoll)", _t.melden("T", "Text") is False)
_gezeigt = []; _hw.zeigen = lambda t, x: _gezeigt.append((t, x)) or True
pruefe("runde(): ruft die Anzeige einmal auf", _hw.runde("Live-Start", {"x": {"s": "fehler"}}, _E) is True and _gezeigt == [("Live-Start: bitte nachsehen", "X: Fehler")], _gezeigt)
_hw.zeigen = lambda t, x: 1 / 0
pruefe("runde(): Fehler der Anzeige stört nicht", _hw.runde("Live-Start", {"x": {"s": "fehler"}}, _E) is False)
_hw.zeigen = None
from livepost import videos as _vds
pruefe("Vorschaubild-Adresse für die Karte", _vds.vorschaubild_url("ab_c-1") == "https://i.ytimg.com/vi/ab_c-1/hqdefault.jpg" and _vds.vorschaubild_url("a/b") is None)
fertig()
