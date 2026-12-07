"""0.5.0/0.6.0: Mehrere Discord-Kanäle (Ziele) mit Zuordnung je Meldungsart, neue YouTube-Videos und Shorts melden.
Kanäle anlegen/testen/umbenennen/löschen, Webhooks nur im Tresor, Zuordnung Live/Video/Short, Einschalten nur getestet,
erster Lauf merkt nur, nur öffentliche und fertige Videos, keine Stream-Aufzeichnung, nicht älter als 24 h, nie doppelt (auch nach Neustart),
Short-Link, {beschreibung}, Pause, Fehler nachsenden, Instagram mit Vorschaubild, Trockenlauf/Vorschau je Art, Oberfläche.
0.6.0: Premieren als eigene Meldung beim Start (vormerken, nach Neustart weiter vorgemerkt, nur einmal, zu spät, nicht öffentlich,
gelöscht, Live-Stream ≠ Premiere, erster Lauf merkt geplante Premieren vor)."""
import datetime, json, time
from hilfe import *
from playwright.sync_api import sync_playwright

HOOK2 = "https://discord.com/api/webhooks/987654321/hook2-GEHEIM-zyxwvutsrq"
HOOK3 = "https://discord.com/api/webhooks/555000555/hook3-GEHEIM-mnopqrstuv"
META_TOKEN = "EAA-systemnutzer-GEHEIM-0123456789"

def iso(vor=0): return (datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(seconds=vor)).strftime("%Y-%m-%dT%H:%M:%SZ")
def uploads(): return json.loads((AUS / "yt-uploads.json").read_text()) if (AUS / "yt-uploads.json").exists() else {"video": [], "short": []}
def hochladen(art, vid, **k):
    u = uploads(); u.setdefault(art, []); u[art] = [v for v in u[art] if v["id"] != vid] + [{"id": vid, "published": k.pop("published", iso(5)), **k}]
    (AUS / "yt-uploads.json").write_text(json.dumps(u))
def aendern(vid, **k):
    u = uploads()
    for art in u:
        for v in u[art]:
            if v["id"] == vid: v.update(k)
    (AUS / "yt-uploads.json").write_text(json.dumps(u))
def dposts(hook=None): return [l for l in netz() if l.startswith("DISCORD POST") and (hook is None or f"hook={hook}" in l)]
def xposts(): return [l for l in netz() if l.startswith("X POST")]
def z(): return api("zustand")
def video(vid): return next((v for v in z()["videos"]["liste"] if v["id"] == vid), None)
def tresor(): return (AUS / "tresor.json").read_text() if (AUS / "tresor.json").exists() else ""
def sitzung(): return z()["sitzung"] or {}

frisch()
api("einstellungen_speichern", {"obs": {"an": False}, "wartezeit": 1, "neustart_fenster": 0,
    "stream": {"kanal": "FXDE84", "plattformen": ["youtube"], "hauptlink": "youtube"}})
api("zugang_speichern", "discord", {"webhook": HOOK}); api("zugang_testen", "discord"); warten_aufgabe(); api("plattform_schalten", "discord", True)
api("zugang_speichern", "x", X); api("zugang_testen", "x"); warten_aufgabe()

# ================= Update von 0.4.0: alte Einstellungen ohne Kanäle/Meldungen =================
app_stoppen()
alt = json.loads((DATEN / "einstellungen.json").read_text(encoding="utf-8"))
for schluessel in ("discord_ziele", "meldungen"): alt.pop(schluessel, None)
alt["plattformen"]["discord"].pop("ziel", None); alt["youtube"].pop("videos", None); alt["youtube"].pop("video_intervall", None)
(DATEN / "einstellungen.json").write_text(json.dumps(alt), encoding="utf-8"); app_starten()
pruefe("Update von 0.4.0: Discord bleibt bereit (Hauptkanal = bisheriger Webhook)", z()["plattformen"]["discord"]["bereit"], z()["plattformen"]["discord"])
e = api("einstellungen")
pruefe("Update: neue Einstellungen mit sicheren Standardwerten (Videos aus, nichts eingeschaltet)",
       not e["youtube"]["videos"] and e["youtube"]["video_intervall"] == 300 and e["plattformen"]["discord"]["ziel"] == "1"
       and not any(e["meldungen"][a]["plattformen"][p] for a in ("video", "short", "premiere") for p in e["meldungen"][a]["plattformen"]))

