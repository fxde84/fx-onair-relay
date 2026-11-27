"""MVP 3b: YouTube (Gerätecode bei Google, nur Lese-Recht, Nachfragen per liveBroadcasts) und Kick (App-Token, Nachfragen per /channels).
Live-Start/-Ende durch Nachfragen, Titel/Kategorie in den Posts, Reihenfolge der Quellen, mehrere Plattformen gleichzeitig ohne Doppelpost,
privater YouTube-Stream wird nicht gemeldet, Kontingent/429 = Pause, Token erneuern, Anmeldung abgelaufen ohne Dauerfeuer,
App-Neustart mitten im Stream, Abmelden/Entfernen, Oberfläche."""
import datetime, json, time
from hilfe import *
from playwright.sync_api import sync_playwright

def sitzung(): return api("zustand")["sitzung"] or {}
def yt(): return api("zustand")["youtube"]
def kk(): return api("zustand")["kick"]
def posts(): return [l for l in netz() if l.startswith(("DISCORD POST", "X POST"))]
def iso(vor=0): return (datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(seconds=vor)).strftime("%Y-%m-%dT%H:%M:%SZ")
def yt_live(an=True, **k):
    if an: (AUS / "yt-live.json").write_text(json.dumps({"start": iso(5), **k}))
    else: (AUS / "yt-live.json").unlink(missing_ok=True)
def kick_live(an=True):
    if an: (AUS / "kick-live.json").write_text(json.dumps({"start": iso(5)}))
    else: (AUS / "kick-live.json").unlink(missing_ok=True)
def tresor(): return (AUS / "tresor.json").read_text() if (AUS / "tresor.json").exists() else ""
def zaehle(wort): return len([l for l in netz() if wort in l])
def anstossen(q): api("einstellungen_speichern", {q: {"intervall": 60}})   # speichern = neu verbinden (weckt die Abfrage)

frisch()
api("einstellungen_speichern", {"obs": {"an": False}, "wartezeit": 1, "neustart_fenster": 0,
    "stream": {"kanal": "FXDE84", "titel": "Mein Handtitel", "spiel": "Mein Handspiel", "plattformen": ["youtube", "kick"], "hauptlink": "youtube"}})
api("zugang_speichern", "discord", {"webhook": HOOK}); api("zugang_testen", "discord"); warten_aufgabe(); api("plattform_schalten", "discord", True)
api("zugang_speichern", "x", X); api("zugang_testen", "x"); warten_aufgabe(); api("plattform_schalten", "x", True)

# ================= YouTube =================
pruefe("YouTube am Anfang: nicht angemeldet, Erkennung aus", not yt()["angemeldet"] and not yt()["verbunden"])
pruefe("falsch geformte Client-ID abgelehnt", "googleusercontent" in (api_fehler("youtube_anmelden_start", "abc", YT_SECRET) or ""))
pruefe("ohne Clientschlüssel abgelehnt", "Clientschlüssel" in (api_fehler("youtube_anmelden_start", YT_CID, "") or ""))
pruefe("unbekannte Client-ID: Hinweis auf den richtigen Client-Typ", "Fernseher" in (api_fehler("youtube_anmelden_start", "999-zzzz.apps.googleusercontent.com", YT_SECRET) or ""))
pruefe("Zugänge von Twitch/YouTube/Kick nicht über den allgemeinen Weg speicherbar", "Unbekannt" in (api_fehler("zugang_speichern", "youtube", {"client_secret": "x" * 20}) or ""))
netz_leeren(); s = api("youtube_anmelden_start", YT_CID, YT_SECRET)
pruefe("Gerätecode und google.com/device angezeigt", s["code"] == "WXYZ-1234" and s["status"] == "wartet" and s["uri"].startswith("https://www.google.com/device"), s)
pruefe("Anmeldung fertig, sobald Google zustimmt (erst „pending“, dann Token)", warten_bis(lambda: api("youtube_anmelde_status")["status"] == "ok", 15), api("youtube_anmelde_status"))
pruefe("es wurde nachgefragt, bis zugestimmt war", zaehle("grant=urn:ietf:params:oauth:grant-type:device_code") >= 2)
pruefe("nur das Lese-Recht youtube.readonly angefragt", [l for l in netz() if "scope=" in l] and all("scope=https://www.googleapis.com/auth/youtube.readonly" in l for l in netz() if "scope=" in l))
z = yt(); e = api("einstellungen")
pruefe("angemeldet als @fxde84, Kanal-ID gespeichert, YouTube an", z["angemeldet"] and z["kanal"] == "@fxde84" and e["youtube"]["kanal_id"] == "UCtest123" and z["an"], z)
pruefe("YouTube-Link (…/live) im Kanal automatisch eingetragen", e["stream"]["links"]["youtube"] == "https://www.youtube.com/@fxde84/live", e["stream"]["links"])
pruefe("Tokens und Clientschlüssel im Tresor, nicht in den App-Daten", "yt-refresh-GEHEIM" in tresor() and YT_SECRET in tresor() and not geheim_suchen(), geheim_suchen())
pruefe("Anmelde-Status und Zustand geben nichts Geheimes heraus", "GEHEIM" not in json.dumps(api("youtube_anmelde_status")) + json.dumps(api("zustand")))
pruefe("Google-Gerätecode steht NICHT im Protokoll (Fenster und Datei)", not [z for z in log() if "WXYZ-1234" in z]
       and not any("WXYZ-1234" in d.read_text(encoding="utf-8") for d in (DATEN / "protokolle").glob("*.log")))
