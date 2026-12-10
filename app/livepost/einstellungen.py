"""Einstellungen als JSON in den App-Daten. Fehlende Werte kommen aus STANDARD (auch nach Updates mit neuen Feldern)."""
import copy, json, os, threading
from . import pfade

PLATTFORMEN = ("discord", "x", "facebook", "instagram")   # Reihenfolge = Reihenfolge beim Posten
NAMEN = {"discord": "Discord", "x": "X", "obs": "OBS", "twitch": "Twitch", "youtube": "YouTube", "kick": "Kick", "instagram": "Instagram", "facebook": "Facebook"}

STANDARD = {
    "wartezeit": 60,           # Sekunden nach dem Live-Start, bis gepostet wird (Stream soll sicher laufen)
    "neustart_fenster": 20,    # Minuten: startet der Stream innerhalb dieser Zeit nach dem Ende neu, gilt er als derselbe Stream
    "spaet_max": 15,           # Minuten: bemerkt die App einen Stream erst, wenn er schon länger läuft, postet sie nicht mehr
    "pause_vorher": [],        # vom Symbol „Alles pausieren“ gemerkt: Plattformen, die schon vorher einzeln pausiert waren
    "obs": {"an": True, "host": "127.0.0.1", "port": 4455, "geprueft": None},   # „an“ = Live-Erkennung über das Programm (alle Programme)
    # 0.17.0: weitere Streaming-Programme (livepost/programme.py). art "" = aus der Einstiegsfrage „Womit gehst du live?“, sonst OBS
    "programm": {"art": ""},
    "prism": {"host": "127.0.0.1", "port": 4455, "geprueft": None},
    "streamlabs": {"host": "127.0.0.1", "port": 59650, "geprueft": None},
    "meld": {"host": "127.0.0.1", "port": 13376, "geprueft": None},
    "vmix": {"host": "127.0.0.1", "port": 8099, "geprueft": None},
    "stream": {
        "kanal": "",                                   # dein Name, z. B. FXDE84
        "titel": "",                                   # Titel des nächsten Streams ({titel})
        "spiel": "",                                   # Spiel/Kategorie ({spiel})
        "plattformen": ["twitch"],                     # wo du streamst ({plattform})
        "links": {"twitch": "", "youtube": "", "kick": ""},
        "hauptlink": "twitch",                         # {link}
    },
    "plattformen": {
        "discord": {"an": False, "pause": False, "geprueft": None, "rolle": "", "ping": True, "bild": "",
                    "ziel": "1",       # Discord-Kanal (Ziel) für die Live-Meldung; Ziel „1“ = Hauptkanal (geprueft oben gilt für ihn)
                    "karte": False,    # als Embed-Nachricht senden (0.12.0)
                    "nachricht": None,       # Embed-Design (0.13.0, discord.nachricht_pruefen); None = Standard (discord.standard)
                    "ende_nachricht": None,  # Embed-Design „Nach dem Stream“; None = Kopie des Live-Designs, grau (discord.standard_ende)
                    "ende_aendern": False,   # nach dem Stream-Ende die Nachricht ändern (erst nach dem Neustart-Fenster, ohne Ping)
                    "ende_text": "⚫ **{kanal} war live** – {titel}\n🎮 {spiel} · {dauer}\n📼 Aufzeichnung: {link}",
                    "varianten": [], "text": "🔴 **{kanal} ist jetzt live!**\n{titel}\n🎮 {spiel}\n👉 {link}"},
        "x":       {"an": False, "pause": False, "geprueft": None, "bild": "",
                    "varianten": [], "text": "🔴 Ich bin jetzt live auf {plattform}!\n{titel} – {spiel}\n\n{link}"},
        "facebook": {"an": False, "pause": False, "geprueft": None, "bild": "",
                     "varianten": [], "text": "🔴 Jetzt live auf {plattform}!\n{titel}\n🎮 {spiel}\n\n👉 {link}"},
        "instagram": {"an": False, "pause": False, "geprueft": None, "bild": "",
                      "varianten": [], "text": "🔴 Jetzt live auf {plattform}!\n{titel}\n🎮 {spiel}\n\nLink in der Bio 🔗"},
    },
    "twitch": {"an": False, "client_id": "", "login": "", "user_id": "", "geprueft": None,
               "erkennung": True,      # Live-Start/-Ende auch über Twitch erkennen (EventSub)
               "titel_spiel": True},   # {titel} und {spiel} beim Posten von Twitch holen
    "youtube": {"an": False, "client_id": "", "kanal_id": "", "kanal_name": "", "handle": "", "geprueft": None,
                "erkennung": True,     # Live-Start/-Ende durch Nachfragen erkennen
                "titel": True,         # {titel} beim Posten vom laufenden YouTube-Stream holen
                "intervall": 60,       # Sekunden zwischen zwei Abfragen (30–600; 1 Abfrage = 1 von 10.000 Einheiten am Tag)
                "videos": False,       # neue Videos, Shorts und Premieren erkennen (Uploads-Listen, siehe videos.py)
                "video_intervall": 300},  # Sekunden zwischen zwei Video-Abfragen (120–3600; je Abfrage 2–3 Einheiten)
    "kick": {"an": False, "client_id": "", "slug": "", "user_id": "", "geprueft": None,
             "erkennung": True, "titel_spiel": True, "intervall": 60},
    # Weitere Discord-Kanäle (Ziele). „1“ ist immer der Hauptkanal (Webhook im Tresor unter discord.webhook).
    "discord_ziele": {"1": {"name": "Hauptkanal"}},
    # Meldungen außer dem Live-Start: wohin (an je Plattform, Standard alles aus), Texte, Discord-Kanal und -Rolle
    "meldungen": {
        "video": {"plattformen": {"discord": False, "x": False, "facebook": False, "instagram": False},
                  "discord_ziel": "1", "rolle": "", "ping": False, "karte": False, "nachricht": None,
                  "varianten": {"discord": [], "x": [], "facebook": [], "instagram": []},
                  "texte": {"discord": "🎬 **Neues Video von {kanal}!**\n{titel}\n👉 {link}",
                            "x": "🎬 Neues Video: {titel}\n\n{link}",
                            "facebook": "🎬 Neues Video ist online!\n{titel}\n\n👉 {link}",
                            "instagram": "🎬 Neues Video ist online!\n{titel}\n\nLink in der Bio 🔗"}},
        "short": {"plattformen": {"discord": False, "x": False, "facebook": False, "instagram": False},
                  "discord_ziel": "1", "rolle": "", "ping": False, "karte": False, "nachricht": None,
                  "varianten": {"discord": [], "x": [], "facebook": [], "instagram": []},
                  "texte": {"discord": "📱 **Neuer Short von {kanal}!**\n{titel}\n👉 {link}",
                            "x": "📱 Neuer Short: {titel}\n\n{link}",
                            "facebook": "📱 Neuer Short!\n{titel}\n\n👉 {link}",
                            "instagram": "📱 Neuer Short ist online!\n{titel}\n\nLink in der Bio 🔗"}},
        "premiere": {"plattformen": {"discord": False, "x": False, "facebook": False, "instagram": False},
                     "discord_ziel": "1", "rolle": "", "ping": False, "karte": False, "nachricht": None,
                  "varianten": {"discord": [], "x": [], "facebook": [], "instagram": []},
                     "texte": {"discord": "🎞️ **Premiere bei {kanal} – jetzt gemeinsam schauen!**\n{titel}\n👉 {link}",
                               "x": "🎞️ Premiere läuft: {titel}\nJetzt mitschauen und im Chat dabei sein!\n\n{link}",
                               "facebook": "🎞️ Premiere läuft jetzt!\n{titel}\n\nSchau mit und schreib im Chat 👉 {link}",
                               "instagram": "🎞️ Premiere läuft jetzt auf YouTube!\n{titel}\n\nLink in der Bio 🔗"}},
    },
    # in_leiste: Fenster schließen = weiter im Hintergrund; navigation: oben | seite (0.13.0), seite_zu = nur Symbole; thema: system | hell | dunkel (0.14.0)
    "fenster": {"in_leiste": True, "navigation": "oben", "seite_zu": False, "thema": "system"},
    "updates": {"pruefen": True},
    "benachrichtigung": {"fehler": True, "erfolg": False},   # Windows-Benachrichtigung nach einer Post-Runde (0.12.0, hinweis.py)     # einmal täglich bei GitHub nach einer neuen Version fragen (updates.py)
    "zuletzt_variante": {},           # Textvarianten: zuletzt benutzte Nummer je Meldung und Plattform, z. B. {"live:discord": 2}
    "emoji": {"zuletzt": [], "hautfarbe": 0},   # Emoji-Auswahl der Vorlagen: zuletzt benutzt (höchstens 24), Hautfarbe 0–5
    "version_gesehen": "",            # Version beim letzten Start – für „Neu in dieser Version“
    # Einrichtungs-Tutorial (tutorial.py) – keine Geheimnisse; Formularwerte sind persönliche Angaben, nie ins Protokoll
    # willkommen_gesehen/uebersprungen: Startlogik des Einstiegs-Assistenten (0.15.0); aus = Schalter „Einrichtungs-Tutorial“ (umgekehrt);
    # zu = Inhalt eingeklappt, Plattform-Leiste bleibt (Wunsch 40, 0.19.2) – unabhängig von aus, keine Rolle für start_ziel()
    "tutorial": {"antworten": {}, "willkommen_gesehen": False, "uebersprungen": False, "aus": False, "zu": False, "aktiv": "", "stelle": {}, "erledigt": {},
                 "formular": {}, "formular_ok": {}, "seite": {"url": "", "geprueft": ""}},
}
STREAM_PLATTFORMEN = {"twitch": "Twitch", "youtube": "YouTube", "kick": "Kick"}
ARTEN = {"live": "Live-Start", "video": "Neues Video", "short": "Neuer Short", "premiere": "Premiere"}   # Meldungsarten
VIDEO_ARTEN = ("video", "short", "premiere")   # Meldungen aus videos.py (eigene Schalter je Plattform unter „meldungen“)

