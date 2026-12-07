"""Einrichtung und Sicherheitsregeln über die API: Zugänge speichern/testen, Einschalten nur nach Test, Pausen,
Eingabeprüfungen, Bilder, Vorschau, Trockenlauf (sendet nichts), Autostart, „GEHEIM“ taucht nirgends auf."""
import base64, io, json, subprocess, sys, time
from hilfe import *
from PIL import Image

# 0.16.1: OBS erst verbinden, wenn eingerichtet (Passwort gespeichert oder Test geklappt) – vorher still, nichts im Protokoll
frisch()
api("einstellungen_speichern", {"obs": {"host": "127.0.0.1", "port": OBS_PORT}}); time.sleep(7)
z = api("zustand")
pruefe("0.16.1: frisch verbindet sich der OBS-Wächter nicht (OBS läuft mit Passwort)", not z["obs"]["verbunden"] and z["obs"]["text"] == "nicht eingerichtet", z["obs"])
pruefe("0.16.1: keine OBS-Meldung im Protokoll", not [t for t in log() if t.startswith("OBS")], log())
api("zugang_speichern", "obs", {"passwort": OBS_PW})
pruefe("0.16.1: Passwort gespeichert → verbindet sich", warten_bis(lambda: api("zustand")["obs"]["verbunden"], 15))
frisch(); obs("passwort?pw="); api("einstellungen_speichern", {"obs": {"host": "127.0.0.1", "port": OBS_PORT}}); time.sleep(6)
pruefe("0.16.1: OBS ohne Passwort, noch nicht getestet → bleibt still", not api("zustand")["obs"]["verbunden"])
api("zugang_testen", "obs"); warten_aufgabe()
pruefe("0.16.1: nach geklapptem Test → verbindet sich", warten_bis(lambda: api("zustand")["obs"]["verbunden"], 15))
obs(f"passwort?pw={OBS_PW}")

frisch()
z = api("zustand")
pruefe("Start: keine Plattform bereit, alles aus", all(not x["bereit"] and not x["an"] for x in z["plattformen"].values()))
pruefe("Start: kein Zugang vorhanden", all(not x["zugang"] for x in z["plattformen"].values()) and not z["obs_passwort"])
pruefe("Einschalten ohne Zugang wird abgelehnt", "Erst den Zugang" in (api_fehler("plattform_schalten", "discord", True) or ""))
pruefe("unbekannte Plattform abgelehnt", api_fehler("plattform_schalten", "myspace", True) is not None)

# Discord
pruefe("falsche Webhook-Adresse abgelehnt", "Webhook-Adresse" in (api_fehler("zugang_speichern", "discord", {"webhook": "https://example.com/hook"}) or ""))
pruefe("leere Eingabe abgelehnt", "Nichts eingetragen" in (api_fehler("zugang_speichern", "discord", {"webhook": ""}) or ""))
z = api("zugang_speichern", "discord", {"webhook": HOOK})
pruefe("Webhook gespeichert: vorhanden, aber nicht getestet", z["plattformen"]["discord"]["zugang"] and not z["plattformen"]["discord"]["geprueft"])
pruefe("Webhook liegt im Tresor (Attrappe), nicht in den App-Daten", HOOK in (AUS / "tresor.json").read_text() and not geheim_suchen(), geheim_suchen())
pruefe("Einschalten vor dem Test abgelehnt", "testen" in (api_fehler("plattform_schalten", "discord", True) or ""))
netz_leeren(); schalter("discord-404")
api("zugang_testen", "discord"); a = warten_aufgabe()
pruefe("Test mit gelöschtem Webhook schlägt fehl", not a["ok"] and any("kennt diesen Webhook nicht" in t for t in log()))
schalter("discord-404", False)
api("zugang_testen", "discord"); a = warten_aufgabe(); z = api("zustand")
pruefe("Test klappt: geprüft mit Webhook-Namen", a["ok"] and "Live-Bot" in z["plattformen"]["discord"]["geprueft"]["info"])
pruefe("Test liest nur (GET), postet nichts", netz() and all(l.startswith("DISCORD GET") for l in netz()), netz())
z = api("plattform_schalten", "discord", True)
pruefe("nach Test einschaltbar und bereit", z["plattformen"]["discord"]["an"] and z["plattformen"]["discord"]["bereit"])
z = api("zugang_speichern", "discord", {"webhook": HOOK.replace("hook-GEHEIM", "neu-GEHEIM")})
pruefe("neuer Zugang: wieder ungetestet und ausgeschaltet", not z["plattformen"]["discord"]["an"] and not z["plattformen"]["discord"]["geprueft"])
api("zugang_testen", "discord"); warten_aufgabe(); api("plattform_schalten", "discord", True)

