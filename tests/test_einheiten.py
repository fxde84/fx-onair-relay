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
fertig()
