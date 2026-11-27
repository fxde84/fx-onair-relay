# MVP 1 erklärt: Begriffe und wie die Teile zusammenarbeiten

Stand: 24.11.2026

## Begriffe

- **MVP (Minimum Viable Product):** die kleinste Fassung, die schon echt nützt. Hier: OBS erkennt den Start, die App postet auf Discord und X.
- **OBS-WebSocket v5:** in OBS ab Version 28 eingebaute Schnittstelle (Port 4455). Andere Programme verbinden sich und bekommen Ereignisse. Die App abonniert nur die Gruppe „Outputs“ und **hört nur zu**, sie steuert OBS nie.
- **StreamStateChanged / OBS_WEBSOCKET_OUTPUT_STARTED:** das Ereignis „Stream läuft jetzt“. Es kommt, egal ob du zu Twitch, YouTube oder Kick streamst.
- **GetStreamStatus:** Anfrage beim Verbinden: „Läuft gerade ein Stream, und seit wann?“ Damit erkennt die App einen Stream, der schon lief, bevor sie gestartet wurde.
- **Challenge/Salt (OBS-Anmeldung):** Das Passwort wird nie selbst gesendet. OBS schickt zwei Zufallswerte, die App berechnet daraus mit SHA-256 einen Beweis, dass sie das Passwort kennt.
- **Webhook (Discord):** eine geheime Adresse, über die man in genau einen Kanal posten kann, ohne Bot und ohne Server.
- **allowed_mentions:** Discord-Einstellung, wer angepingt werden darf. Die App erlaubt nur die eingestellte Rolle, nie @everyone, @here oder einzelne Nutzer.
- **OAuth 1.0a (X):** Jede Anfrage an X wird mit deinen vier Schlüsseln **signiert** (HMAC-SHA1). Die Schlüssel selbst gehen nicht über die Leitung.
- **Pay-per-use (X):** Guthaben kaufen, jede Anfrage kostet. Laut docs.x.com (geprüft 24.11.2026): Post 0,015 $, Post mit Link 0,20 $.
- **keyring / Windows-Anmeldeinformationsverwaltung:** der eingebaute Tresor von Windows. Die App legt dort Einträge „FXDE84 Live-Posting“ an.
- **Trockenlauf:** alles wie echt berechnen, aber nichts senden.
- **Attrappe:** Ersatz für einen echten Dienst in den Tests (falsches Discord, falsches X, falsches OBS). So prüfen die Tests alles, ohne je etwas zu posten.

## Aufbau (Ordner `app/livepost/`)

| Datei | Aufgabe |
|---|---|
| `start.py` | Start, eigenes Fenster (pywebview) oder Browser, Doppelstart-Schutz, Symbol neben der Uhr, Fenster schließen = Hintergrund |
| `obs.py` | Wächter: hält die Verbindung zu OBS, verbindet neu (5–30 s), meldet start/stop/„läuft schon“/„getrennt“/„lebt“ |
| `ws.py` | kleiner WebSocket-Client ohne Fremdpakete (auch für Twitch EventSub später, `wss://`) |
| `ablauf.py` | Herzstück: Stream-Sitzung, Wartezeit, „nur einmal pro Stream“, Posten, Trockenlauf, Jetzt posten |
| `vorlagen.py` | Platzhalter füllen, leere Zeilen weg, X-Länge zählen und kürzen, Kosten |
| `discord.py`, `x.py` | Senden und Testen je Plattform (X übernommen aus der Werkzeuge-App) |
| `tresor.py` | Zugangsdaten lesen/schreiben (nur „vorhanden/fehlt“ nach außen) |
| `einstellungen.py` | Einstellungen mit Standardwerten (kaputte Werte werden ersetzt) |
| `protokoll.py` | Protokoll und Verlauf. Alles, was nach Geheimnis aussieht oder aus dem Tresor kommt, wird „[verborgen]“ |
| `api.py` | alles, was die Oberfläche aufrufen darf |
| `bilder.py`, `autostart.py`, `tray.py`, `pfade.py`, `netz.py` | Bilder je Plattform, Registry-Eintrag, Symbol, Ordner, HTTP-Hilfe |

## Wie „nur einmal pro Stream“ funktioniert

Die App merkt sich in `stand.json` die aktuelle **Sitzung**: Startzeit, Ende, was wohin gepostet wurde.
- Neuer Start-Ereignis von OBS → ist das alte Ende (oder das letzte Lebenszeichen, alle 30 s) höchstens „Neustart-Fenster“ Minuten her? Dann dieselbe Sitzung, kein Post.
- App startet neu, OBS sagt „läuft seit 12 Minuten“ → Startzeit passt zur gespeicherten Sitzung → weiter wie bisher, kein Post.
- Bei „unklar“ (Verbindung brach beim Senden ab) wird nie automatisch nochmal gesendet. Du entscheidest.

## Sicherheitsregeln im Code

1. Eine Plattform postet nur, wenn **alle vier** stimmen: Zugang vorhanden, Test erfolgreich, eingeschaltet, nicht pausiert.
2. Neuer oder geänderter Zugang → Test und Schalter werden zurückgesetzt.
3. Die Pause wird direkt vor dem Senden frisch gelesen.
4. Lehnt X das Bild ab, wird nicht ohne Bild gepostet.
5. Nur eine App-Instanz (Port 42084), sonst würde doppelt gepostet.
6. Die Oberfläche läuft nur auf 127.0.0.1 mit Zufallsschlüssel. Links öffnet sie nur aus einer festen Liste.