pruefe("Erkennung läuft: verbunden, nicht live", warten_bis(lambda: yt()["verbunden"] and "nicht live" in yt()["text"], 10), yt())
pruefe("Abfrage mit broadcastStatus=active und broadcastType=all (auch „Jetzt streamen“)", any("liveBroadcasts?part=snippet,status&broadcastStatus=active&broadcastType=all" in l for l in netz()))
api("youtube_testen"); a = warten_aufgabe()
pruefe("Testen: Kanal und „nicht live“", a["ok"] and "@fxde84" in a["text"] and "nicht live" in a["text"], a)

netz_leeren(); yt_live(titel="YouTube-Titel aus der API")
pruefe("Live-Start über YouTube erkannt (OBS aus)", warten_bis(lambda: sitzung().get("quelle") == "youtube", 10), sitzung())
pruefe("nach der Wartezeit gepostet", warten_bis(lambda: sitzung().get("status") == "gepostet", 10), sitzung())
p = posts()
pruefe("Posts tragen den YouTube-Titel (nicht den Handtitel)", len(p) == 2 and all("YouTube-Titel aus der API" in l for l in p) and not any("Mein Handtitel" in l for l in p), p)
pruefe("{link} = YouTube-Link (Hauptlink YouTube)", any("youtube.com/@fxde84/live" in l for l in p), p)
pruefe("Übersicht: YouTube live", yt()["live"])
yt_live(False)
pruefe("Stream-Ende über YouTube: Sitzung beendet", warten_bis(lambda: sitzung().get("ende") is not None, 6), sitzung())

alt = sitzung()["id"]; yt_live(privat=True); time.sleep(3)
pruefe("privater YouTube-Stream wird NICHT als Live-Start gemeldet", sitzung()["id"] == alt and not yt()["live"] and any("privater Stream" in t for t in log()))
yt_live(False)

schalter("yt-quota"); anstossen("youtube")
pruefe("Kontingent verbraucht: klare Meldung, Pause statt Dauerfeuer", warten_bis(lambda: "Kontingent" in yt()["text"], 8), yt())
n = zaehle("liveBroadcasts"); time.sleep(3)
pruefe("… und keine weiteren Abfragen während der Pause", zaehle("liveBroadcasts") == n)
schalter("yt-quota", False); anstossen("youtube")
pruefe("nach der Pause (bzw. Speichern) fragt die App wieder", warten_bis(lambda: yt()["verbunden"], 8), yt())

alt_tok = json.loads((AUS / "yt-tokens.json").read_text()); schalter("yt-token-abgelaufen")
api("youtube_testen"); a = warten_aufgabe()
pruefe("abgelaufenes Access-Token wird mit dem Refresh-Token erneuert", a["ok"] and json.loads((AUS / "yt-tokens.json").read_text())["n"] > alt_tok["n"], a)

schalter("yt-refresh-kaputt"); schalter("yt-token-abgelaufen"); anstossen("youtube")
pruefe("Anmeldung abgelaufen/widerrufen: „neu anmelden“ mit Hinweis auf 7 Tage", warten_bis(lambda: "neu anmelden" in yt()["text"] and "7 Tagen" in yt()["text"], 10), yt())
n = zaehle("grant=refresh_token"); time.sleep(4)
pruefe("… und kein Dauerfeuer an Erneuerungsversuchen", zaehle("grant=refresh_token") <= n + 1)
pruefe("Vorschau nimmt dann die anderen Werte (YouTube-Fehler bricht nichts)", api("vorschau", "discord", "{titel}")["text"] == "Mein Handtitel")
schalter("yt-refresh-kaputt", False); schalter("yt-token-abgelaufen", False)

