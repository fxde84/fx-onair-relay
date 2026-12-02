# Tests von „FXDE84 Live-Posting“

Gedacht für den Chat im Linux-Container. Am PC braucht das niemand.
Es geht nichts wirklich hinaus: Discord, X, OBS, die Windows-Anmeldeinformationsverwaltung (keyring) und die Registry (Autostart) sind Attrappen.

## Ablauf

1. Den Projektordner in den Container holen (per device_stage_files: `app/` und `tests/`), z. B. nach `/mnt/user-data/uploads/Live-Posting/`.
2. Starten:
   ```
   bash /mnt/user-data/uploads/Live-Posting/tests/lauf.sh /mnt/user-data/uploads/Live-Posting
   ```
   Das Skript kopiert `app/` nach `/tmp/lp-test/app`, startet die OBS-Attrappe (Port 4466/4467) und die App im Browser-Modus (Port 8791), dann alle Tests. Dauer etwa 2 bis 3 Minuten.
3. Am Ende steht `ALLES BESTANDEN: n Prüfungen` oder welcher Teil abgebrochen ist.

Pakete im Container: `websockets` (installiert lauf.sh bei Bedarf), `pillow`, `playwright` mit Chromium unter `/opt/pw-browsers`.

## Was wozu gehört

| Datei | Inhalt |
|---|---|
| `lauf.sh` | Reihenfolge, Start von OBS-Attrappe und App, Endergebnis |
| `hilfe.py` | `api()`, `pruefe()`, `warten_bis()`, `obs()` (Attrappe steuern), `netz()` (Mitschrift), `frisch()` (sauberer Zustand), `alles_einrichten()`, `geheim_suchen()` |
| `obs_attrappe.py` | spricht obs-websocket v5 mit dem Paket `websockets` (unabhängig vom Client der App). Steuerung über HTTP: `start`, `stop`, `aktiv?dauer=S`, `trennen`, `beenden`, `passwort?pw=`, `zu?an=1`, `stand` |
| `attrappen_py/sitecustomize.py` | fängt alle Netzanfragen der App ab, Mitschrift `aus/netz.log`. Schalter (Dateien in `aus/`): `discord-404`, `discord-500`, `discord-429`, `x-401`, `x-402`, `x-media-403`, `netz-weg`; Meta (Seite 5550, Instagram 1784): `meta-190`, `fb-190`, `ig-190`, `ig-status-error`, `ig-publish-400`, `fb-delete-fehler`, `meta-368`; Twitch (Client-ID `abcdefghijklmnopqrstuvwxyz0123`, Nutzer fxde84/424242): `twitch-token-abgelaufen`, `twitch-refresh-kaputt`; Google/YouTube (Kanal UCtest123/@fxde84, Zustand in `yt-tokens.json`, live = Datei `yt-live.json` mit `start`, `titel`, `privat`): `yt-abgelehnt`, `yt-token-abgelaufen`, `yt-refresh-kaputt`, `yt-quota`, `yt-api-aus`; Kick (Kanal fxde84/99887766, live = Datei `kick-live.json`): `kick-token-abgelaufen`, `kick-429`; YouTube-Uploads (Datei `yt-uploads.json`: `{"video": [...], "short": [...]}` mit `id`, `published`, `titel`, `beschreibung`, `privacy`, `upload`, `stream`, `lbc`, `lsd` = liveStreamingDetails für Premieren, `geloescht`): `yt-keine-shorts-liste`; Vorschaubilder (i.ytimg.com): `ytimg-404`, `ytimg-kein-maxres`; GitHub Releases (ohne Datei `gh-release.json` = 404, Downloads aus `gh-dateien/<name>`): `gh-500`, `gh-dl-404`. Discord-Posts stehen mit `hook=<Webhook-ID>` im Protokoll |
| `attrappen_py/keyring.py` | Tresor-Attrappe (`aus/tresor.json`), Schalter `aus/tresor-kaputt` |
| `attrappen_py/winreg_attrappe.py` | Registry-Attrappe für Autostart (über `LP_WINREG=winreg_attrappe`; absichtlich nicht `winreg` genannt, sonst stört sie `mimetypes`) |
| `attrappen_py/powershell_attrappe.py` | PowerShell-Attrappe für die Desktop-Verknüpfung (über `LP_POWERSHELL`): schreibt die Werte nach `aus/verknuepfung.json`, Schalter `aus/ps-fehler` |
| `attrappen_py/installer_attrappe.py` | Installer-Attrappe für „Herunterladen und installieren“ (über `LP_UPDATE_STARTER`): installiert nichts, schreibt Pfad und SHA-256 nach `aus/installer.txt` |
| `test_einheiten.py` | Platzhalter, leere Platzhalter, X-Länge/Kürzen/Kosten, Verbergen von Geheimnissen, OBS-Anmeldeformel, Webhook-/Rollen-Prüfung, Bilder, kaputte Einstellungen, Abstand der Abfragen rund um eine Premiere; 0.6.2: abgebrochener Test-Stream → nächster Start ist neuer Stream, verspätete Meldung des alten Streams (mit/ohne OBS), „Alles pausieren“ mit Merkliste; 0.7.0: Empfänger der YouTube-Anmeldung (nur 127.0.0.1, 404/400, Ablauf nach der Wartezeit); 0.7.2: Aufräumen nach 30 Tagen (Protokoll-Dateien, Verlauf, gemerkte Videos, Umstellung alter videos.json), „vergessen“ |
| `test_api.py` | Zugänge speichern/testen, Einschalten nur nach Test, neuer Zugang = neu testen, Pause, Eingabeprüfungen, Vorschau, Bilder, Trockenlauf sendet nichts, Autostart, Tresor-Fehler; 0.6.2: `alles_pausieren` – Einzelpausen bleiben beim Aufheben; 0.7.1: alle Links aus `app/tutorial/links.md` in LINKS, nur https; 0.7.2: tägliche Pflege, „Verlauf und Protokoll löschen“ |
| `test_live.py` | Live-Start → Wartezeit → Posts; Neustart im Fenster, App-Neustart mitten im Stream, Verbindungsabbruch, OBS-Absturz = kein Doppelpost; zu früh beendet; zu spät bemerkt; Pause als letzte Sperre; Jetzt posten; X 402, Discord 500 (unklar, nicht wiederholt), 429; Bild-Anhänge; Rollen-Ping; falsches OBS-Passwort; 0.6.2: echter Stream nach abgebrochenem Test-Stream im Neustart-Fenster wird gepostet |
| `test_einzelstart.py` | Doppelstart-Schutz: zweiter Start holt die erste App nach vorn; kein „ok“ auf den Gruß der Werkzeuge-App oder unvollständige Grüße; Ports 42001/42002/42102 bleiben frei; Nachahmer auf dem Port (antwortet falsch oder schweigt) → App startet trotzdem mit Hinweis |
| `test_meta.py` | MVP 2: Seiten suchen per Token (Tokens bleiben im Programm), von Hand eintragen, Facebook-/Instagram-Test, Bedingungen für Instagram (Bild, Seitenverhältnis, Facebook-Zugang, Facebook-Pause), Facebook mit/ohne Bild, Instagram über unveröffentlichtes Hilfsbild → Container → FINISHED → veröffentlichen → Hilfsbild löschen, Fehler (ERROR, 368, Löschen klappt nicht), Jetzt posten, Oberfläche. 0.6.1: Seite neu wählen – gleiche Seite/gleiches Instagram = nur Schlüssel erneuern (Schalter und Test bleiben), andere Seite = neu und aus, alter Instagram-Zugang einer anderen Seite wird entfernt; Haken „Instagram mit übernehmen“ nur vorausgewählt, wenn Instagram schon eingerichtet ist; Rückmeldung in der Oberfläche; Tutorial-Kontrollpunkte (`kontrollpunkte_stand`) |
| `twitch_attrappe.py` | EventSub-WebSocket-Attrappe (Port 4468, Steuerung 4469: `online`, `offline`, `umzug`, `stumm?an=1`, `trennen`, `stand`); teilt Sitzungen/Abos über Dateien in `aus/` mit der HTTP-Attrappe |
| `test_twitch.py` | MVP 3a: Gerätecode-Anmeldung (pending → Token, ohne Secret/Rechte), Abos, Titel/Kategorie in Vorschau und Posts, Erkennung nur über Twitch, OBS + Twitch ohne Doppelpost, Twitch-Ende bei verbundenem OBS ignoriert, Umzug, fehlende Keepalives, Token erneuern (Refresh einmal verwendbar), Refresh ungültig → „neu anmelden“ ohne Dauerfeuer, Abmelden mit Widerruf, Oberfläche; 0.6.1: Gerätecode nicht im Protokoll; 0.7.2: „Twitch-Zugang ganz entfernen“ |
| `test_quellen.py` | MVP 3b: YouTube-Anmeldung per Gerätecode (nur youtube.readonly), Kanal/Link übernehmen, Nachfragen mit broadcastType=all, Live-Start/-Ende, YouTube-Titel in Posts, privater Stream wird nicht gemeldet, Kontingent = Pause, Token erneuern, Anmeldung abgelaufen ohne Dauerfeuer, Abmelden (Schlüssel bleibt), API nicht aktiviert; Kick mit App-Token (falsches Secret, unbekannter Kanal, Link → Name), Titel/Kategorie, YouTube + Kick gleichzeitig = ein Post, Ende auf einer Plattform bei laufender anderer, Reihenfolge der Quellen, App-Neustart mitten im Stream, 429, Token abgelaufen, Entfernen; Oberfläche; 0.6.1: Google-Gerätecode nicht im Protokoll, Tutorial-Kontrollpunkte YouTube/Kick; 0.7.0: YouTube-Anmeldung im Browser (Rücksprung 127.0.0.1, PKCE S256, state, fremde Antwort abgewiesen, Abbrechen, alte Bestätigung, Anmeldeseite erneut öffnen, Port danach zu); 0.7.1: Hinweistext (Warnseite/„Weiter“), Anmeldung ok + API aus → „unvollständig“, „Testen“ schließt ab; 0.7.2: Pflege liest den YouTube-Kanal neu, „YouTube-Zugang ganz entfernen“ |
| `test_videos.py` | 0.5.0/0.6.0: Update von 0.4.0 (alte Einstellungen), Discord-Kanäle anlegen/testen/umbenennen/Webhook ändern/löschen (Webhook nur im Tresor, Hauptkanal bleibt), Zuordnung Live/Video/Short, Einschalten nur getestet; YouTube-Videos: erster Lauf merkt nur, UULF/UUSH-Listen, Video und Short mit richtigem Kanal/Link/Text, {beschreibung}, Rolle je Meldung, privat/in Verarbeitung/Aufzeichnung/zu alt nicht, später öffentlich dann schon, Pause, Fehler nachsenden, unklar nie wiederholt, Instagram mit Vorschaubild (und ohne), Live-Start weiter im Hauptkanal, Neustart ohne Doppelpost, Trockenlauf/Vorschau je Art; Oberfläche. 0.6.0 Premieren: geplant = vorgemerkt (auch nach Neustart), beim Start gepostet, nur einmal, zu spät (> 30 Min.), nicht öffentlich, gelöscht, Live-Stream mit gleicher ID ist keine Premiere, erster Lauf merkt geplante Premieren vor; Spalte/Vorlage/Zuordnung in der Oberfläche |
| `test_ui.py` | Playwright: Einrichtungs-Assistent komplett, Passwortfelder leeren sich, Einschalten mit Rückfrage, Pause, Trockenlauf, Vorlagen mit Platzhalter-Knöpfen und Vorschau, Bild wählen, Live-Anzeige, Protokoll, Verlauf, Einstellungen, keine Konsolenfehler; 0.7.2: Einstellungen „Daten“ – Hinweis 30 Tage, Löschen mit Rückfrage |
| `test_updates.py` | 0.8.0: Versionen vergleichen, `app/versionen.md` (oberster Eintrag = `pfade.VERSION`, absteigend, bis 0.1.0), SHA256SUMS lesen, „Neu in dieser Version“ (Neuinstallation nein, nach Update ja, nur einmal), Update-Suche (404 = keine, 500/kein Netz = Fehler still, gleich/älter/Vorabversion = aktuell, neuer = neu), nur Downloads aus dem eigenen Release, Download mit Größengrenze und Prüfsumme, Installieren: falsche/fehlende Prüfsumme, 404, nicht während eines Streams, nicht portabel, Erfolg → Installer startet, App beendet sich, alter Installer wird aufgeräumt; Oberfläche: Version oben, Marke „Update“, Fenster „Versionen“ (Esc, Klick daneben), Notizen nur als Text, Haken in den Einstellungen, Installieren mit Rückfrage |