# X
pruefe("X: unvollständige Werte abgelehnt", "alle vier" in (api_fehler("zugang_speichern", "x", {"api_key": X["api_key"]}) or ""))
pruefe("X: Wert mit Leerzeichen abgelehnt", "sieht nicht richtig aus" in (api_fehler("zugang_speichern", "x", {**X, "api_key": "abc def ghi jkl"}) or ""))
api("zugang_speichern", "x", X); schalter("x-401"); netz_leeren()
api("zugang_testen", "x"); a = warten_aufgabe()
pruefe("X: falsche Schlüssel -> Test schlägt fehl mit Tipp", not a["ok"] and any("401" in t and "Schlüssel falsch" in t for t in log()))
pruefe("X: Test war signiert (OAuth)", any("auth=ja" in l for l in netz()), netz())
schalter("x-401", False); api("zugang_testen", "x"); a = warten_aufgabe()
pruefe("X: Test klappt mit @Name", a["ok"] and "@fxde84_test" in api("zustand")["plattformen"]["x"]["geprueft"]["info"])
api("plattform_schalten", "x", True)
z = api("zugang_speichern", "x", {"api_key": "xk-GEHEIM-neu1"})
pruefe("X: einzelnen Wert ändern geht (Rest bleibt), danach neu testen", z["plattformen"]["x"]["zugang"] and not z["plattformen"]["x"]["geprueft"] and not z["plattformen"]["x"]["an"])
api("zugang_testen", "x"); warten_aufgabe(); api("plattform_schalten", "x", True)
schalter("x-401"); api("zugang_testen", "x"); warten_aufgabe(); schalter("x-401", False)
z = api("zustand")
pruefe("fehlgeschlagener Test: Plattform postet nicht mehr", not z["plattformen"]["x"]["bereit"] and z["plattformen"]["x"]["grund"] == "Zugang nicht getestet")
api("zugang_testen", "x"); warten_aufgabe(); api("plattform_schalten", "x", True)

# Pause
z = api("pause_setzen", "x", True)
pruefe("Pause: X nicht bereit, Grund pausiert", not z["plattformen"]["x"]["bereit"] and z["plattformen"]["x"]["grund"] == "pausiert")
z = api("pause_setzen", "x", False); pruefe("Pause aufheben: X wieder bereit", z["plattformen"]["x"]["bereit"])
# „Alles pausieren“ (Symbol neben der Uhr) – Einzelpausen bleiben beim Aufheben erhalten (Wunsch 18)
def pausen(z): return {p: x["pause"] for p, x in z["plattformen"].items()}
api("pause_setzen", "discord", True); z = api("alles_pausieren", True)
pruefe("Alles pausieren: alle vier pausiert", all(pausen(z).values()), pausen(z))
z = api("alles_pausieren", False)
pruefe("Aufheben: vorher einzeln pausiertes Discord bleibt pausiert, Rest frei", pausen(z) == {"discord": True, "x": False, "facebook": False, "instagram": False}
       and z["pausiert_bleiben"] == ["discord"], pausen(z))
