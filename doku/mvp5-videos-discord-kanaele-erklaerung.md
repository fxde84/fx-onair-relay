# Version 0.5.0 erklärt: Discord-Kanäle je Meldung, neue YouTube-Videos und Shorts

Stand: 26.11.2026. Gebaut und mit Attrappen getestet (89 neue Prüfungen, insgesamt 514). Gegen echtes YouTube und Discord noch nicht ausprobiert.

## Entscheidungen des Nutzers (26.11.)
- **Shorts kommen mit rein.** Die App ist auch für andere Streamer gedacht.
- **Discord: mehrere Kanäle.** Je Meldung einstellbar, wohin sie geht. Es soll einfach einzurichten und nachvollziehbar sein, weil viele Server Live-Ankündigungen und Social Media/Videos trennen.
- Bei Videos ist **zuerst nichts eingeschaltet**. Jede Plattform schaltest du einzeln ein, nur mit getestetem Zugang und mit Rückfrage. So gilt es für die ganze App: nie posten ohne deine ausdrückliche Einstellung.

## Die drei Meldungen
| Meldung | Auslöser | Texte | Discord-Kanal |
|---|---|---|---|
| **Live-Start** | OBS, Twitch, YouTube, Kick (wie bisher) | Vorlagen → Live-Start | Einrichtung → 2 → Zuordnung |
| **Neues Video** | neues öffentliches YouTube-Video | Vorlagen → Neues Video | Einrichtung → 2 → Zuordnung |
| **Neuer Short** | neuer öffentlicher YouTube-Short | Vorlagen → Neuer Short | Einrichtung → 2 → Zuordnung |

Für alle drei gelten gleich: **Pause** je Plattform, **Zugangstest**, **„So würde gepostet“**, Protokoll und Verlauf.

## Discord: mehrere Kanäle (Ziele)
- Jeder Discord-Kanal bekommt in Discord einen eigenen **Webhook**. In der App gibst du ihm einen **Namen** (z. B. „Neue Videos“).
- **Hauptkanal** = der bisherige Webhook. Er bleibt immer da: umbenennen ja, löschen nein. Nach dem Update von 0.4.0 geht alles wie vorher in ihn.
- **Weitere Kanäle:** Name + Webhook-URL → **Kanal hinzufügen** → **Testen**. Der Test liest nur den Namen des Webhooks, gepostet wird nichts. Ein ungetesteter Kanal wird nicht benutzt.
- **Zuordnung:** „Welche Meldung geht in welchen Kanal?“ – je Meldung eine Auswahlliste.
- **Webhook ändern** heißt: der Kanal muss neu getestet werden.
- **Kanal löschen:** Meldungen, die dorthin gingen, gehen danach in den Hauptkanal. Das steht dann auch im Protokoll.
- **Rolle anpingen:** je Meldung eigene Rolle (Vorlagen → Discord). Bei Videos und Shorts ist der Ping zuerst aus.
- Sicherheit: Jede Webhook-Adresse liegt nur in der Windows-Anmeldeinformationsverwaltung (`discord.webhook` = Hauptkanal, `discord.webhook-2`, `-3` … = weitere). Die Oberfläche sieht nur Name und „vorhanden/getestet“.

## Neue Videos und Shorts – wie die App sie findet
1. Jeder YouTube-Kanal hat automatische Listen: **`UULF…`** = nur normale Videos, **`UUSH…`** = nur Shorts. Gebildet werden sie aus der Kanal-ID, bei der „UC“ ersetzt wird.
2. Die App fragt beide Listen ab, Standard alle **5 Minuten** (einstellbar 120–3600 s), mit deiner YouTube-Anmeldung (nur Lese-Recht).
3. Für Einträge, die sie noch nicht kennt, holt sie einmal die **Details**: öffentlich? fertig verarbeitet? Stream oder Premiere? Veröffentlichungszeit?
4. Kosten im YouTube-Kontingent: 2 Einheiten je Abfrage, dazu 1 für die Details, wenn etwas neu ist. Alle 5 Minuten sind das etwa 600 von 10.000 am Tag. Zusammen mit der Live-Abfrage (jede Minute = 1.440) bleibt viel Luft.

### Regeln, damit nichts Falsches rausgeht
- **Erster Lauf:** Alle vorhandenen Videos werden nur **gemerkt**. Gepostet werden nur danach neu erscheinende. Das gilt auch, wenn du dich mit einem anderen Kanal anmeldest.
- **Nur öffentlich und fertig:** Private, nicht gelistete und geplante Videos sowie Videos, die YouTube noch verarbeitet, **warten**. Sobald sie öffentlich sind, werden sie gemeldet. Den Hinweis dazu gibt es einmal im Protokoll.
- **Keine Stream-Aufzeichnungen und keine Premieren:** Der Stream wurde ja schon als Live-Start angekündigt. Premieren haben bei YouTube dieselben Stream-Daten und lassen sich nicht sicher unterscheiden, darum werden auch sie nicht gemeldet. **Nachtrag 0.6.0:** Premieren werden jetzt als eigene Meldung beim Start gemeldet. Unterschieden wird über die Liste (Premieren stehen in UULF…, Livestreams in UULV…) und die Video-IDs der Live-Erkennung, siehe `doku/premieren-erklaerung.md`.
- **Nicht älter als 24 Stunden:** Lief die App lange nicht, werden alte Uploads nur gemerkt (Hinweis im Protokoll), damit nicht plötzlich ein Schwall alter Posts rausgeht.
- **Nur einmal je Video:** Das Video wird **vor** dem Posten gemerkt und gespeichert (`videos.json` in den App-Daten). Auch ein Neustart der App postet nichts doppelt.
- **„Unklar“** (Netzwerkfehler beim Senden) wird **nie automatisch** wiederholt. In der Übersicht markierst du „ist angekommen“ oder „fehlt“.
- **Fehler** (z. B. Webhook gelöscht) lassen sich in der Übersicht mit **„Nochmal senden“** nachholen, und zwar nur dort, wo es nicht geklappt hat.

