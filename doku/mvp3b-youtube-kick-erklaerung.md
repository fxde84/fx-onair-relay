# MVP 3b erklärt: YouTube und Kick

Stand: 24.11.2026 (Version 0.4.0). Gebaut und mit Attrappen getestet (75 neue Prüfungen). Gegen das echte YouTube und Kick noch nicht ausprobiert. Die Schnittstellen wurden am 24.11. nachgelesen (developers.google.com, Kick-API).

## Was die beiden bringen
1. **Live-Erkennung ohne OBS:** Die App fragt regelmäßig nach, ob du auf YouTube bzw. Kick live bist (Standard: alle 60 Sekunden).
2. **Titel automatisch:** YouTube liefert den Titel des laufenden Streams für `{titel}`. Kick liefert Titel und Kategorie für `{titel}` und `{spiel}`.
3. **Mehrere Plattformen gleichzeitig:** Wer auf Twitch, YouTube und Kick zugleich streamt, bekommt trotzdem nur **einen** Post. Die erste Plattform, die den Start meldet, startet die Sitzung. Die anderen „bestätigen“ nur.
4. **Ende:** Endet der Stream auf einer Plattform, während er auf einer anderen noch läuft, läuft die Sitzung weiter. Ist OBS verbunden, entscheidet wie bisher OBS.

## Warum „nachfragen“ statt Meldung wie bei Twitch?
- **YouTube** verschickt keine Meldung „Live gestartet“ an Programme. Es bleibt nur Nachfragen.
- **Kick** verschickt Meldungen nur per **Webhook**, also an einen Server mit öffentlicher Adresse im Internet. Den hat die App nicht (Weg a: alles läuft auf deinem PC, kein Server).
- Folge: Die Erkennung ist bis zu einen Abfrage-Abstand später als bei OBS oder Twitch. Mit Wartezeit 60 s und Abstand 60 s wird spätestens etwa 2 Minuten nach dem Start gepostet. Wer OBS nutzt, merkt davon nichts: OBS meldet sofort, YouTube/Kick bestätigen nur.

## Welche Werte woher kommen
Reihenfolge: zuerst die Plattform, deren Link für `{link}` gilt (Einrichtung → Dein Kanal), dann Twitch, YouTube, Kick. Jeder Platzhalter kommt von der ersten Plattform, die ihn liefert. Was keine liefert, kommt aus „Nächster Stream“.
Beispiel: `{link}` = YouTube, YouTube ist live, Kick auch → `{titel}` von YouTube, `{spiel}` von Kick (YouTube liefert keine Kategorie).

## YouTube
### Einrichtung (einmalig, ca. 10 Minuten)
> **Ab Version 0.7.0 anders:** Anmeldung im Browser statt Gerätecode, Google-Projekt im persönlichen Modus, Client-Typ „Desktopanwendung“. Siehe `doku/youtube-browser-anmeldung-0-7-0-erklaerung.md`. Die Schritte unten beschreiben den alten Weg (bis 0.6.2).

1. **console.cloud.google.com** mit dem Google-Konto deines Kanals öffnen → neues Projekt (z. B. „Live-Posting“).
2. **YouTube Data API v3** suchen → **Aktivieren**.
3. **Google Auth Platform** (OAuth-Zustimmungsbildschirm): App-Name, deine E-Mail, Zielgruppe **Extern**. Danach unter **Zielgruppe → „App veröffentlichen“** auf **„In Produktion“** stellen.
   - Warum: Im Status „Testen“ lässt Google jede Anmeldung **nach 7 Tagen** ablaufen.
   - „In Produktion“ heißt hier nicht, dass Google die App prüft. Für deine eigene App (unter 100 Nutzer) ist keine Prüfung nötig. Beim Anmelden steht dann „Google hat diese App nicht überprüft“ → **Erweitert → Weiter zu …**. Das ist normal.
4. **Clients → Client erstellen** → Typ **„Fernseher und Geräte mit begrenzter Eingabe“** (englisch „TVs and Limited Input devices“). Client-ID und Clientschlüssel kopieren.
5. In der App: beide Werte einfügen → **Mit YouTube anmelden** → Code auf **google.com/device** eingeben → Konto bzw. Kanal wählen → zustimmen.

### Sicherheit
- Einziges Recht: **youtube.readonly** („YouTube-Konto ansehen“). Die App kann nichts an deinem Kanal ändern.
- Clientschlüssel, Access-Token (ca. 1 Stunde) und Refresh-Token liegen in der Windows-Anmeldeinformationsverwaltung.
- **Abmelden** widerruft die Anmeldung bei Google und löscht die Tokens. Der Clientschlüssel bleibt, damit du dich ohne neue Eingabe wieder anmelden kannst.
- **Private Streams meldet die App absichtlich nicht.** Ein privater Test-Stream löst also keinen Post aus. Bei „nicht gelistet“ wird gemeldet, denn dafür kann es einen Grund geben.

### Kontingent (Kosten)
- Die YouTube-API ist kostenlos, aber begrenzt: **10.000 Einheiten am Tag** je Google-Projekt. Eine Abfrage kostet 1 Einheit.
- Alle 60 s = 1.440 am Tag, alle 30 s = 2.880. Dazu kommen ein paar Einheiten für Titel und Tests.
- Ist das Kontingent doch verbraucht, pausiert die App 30 Minuten und schreibt das ins Protokoll. Um Mitternacht (Zeit an der US-Westküste) setzt Google es zurück.