pruefe("Aufheben: Protokoll nennt, was pausiert bleibt", any("pausiert bleiben" in t and "Discord" in t for t in log()))
api("alles_pausieren", True); api("pause_setzen", "discord", False); api("pause_setzen", "discord", True)
z = api("alles_pausieren", False)
pruefe("Einzelpause währenddessen aufgehoben → wird beim Aufheben nicht wiederhergestellt", not pausen(z)["discord"] and not any(pausen(z).values()), pausen(z))
api("pause_setzen", "x", True); api("alles_pausieren", True); api("alles_pausieren", True); z = api("alles_pausieren", False)
pruefe("Zweimal „alles pausieren“ überschreibt die Merkliste nicht", pausen(z) == {"discord": False, "x": True, "facebook": False, "instagram": False}, pausen(z))
z = api("pause_setzen", "x", False); pruefe("danach wieder alles frei", not any(pausen(z).values()))

# Zugang löschen
api("zugang_speichern", "obs", {"passwort": OBS_PW})
z = api("zugang_loeschen", "obs"); pruefe("OBS-Passwort gelöscht", not z["obs_passwort"])

# Einstellungen prüfen
pruefe("Wartezeit -1 abgelehnt", "erlaubt" in (api_fehler("einstellungen_speichern", {"wartezeit": -1}) or ""))
pruefe("Wartezeit Text abgelehnt", "ganze Zahl" in (api_fehler("einstellungen_speichern", {"wartezeit": "bald"}) or ""))
pruefe("Link ohne https abgelehnt", "https://" in (api_fehler("einstellungen_speichern", {"stream": {"links": {"twitch": "http://twitch.tv/x"}}}) or ""))
api("einstellungen_speichern", {"plattformen": {"x": {"text": "A", "varianten": ["B", "", "C"]}}})
pruefe("Varianten gespeichert, leere entfernt", api("einstellungen")["plattformen"]["x"]["text"] == "A" and api("einstellungen")["plattformen"]["x"]["varianten"] == ["B", "C"])
pruefe("mehr als 5 Varianten abgelehnt", "Höchstens 5 Varianten" in (api_fehler("einstellungen_speichern", {"plattformen": {"x": {"varianten": ["1", "2", "3", "4", "5"]}}}) or ""))
api("einstellungen_speichern", {"meldungen": {"video": {"varianten": {"discord": ["V2"]}}}})
pruefe("Video-Varianten gespeichert", api("einstellungen")["meldungen"]["video"]["varianten"]["discord"] == ["V2"])
api("einstellungen_speichern", {"emoji": {"zuletzt": ["🔥"] * 30, "hautfarbe": 3}})
_em = api("einstellungen")["emoji"]
pruefe("Emoji: höchstens 24 zuletzt benutzt, Hautfarbe gemerkt", len(_em["zuletzt"]) == 24 and _em["hautfarbe"] == 3, _em)
pruefe("Emoji: Hautfarbe 9 abgelehnt", api_fehler("einstellungen_speichern", {"emoji": {"hautfarbe": 9}}) is not None)
api("einstellungen_speichern", {"plattformen": {"x": {"varianten": []}}})
pruefe("OBS-Port 70000 abgelehnt", "OBS-Port" in (api_fehler("einstellungen_speichern", {"obs": {"port": 70000}}) or ""))
pruefe("OBS-Adresse mit Leerzeichen abgelehnt", api_fehler("einstellungen_speichern", {"obs": {"host": "a b"}}) is not None)
pruefe("Rollen-ID mit Buchstaben abgelehnt", api_fehler("einstellungen_speichern", {"plattformen": {"discord": {"rolle": "abc"}}}) is not None)
e = api("einstellungen_speichern", {"wartezeit": 45, "stream": {"kanal": "FXDE84", "titel": "Mein Titel", "spiel": "Mein Spiel", "plattformen": ["twitch", "kick", "myspace"],
        "links": {"twitch": "https://twitch.tv/fxde84", "kick": "https://kick.com/fxde84"}, "hauptlink": "kick"}, "plattformen": {"discord": {"rolle": "<@&987>", "ping": True}}})
