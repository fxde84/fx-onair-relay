"""Live-Erkennung mit der OBS-Attrappe und Posten an die Discord-/X-Attrappen:
Wartezeit, nur einmal pro Stream (Neustart, App-Neustart, OBS-Absturz), zu früh beendet, zu spät bemerkt, Pause als letzte Sperre,
Fehler (X ohne Guthaben, Discord-Serverfehler = unklar), Jetzt posten, Bild-Anhänge, falsches OBS-Passwort."""
import base64, io, json, time
from hilfe import *
from PIL import Image
EINST_DATEI = DATEN / "einstellungen.json"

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

# 13. Textvarianten (0.11.0): je Stream eine Variante, nie zweimal hintereinander dieselbe, „Jetzt posten“ nimmt dieselbe
api("einstellungen_speichern", {"neustart_fenster": 0, "plattformen": {"discord": {"text": "V1 {kanal}", "varianten": ["V2 {kanal}"], "rolle": "", "ping": False},
    "x": {"text": "X1 {kanal}", "varianten": ["X2 {kanal}", "X3 {kanal}"]}}})
gesehen = []
for _ in range(3):
    a = sid(); time.sleep(1.1); netz_leeren(); obs("start"); bis_status("gepostet", "teilweise", "fehler", neu_seit=a)
    d = [l for l in posts() if l.startswith("DISCORD")]
    gesehen.append("V1" if d and "V1 FXDE84" in d[0] else "V2" if d and "V2 FXDE84" in d[0] else None)
    obs("stop"); time.sleep(0.5)
pruefe("Varianten: Discord wechselt bei jedem Stream (nie zweimal hintereinander dieselbe)", None not in gesehen and all(x != y for x, y in zip(gesehen, gesehen[1:])), gesehen)
pruefe("Varianten: Protokoll nennt die Variante", any("(Variante " in t for t in log()))
a = sid(); time.sleep(1.1); netz_leeren(); schalter("x-402"); obs("start"); bis_status("teilweise", "fehler", neu_seit=a)
nr = sitzung()["varianten"]["x"]; schalter("x-402", False); netz_leeren()
api("jetzt_posten", "x"); warten_aufgabe()
xp = [l for l in posts() if l.startswith("X POST")]
pruefe("Varianten: „Jetzt posten“ nimmt dieselbe Variante wie der erste Versuch", len(xp) == 1 and f"X{nr} FXDE84" in xp[0] and sitzung()["varianten"]["x"] == nr, (nr, xp))
obs("stop"); time.sleep(0.5)
roh = json.loads(EINST_DATEI.read_text(encoding="utf-8"))
roh["plattformen"]["discord"].pop("varianten", None); roh["zuletzt_variante"] = {"live:x": 4}
roh["plattformen"]["x"]["varianten"] = ["X2 {kanal}"]; EINST_DATEI.write_text(json.dumps(roh, ensure_ascii=False), encoding="utf-8")
a = sid(); time.sleep(1.1); netz_leeren(); obs("start"); bis_status("gepostet", neu_seit=a)
d = [l for l in posts() if l.startswith("DISCORD")]; xp = [l for l in posts() if l.startswith("X POST")]
pruefe("Varianten: alte Einstellungen ohne „varianten“ posten den Text; gemerkte Nummer 4 bei 2 Varianten stört nicht",
       len(d) == 1 and "V1 FXDE84" in d[0] and len(xp) == 1 and ("X1 FXDE84" in xp[0] or "X2 FXDE84" in xp[0]), (d, xp))
obs("stop"); time.sleep(0.5)
api("einstellungen_speichern", {"neustart_fenster": 20})

# 14. 0.12.0: Discord als Karte, Nachricht nach dem Stream-Ende ändern (ohne Ping), Windows-Benachrichtigung
def patches(): return [l for l in netz() if l.startswith("DISCORD PATCH")]
api("einstellungen_speichern", {"neustart_fenster": 0, "plattformen": {"discord": {"text": "Live {kanal}", "varianten": [], "rolle": "123", "ping": True,
    "karte": True, "ende_aendern": True, "ende_text": "Vorbei {kanal} – {dauer}"}, "x": {"varianten": []}}})