# ================= Discord-Kanäle =================
k = z()["discord_ziele"]
pruefe("Hauptkanal ist Kanal 1, getestet (aus dem bisherigen Discord-Zugang)", len(k) == 1 and k[0]["id"] == "1" and k[0]["name"] == "Hauptkanal" and k[0]["webhook"] and k[0]["geprueft"], k)
pruefe("Hauptkanal ist für alle vier Meldungen zuständig", k[0]["fuer"] == ["live", "video", "short", "premiere"], k)
pruefe("Kanal anlegen: falsche Webhook-Adresse abgelehnt", "Webhook-Adresse" in (api_fehler("discord_ziel_anlegen", "Videos", "https://example.com/x") or ""))
pruefe("Kanal anlegen: Name fehlt → Meldung", "1 bis 40 Zeichen" in (api_fehler("discord_ziel_anlegen", "  ", HOOK2) or ""))
pruefe("Kanal anlegen: doppelter Name abgelehnt", "gibt es schon" in (api_fehler("discord_ziel_anlegen", "hauptkanal", HOOK2) or ""))
netz_leeren(); k = api("discord_ziel_anlegen", "Neue Videos", HOOK2)["discord_ziele"]
pruefe("Kanal „Neue Videos“ angelegt (ID 2), Webhook da, noch nicht getestet", k[1]["id"] == "2" and k[1]["name"] == "Neue Videos" and k[1]["webhook"] and not k[1]["geprueft"], k)
pruefe("Webhook im Tresor unter discord.webhook-2, nicht in den App-Daten", "|discord.webhook-2" in tresor() and "hook2-GEHEIM" in tresor() and not geheim_suchen(), geheim_suchen())
pruefe("Zustand gibt keine Webhook-Adresse heraus", "GEHEIM" not in json.dumps(z()))
pruefe("Anlegen sendet nichts an Discord", not netz())
pruefe("unbekannten Kanal zuordnen abgelehnt", "gibt es nicht" in (api_fehler("einstellungen_speichern", {"meldungen": {"video": {"discord_ziel": "9"}}}) or ""))
api("einstellungen_speichern", {"meldungen": {"video": {"discord_ziel": "2"}}})
pruefe("Video → „Neue Videos“ zugeordnet", z()["discord_ziele"][1]["fuer"] == ["video"] and z()["discord_ziele"][0]["fuer"] == ["live", "short", "premiere"])
pruefe("Discord für Videos einschalten, solange der Kanal ungetestet ist: abgelehnt",
       "erst eintragen und erfolgreich testen" in (api_fehler("einstellungen_speichern", {"meldungen": {"video": {"plattformen": {"discord": True}}}}) or ""))
netz_leeren(); api("discord_ziel_testen", "2"); a = warten_aufgabe()
pruefe("Kanal testen: liest nur (GET), Ergebnis mit Webhook-Name", a["ok"] and "Live-Bot" in a["text"] and netz() and all(l.startswith("DISCORD GET") for l in netz()), (a, netz()))
pruefe("Kanal 2 getestet", z()["discord_ziele"][1]["geprueft"])
schalter("discord-404"); api("discord_ziel_testen", "2"); a = warten_aufgabe(); schalter("discord-404", False)
pruefe("Test schlägt fehl → Kanal wieder ungetestet", not a["ok"] and not z()["discord_ziele"][1]["geprueft"], a)
api("discord_ziel_testen", "2"); warten_aufgabe()
api("discord_ziel_aendern", "2", "Videos & Shorts")
pruefe("Umbenennen", z()["discord_ziele"][1]["name"] == "Videos & Shorts")
pruefe("Umbenennen auf vorhandenen Namen abgelehnt", "gibt es schon" in (api_fehler("discord_ziel_aendern", "2", "Hauptkanal") or ""))
pruefe("Hauptkanal lässt sich nicht löschen", "Hauptkanal bleibt" in (api_fehler("discord_ziel_loeschen", "1") or ""))

# ================= YouTube anmelden, Videos einschalten =================
pruefe("Videos melden ohne YouTube-Anmeldung abgelehnt", "erst anmelden" in (api_fehler("einstellungen_speichern", {"youtube": {"videos": True}}) or ""))
api("youtube_anmelden_start", YT_CID, YT_SECRET); warten_bis(lambda: api("youtube_anmelde_status")["status"] == "ok", 15)
api("einstellungen_speichern", {"youtube": {"erkennung": True}})
pruefe("Abstand für Videos: nur 120–3600 s", "120 bis 3600" in (api_fehler("einstellungen_speichern", {"youtube": {"video_intervall": 30}}) or ""))
hochladen("video", "alt1", titel="Altes Video", published=iso(3600))
hochladen("short", "alts1", titel="Alter Short", published=iso(7200))
hochladen("video", "altstream", titel="Alte Stream-Aufzeichnung", stream=True, published=iso(5000))
netz_leeren(); api("einstellungen_speichern", {"youtube": {"videos": True}})
pruefe("Erster Lauf: vorhandene Videos nur gemerkt, nichts gepostet",
       warten_bis(lambda: any("3 vorhandene Videos/Shorts gemerkt" in t for t in log()), 10) and not dposts() and not xposts(), log()[-5:])
pruefe("Abfrage über die Listen „nur Videos“ (UULF…) und „nur Shorts“ (UUSH…)",
       any("playlistId=UULFtest123" in l for l in netz()) and any("playlistId=UUSHtest123" in l for l in netz()))
pruefe("Übersicht: Video-Erkennung verbunden", warten_bis(lambda: z()["videos"]["verbunden"], 8), z()["videos"])
api("einstellungen_speichern", {"meldungen": {"video": {"plattformen": {"discord": True, "x": True}}, "short": {"plattformen": {"discord": True}}}})
m = z()["meldungen"]
pruefe("Video: Discord + X an und bereit; Short: Discord", m["video"]["discord"]["an"] and m["video"]["discord"]["bereit"] and m["video"]["x"]["bereit"]
       and m["short"]["discord"]["bereit"] and not m["short"]["x"]["an"], m)
pruefe("Facebook für Videos einschalten ohne getesteten Zugang: abgelehnt", "erst den Zugang" in (api_fehler("einstellungen_speichern", {"meldungen": {"video": {"plattformen": {"facebook": True}}}}) or "").lower()
       or "Erst den Zugang" in (api_fehler("einstellungen_speichern", {"meldungen": {"video": {"plattformen": {"facebook": True}}}}) or ""))