### Was gepostet wird
- Platzhalter wie beim Live-Start. `{titel}` = Titel des Videos, `{link}` = `https://youtu.be/<ID>` bzw. bei Shorts `https://www.youtube.com/shorts/<ID>`, `{plattform}` = „YouTube“, `{spiel}` bleibt leer. Neu: **`{beschreibung}`** = erste nicht leere Zeile der Videobeschreibung (höchstens 200 Zeichen).
- **Bilder:**
  - **Instagram** nimmt automatisch das **Vorschaubild** des Videos (große Fassung, sonst die mittlere). Hochgeladen wird es wie bisher über das Facebook-Hilfsbild. Lässt es sich nicht laden, postet nur Instagram nicht.
  - **Discord, X und Facebook** zeigen die Vorschau über den Link.
- Standard-Texte: „🎬 Neues Video von {kanal}! …“ bzw. „📱 Neuer Short von {kanal}! …“. Du änderst sie unter Vorlagen.

## In der Oberfläche
- **Einrichtung → 2 · Discord:** Hauptkanal, weitere Kanäle (Liste mit Stand, Testen, Ändern, Löschen), Zuordnung je Meldung.
- **Einrichtung → 6 · YouTube:** Haken „Neue Videos und Shorts melden“ und Abstand.
- **Einrichtung → 9 · Einschalten:** wie bisher „Beim Live-Start posten“, dazu die Tabelle **„Neue Videos und Shorts posten“** (Plattform × Video/Short).
- **Vorlagen:** oben die **Meldung** wählen, darunter die Plattform. Die Vorschau bei Video/Short nutzt das zuletzt erkannte Video, sonst ein Beispiel.
- **Übersicht:** Karte **„YouTube-Videos und Shorts“** mit den letzten 5 und dem Stand je Plattform. „So würde gepostet“ hat eine Auswahl der Meldung.

## Noch nicht geprüft (echtes YouTube)
- Ob die Listen `UULF…`/`UUSH…` über die API bei jedem Kanal erreichbar sind. Fehlt die Shorts-Liste (Kanal ohne Shorts), behandelt die App das als „leer“.
- Wie schnell ein neues Video in den Listen erscheint.
- Ob YouTube Premieren immer mit Stream-Daten liefert.

## Begriffe
- **Meldung (Meldungsart):** wofür gepostet wird – Live-Start, Neues Video oder Neuer Short.
- **Ziel / Discord-Kanal:** ein Webhook mit Namen. Je Meldung wählst du ein Ziel.
- **Hauptkanal:** das erste Ziel, der bisherige Discord-Webhook.
- **Uploads-Listen `UULF`/`UUSH`:** automatische YouTube-Playlists eines Kanals: nur Videos bzw. nur Shorts.
- **playlistItems.list / videos.list:** YouTube-Abfragen: Einträge einer Liste bzw. Details zu Videos.
- **liveStreamingDetails:** Teil der Video-Details, den nur Streams und Premieren haben.
- **privacyStatus / uploadStatus:** öffentlich/privat/nicht gelistet bzw. Stand der Verarbeitung („processed“ = fertig).
- **Vorschaubild (Thumbnail):** Bild, das YouTube zum Video zeigt (`i.ytimg.com/vi/<ID>/…`).
- **Baseline (erster Lauf):** Liste der schon vorhandenen Videos, die nie gepostet werden.

## Funktionen im Code (für später)
- `livepost/videos.py`: `Videos` (Thread). `einmal()` = eine Abfrage (Listen, Details, Regeln, Merken, Posten). Dazu `alle_posten()`, `nachposten()`, `unklar_klaeren()`, `trockenlauf()`, `beispiel()`, `vorschaubild()`, `werte()`.
- `livepost/ablauf.py`: `bereit(p, e, art)` und `senden(p, text, bild, art, e)` gelten jetzt für alle Meldungen. `ziel_fuer()` und `ziel_geprueft()` sind für die Discord-Kanäle.
- `livepost/tresor.py`: `webhook_lesen/-speichern/-loeschen/-da(ziel)`.
- `livepost/api.py`: `discord_ziel_anlegen/-aendern/-testen/-loeschen`, `einstellungen_speichern({"meldungen": …})`, `vorschau(…, art)`, `trockenlauf(art)`, `video_nachposten`, `video_unklar_klaeren`. Im Zustand neu: `discord_ziele`, `meldungen`, `videos`.
- `livepost/einstellungen.py`: neu `discord_ziele`, `meldungen`, `youtube.videos`, `youtube.video_intervall`, `plattformen.discord.ziel`, `ARTEN`.
- Tests: `tests/test_videos.py`. Attrappen für Uploads, Videodetails und Vorschaubilder in `sitecustomize.py`.
