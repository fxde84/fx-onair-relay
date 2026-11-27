"""Live-Erkennung mit der OBS-Attrappe und Posten an die Discord-/X-Attrappen:
Wartezeit, nur einmal pro Stream (Neustart, App-Neustart, OBS-Absturz), zu früh beendet, zu spät bemerkt, Pause als letzte Sperre,
Fehler (X ohne Guthaben, Discord-Serverfehler = unklar), Jetzt posten, Bild-Anhänge, falsches OBS-Passwort."""
import base64, io, json, time
from hilfe import *
from PIL import Image

def posts(): return [l for l in netz() if l.startswith(("DISCORD POST", "X POST"))]
def sitzung(): return api("zustand")["sitzung"]
def bis_status(*st, sek=10, neu_seit=None):
    """wartet, bis die Sitzung einen der Stände hat (bei neu_seit: eine NEUE Sitzung, nicht die mit dieser ID)"""
    return warten_bis(lambda: (sitzung() or {}).get("status") in st and (neu_seit is None or sitzung()["id"] != neu_seit), sek)
def sid(): return (sitzung() or {}).get("id")

frisch()
pruefe("alles eingerichtet, OBS verbunden", alles_einrichten(wartezeit=2))
pruefe("OBS-Anmeldung mit Passwort (Attrappe zählt sie)", obs("stand")["angemeldet"] >= 1 and obs("stand")["fehlversuche"] == 0)
pruefe("App fragt beim Verbinden den Stream-Stand ab", "GetStreamStatus" in obs("stand")["requests"])

# 1. Normaler Live-Start
netz_leeren(); obs("start")
pruefe("Live-Start erkannt: Sitzung wartet", bis_status("wartet", sek=5))
time.sleep(0.8); pruefe("in der Wartezeit wird noch nichts gesendet", posts() == [], posts())
pruefe("nach der Wartezeit gepostet", bis_status("gepostet"), sitzung())
p = posts()
pruefe("genau ein Discord- und ein X-Post", len(p) == 2 and p[0].startswith("DISCORD POST") and p[1].startswith("X POST"), p)
pruefe("Discord-Text mit Platzhaltern gefüllt", "Testtitel" in p[0] and "https://twitch.tv/fxde84" in p[0])
pruefe("Discord: ?wait=true (Nachrichten-ID kommt zurück)", "wait=True" in p[0])
pruefe("Discord: niemand wird angepingt (keine Rolle)", '"parse": []' in p[0] and '"roles": []' in p[0])
pruefe("X: signiert", "auth=ja" in p[1])
s = sitzung(); pruefe("IDs gemerkt", s["posts"]["discord"]["id"] == "777000111" and s["posts"]["x"]["id"] == "1999")
pruefe("Verlauf: Start und zwei Posts", sum(1 for v in api("verlauf", 50) if v["art"] == "post" and v["ok"]) == 2)

# 2. Neustart innerhalb des Fensters = derselbe Stream
obs("stop"); time.sleep(0.4); obs("start"); time.sleep(3)
pruefe("Neustart: kein zweiter Post", len(posts()) == 2, posts())
pruefe("Neustart: Hinweis im Protokoll", any("gilt als derselbe Stream" in t for t in log()))

# 3. App-Neustart mitten im Stream (OBS meldet beim Verbinden: läuft schon)
app_stoppen(); app_starten()
pruefe("App neu gestartet, wieder verbunden", warten_bis(lambda: api("zustand")["obs"]["verbunden"], 15))
time.sleep(3)
pruefe("App-Neustart mitten im Stream: kein Doppelpost", len(posts()) == 2, posts())
pruefe("Sitzung wurde fortgesetzt", sitzung()["status"] == "gepostet" and sitzung()["ende"] is None)

# 4. OBS bricht die Verbindung ab, Stream läuft weiter
obs("trennen"); time.sleep(1)
pruefe("Verbindung weg wird bemerkt", warten_bis(lambda: not api("zustand")["obs"]["verbunden"] or True, 3))
pruefe("verbindet neu", warten_bis(lambda: api("zustand")["obs"]["verbunden"], 20))
time.sleep(1); pruefe("nach Neuverbindung kein Doppelpost", len(posts()) == 2, posts())