# ================= Neues Video =================
netz_leeren(); hochladen("video", "vid001", titel="Mein neues Video", beschreibung="Erste Zeile der Beschreibung\nZweite Zeile")
pruefe("neues Video erkannt und gepostet", warten_bis(lambda: (video("vid001") or {}).get("posts", {}).get("x", {}).get("s") == "ok", 10), video("vid001"))
d = dposts()
pruefe("Discord: Video geht in den Kanal „Videos & Shorts“ (Webhook 2), nicht in den Hauptkanal", len(d) == 1 and "hook=987654321" in d[0] and not dposts("123456789"), d)
pruefe("Discord-Text: Titel + Video-Link (youtu.be)", "Mein neues Video" in d[0] and "https://youtu.be/vid001" in d[0] and "Neues Video von FXDE84" in d[0], d)
pruefe("Discord ohne Rollen-Ping (Standard bei Videos)", '"roles": []' in d[0], d)
pruefe("X: Video-Text mit Link", len(xposts()) == 1 and "https://youtu.be/vid001" in xposts()[0], xposts())
pruefe("Details nur für neue Videos abgefragt (videos.list mit vid001)", any("/youtube/v3/videos?part=snippet,status,liveStreamingDetails&id=vid001" in l for l in netz()))
pruefe("Verlauf: Video erkannt + Posts mit Meldungsart", any(v["art"] == "video" and "Mein neues Video" in v["text"] for v in api("verlauf", 50))
       and any(v["art"] == "post" and v.get("meldung") == "video" for v in api("verlauf", 50)))
n = len(dposts()) + len(xposts()); time.sleep(3)
pruefe("nur einmal: weitere Abfragen posten nicht nochmal", len(dposts()) + len(xposts()) == n)

# {beschreibung} und Rolle bei Videos
api("einstellungen_speichern", {"meldungen": {"video": {"texte": {"discord": "🎬 {titel}\n{beschreibung}\n{link}"}, "rolle": "4242", "ping": True}}})
netz_leeren(); hochladen("video", "vid002", titel="Zweites Video", beschreibung="\n  Kurz gesagt: so gehts  \nmehr dazu")
pruefe("{beschreibung} = erste nicht leere Zeile, Rolle angepingt",
       warten_bis(lambda: len(dposts()) == 1, 10) and "Kurz gesagt: so gehts" in dposts()[0] and "mehr dazu" not in dposts()[0] and '"roles": ["4242"]' in dposts()[0], dposts())

# 0.12.0: Video als Discord-Karte mit Vorschaubild (Adresse, kein Upload)
api("einstellungen_speichern", {"meldungen": {"video": {"karte": True}}})
pruefe("Karte für Videos gespeichert", api("einstellungen")["meldungen"]["video"]["karte"] is True)
netz_leeren(); hochladen("video", "karte01", titel="Drittes Video")
pruefe("Video als Karte: Titel, Link auf das Video, Vorschaubild hqdefault, Ping außerhalb",
       warten_bis(lambda: len(dposts()) == 1, 10) and '"title": "Drittes Video"' in dposts()[0] and '"url": "https://youtu.be/karte01"' in dposts()[0]
       and '"image": {"url": "https://i.ytimg.com/vi/karte01/hqdefault.jpg"}' in dposts()[0] and '"content": "<@&4242>"' in dposts()[0], dposts())
pruefe("… Fußzeile „Neues Video“, keine Kategorie", '"footer": {"text": "Neues Video"}' in dposts()[0] and "Kategorie" not in dposts()[0], dposts())
api("einstellungen_speichern", {"meldungen": {"video": {"karte": False}}})

# ================= Neuer Short =================
netz_leeren(); hochladen("short", "sh001", titel="Mein Short")
pruefe("Short erkannt: Discord-Hauptkanal, Short-Link, kein X", warten_bis(lambda: len(dposts()) == 1, 10) and "hook=123456789" in dposts()[0]
       and "https://www.youtube.com/shorts/sh001" in dposts()[0] and "Neuer Short von FXDE84" in dposts()[0] and not xposts(), (dposts(), xposts()))

# ================= nicht melden =================
netz_leeren()
hochladen("video", "priv01", titel="Noch privat", privacy="private")
hochladen("video", "proc01", titel="Noch in Verarbeitung", upload="uploaded")
hochladen("video", "vod001", titel="Aufzeichnung vom Stream", stream=True)
hochladen("video", "prem01", titel="Premiere morgen", lbc="upcoming", lsd={"scheduledStartTime": iso(-86400)})
hochladen("video", "alt002", titel="Zwei Tage alt", published=iso(2 * 86400))
time.sleep(3)
pruefe("privat / in Verarbeitung / Aufzeichnung / geplante Premiere / zu alt: nichts gepostet", not dposts() and not xposts(), (dposts(), xposts()))
l = log()
pruefe("Protokoll erklärt: noch nicht öffentlich", any("„Noch privat“ ist noch nicht öffentlich" in t for t in l))
pruefe("Protokoll erklärt: Stream-Aufzeichnung; geplante Premiere vorgemerkt", any("„Aufzeichnung vom Stream“ ist eine Stream-Aufzeichnung" in t for t in l) and any("Premiere „Premiere morgen“ geplant" in t and "beim Start gemeldet" in t for t in l), l[-12:])
pruefe("Protokoll erklärt: älter als 24 Stunden", any("„Zwei Tage alt“ ist älter als 24 Stunden" in t for t in l))
pruefe("Hinweis „noch nicht öffentlich“ nur einmal, nicht bei jeder Abfrage", sum("„Noch privat“ ist noch nicht öffentlich" in t for t in l) == 1)
aendern("priv01", privacy="public", published=iso(5)); aendern("proc01", upload="processed")
pruefe("sobald öffentlich bzw. fertig: gepostet", warten_bis(lambda: len(xposts()) == 2, 10) and any("Noch privat" in l for l in xposts()), xposts())