_lock = threading.RLock()

def _mischen(standard, wert):
    if isinstance(standard, dict):
        aus = {}
        wert = wert if isinstance(wert, dict) else {}
        for k, v in standard.items(): aus[k] = _mischen(v, wert.get(k))
        for k, v in wert.items():
            if k not in aus: aus[k] = v
        return aus
    if wert is None: return copy.deepcopy(standard)
    if isinstance(standard, bool): return bool(wert)
    if isinstance(standard, int) and not isinstance(wert, bool):
        try: return int(wert)
        except (TypeError, ValueError): return standard
    if isinstance(standard, list): return wert if isinstance(wert, list) else copy.deepcopy(standard)
    if isinstance(standard, str): return wert if isinstance(wert, str) else standard
    return wert

def lesen():
    with _lock:
        try: roh = json.loads(pfade.EINST.read_text(encoding="utf-8-sig"))
        except (OSError, ValueError): roh = {}
        if isinstance(roh, dict) and roh:
            # 0.15.0: Datei aus einer älteren Version (ohne den Wert) = bestehender Nutzer → kein Willkommen.
            # Neue Dateien enthalten den Wert immer, weil schreiben() alles schreibt. popup_weg wird nicht zu „übersprungen“.
            tut = roh.get("tutorial") if isinstance(roh.get("tutorial"), dict) else {}
            if "willkommen_gesehen" not in tut: roh = {**roh, "tutorial": {**tut, "willkommen_gesehen": True}}
        d = _mischen(STANDARD, roh)
        d["tutorial"].pop("popup_weg", None)   # bis 0.14.0: „Später“ im alten Fragen-Pop-up
        return d