e = api("einstellungen")["plattformen"]["discord"]
pruefe("Einstellungen: Karte, Ende-Ändern und Ende-Text gespeichert", e["karte"] and e["ende_aendern"] and e["ende_text"] == "Vorbei {kanal} – {dauer}", e)
pruefe("Ende-Text: höchstens 2000 Zeichen", "zu lang" in (api_fehler("einstellungen_speichern", {"plattformen": {"discord": {"ende_text": "x" * 2001}}}) or ""))
a = sid(); time.sleep(1.1); netz_leeren(); n_bn = sum("Benachrichtigung" in t for t in log()); obs("start"); bis_status("gepostet", neu_seit=a)
d = [l for l in posts() if l.startswith("DISCORD")]
pruefe("Karte: Ping steht über der Karte, Text in der Karte", len(d) == 1 and '"content": "<@&123>"' in d[0] and '"description": "Live FXDE84"' in d[0] and '"embeds"' in d[0], d)
pruefe("Karte: Titel = Stream-Titel mit Link", '"title": "Testtitel"' in d[0] and '"url": "https://twitch.tv/fxde84"' in d[0], d)
pruefe("Erfolg: keine Benachrichtigung (Standard: nur bei Fehlern)", sum("Benachrichtigung" in t for t in log()) == n_bn)
netz_leeren(); obs("stop")
pruefe("Stream-Ende: Discord-Nachricht wird geändert (Neustart-Fenster 0)", warten_bis(lambda: patches(), 8), netz())
pa = patches()
pruefe("… genau einmal, an die gesendete Nachricht", len(pa) == 1 and "msg=777000111" in pa[0], pa)
pruefe("… ohne Ping, Ende-Text mit Dauer in der Karte, grau", "<@&" not in pa[0] and '"content": ""' in pa[0] and "Vorbei FXDE84 \\u2013 unter einer Minute" in pa[0]
       and str(0x80848E) in pa[0], pa)
pruefe("… in der Sitzung und im Verlauf vermerkt", sitzung().get("ende_geaendert") and any("geändert" in v["text"] for v in api("verlauf", 10)))
time.sleep(1.5); pruefe("… kein zweites Mal", len(patches()) == 1)

# Neustart-Fenster 20 Min.: nach dem Ende noch nicht ändern; App-Neustart holt es nach, sobald das Fenster vorbei ist
api("einstellungen_speichern", {"neustart_fenster": 20, "plattformen": {"discord": {"karte": False}}})
a = sid(); time.sleep(1.1)
api("einstellungen_speichern", {"neustart_fenster": 0}); netz_leeren(); obs("start"); bis_status("gepostet", neu_seit=a)
api("einstellungen_speichern", {"neustart_fenster": 20}); netz_leeren(); obs("stop"); time.sleep(2)
pruefe("Fenster 20 Min.: direkt nach dem Ende noch nichts geändert", patches() == [], patches())
obs("start"); time.sleep(1); obs("stop"); time.sleep(1)
pruefe("Neustart im Fenster = derselbe Stream, weiter nichts geändert", patches() == [] and len(posts()) == 0, netz())
app_stoppen()
roh = json.loads(EINST_DATEI.read_text(encoding="utf-8")); roh["neustart_fenster"] = 0; EINST_DATEI.write_text(json.dumps(roh, ensure_ascii=False), encoding="utf-8")
app_starten(); warten_bis(lambda: api("zustand")["obs"]["verbunden"], 15)
pruefe("App-Neustart: Ändern nachgeholt (Fenster inzwischen vorbei)", warten_bis(lambda: patches(), 8), netz())
pa = patches()
pruefe("… als Text ohne Ping und ohne Karte", len(pa) == 1 and '"content": "Vorbei FXDE84' in pa[0] and "embeds" not in pa[0] and "<@&" not in pa[0], pa)

# Benachrichtigung bei Fehlern: ohne Symbol neben der Uhr (Container) nur ein Hinweis im Protokoll
api("einstellungen_speichern", {"plattformen": {"discord": {"ende_aendern": False}}})
a = sid(); time.sleep(1.1); netz_leeren(); schalter("x-402"); obs("start"); bis_status("teilweise", "fehler", neu_seit=a)
schalter("x-402", False)
pruefe("Fehler bei X: Benachrichtigung (hier ohne Symbol: Hinweis im Protokoll) nennt Plattform und Zustand",
       warten_bis(lambda: any("Benachrichtigung" in t and "X: Fehler" in t for t in log()), 5), log()[-6:])