# ================= Pause, Fehler nachsenden =================
api("pause_setzen", "x", True); netz_leeren(); schalter("discord-404")
hochladen("video", "vid003", titel="Video bei Pause")
pruefe("X pausiert → nichts an X; Discord-Fehler festgehalten", warten_bis(lambda: (video("vid003") or {}).get("posts", {}).get("discord", {}).get("s") == "fehler", 10)
       and video("vid003")["posts"]["x"]["s"] == "pause" and not xposts(), video("vid003"))
schalter("discord-404", False); api("pause_setzen", "x", False); netz_leeren()
api("video_nachposten", "vid003"); warten_aufgabe()
v = video("vid003")
pruefe("Nochmal senden: Discord und X jetzt gepostet", v["posts"]["discord"]["s"] == "ok" and v["posts"]["x"]["s"] == "ok" and len(dposts()) == 1 and len(xposts()) == 1, v)
netz_leeren(); api("video_nachposten", "vid003"); warten_aufgabe()
pruefe("Nochmal senden bei allem ok: nichts doppelt", not dposts() and not xposts())
# Textvarianten bei Videos (0.11.0)
api("einstellungen_speichern", {"meldungen": {"video": {"texte": {"x": "XV1 {titel}"}, "varianten": {"x": ["XV2 {titel}"]}}}})
netz_leeren(); hochladen("video", "var01", titel="Var eins"); warten_bis(lambda: len(xposts()) == 1, 10)
hochladen("video", "var02", titel="Var zwei"); warten_bis(lambda: len(xposts()) == 2, 10)
xv = ["XV1" if "XV1 Var" in l else "XV2" if "XV2 Var" in l else None for l in xposts()]
pruefe("Videos: zwei neue Videos nehmen zwei verschiedene Varianten", len(xv) == 2 and None not in xv and xv[0] != xv[1], xv)
schalter("x-402"); netz_leeren(); hochladen("video", "var03", titel="Var drei")
warten_bis(lambda: (video("var03") or {}).get("posts", {}).get("x", {}).get("s") == "fehler", 10)
nrv = (video("var03") or {}).get("varianten", {}).get("x"); schalter("x-402", False); netz_leeren()
api("video_nachposten", "var03"); warten_aufgabe()
pruefe("Videos: „Nochmal senden“ nimmt dieselbe Variante", nrv in (1, 2) and len(xposts()) == 1 and f"XV{nrv} Var drei" in xposts()[0], (nrv, xposts()))
api("einstellungen_speichern", {"meldungen": {"video": {"texte": {"x": "🎬 Neues Video: {titel}\n\n{link}"}, "varianten": {"x": []}}}})
schalter("discord-500"); netz_leeren(); hochladen("short", "sh002", titel="Short bei Serverfehler")
pruefe("Discord-Serverfehler → „unklar“, nie automatisch wiederholt", warten_bis(lambda: (video("sh002") or {}).get("posts", {}).get("discord", {}).get("s") == "unklar", 10))
schalter("discord-500", False); n = len(dposts()); time.sleep(2.5)
pruefe("… auch nicht bei weiteren Abfragen", len(dposts()) == n)
api("video_unklar_klaeren", "sh002", "discord", True)
pruefe("unklar von Hand als angekommen markiert", video("sh002")["posts"]["discord"]["s"] == "ok")

# ================= Instagram mit Vorschaubild =================
api("meta_seiten_suchen", META_TOKEN); api("meta_seite_waehlen", "5550", True)
api("zugang_testen", "facebook"); warten_aufgabe(); api("zugang_testen", "instagram"); warten_aufgabe()
api("einstellungen_speichern", {"meldungen": {"video": {"plattformen": {"instagram": True}}}})
netz_leeren(); hochladen("video", "vid004", titel="Video für Instagram")
pruefe("Instagram: Vorschaubild geladen (i.ytimg.com) und veröffentlicht", warten_bis(lambda: (video("vid004") or {}).get("posts", {}).get("instagram", {}).get("s") == "ok", 15)
       and any("YTIMG GET /vi/vid004/maxresdefault.jpg" in l for l in netz()) and any("media_publish" in l for l in netz()), video("vid004"))
schalter("ytimg-404"); netz_leeren(); hochladen("video", "vid005", titel="Ohne Vorschaubild")
pruefe("Vorschaubild nicht ladbar: Instagram Fehler, die anderen posten trotzdem",
       warten_bis(lambda: (video("vid005") or {}).get("posts", {}).get("instagram", {}).get("s") == "fehler", 15) and video("vid005")["posts"]["x"]["s"] == "ok"
       and not any("media_publish" in l for l in netz()), video("vid005"))