netz_leeren(); z = api("youtube_abmelden")
pruefe("Abmelden: bei Google widerrufen, Tokens weg, Clientschlüssel bleibt", not z["youtube"]["angemeldet"] and zaehle("GOOGLE WIDERRUFEN") == 1
       and "yt-refresh-GEHEIM" not in tresor() and YT_SECRET in tresor())
pruefe("YouTube einschalten ohne Anmeldung abgelehnt", "erst anmelden" in (api_fehler("einstellungen_speichern", {"youtube": {"an": True}}) or ""))
s = api("youtube_anmelden_start", YT_CID, "")
pruefe("neu anmelden ohne erneute Eingabe des Clientschlüssels", warten_bis(lambda: api("youtube_anmelde_status")["status"] == "ok", 15) and yt()["angemeldet"])
schalter("yt-api-aus"); api("youtube_testen"); a = warten_aufgabe()
pruefe("API im Google-Projekt nicht aktiviert: verständliche Meldung", not a["ok"] and "YouTube Data API v3" in a["text"] and "nicht aktiviert" in a["text"], a)
schalter("yt-api-aus", False); api("youtube_testen"); warten_aufgabe()
pruefe("Abstand der Abfragen: nur 30–600 Sekunden", "30 bis 600" in (api_fehler("einstellungen_speichern", {"youtube": {"intervall": 5}}) or ""))

# ================= Kick =================
pruefe("Kick am Anfang: nicht eingerichtet", not kk()["eingerichtet"] and not kk()["verbunden"])
pruefe("ungültiger Kanalname abgelehnt", "kick.com/<name>" in (api_fehler("kick_speichern", KICK_CID, KICK_SECRET, "fx de84!") or ""))
pruefe("ohne Client-Secret abgelehnt", "Client-Secret" in (api_fehler("kick_speichern", KICK_CID, "", "fxde84") or ""))
z = api("kick_speichern", KICK_CID, "kick-GEHEIM-falsch-123456", "https://kick.com/FXDE84")
e = api("einstellungen")
pruefe("Kanal aus Link übernommen und klein geschrieben, Kick-Link eingetragen", e["kick"]["slug"] == "fxde84" and e["stream"]["links"]["kick"] == "https://kick.com/fxde84", e["kick"])
pruefe("Kick einschalten vor erfolgreichem Test abgelehnt", "testen" in (api_fehler("einstellungen_speichern", {"kick": {"an": True}}) or ""))
api("kick_testen"); a = warten_aufgabe()
pruefe("falsches Client-Secret: Kick lehnt ab, klare Meldung", not a["ok"] and "lehnt Client-ID/Client-Secret ab" in a["text"] and not kk()["an"], a)
api("kick_speichern", KICK_CID, KICK_SECRET, "gibtsnicht"); api("kick_testen"); a = warten_aufgabe()
pruefe("unbekannter Kanal: „nicht gefunden“", not a["ok"] and "nicht gefunden" in a["text"], a)
netz_leeren(); api("kick_speichern", KICK_CID, "", "fxde84"); api("kick_testen"); a = warten_aufgabe()
pruefe("Testen klappt (gespeichertes Secret bleibt): Titel und Kategorie", a["ok"] and "Kick-Titel aus der API" in a["text"] and "Just Chatting" in a["text"], a)
pruefe("App-Token per Client Credentials, kein Login mit dem Kick-Konto", any("grant=client_credentials" in l for l in netz()) and not any("oauth/authorize" in l for l in netz()))
z = kk()
pruefe("Kick nach erstem erfolgreichem Test an, Secret im Tresor, nicht in den Daten", z["an"] and z["eingerichtet"] and KICK_SECRET in tresor() and not geheim_suchen(), (z, geheim_suchen()))
pruefe("Erkennung läuft: verbunden, nicht live", warten_bis(lambda: kk()["verbunden"] and "nicht live" in kk()["text"], 10), kk())
k = api("kontrollpunkte_stand")
pruefe("Tutorial-Kontrollpunkte: Kick gespeichert + getestet, YouTube angemeldet + getestet", k["speichern:kick"]["erledigt"] and k["testen:kick"]["erledigt"]
       and k["anmelden:youtube"]["erledigt"] and k["testen:youtube"]["erledigt"] and "fxde84" in k["speichern:kick"]["text"], k)