pruefe("Einstellungen gespeichert", e["wartezeit"] == 45 and e["stream"]["hauptlink"] == "kick" and e["stream"]["plattformen"] == ["twitch", "kick"])
pruefe("Rollen-ID bereinigt", e["plattformen"]["discord"]["rolle"] == "987")
pruefe("Einstellungen liefern Platzhalter-Liste", any(p["name"] == "titel" for p in e["platzhalter"]))

# Vorschau
v = api("vorschau", "x", "Live auf {plattform}: {titel} {link}")
pruefe("Vorschau X: gefüllt, Hauptlink Kick", v["text"] == "Live auf Twitch und Kick: Mein Titel https://kick.com/fxde84", v["text"])
pruefe("Vorschau X: Länge wie X zählt und Kosten", v["laenge"] == len("Live auf Twitch und Kick: Mein Titel ") + 23 and v["kosten"] == 0.2)
v = api("vorschau", "discord", None)
pruefe("Vorschau Discord mit gespeicherter Vorlage und Ping", "Mein Titel" in v["text"] and v["ping"])
v = api("vorschau", "discord", "Hallo", {"titel": ""})
pruefe("Vorschau mit ungespeichertem Text", v["text"] == "Hallo")

# Bilder
def png(farbe=(200, 0, 0), groesse=(300, 200)):
    b = io.BytesIO(); Image.new("RGB", groesse, farbe).save(b, "PNG"); return "data:image/png;base64," + base64.b64encode(b.getvalue()).decode()
r = api("bild_hochladen", "x", png())
pruefe("Bild für X gespeichert (Name nach Inhalt)", r["name"].startswith("x-") and r["name"].endswith(".png") and (DATEN / "bilder" / r["name"]).is_file())
pruefe("Bild steht in den Einstellungen", api("einstellungen")["plattformen"]["x"]["bild"] == r["name"])
pruefe("Bild als Vorschau abrufbar", (api("bild", "x") or "").startswith("data:image/png;base64,"))
pruefe("Text als Bild abgelehnt", "kein Bild" in (api_fehler("bild_hochladen", "x", "data:image/png;base64," + base64.b64encode(b"hallo welt").decode()) or ""))
pruefe("kaputtes base64 abgelehnt", api_fehler("bild_hochladen", "x", "data:image/png;base64,@@@") is not None)
gross = "data:image/png;base64," + base64.b64encode(b"\x89PNG\r\n\x1a\n" + b"0" * (5 * 1024 * 1024 + 10)).decode()
pruefe("über 5 MB für X abgelehnt", "zu groß" in (api_fehler("bild_hochladen", "x", gross) or ""))
api("bild_entfernen", "x"); pruefe("Bild entfernt", api("bild", "x") is None)

# Trockenlauf
netz_leeren(); t = api("trockenlauf")
tp = {x["plattform"]: x for x in t["plattformen"]}
pruefe("Trockenlauf: Discord und X würden posten, Facebook/Instagram (nicht eingerichtet) nicht", tp["discord"]["bereit"] and tp["x"]["bereit"] and not tp["facebook"]["bereit"] and not tp["instagram"]["bereit"], t)
pruefe("Trockenlauf: Texte fertig", "Mein Titel" in t["plattformen"][0]["text"])
pruefe("Trockenlauf sendet nichts", netz() == [], netz())
pruefe("Trockenlauf steht im Verlauf", any(x["art"] == "trockenlauf" for x in api("verlauf", 20)))
api("pause_setzen", "x", True); t = api("trockenlauf")
tp = {x["plattform"]: x for x in t["plattformen"]}
pruefe("Trockenlauf meldet Pause", not tp["x"]["bereit"] and tp["x"]["grund"] == "pausiert")
api("pause_setzen", "x", False)