schalter("ytimg-404", False)
api("einstellungen_speichern", {"meldungen": {"video": {"plattformen": {"instagram": False}}}})

# ================= Live-Start geht weiter in den Hauptkanal; Zuordnung ändern =================
netz_leeren(); (AUS / "yt-live.json").write_text(json.dumps({"start": iso(2), "titel": "Live-Titel"}))
pruefe("Live-Start (YouTube) → Discord-Hauptkanal", warten_bis(lambda: sitzung().get("status") == "gepostet", 12) and len(dposts("123456789")) == 1 and not dposts("987654321"), dposts())
(AUS / "yt-live.json").unlink(); warten_bis(lambda: sitzung().get("ende") is not None, 8)
api("einstellungen_speichern", {"plattformen": {"discord": {"ziel": "2"}}})
pruefe("Live-Start → „Videos & Shorts“ zugeordnet", z()["discord_ziele"][1]["fuer"] == ["live", "video"])
pruefe("Live-Zustand Discord bereit (Kanal 2 getestet)", z()["plattformen"]["discord"]["bereit"])
api("einstellungen_speichern", {"plattformen": {"discord": {"ziel": "1"}}})

# Webhook ändern = neu testen; löschen = Hauptkanal übernimmt
api("discord_ziel_aendern", "2", "Videos & Shorts", HOOK3)
pruefe("neuer Webhook für Kanal 2 → ungetestet, Video-Discord nicht bereit", not z()["discord_ziele"][1]["geprueft"] and not z()["meldungen"]["video"]["discord"]["bereit"]
       and "nicht getestet" in z()["meldungen"]["video"]["discord"]["grund"])
pruefe("neuer Webhook im Tresor, alter weg", "hook3-GEHEIM" in tresor() and "hook2-GEHEIM" not in tresor())
z_ = api("discord_ziel_loeschen", "2")
pruefe("Kanal 2 gelöscht: Webhook aus dem Tresor, Video geht wieder in den Hauptkanal",
       len(z_["discord_ziele"]) == 1 and "|discord.webhook-2" not in tresor() and z_["discord_ziele"][0]["fuer"] == ["live", "video", "short", "premiere"]
       and any("geht jetzt in den Hauptkanal" in t for t in log()))
netz_leeren(); hochladen("video", "vid006", titel="Nach dem Löschen")
pruefe("Video jetzt im Hauptkanal", warten_bis(lambda: len(dposts("123456789")) == 1, 10), dposts())

# ================= Neustart: nichts doppelt =================
n = len(dposts()) + len(xposts()); app_stoppen(); app_starten(); time.sleep(4)
pruefe("App-Neustart: bekannte Videos werden nicht nochmal gepostet", len(dposts()) + len(xposts()) == n and z()["videos"]["verbunden"], (dposts(), xposts()))
pruefe("Übersicht listet die letzten Videos (neueste zuerst, höchstens 5)", [v["id"] for v in z()["videos"]["liste"]][:2] == ["vid006", "vid005"] and len(z()["videos"]["liste"]) == 5)
schalter("yt-keine-shorts-liste"); time.sleep(2.5)
pruefe("Kanal ohne Shorts-Liste (404): kein Fehler", z()["videos"]["verbunden"], z()["videos"]); schalter("yt-keine-shorts-liste", False)

# ================= Premieren (0.6.0) =================
pruefe("Premiere: eigene Meldung, Standard alles aus", not any(x["an"] for x in z()["meldungen"]["premiere"].values()), z()["meldungen"]["premiere"])
api("einstellungen_speichern", {"meldungen": {"premiere": {"plattformen": {"discord": True, "x": True}}}})
pruefe("Premiere: Discord + X eingeschaltet und bereit", z()["meldungen"]["premiere"]["discord"]["bereit"] and z()["meldungen"]["premiere"]["x"]["bereit"])
netz_leeren(); hochladen("video", "pre001", titel="Meine Premiere", lbc="upcoming", lsd={"scheduledStartTime": iso(-600)})
pruefe("geplante Premiere: vorgemerkt, noch nichts gepostet", warten_bis(lambda: any("Premiere „Meine Premiere“ geplant" in t for t in log()), 10)
       and (time.sleep(2.5) or True) and not dposts() and not xposts(), (dposts(), xposts()))
pruefe("vorgemerkte Premiere steht in videos.json", "pre001" in json.loads((DATEN / "videos.json").read_text(encoding="utf-8")).get("premieren", {}))
pruefe("Hinweis „geplant“ nur einmal (nicht bei jeder Abfrage)", sum("Premiere „Meine Premiere“ geplant" in t for t in log()) == 1)
app_stoppen(); app_starten(); time.sleep(3)
pruefe("App-Neustart: Premiere bleibt vorgemerkt, nichts gepostet", "pre001" in json.loads((DATEN / "videos.json").read_text(encoding="utf-8")).get("premieren", {})
       and not dposts() and not xposts())