pruefe("Tutorial-Kontrollpunkte: nichts Geheimes", "GEHEIM" not in json.dumps(k))

alt = sitzung()["id"]; time.sleep(1.1); netz_leeren(); kick_live()
pruefe("Live-Start über Kick erkannt", warten_bis(lambda: sitzung()["id"] != alt and sitzung().get("quelle") == "kick", 10), sitzung())
pruefe("gepostet mit Titel und Kategorie von Kick (YouTube ist gerade nicht live)", warten_bis(lambda: sitzung().get("status") == "gepostet", 10)
       and all("Kick-Titel aus der API" in l and "Just Chatting" in l for l in posts() if l.startswith("DISCORD")) and len(posts()) == 2, posts())
yt_live(titel="YouTube-Titel aus der API")
pruefe("YouTube startet dazu: nur Bestätigung, kein zweiter Post", warten_bis(lambda: "youtube" in sitzung().get("quellen", []), 10)
       and any("YouTube bestätigt den Live-Start" in t for t in log()) and len(posts()) == 2, sitzung())
pruefe("Vorschau: {titel} vom Hauptlink (YouTube), {spiel} von Kick", warten_bis(lambda: api("vorschau", "discord", "{titel} | {spiel}")["text"] == "YouTube-Titel aus der API | Just Chatting", 70),
       api("vorschau", "discord", "{titel} | {spiel}")["text"])
kick_live(False)
pruefe("Kick-Ende, YouTube läuft noch: Stream läuft weiter", warten_bis(lambda: any("auf YouTube läuft der Stream noch" in t for t in log()), 8) and sitzung()["ende"] is None)
yt_live(False)
pruefe("YouTube-Ende: jetzt ist der Stream zu Ende", warten_bis(lambda: sitzung()["ende"] is not None, 8), sitzung())
pruefe("insgesamt genau ein Post je Plattform", len(posts()) == 2, posts())

# App-Neustart mitten im YouTube-Stream
alt = sitzung()["id"]; time.sleep(1.1); netz_leeren(); yt_live(titel="Neustart-Test", start=iso(0))
pruefe("neuer Stream über YouTube gepostet", warten_bis(lambda: sitzung()["id"] != alt and sitzung().get("status") == "gepostet", 10) and len(posts()) == 2, posts())
sid = sitzung()["id"]; app_stoppen(); app_starten(); time.sleep(4)
pruefe("App-Neustart mitten im Stream: dieselbe Sitzung, kein zweiter Post", sitzung()["id"] == sid and len(posts()) == 2, (sitzung(), posts()))
yt_live(False); warten_bis(lambda: sitzung()["ende"] is not None, 8)

schalter("kick-429"); anstossen("kick")
pruefe("Kick: zu viele Anfragen → Pause mit Meldung", warten_bis(lambda: "zu viele Anfragen" in kk()["text"], 8), kk())
schalter("kick-429", False); anstossen("kick")
pruefe("… danach wieder verbunden", warten_bis(lambda: kk()["verbunden"], 8), kk())
n = json.loads((AUS / "kick-tokens.json").read_text())["n"]; schalter("kick-token-abgelaufen")
pruefe("Kick-Token abgelaufen: neues App-Token, Abfrage läuft weiter", warten_bis(lambda: json.loads((AUS / "kick-tokens.json").read_text())["n"] > n and kk()["verbunden"], 8))
pruefe("App-Token nie im Protokoll", "kick-app-GEHEIM" not in json.dumps(api("protokoll", 0)))

z = api("kick_entfernen")
pruefe("Kick entfernen: Secret aus dem Tresor, nicht mehr eingerichtet", not z["kick"]["eingerichtet"] and KICK_SECRET not in tresor())