# Jetzt posten ohne Stream
pruefe("Jetzt posten ohne Stream: Fehlermeldung, nichts gesendet", (api("jetzt_posten", None)["ok"], warten_aufgabe())[1]["ok"] is False and netz() == [])

# Autostart (winreg-Attrappe)
pruefe("Autostart möglich (Attrappe)", api("zustand")["autostart_moeglich"])
pruefe("Autostart an", api("autostart_setzen", True) is True and "--versteckt" in (AUS / "registry.json").read_text())
pruefe("Autostart aus", api("autostart_setzen", False) is False)

# Desktop-Verknüpfung (PowerShell-Attrappe)
pfad = api("verknuepfung_erstellen")
v = json.loads((AUS / "verknuepfung.json").read_text(encoding="utf-8"))
pruefe("Verknüpfung: Pfad auf dem Desktop zurück", pfad.endswith("\\Desktop\\FX OnAir Relay.lnk"), pfad)
pruefe("Verknüpfung: startet die .pyw im Programmordner", v["LP_ARG"].endswith('FX-OnAir-Relay.pyw"') and v["LP_ORDNER"] == str(APP), v)
pruefe("Verknüpfung: eigenes Symbol fx-onair-relay.ico", v["LP_SYMBOL"].endswith("fx-onair-relay.ico") and (APP / "fx-onair-relay.ico").is_file())
pruefe("Verknüpfung: Desktop-Ordner kommt von Windows (auch bei OneDrive)", "GetFolderPath('Desktop')" in v["befehl"] and "WScript.Shell" in v["befehl"])
pruefe("Verknüpfung: ohne --versteckt (Fenster soll aufgehen)", "--versteckt" not in v["LP_ARG"])
schalter("ps-fehler"); f = api_fehler("verknuepfung_erstellen"); schalter("ps-fehler", False)
pruefe("Verknüpfung: Fehler von PowerShell wird klar gemeldet", f and "nicht anlegen" in f and "verweigert" in f, f)
pruefe("Autostart nutzt dieselbe Startlogik (+ --versteckt)", (api("autostart_setzen", True), json.loads((AUS / "registry.json").read_text()))[1] and
       any(w.endswith('FX-OnAir-Relay.pyw" --versteckt') for d in json.loads((AUS / "registry.json").read_text()).values() for w in d.values()))
api("autostart_setzen", False)
(AUS / "verknuepfung.json").unlink()
r = subprocess.run([sys.executable, str(APP / "FX-OnAir-Relay.pyw"), "--verknuepfung"], env=UMGEBUNG, capture_output=True, text=True, timeout=30)
pruefe("--verknuepfung (für die .bat): legt an, gibt den Pfad aus, startet keine zweite App", r.returncode == 0 and "Desktop-Verknüpfung angelegt" in r.stdout and (AUS / "verknuepfung.json").is_file(), r.stdout + r.stderr)
pruefe("erste App läuft danach weiter", api("zustand")["verknuepfung_moeglich"])
pruefe(".bat zum Anlegen liegt im Programmordner", "--verknuepfung" in (APP / "Desktop-Verknuepfung-erstellen.bat").read_text())

# Links nur aus fester Liste
pruefe("unbekannter Link wird nicht geöffnet", api("link_oeffnen", "https://boese.example")["ok"] is False)

# Tresor kaputt
schalter("tresor-kaputt"); z = api("zustand")
pruefe("Tresor-Fehler wird gemeldet, nichts bereit", z["tresor_fehler"] and not any(x["bereit"] for x in z["plattformen"].values()))
schalter("tresor-kaputt", False)