pruefe("nach dem Neustart kein neuer Hinweis „geplant“ (schon vorgemerkt)", not any("Premiere „Meine Premiere“ geplant" in t for t in log()))
aendern("pre001", lbc="live", lsd={"scheduledStartTime": iso(5), "actualStartTime": iso(5)})
pruefe("Premiere startet → gepostet (Discord + X)", warten_bis(lambda: (video("pre001") or {}).get("posts", {}).get("x", {}).get("s") == "ok", 10), video("pre001"))
d = dposts()
pruefe("Discord: Premieren-Text, youtu.be-Link, Hauptkanal", len(d) == 1 and "Premiere bei FXDE84" in d[0] and "https://youtu.be/pre001" in d[0] and "hook=123456789" in d[0], d)
pruefe("X: Premieren-Text", len(xposts()) == 1 and "Jetzt mitschauen" in xposts()[0] and "youtu.be/pre001" in xposts()[0], xposts())
pruefe("Übersicht: Eintrag mit Art „premiere“, nicht mehr vorgemerkt", video("pre001")["art"] == "premiere"
       and "pre001" not in json.loads((DATEN / "videos.json").read_text(encoding="utf-8")).get("premieren", {}))
pruefe("Verlauf: Premiere erkannt", any(v["art"] == "video" and v.get("meldung") == "premiere" for v in api("verlauf", 50)))
aendern("pre001", lbc="none", lsd={"scheduledStartTime": iso(5), "actualStartTime": iso(5), "actualEndTime": iso(1)}); time.sleep(2.5)
pruefe("nur einmal: auch nach dem Ende der Premiere kein zweiter Post", len(dposts()) == 1 and len(xposts()) == 1)

netz_leeren(); hochladen("video", "pre002", titel="Lange Premiere", lbc="live", lsd={"actualStartTime": iso(3600)})
pruefe("Premiere läuft schon über 30 Min.: nicht gepostet, Hinweis", warten_bis(lambda: any("„Lange Premiere“ läuft schon länger als 30 Minuten" in t for t in log()), 10)
       and not dposts() and not xposts())
hochladen("video", "pre003", titel="Nicht gelistete Premiere", lbc="live", privacy="unlisted", lsd={"actualStartTime": iso(30)})
pruefe("nicht öffentliche Premiere: nicht gepostet", warten_bis(lambda: any("„Nicht gelistete Premiere“ ist nicht öffentlich" in t for t in log()), 10) and not dposts())
hochladen("video", "pre004", titel="Abgesagte Premiere", lbc="upcoming", lsd={"scheduledStartTime": iso(-3600)})
warten_bis(lambda: any("Premiere „Abgesagte Premiere“ geplant" in t for t in log()), 10); aendern("pre004", geloescht=True)
pruefe("vorgemerkte Premiere gelöscht → vergessen, nichts gepostet", warten_bis(lambda: any("„Abgesagte Premiere“ ist nicht mehr da" in t for t in log()), 10) and not dposts())
hochladen("video", "pre005", titel="Spontane Premiere", lbc="live", lsd={"actualStartTime": iso(60)})
pruefe("Premiere schon gestartet, als die App sie das erste Mal sieht: gepostet", warten_bis(lambda: len(dposts()) == 1 and len(xposts()) == 1, 10)
       and "Spontane Premiere" in dposts()[0], dposts())

# Live-Stream mit derselben Video-ID ist keine Premiere
netz_leeren(); (AUS / "yt-live.json").write_text(json.dumps({"start": iso(2), "titel": "Live-Titel"}))
warten_bis(lambda: sitzung().get("status") == "gepostet", 12)
hochladen("video", "vid123", titel="Mein Livestream", lbc="live", lsd={"actualStartTime": iso(2)})
pruefe("Live-Stream (von der Live-Erkennung gesehen) wird nicht als Premiere gemeldet",
       warten_bis(lambda: any("„Mein Livestream“ läuft als Live-Stream" in t for t in log()), 10) and not any("Premiere" in l for l in dposts() + xposts()), dposts())
(AUS / "yt-live.json").unlink(); warten_bis(lambda: sitzung().get("ende") is not None, 8)

# ================= Trockenlauf, Vorschau =================
netz_leeren(); r = api("trockenlauf", "video")
pruefe("Trockenlauf „Neues Video“ mit dem letzten Video, nichts gesendet", r["art"] == "video" and r["video"]["titel"] == "Nach dem Löschen"
       and not dposts() and not xposts() and next(x for x in r["plattformen"] if x["plattform"] == "discord")["bereit"], r)
r = api("trockenlauf", "short")
pruefe("Trockenlauf „Neuer Short“: X würde nicht posten (aus)", not next(x for x in r["plattformen"] if x["plattform"] == "x")["bereit"])
r = api("trockenlauf", "premiere")
pruefe("Trockenlauf „Premiere“ mit der letzten Premiere, nichts gesendet", r["art"] == "premiere" and r["video"]["titel"] == "Spontane Premiere"
       and not dposts() and not xposts(), r)
v = api("vorschau", "discord", None, None, "premiere")
pruefe("Vorschau Premiere/Discord: Premieren-Text", "Premiere bei FXDE84" in v["text"] and "Spontane Premiere" in v["text"], v)
v = api("vorschau", "instagram", None, None, "video")
pruefe("Vorschau Video/Instagram: Text mit Titel, Hinweis aufs Vorschaubild", "Nach dem Löschen" in v["text"] and v["vorschaubild"], v)
v = api("vorschau", "discord", "{titel} – {spiel} – {beschreibung}", None, "short")
pruefe("Vorschau Short: {spiel} leer → Trenner weg", v["text"].startswith("Short bei Serverfehler") and " – –" not in v["text"], v)
v = api("vorschau", "discord", "{titel}\n{beschreibung}")
pruefe("Live-Vorschau: {beschreibung} leer → Zeile fällt weg", "\n" not in v["text"], v)