# ================= Oberfläche =================
api("youtube_abmelden")
basis, schl = adresse(); fehler = []
with sync_playwright() as pw:
    br = pw.chromium.launch(args=["--no-proxy-server"]); s = br.new_page(viewport={"width": 1280, "height": 900})
    s.on("console", lambda m: fehler.append(m.text) if m.type == "error" else None); s.on("pageerror", lambda e: fehler.append(str(e)))
    s.goto(f"{basis}/index.html#schluessel={schl}"); s.wait_for_timeout(1000)
    s.click('[data-seite="einrichtung"]'); s.wait_for_timeout(400)
    pruefe("UI: YouTube-Schritt mit Anleitung (Client-Typ, „In Produktion“)", "Fernseher und Geräte mit begrenzter Eingabe" in s.inner_text('[data-schritt="youtube"]')
           and "App veröffentlichen" in s.inner_text('[data-schritt="youtube"]') and "nicht angemeldet" in s.inner_text("#ei-youtube-stand"))
    pruefe("UI: Kick-Schritt mit Anleitung", "Entwickler" in s.inner_text('[data-schritt="kick"]') and "nicht eingerichtet" in s.inner_text("#ei-kick-stand"))
    pruefe("UI: Nummerierung bis 9 · Einschalten", "9 · einschalten" in s.inner_text('[data-schritt="an"]').lower() and "8 · dein kanal" in s.inner_text('[data-schritt="stream"]').lower())
    s.fill("#ei-youtube-client", YT_CID); s.fill("#ei-youtube-secret", YT_SECRET); s.click("#ei-youtube-anmelden")
    s.wait_for_selector("#ei-youtube-code:not([hidden])", timeout=5000)
    pruefe("UI: Google-Code angezeigt, Schlüsselfeld geleert", s.inner_text("#ei-youtube-code-text") == "WXYZ-1234" and s.input_value("#ei-youtube-secret") == "")
    s.wait_for_function("document.querySelector('#ei-youtube-ergebnis').textContent.includes('Angemeldet als @fxde84')", timeout=15000)
    s.wait_for_function("document.querySelector('#ei-youtube-stand').textContent !== 'nicht angemeldet'", timeout=10000)
    pruefe("UI: YouTube angemeldet, Code ausgeblendet", s.is_hidden("#ei-youtube-code") and s.is_checked("#ei-youtube-an"))
    s.fill("#ei-kick-client", KICK_CID); s.fill("#ei-kick-secret", KICK_SECRET); s.fill("#ei-kick-kanal", "fxde84"); s.click("#ei-kick-speichern")
    s.wait_for_function("document.querySelector('#ei-kick-ergebnis').textContent.includes('Gespeichert')", timeout=5000)
    pruefe("UI: Kick gespeichert, Secret-Feld geleert, Einschalten noch gesperrt", s.input_value("#ei-kick-secret") == "" and s.is_disabled("#ei-kick-an"))
    s.click("#ei-kick-testen")
    s.wait_for_function("document.querySelector('#ei-kick-ergebnis').textContent.includes('Kick-Titel aus der API')", timeout=10000)
    pruefe("UI: Kick getestet und eingeschaltet", "getestet" in s.inner_text("#ei-kick-stand") or "verbunden" in s.inner_text("#ei-kick-stand"))
    pruefe("UI: OBS aus, YouTube/Kick erkennen → OBS ist kein offener Pflichtschritt", "naechster" not in (s.get_attribute('[data-schritt="obs"]', "class") or "") and s.is_hidden("#ei-offen"))
    s.fill("#ei-youtube-intervall", "5"); s.dispatch_event("#ei-youtube-intervall", "change"); s.wait_for_timeout(500)
    pruefe("UI: zu kurzer Abstand wird mit Meldung abgelehnt", "30 bis 600" in s.inner_text("#ei-youtube-ergebnis"))
    s.click('[data-seite="uebersicht"]'); s.wait_for_timeout(2500)
    pruefe("UI: Übersicht zeigt YouTube- und Kick-Zeile", s.is_visible("#ue-youtube-zeile") and s.is_visible("#ue-kick-zeile"))
    pruefe("UI: Hinweis nennt YouTube / Kick als Quelle für Titel", "YouTube / Kick" in s.inner_text("#ns-hinweis"), s.inner_text("#ns-hinweis"))
    pruefe("UI: „GEHEIM“ nie im Fenster", "GEHEIM" not in s.content())
    br.close()
pruefe("UI: keine Fehler in der Browser-Konsole", not fehler, fehler)
pruefe("„GEHEIM“ in keiner Datei der App-Daten", not geheim_suchen(), geheim_suchen())
pruefe("„GEHEIM“ nicht im Protokoll", "GEHEIM" not in json.dumps(api("protokoll", 0)))
pruefe("kein Zugriff auf unbekannte Adressen", not any("GESPERRT" in l for l in netz()))
fertig()