## Regeln

- Neue Funktion = neue Prüfungen (in der passenden Datei oder als neue Testdatei, dann in `lauf.sh` und hier eintragen).
- Echte Zugangsdaten kommen nie in die Tests. Alle Testwerte enthalten „GEHEIM“. `geheim_suchen()` prüft alle Dateien der App-Daten, die Tests prüfen außerdem API-Antworten, Protokoll und Fenster.
- Feste Pfade und Ports: `/tmp/lp-test`, 8791 (App), 4466/4467 (OBS-Attrappe), 4468/4469 (Twitch-EventSub-Attrappe), 42184 (Doppelstart-Schutz im Test).
- `LP_ABFRAGE_SEK=1` (in `hilfe.py`): YouTube/Kick fragen im Test jede Sekunde nach statt alle 30–600 s.
- `LP_UPDATE_ART` (`installiert`/`portabel`/`quelle`) und `LP_UPDATE_STARTER` (Installer-Attrappe) setzt nur `test_updates.py`.
- Unter Windows (z. B. mit einem Code-Assistenten am PC) laufen die Tests so nicht: Sie brauchen bash, `/tmp` und `pkill`. Mit WSL geht es unverändert.


## Browser-Attrappe (ab 0.7.0)
`webbrowser.open` öffnet in den Tests nichts, sondern schreibt `BROWSER <adresse>` nach `netz.log`. Bei der Google-Anmeldeseite
spielt die Attrappe Google nach: Sie merkt sich die Anfrage (`yt-auth.json`) und schickt den „Browser“ an die Rücksprung-Adresse
`http://127.0.0.1:<port>/?code=…&state=…` zurück. Der Token-Abruf prüft PKCE (`GOOGLE PKCE ok/FALSCH`).
Schalter: `yt-browser-still` (Nutzer tut nichts), `yt-abgelehnt` (Abbrechen auf der Google-Seite), `yt-falscher-state`
(zuerst eine fremde Antwort), `yt-code-alt` (Google lehnt den Code ab).