# ================= Oberfläche =================
api("discord_ziel_anlegen", "Social Media", HOOK2)
basis, schl = adresse(); fehler = []
with sync_playwright() as pw:
    br = pw.chromium.launch(args=["--no-proxy-server"]); s = br.new_page(viewport={"width": 1280, "height": 1000})
    s.on("console", lambda m: fehler.append(m.text) if m.type == "error" else None); s.on("pageerror", lambda e: fehler.append(str(e)))
    s.goto(f"{basis}/index.html#schluessel={schl}"); s.wait_for_timeout(1200); popup_zu(s)   # 0.15.0: Willkommen/Assistent
    pruefe("UI: Übersicht zeigt die Video-Karte mit dem letzten Video", s.is_visible("#ue-videos") and "Nach dem Löschen" in s.inner_text("#ue-videos-liste"))
    s.select_option("#trocken-art", "video"); netz_leeren(); s.click("#trocken-knopf"); s.wait_for_selector('[data-trocken="discord"]')
    pruefe("UI: Trockenlauf „Neues Video“ zeigt Beispiel, sendet nichts", "Nach dem Löschen" in s.inner_text("#trocken-ergebnis") and not dposts())
    pruefe("UI 0.12: Trockenlauf Video – Instagram mit gekennzeichnetem Beispielbild, X ohne Bild",
           s.locator('[data-trocken="instagram"] .vorschau-beispielbild .vorschau-marke').inner_text().lower() == "beispielbild"
           and s.locator('[data-trocken="x"] .vorschau-beispielbild').count() == 0 and s.locator('[data-trocken="x"] .vorschau.x').count() == 1)
    karte(s, "discord")
    pruefe("UI: Kanal-Liste mit Hauptkanal und „Social Media“ (bitte testen)", "Hauptkanal" in s.inner_text("#ei-dz-liste") and "Social Media" in s.inner_text('[data-ziel="2"]')
           and "bitte testen" in s.inner_text('[data-ziel="2"]'), s.inner_text("#ei-dz-liste"))
    s.click('[data-dz-testen="2"]'); s.wait_for_function("document.querySelector('[data-ziel=\"2\"]').textContent.includes('getestet')", timeout=10000)
    pruefe("UI: Kanal getestet", "getestet ✔" in s.inner_text('[data-ziel="2"]'))
    s.select_option('[data-dz-art="short"]', "2"); s.wait_for_timeout(800)
    pruefe("UI: Short → „Social Media“ zugeordnet", api("einstellungen")["meldungen"]["short"]["discord_ziel"] == "2" and "Neuer Short geht jetzt" in s.inner_text("#ei-dz-ergebnis"))
    s.fill("#ei-dz-name", "Clips"); s.fill("#ei-dz-webhook", HOOK3); s.click("#ei-dz-anlegen"); s.wait_for_selector('[data-ziel="3"]', timeout=5000)
    pruefe("UI: Kanal hinzugefügt, Webhook-Feld geleert", s.input_value("#ei-dz-webhook") == "" and "Clips" in s.inner_text('[data-ziel="3"]'))
    s.click('[data-dz-loeschen="3"]'); s.wait_for_selector("#dialog:not([hidden])"); s.click("#dl-ja"); s.wait_for_timeout(800)
    pruefe("UI: Kanal gelöscht", s.locator('[data-ziel="3"]').count() == 0 and "Gelöscht" in s.inner_text("#ei-dz-ergebnis"))
    karte(s, "youtube")
    pruefe("UI: YouTube-Karte mit Haken „Neue Videos und Shorts melden“ (an)", s.is_checked("#ei-youtube-videos"))
    karte(s, "an")
    pruefe("UI: Matrix zeigt Video/Discord an, Short/X aus", s.is_checked('[data-vm="video-discord"]') and not s.is_checked('[data-vm="short-x"]'))
    pruefe("UI: Matrix mit Spalte Premiere (Discord an, Facebook aus)", s.is_checked('[data-vm="premiere-discord"]') and not s.is_checked('[data-vm="premiere-facebook"]'))
    pruefe("UI: Discord-Zuordnung hat „Premiere“", s.locator('[data-dz-art="premiere"]').count() == 1)
    s.click('[data-vm="short-x"]'); s.wait_for_selector("#dialog:not([hidden])"); s.click("#dl-ja"); s.wait_for_timeout(800)
    pruefe("UI: Short auf X eingeschaltet (nach Rückfrage)", api("einstellungen")["meldungen"]["short"]["plattformen"]["x"] and s.is_checked('[data-vm="short-x"]'))
    s.click('[data-vm="short-x"]'); s.wait_for_timeout(800)
    pruefe("UI: Ausschalten ohne Rückfrage", s.is_hidden("#dialog") and not api("einstellungen")["meldungen"]["short"]["plattformen"]["x"])
    s.click('[data-seite="vorlagen"]'); s.wait_for_timeout(600)
    pruefe("UI: Vorlagen Live: {beschreibung} nicht als Platzhalter angeboten", s.locator('[data-ph="beschreibung"]').count() == 0)
    s.click('.art-knopf[data-art="video"]'); s.wait_for_timeout(700)
    pruefe("UI: Vorlage „Neues Video“ geladen, {beschreibung} angeboten, Bild-Kasten weg", "{beschreibung}" in s.input_value("#vo-text")
           and s.locator('[data-ph="beschreibung"]').count() == 1 and s.is_hidden("#vo-bild-kasten") and s.is_visible("#vo-video-hinweis"))
    if s.get_attribute("#vo-discord-extra", "open") is None: s.click("#vo-discord-extra > summary")
    pruefe("UI: Discord-Kasten zeigt Rolle (Video) und Ziel-Kanal", s.input_value("#vo-rolle") == "4242" and "Hauptkanal" in s.inner_text("#vo-discord-ziel")
           and "neuen Videos" in s.inner_text("#vo-ping-text"))
    s.fill("#vo-text", "🎬 Neu: {titel}\n{link}"); s.click("#vo-speichern"); s.wait_for_timeout(700)
    pruefe("UI: Video-Vorlage gespeichert", api("einstellungen")["meldungen"]["video"]["texte"]["discord"] == "🎬 Neu: {titel}\n{link}"
           and api("einstellungen")["plattformen"]["discord"]["text"].startswith("🔴"))
    s.click('.art-knopf[data-art="short"]'); s.wait_for_timeout(500)
    pruefe("UI: Short-Vorlage, Kanal „Social Media“", "Neuer Short" in s.input_value("#vo-text") and "Social Media" in s.inner_text("#vo-discord-ziel"))
    s.click('.reiter-knopf[data-vorlage="instagram"]'); s.wait_for_timeout(800)
    pruefe("UI: Instagram-Vorschau mit Platzhalter für das Vorschaubild", "Vorschaubild des Videos" in s.inner_text("#vo-vorschau"))
    s.click('.reiter-knopf[data-vorlage="discord"]'); s.wait_for_timeout(600)
    if s.get_attribute("#vo-discord-extra", "open") is None: s.click("#vo-discord-extra > summary")
    pruefe("UI 0.12: bei Videos kein „nach dem Stream ändern“", s.is_hidden("#vo-ende") and s.is_visible("#vo-karte"))
    s.check("#vo-karte"); s.wait_for_timeout(700)
    pruefe("UI 0.12: Short als Karte – Vorschau mit Karte und Beispielbild", s.locator("#vo-vorschau .vorschau-karte").count() == 1
           and s.locator("#vo-vorschau .vorschau-karte .vorschau-beispielbild").count() == 1 and "Neuer Short" in s.inner_text("#vo-vorschau .vk-fuss"))
    s.click("#vo-speichern"); s.wait_for_timeout(600)
    pruefe("UI 0.12: Karte für Shorts gespeichert, Videos unverändert", api("einstellungen")["meldungen"]["short"]["karte"] is True and api("einstellungen")["meldungen"]["video"]["karte"] is False)
    api("einstellungen_speichern", {"meldungen": {"short": {"karte": False}}})
    s.click('.reiter-knopf[data-vorlage="discord"]'); s.wait_for_timeout(400); s.click('.art-knopf[data-art="premiere"]'); s.wait_for_timeout(600)
    pruefe("UI: Vorlage „Premiere“ geladen, Ping-Text für Premieren", "Premiere bei {kanal}" in s.input_value("#vo-text") and "Premieren" in s.inner_text("#vo-ping-text"))
    s.click('.art-knopf[data-art="live"]'); s.wait_for_timeout(500)
    pruefe("UI: zurück zu Live-Start: Bild-Kasten wieder da", s.is_visible("#vo-bild-kasten"))
    pruefe("UI: „GEHEIM“ nie im Fenster", "GEHEIM" not in s.content())
    br.close()