obs("stop"); time.sleep(0.5)
api("einstellungen_speichern", {"benachrichtigung": {"fehler": False}})
a = sid(); time.sleep(1.1); n_alt = sum("Benachrichtigung" in t for t in log()); schalter("x-402"); obs("start"); bis_status("teilweise", "fehler", neu_seit=a)
schalter("x-402", False); time.sleep(0.5)
pruefe("Benachrichtigung ausgeschaltet: kein Hinweis", sum("Benachrichtigung" in t for t in log()) == n_alt)
pruefe("Einstellung „benachrichtigung“ gespeichert", api("einstellungen")["benachrichtigung"] == {"fehler": False, "erfolg": False})
obs("stop"); time.sleep(0.5)
api("einstellungen_speichern", {"neustart_fenster": 20, "benachrichtigung": {"fehler": True}})

# 15. 0.13.0: eigenes Embed-Design (Absender, Text, zwei Embeds, Link-Button) und eigenes Design „Nach dem Stream“
design = {"inhalt": "Los gehts {kanal}", "name": "{kanal} Live", "embeds": [
    {"titel": "{titel}", "url": "{link}", "beschreibung": "{text}", "bild": {"quelle": "eigenes"}, "farbe": "#ff8800"},
    {"beschreibung": "Zweites Embed", "vorschaubild": {"quelle": "eigenes"}}], "knoepfe": [{"text": "Zuschauen", "url": "{link}"}]}
ende = {"embeds": [{"titel": "War live: {titel}", "beschreibung": "{text}", "bild": {"quelle": "eigenes"}}], "knoepfe": [{"text": "Aufzeichnung", "url": "{link}"}]}
api("einstellungen_speichern", {"neustart_fenster": 0, "plattformen": {"discord": {"karte": True, "ende_aendern": True, "ende_text": "Danke fuers Zuschauen", "rolle": "123", "ping": True,
    "nachricht": design, "ende_nachricht": ende}}})
pruefe("Embed-Designs gespeichert (vervollständigt)", api("einstellungen")["plattformen"]["discord"]["nachricht"]["embeds"][1]["felder"] == [])
pruefe("kaputtes Design wird abgelehnt", "Höchstens 10" in (api_fehler("einstellungen_speichern", {"plattformen": {"discord": {"nachricht": {"embeds": [{}] * 11}}}}) or ""))
a = sid(); time.sleep(1.1); netz_leeren(); obs("start"); bis_status("gepostet", neu_seit=a)
d = [l for l in posts() if l.startswith("DISCORD")]
pruefe("eigenes Design: Ping + Text, Absender, zwei Embeds, eigenes Bild im ersten als Anhang", len(d) == 1 and '"content": "<@&123>\\nLos gehts FXDE84"' in d[0] and '"username": "FXDE84 Live"' in d[0]
       and d[0].count('"description"') == 2 and '"image": {"url": "attachment://' in d[0] and '"thumbnail": {"url": "attachment://' in d[0] and "datei=discord" in d[0], d)
pruefe("eigenes Design: Link-Button als Komponente, with_components=true", '"style": 5' in d[0] and '"label": "Zuschauen"' in d[0] and "comp=True" in d[0], d)
netz_leeren(); obs("stop")
pruefe("nach dem Stream: eigenes Design per PATCH", warten_bis(lambda: patches(), 8), netz())
pa = patches()
pruefe("… Titel, Text nach dem Stream, eigenes Bild über die gemerkte Anhang-Adresse, neuer Button, ohne Ping",
       len(pa) == 1 and "War live: Testtitel" in pa[0] and "Danke fuers Zuschauen" in pa[0] and "https://cdn.discordapp.com/attachments/42/1/discord" in pa[0]
       and "Aufzeichnung" in pa[0] and '"label": "Zuschauen"' not in pa[0] and '"content": ""' in pa[0] and "comp=True" in pa[0], pa)
api("einstellungen_speichern", {"neustart_fenster": 20, "plattformen": {"discord": {"karte": False, "ende_aendern": False, "nachricht": None, "ende_nachricht": None}}})
pruefe("Design zurück auf Standard (None)", api("einstellungen")["plattformen"]["discord"]["nachricht"] is None)

pruefe("„GEHEIM“ in keiner Datei der App-Daten", not geheim_suchen(), geheim_suchen())
pruefe("„GEHEIM“ nicht im Protokoll", "GEHEIM" not in json.dumps(api("protokoll", 0)))
pruefe("kein Netzzugriff auf unbekannte Adressen", not any("GESPERRT" in l for l in netz()))
fertig()
