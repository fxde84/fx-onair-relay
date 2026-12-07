"""MVP 3a: Twitch – Anmeldung per Gerätecode (ohne Secret, ohne Rechte), Titel/Kategorie aus der API in den Posts,
Live-Erkennung über EventSub-WebSocket (Abos, Umzug, fehlende Keepalives), Zusammenspiel mit OBS (kein Doppelpost),
Token erneuern (einmal verwendbar), Anmeldung abgelaufen, Abmelden (widerrufen), Oberfläche."""
import json, time
from hilfe import *
from playwright.sync_api import sync_playwright

def sitzung(): return api("zustand")["sitzung"]
def tw(): return api("zustand")["twitch"]
def posts(): return [l for l in netz() if l.startswith(("DISCORD POST", "X POST"))]
def tokens(): return json.loads((AUS / "twitch-tokens.json").read_text())

frisch()
pruefe("Twitch am Anfang: nicht angemeldet, Erkennung aus", not tw()["angemeldet"] and not tw()["verbunden"])
pruefe("Anmelden mit falsch geformter Client-ID abgelehnt", "Client-ID" in (api_fehler("twitch_anmelden_start", "abc") or ""))
pruefe("Anmelden mit unbekannter Client-ID: klare Meldung", "Öffentlich" in (api_fehler("twitch_anmelden_start", "zzzzzzzzzzzzzzzzzzzzzzzzzzzzzz") or ""))
netz_leeren(); s = api("twitch_anmelden_start", TWITCH_CID)
pruefe("Gerätecode angezeigt, Status „wartet“", s["code"] == "ABCD-EFGH" and s["status"] == "wartet" and s["uri"].startswith("https://www.twitch.tv/activate"))
pruefe("Anmeldung fertig, sobald Twitch zustimmt (erst „pending“, dann Token)", warten_bis(lambda: api("twitch_anmelde_status")["status"] == "ok", 15), api("twitch_anmelde_status"))
geraet = [l for l in netz() if "oauth2/token" in l]
pruefe("es wurde nachgefragt, bis zugestimmt war (mind. 2 Abfragen)", len(geraet) >= 2, geraet)
pruefe("kein Client-Secret und keine Rechte angefragt", all("client_secret" not in l for l in netz()))
z = tw(); e = api("einstellungen")
pruefe("angemeldet als fxde84, Benutzer-ID gespeichert, Twitch an", z["angemeldet"] and z["login"] == "fxde84" and e["twitch"]["user_id"] == "424242" and z["an"])
pruefe("Twitch-Link im Kanal automatisch eingetragen", e["stream"]["links"]["twitch"] == "https://twitch.tv/fxde84")
pruefe("Tokens im Tresor (Attrappe), nicht in den App-Daten", "tw-refresh-GEHEIM" in (AUS / "tresor.json").read_text() and not geheim_suchen())
pruefe("Anmelde-Status gibt keine Tokens heraus", "GEHEIM" not in json.dumps(api("twitch_anmelde_status")))
pruefe("Gerätecode steht NICHT im Protokoll (Fenster und Datei)", not [z for z in log() if "ABCD-EFGH" in z or "ABCDEFGH" in z]
       and not any("ABCD-EFGH" in d.read_text(encoding="utf-8") or "ABCDEFGH" in d.read_text(encoding="utf-8") for d in (DATEN / "protokolle").glob("*.log")))
pruefe("Protokoll nennt den Start der Anmeldung ohne Code", any("Twitch-Anmeldung gestartet" in z and "aus dem Fenster" in z for z in log()))

# EventSub
pruefe("EventSub verbunden", warten_bis(lambda: tw()["verbunden"], 15), tw())
st = twitch("stand"); abos = [a for a in st["abos"] if a["session_id"] in st["sitzungen"]]
pruefe("Abos stream.online + stream.offline für 424242 auf der aktuellen Sitzung", sorted(a["type"] for a in abos) == ["stream.offline", "stream.online"]
       and all(a["condition"]["broadcaster_user_id"] == "424242" for a in abos), st)
api("twitch_testen"); a = warten_aufgabe()
pruefe("Testen: Titel und Kategorie aus der API", a["ok"] and "Twitch-Titel aus der API" in a["text"] and "Software and Game Development" in a["text"], a)