pruefe("UI: keine Fehler in der Browser-Konsole", not fehler, fehler)

# ================= Erster Lauf (anderer Kanal): geplante Premieren werden vorgemerkt =================
app_stoppen(); vj = json.loads((DATEN / "videos.json").read_text(encoding="utf-8")); vj["kanal_id"] = "UCanders"
(DATEN / "videos.json").write_text(json.dumps(vj), encoding="utf-8")
hochladen("video", "pre006", titel="Premiere vor dem ersten Lauf", lbc="upcoming", lsd={"scheduledStartTime": iso(-900)})
netz_leeren(); app_starten()
pruefe("erster Lauf: alles nur gemerkt, geplante Premiere vorgemerkt, nichts gepostet",
       warten_bis(lambda: any("Premiere „Premiere vor dem ersten Lauf“ geplant" in t for t in log()), 10) and (time.sleep(2) or True) and not dposts() and not xposts())
aendern("pre006", lbc="live", lsd={"scheduledStartTime": iso(5), "actualStartTime": iso(5)})
pruefe("… beim Start gepostet", warten_bis(lambda: any("Premiere vor dem ersten Lauf" in l for l in dposts()), 10), dposts())
pruefe("„GEHEIM“ in keiner Datei der App-Daten", not geheim_suchen(), geheim_suchen())
pruefe("„GEHEIM“ nicht im Protokoll", "GEHEIM" not in json.dumps(api("protokoll", 0)))
pruefe("kein Zugriff auf unbekannte Adressen", not any("GESPERRT" in l for l in netz()))
fertig()