# Keine Geheimnisse
alles = json.dumps([api("zustand"), api("einstellungen"), api("protokoll", 0), api("verlauf", 500)], ensure_ascii=False)
pruefe("„GEHEIM“ in keiner API-Antwort", "GEHEIM" not in alles)
pruefe("„GEHEIM“ in keiner Datei der App-Daten", not geheim_suchen(), geheim_suchen())
pruefe("kein Netzzugriff auf unbekannte Adressen", not any("GESPERRT" in l for l in netz()))
# Link-Liste des Tutorials (app/tutorial/links.md) ist vollständig in LINKS übernommen
import re as _re
_lm = APP / "tutorial" / "links.md"
if _lm.exists():
    _soll = dict(_re.findall(r"^- ([a-z0-9-]+): (https://\S+)$", _lm.read_text(encoding="utf-8"), _re.M))
    sys.path.insert(0, str(APP)); from livepost import api as _api_mod
    pruefe("alle Links aus app/tutorial/links.md stehen mit gleicher Adresse in LINKS", _soll and all(_api_mod.LINKS.get(k) == v for k, v in _soll.items()),
           {k: v for k, v in _soll.items() if _api_mod.LINKS.get(k) != v})
    pruefe("alle Links nur https://", all(v.startswith("https://") for v in _api_mod.LINKS.values()))
# Verlauf und Protokoll löschen (Knopf in den Einstellungen) + tägliche Pflege
pruefe("vorher: Verlauf und Protokoll-Datei vorhanden", api("verlauf", 5) and list((DATEN / "protokolle").glob("*.log")))
r = api("taeglich_pflegen"); pruefe("tägliche Pflege ohne YouTube: nichts Junges gelöscht", r["verlauf"] == 0 and r["protokoll_dateien"] == 0 and api("verlauf", 5), r)
api("verlauf_protokoll_loeschen")
pruefe("Verlauf gelöscht", api("verlauf", 50) == [])
pruefe("Protokoll im Fenster nur noch mit der Löschmeldung", [z["t"] for z in api("protokoll", 0)] == ["Verlauf und Protokoll gelöscht (Knopf in den Einstellungen)."], api("protokoll", 0))
pruefe("Protokoll-Dateien gelöscht (neu nur die Löschmeldung)", all("Verlauf und Protokoll gelöscht" in p.read_text(encoding="utf-8") and len(p.read_text(encoding="utf-8").splitlines()) == 1
       for p in (DATEN / "protokolle").glob("*.log")))
# 0.12.0: Übersicht zeigt nur gewählte Verbindungen (Einstiegsfragen) plus Eingerichtetes
z0 = api("zustand")
_ein0 = [p for p in ("discord", "x", "facebook", "instagram") if z0["plattformen"][p]["zugang"] or z0["plattformen"][p]["an"]]
pruefe("0.13 ohne Einstiegsfragen: nur Eingerichtetes/Eingeschaltetes", z0["anzeigen"]["plattformen"] == _ein0
       and "youtube" not in z0["anzeigen"]["quellen"] and "kick" not in z0["anzeigen"]["quellen"], (z0["anzeigen"], _ein0))
_ts = api("tutorial_stand")
pruefe("0.13 ohne Einstiegsfragen: Einrichtung nur eingerichtete Karten (+ Kanal, Einschalten), Tutorial ohne Plan",
       _ts["plan"] == [] and "youtube" not in _ts["karten"] and "kick" not in _ts["karten"] and (not _ts["karten"] or {"stream", "an"} <= set(_ts["karten"])), _ts["karten"])
api("tutorial_antworten", {"programm": "anderes", "streamen": ["kick"], "posten": ["instagram"]}, "start")
z1 = api("zustand"); an = z1["anzeigen"]
ein_p = [p for p in ("discord", "x", "facebook", "instagram") if z1["plattformen"][p]["zugang"] or z1["plattformen"][p]["an"] or p == "instagram"]
pruefe("mit Antworten: Kick dabei, YouTube nur wenn eingerichtet, Plattformen = gewählt + eingerichtet", "kick" in an["quellen"]
       and ("youtube" in an["quellen"]) == bool(z1["youtube"]["angemeldet"] or z1["youtube"]["client_id"] or z1["youtube"]["unvollstaendig"])
       and an["plattformen"] == ein_p, (an, ein_p))
fertig()