### Abfrage-Details
`liveBroadcasts.list` mit `broadcastStatus=active` und `broadcastType=all`. „all“ ist wichtig: Sonst zählt „Jetzt streamen“ (der Standard-Stream in YouTube Studio) nicht mit.
Der `{youtube}`-Link wird bei der Anmeldung auf `https://www.youtube.com/@deinname/live` gesetzt (falls leer). Diese Adresse führt immer zum laufenden Stream.

## Kick
### Einrichtung (einmalig, ca. 3 Minuten)
1. **kick.com** → Einstellungen → **Entwickler** → **App erstellen**. Falls Kick es verlangt: vorher die Zwei-Faktor-Anmeldung einschalten.
2. Name z. B. „FXDE84 Live-Posting“, Weiterleitungs-URL `http://localhost` (Pflichtfeld, wird nicht benutzt), **keine Rechte ankreuzen**.
3. In der App: Client-ID, Client-Secret und deinen Kanalnamen (wie in kick.com/name; ein Link geht auch) → **Speichern** → **Testen**. Nach dem ersten erfolgreichen Test ist Kick an.

### Sicherheit
- Die App meldet sich **nicht mit deinem Kick-Konto** an. Sie holt mit Client-ID und Secret ein **App-Token** und liest damit nur öffentliche Daten deines Kanals.
- Das Client-Secret liegt in der Windows-Anmeldeinformationsverwaltung. Das App-Token (ca. 2 Stunden gültig) liegt nur im Arbeitsspeicher und wird bei Bedarf neu geholt.
- **Entfernen** löscht Client-ID, Secret und Kanal.

### Abfrage-Details
`GET api.kick.com/public/v1/channels?slug=<kanal>` liefert `stream.is_live`, `stream.start_time`, `stream_title` und `category.name`. Bei „zu viele Anfragen“ (429) pausiert die App 2 Minuten.

## Abstand der Abfragen
Einrichtung → YouTube bzw. Kick → „Nachfragen alle … Sekunden“, erlaubt 30 bis 600. Kürzer = schnellere Erkennung, bei YouTube mehr Kontingent.

## Noch nicht geprüft (echte Plattformen)
- YouTube: ob das Anmelden mit einem **Brand-Konto** (Kanal mit eigenem Namen unter deinem Google-Konto) gleich klappt. Bei der Anmeldung den Kanal wählen.
- YouTube: Verzögerung zwischen „Live“ in YouTube Studio und `lifeCycleStatus = live`.
- Kick: ob die öffentliche API Anfragen von Python ohne Probleme annimmt. Kick sitzt hinter Cloudflare, die öffentliche API sollte das aber erlauben.
- Kick: genaue Werte von `start_time` und `stream_title` außerhalb eines Streams.

## Begriffe
- **Polling (Nachfragen):** in festen Abständen fragen „bist du live?“, statt auf eine Meldung zu warten.
- **Webhook:** Die Plattform ruft selbst eine Internet-Adresse auf, wenn etwas passiert. Braucht einen öffentlich erreichbaren Server.
- **Google-Cloud-Projekt:** dein „Konto“ für Google-Schnittstellen. Darin hängen Kontingent, API-Freigaben und Zugangsdaten.
- **OAuth-Client „Fernseher und Geräte mit begrenzter Eingabe“:** Client-Typ, der die Anmeldung per Code erlaubt (wie bei Twitch).
- **Clientschlüssel / Client-Secret:** zweites Merkmal der App neben der Client-ID. Bei diesem Google-Client-Typ technisch nicht wirklich geheim, wird trotzdem im Tresor abgelegt.
- **Scope (Recht):** wofür die Anmeldung gilt. Hier nur „ansehen“.
- **Kontingent (Quota):** Tagesbudget an API-Einheiten.
- **App-Token (Client Credentials):** Zugangsschein für die App selbst, nicht für ein Nutzerkonto. Reicht für öffentliche Daten.
- **Slug:** der Kanalname in der Adresse, z. B. `fxde84` in kick.com/fxde84.
- **lifeCycleStatus:** YouTube-Zustand einer Übertragung (z. B. `live`, `complete`, `testing`). Gezählt werden `live` und `liveStarting`.

## Funktionen im Code (für später)
- `livepost/abfrager.py`: gemeinsamer Nachfrage-Wächter. Erkennt den Wechsel nicht live → live (Start), live → nicht live (Ende) und schickt Lebenszeichen. Fehler ändern den Live-Zustand nicht. Pause bei Kontingent/429, „dauerhaft“ bei abgelaufener Anmeldung (kein Dauerfeuer).
- `livepost/youtube.py`: Gerätecode-Anmeldung, Token erneuern, `kanal_info()`, `live()`, `daten()` (Titel), `Waechter`.
- `livepost/kick.py`: App-Token, `kanal()`, `daten()` (Titel/Kategorie), `Waechter`.
- `livepost/quellen.py`: führt Titel/Kategorie aller Plattformen in der beschriebenen Reihenfolge zusammen.
- `ablauf.py`: neu `weitere_live` – Ende einer Plattform zählt nur, wenn keine andere mehr live ist.
- Tests: `tests/test_quellen.py`, Attrappen für Google und Kick in `tests/attrappen_py/sitecustomize.py`.