# Posten mit Twitch-Daten, Erkennung nur über Twitch (OBS aus)
api("einstellungen_speichern", {"obs": {"an": False}})
api("einstellungen_speichern", {"wartezeit": 1, "stream": {"kanal": "FXDE84", "titel": "Mein Handtitel", "spiel": "Mein Handspiel", "plattformen": ["twitch"], "hauptlink": "twitch"}})
api("zugang_speichern", "discord", {"webhook": HOOK}); api("zugang_testen", "discord"); warten_aufgabe(); api("plattform_schalten", "discord", True)
api("zugang_speichern", "x", X); api("zugang_testen", "x"); warten_aufgabe(); api("plattform_schalten", "x", True)
v = api("vorschau", "discord", "{titel} | {spiel}")
pruefe("Vorschau nimmt Titel/Kategorie von Twitch", v["text"] == "Twitch-Titel aus der API | Software and Game Development", v["text"])
netz_leeren(); twitch("online")
pruefe("Live-Start über Twitch erkannt (OBS aus)", warten_bis(lambda: (sitzung() or {}).get("quelle") == "twitch", 10), sitzung())
pruefe("nach der Wartezeit gepostet", warten_bis(lambda: sitzung()["status"] == "gepostet", 10), sitzung())
p = posts()
pruefe("Posts tragen Titel und Kategorie von Twitch (nicht die Handwerte)", len(p) == 2 and all("Twitch-Titel aus der API" in l for l in p) and not any("Mein Handtitel" in l for l in p), p)
pruefe("Lebenszeichen/Live-Anzeige: Twitch live", tw()["live"])
twitch("offline")
pruefe("Stream-Ende über Twitch (OBS aus): Sitzung beendet", warten_bis(lambda: sitzung()["ende"] is not None, 5), sitzung())

# Titel/Kategorie aus -> Handwerte
api("einstellungen_speichern", {"twitch": {"titel_spiel": False}})
pruefe("Titel von Twitch ausgeschaltet: Handwerte gelten", api("vorschau", "discord", "{titel}")["text"] == "Mein Handtitel")
api("einstellungen_speichern", {"twitch": {"titel_spiel": True}})

# OBS + Twitch: kein Doppelpost
api("einstellungen_speichern", {"obs": {"an": True, "port": OBS_PORT}, "neustart_fenster": 0})
api("zugang_speichern", "obs", {"passwort": OBS_PW}); api("zugang_testen", "obs"); warten_aufgabe()
pruefe("OBS wieder verbunden", warten_bis(lambda: api("zustand")["obs"]["verbunden"], 15))
alt = sitzung()["id"]; time.sleep(1.1); netz_leeren(); obs("start")
pruefe("OBS meldet Live-Start", warten_bis(lambda: sitzung()["id"] != alt and sitzung()["quelle"] == "obs", 5))
twitch("online")
pruefe("Twitch bestätigt nur (kein zweiter Stream)", warten_bis(lambda: "twitch" in sitzung().get("quellen", []), 5) and any("bestätigt den Live-Start" in t for t in log()), sitzung())
pruefe("genau ein Post je Plattform", warten_bis(lambda: sitzung()["status"] == "gepostet", 10) and len(posts()) == 2, posts())
twitch("offline"); time.sleep(1)
pruefe("Twitch-Ende, während OBS verbunden ist: OBS entscheidet, Stream läuft weiter", sitzung()["ende"] is None and any("OBS ist verbunden und entscheidet" in t for t in log()))
obs("stop"); pruefe("OBS-Ende beendet den Stream", warten_bis(lambda: sitzung()["ende"] is not None, 5))

# Umzug (session_reconnect) und fehlende Keepalives
v0 = twitch("stand")["verbindungen"]; twitch("umzug")
pruefe("Umzug: neue Verbindung, alte zu, kein neues Abo nötig", warten_bis(lambda: twitch("stand")["verbindungen"] == v0 + 1 and len(twitch("stand")["sitzungen"]) == 1, 10)
       and any("umgezogen" in t for t in log()), twitch("stand"))
api("einstellungen_speichern", {"obs": {"an": False}}); time.sleep(0.5)
alt = sitzung()["id"]; time.sleep(1.1); netz_leeren(); twitch("online")
pruefe("nach dem Umzug kommen Ereignisse weiter an", warten_bis(lambda: sitzung()["id"] != alt and sitzung()["status"] == "gepostet", 10), sitzung())
twitch("offline"); time.sleep(0.5)
v1 = twitch("stand")["verbindungen"]; twitch("stumm?an=1")
pruefe("keine Keepalives mehr: App verbindet neu und abonniert neu", warten_bis(lambda: twitch("stand")["verbindungen"] > v1, 30), twitch("stand"))
twitch("stumm?an=0")
pruefe("… und ist wieder verbunden mit beiden Abos", warten_bis(lambda: tw()["verbunden"] and sum(1 for a in twitch("stand")["abos"] if a["session_id"] in twitch("stand")["sitzungen"]) == 2, 20))

# Token abgelaufen -> erneuern (Refresh-Token einmal verwendbar)
alt_tok = tokens(); schalter("twitch-token-abgelaufen")
api("twitch_testen"); a = warten_aufgabe()
neu_tok = tokens()
pruefe("abgelaufenes Token wird erneuert, Test klappt", a["ok"] and neu_tok["n"] == alt_tok["n"] + 1, (a, neu_tok))
pruefe("neues Refresh-Token im Tresor (das alte ist verbraucht)", neu_tok["refresh"] in (AUS / "tresor.json").read_text() and alt_tok["refresh"] not in (AUS / "tresor.json").read_text())
pruefe("Erneuern ohne Client-Secret", any("grant=refresh_token" in l for l in netz()) and all("client_secret" not in l for l in netz()))