def schreiben(d):
    with _lock:
        pfade.anlegen()
        tmp = pfade.EINST.with_suffix(".tmp")
        tmp.write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        os.replace(tmp, pfade.EINST)

def aendern(f):
    """f(d) ändert d; wird gespeichert und zurückgegeben (unter Sperre, damit sich zwei Änderungen nicht überschreiben)."""
    with _lock:
        d = lesen(); f(d); schreiben(d); return d


def alles_pausieren(an):
    """„Alles pausieren“ (Symbol neben der Uhr): an=True pausiert alle Plattformen und merkt, welche schon vorher einzeln
    pausiert waren; an=False hebt die Pause auf und stellt diese Einzelpausen wieder her.
    Rückgabe: Liste der Plattformen, die pausiert bleiben."""
    bleibt = []
    def f(d):
        pl = d["plattformen"]
        if an:
            if not all(pl[p]["pause"] for p in PLATTFORMEN):   # schon alles pausiert = Merkliste nicht überschreiben
                d["pause_vorher"] = [p for p in PLATTFORMEN if pl[p]["pause"]]
            for p in PLATTFORMEN: pl[p]["pause"] = True
        else:
            vorher = [p for p in (d.get("pause_vorher") or []) if p in PLATTFORMEN]
            for p in PLATTFORMEN: pl[p]["pause"] = p in vorher
            bleibt.extend(vorher); d["pause_vorher"] = []
    aendern(f)
    return bleibt