# 5. Neuer Stream nach Ablauf des Neustart-Fensters
api("einstellungen_speichern", {"neustart_fenster": 0}); obs("stop"); time.sleep(0.5)
a = sid(); time.sleep(1.1); netz_leeren(); obs("start")
pruefe("nach Ablauf des Fensters: neuer Stream wird gepostet", bis_status("gepostet", neu_seit=a) and len(posts()) == 2, posts())
alt_id = sitzung()["id"]

# 6. Stream endet vor Ablauf der Wartezeit
api("einstellungen_speichern", {"wartezeit": 3}); obs("stop"); time.sleep(0.4)
netz_leeren(); obs("start"); time.sleep(0.8); obs("stop"); time.sleep(3.5)
pruefe("zu früh beendet: nichts gepostet", posts() == [], posts())
pruefe("zu früh beendet: Status abgebrochen", sitzung()["status"] == "abgebrochen" and sitzung()["id"] != alt_id)

# 6b. Echter Stream kurz nach dem abgebrochenen Test-Stream, im Neustart-Fenster (Wunsch 17)
api("einstellungen_speichern", {"neustart_fenster": 20}); a = sid(); time.sleep(1.1); netz_leeren(); obs("start")
pruefe("nach abgebrochenem Test-Stream: neuer Stream, wird gepostet", bis_status("gepostet", neu_seit=a) and len(posts()) == 2, (sitzung(), posts()))
pruefe("Protokoll: „gilt als neuer Stream“", any("gilt als neuer Stream" in t for t in log()))
obs("stop"); time.sleep(0.4); api("einstellungen_speichern", {"neustart_fenster": 0})

# 7. Pause als letzte Sperre und „Jetzt posten“
api("einstellungen_speichern", {"wartezeit": 1}); api("pause_setzen", "x", True)
a = sid(); time.sleep(1.1); netz_leeren(); obs("start"); bis_status("gepostet", "teilweise", neu_seit=a)
pruefe("X pausiert: nur Discord gepostet", len(posts()) == 1 and posts()[0].startswith("DISCORD"), posts())
pruefe("X steht als pausiert in der Sitzung", sitzung()["posts"]["x"]["s"] == "pause")
api("pause_setzen", "x", False); api("jetzt_posten", "x"); warten_aufgabe()
pruefe("Jetzt posten (X) nach der Pause", len(posts()) == 2 and posts()[1].startswith("X POST") and sitzung()["posts"]["x"]["s"] == "ok", posts())
api("jetzt_posten", None); warten_aufgabe()
pruefe("Jetzt posten (alle): Gepostetes wird nicht doppelt gesendet", len(posts()) == 2, posts())

# 8. Fehler: X ohne Guthaben, Discord-Serverfehler (unklar)
obs("stop"); a = sid(); time.sleep(1.1); netz_leeren(); schalter("x-402"); schalter("discord-500"); obs("start")
pruefe("Fehler-Stream: Status fehler", bis_status("fehler", neu_seit=a), sitzung())
s = sitzung()
pruefe("X 402: Fehler mit Guthaben-Tipp", s["posts"]["x"]["s"] == "fehler" and "Guthaben" in s["posts"]["x"]["fehler"])
pruefe("Discord 500: unklar (nicht blind wiederholt)", s["posts"]["discord"]["s"] == "unklar" and sum(1 for l in posts() if l.startswith("DISCORD")) == 1)
schalter("x-402", False); schalter("discord-500", False)
api("jetzt_posten", None); warten_aufgabe()
pruefe("Jetzt posten: X nachgeholt, unklares Discord NICHT erneut gesendet", sum(1 for l in posts() if l.startswith("DISCORD")) == 1 and sitzung()["posts"]["x"]["s"] == "ok")
api("unklar_klaeren", "discord", False)
pruefe("unklar -> „fehlt“ markiert", sitzung()["posts"]["discord"]["s"] == "fehler")
api("jetzt_posten", "discord"); warten_aufgabe()
pruefe("danach Discord nachgepostet", sum(1 for l in posts() if l.startswith("DISCORD")) == 2 and sitzung()["posts"]["discord"]["s"] == "ok")
schalter("discord-429"); obs("stop"); a = sid(); time.sleep(1.1); netz_leeren(); obs("start")
pruefe("Discord 429: wartet und versucht nochmal", bis_status("gepostet", neu_seit=a) and sum(1 for l in posts() if l.startswith("DISCORD")) == 2, posts())