# Refresh-Token ungültig -> neu anmelden nötig, dauerhaft (kein Dauerfeuer)
schalter("twitch-refresh-kaputt"); schalter("twitch-token-abgelaufen"); twitch("trennen")
pruefe("Anmeldung abgelaufen: klare Meldung „neu anmelden“", warten_bis(lambda: "neu anmelden" in tw()["text"], 20), tw())
n = len([l for l in netz() if "oauth2/token" in l]); time.sleep(6)
pruefe("… und kein Dauerfeuer an Erneuerungsversuchen", len([l for l in netz() if "oauth2/token" in l]) <= n + 1)
pruefe("Posten nimmt dann die Handwerte (Twitch-Fehler bricht nichts)", api("vorschau", "discord", "{titel}")["text"] in ("Mein Handtitel", "Twitch-Titel aus der API"))
schalter("twitch-refresh-kaputt", False); schalter("twitch-token-abgelaufen", False)

# Abmelden
netz_leeren(); z = api("twitch_abmelden")
pruefe("Abmelden: Anmeldung gelöscht und bei Twitch widerrufen", not z["twitch"]["angemeldet"] and any("WIDERRUFEN" in l for l in netz()) and "twitch.access_token" not in (AUS / "tresor.json").read_text())
pruefe("Vorschau ohne Twitch: Handwerte", api("vorschau", "discord", "{titel}")["text"] == "Mein Handtitel")
pruefe("Twitch einschalten ohne Anmeldung abgelehnt", "erst anmelden" in (api_fehler("einstellungen_speichern", {"twitch": {"an": True}}) or ""))

# Oberfläche
basis, schl = adresse(); fehler = []
with sync_playwright() as pw:
    br = pw.chromium.launch(args=["--no-proxy-server"]); s = br.new_page(viewport={"width": 1280, "height": 900})
    s.on("console", lambda m: fehler.append(m.text) if m.type == "error" else None); s.on("pageerror", lambda e: fehler.append(str(e)))
    s.goto(f"{basis}/index.html#schluessel={schl}"); s.wait_for_timeout(1000); popup_zu(s)   # 0.15.0: Willkommen/Assistent
    karte(s, "twitch")
    pruefe("UI: Twitch-Karte mit Anleitung (Client-Typ Öffentlich)", "Öffentlich" in s.text_content('#ei-lb-inhalt [data-schritt="twitch"]') and "nicht angemeldet" in s.inner_text("#ei-twitch-stand"))
    s.fill("#ei-twitch-client", TWITCH_CID); s.click("#ei-twitch-anmelden")
    s.wait_for_selector("#ei-twitch-code:not([hidden])", timeout=5000)
    pruefe("UI: Code groß angezeigt", s.inner_text("#ei-twitch-code-text") == "ABCD-EFGH")
    s.wait_for_function("document.querySelector('#ei-twitch-ergebnis').textContent.includes('Angemeldet als fxde84')", timeout=15000)
    pruefe("UI: nach Zustimmung „Angemeldet als fxde84“, Code ausgeblendet", s.is_hidden("#ei-twitch-code"))
    s.wait_for_function("document.querySelector('#ei-twitch-stand').textContent !== 'nicht angemeldet'", timeout=10000)
    s.click('[data-seite="uebersicht"]'); s.wait_for_timeout(2500)
    pruefe("UI: Übersicht zeigt Twitch-Zeile", s.is_visible("#ue-twitch-zeile") and "Twitch" in s.inner_text("#ue-statusbereich"))
    pruefe("UI: Hinweis „Titel und Kategorie kommen von Twitch“", "kommen beim Posten von Twitch" in s.inner_text("#ns-hinweis"))
    pruefe("UI: „GEHEIM“ nie im Fenster", "GEHEIM" not in s.content())
    br.close()
pruefe("UI: keine Fehler in der Browser-Konsole", not fehler, fehler)
z = api("twitch_entfernen")
pruefe("Twitch ganz entfernen: abgemeldet, keine Client-ID mehr", not z["twitch"]["angemeldet"] and not api("einstellungen")["twitch"]["client_id"], z["twitch"])
pruefe("„GEHEIM“ in keiner Datei der App-Daten", not geheim_suchen(), geheim_suchen())
pruefe("„GEHEIM“ nicht im Protokoll", "GEHEIM" not in json.dumps(api("protokoll", 0)))
pruefe("kein Zugriff auf unbekannte Adressen", not any("GESPERRT" in l for l in netz()))
fertig()