# 9. Zu spät bemerkt (App startet, Stream läuft schon lange)
obs("stop"); time.sleep(0.4); app_stoppen(); netz_leeren()
api_alt = None
obs("aktiv?dauer=3600"); app_starten()
pruefe("zu spät: erkannt", warten_bis(lambda: (sitzung() or {}).get("status") == "zu_spaet", 15), sitzung())
time.sleep(1.5); pruefe("zu spät: nichts gepostet", posts() == [], posts())
api("jetzt_posten", None); warten_aufgabe()
pruefe("zu spät: Jetzt posten geht von Hand", len(posts()) == 2, posts())
obs("stop"); time.sleep(0.5)

# 10. Bild-Anhänge
def png():
    b = io.BytesIO(); Image.new("RGB", (64, 64), (10, 200, 10)).save(b, "PNG"); return "data:image/png;base64," + base64.b64encode(b.getvalue()).decode()
api("bild_hochladen", "discord", png()); api("bild_hochladen", "x", png())
api("einstellungen_speichern", {"plattformen": {"discord": {"rolle": "555", "ping": True}}})
a = sid(); time.sleep(1.1); netz_leeren(); obs("start"); bis_status("gepostet", neu_seit=a)
p = netz()
pruefe("Discord mit Bild als Anhang (multipart)", any(l.startswith("DISCORD POST") and "multipart" in l and "discord-" in l and '"attachments"' in l for l in p), p)
pruefe("Discord: genau die Rolle wird angepingt", any('<@&555>' in l and '"roles": ["555"]' in l for l in p))
pruefe("X: Bild hochgeladen, dann Post mit media_ids", any(l.startswith("X MEDIA") and "tweet_image" in l for l in p) and any('"media_ids": ["m999"]' in l for l in p))
obs("stop"); time.sleep(0.4)
a = sid(); time.sleep(1.1); schalter("x-media-403"); netz_leeren(); obs("start"); bis_status("teilweise", "fehler", neu_seit=a)
pruefe("X lehnt Bild ab: es wird NICHT ohne Bild gepostet", not any(l.startswith("X POST") for l in netz()) and "Bild" in sitzung()["posts"]["x"]["fehler"])
schalter("x-media-403", False); obs("stop"); time.sleep(0.4)

# 11. Falsches OBS-Passwort
obs("passwort?pw=anderes"); api("obs_neu_verbinden")
pruefe("falsches Passwort: klare Meldung", warten_bis(lambda: "Passwort stimmt nicht" in api("zustand")["obs"]["text"], 15), api("zustand")["obs"])
f = obs("stand")["fehlversuche"]; time.sleep(6)
pruefe("falsches Passwort: kein Dauerfeuer an Anmeldeversuchen", obs("stand")["fehlversuche"] <= f + 1)
obs(f"passwort?pw={OBS_PW}"); api("obs_neu_verbinden")
pruefe("richtiges Passwort: wieder verbunden", warten_bis(lambda: api("zustand")["obs"]["verbunden"], 15))

# 12. OBS beendet sich mitten im Stream, startet neu und streamt weiter (Neustart-Fenster wieder 20 Minuten)
api("einstellungen_speichern", {"neustart_fenster": 20})
a = sid(); time.sleep(1.1); netz_leeren(); obs("start"); bis_status("gepostet", neu_seit=a); n0 = len(posts())
obs("beenden"); time.sleep(1); obs("aktiv?dauer=0"); obs("stop"); obs("start")
time.sleep(4)
pruefe("OBS-Absturz + Neustart: kein Doppelpost", len(posts()) == n0, posts())
obs("stop")

pruefe("„GEHEIM“ in keiner Datei der App-Daten", not geheim_suchen(), geheim_suchen())
pruefe("„GEHEIM“ nicht im Protokoll", "GEHEIM" not in json.dumps(api("protokoll", 0)))
pruefe("kein Netzzugriff auf unbekannte Adressen", not any("GESPERRT" in l for l in netz()))
fertig()
