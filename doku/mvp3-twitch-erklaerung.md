# MVP 3a erklärt: Twitch

Stand: 24.11.2026 (Version 0.3.0). Gebaut und mit Attrappen getestet. Gegen das echte Twitch noch nicht ausprobiert. Die Schnittstellen wurden am 24.11. auf dev.twitch.tv nachgelesen.

## Was Twitch der App bringt
1. **Titel und Kategorie automatisch:** Beim Posten holt die App den aktuellen Titel und die Kategorie deines Kanals. Damit füllt sie `{titel}` und `{spiel}`. Die Felder unter „Nächster Stream“ gelten nur noch, wenn Twitch nichts liefert.
2. **Live-Erkennung ohne OBS:** Twitch meldet „stream.online“ und „stream.offline“ sofort an die App. Das hilft, wenn die App nicht auf dem Streaming-PC läuft oder OBS gerade nicht verbunden ist.
3. **Zusammen mit OBS:** OBS bleibt maßgeblich. Meldet Twitch kurz nach OBS denselben Start, steht im Protokoll „Twitch bestätigt den Live-Start (kein zweiter Post)“. Meldet Twitch das Ende, solange OBS verbunden ist, entscheidet OBS.

## Einrichtung (einmalig)
1. **dev.twitch.tv/console** → „Anwendung registrieren“.
2. Name z. B. „FXDE84 Live-Posting“, OAuth-Umleitungs-URL `http://localhost` (Pflichtfeld, wird nicht benutzt), Kategorie „Application Integration“, **Client-Typ „Öffentlich“**.
3. „Verwalten“ → **Client-ID** kopieren und in der App einfügen. Die Client-ID ist nicht geheim. Ein Client-Secret gibt es bei „Öffentlich“ nicht und braucht es auch nicht.
4. **Mit Twitch anmelden** → Die App zeigt einen Code (z. B. ABCD-EFGH) → „twitch.tv/activate öffnen“ → Code eingeben → zustimmen. Die App merkt das von selbst.
5. Häkchen „Live-Start und -Ende auch über Twitch erkennen“ und „Titel und Kategorie von Twitch holen“ (beide sind Standard).

## Sicherheit
- **Keine Rechte:** Die App fragt bei Twitch keine Berechtigungen an. Sie liest nur, was ohnehin öffentlich ist: Titel, Kategorie, ob du live bist.
- Die Anmeldung (Access-Token, ca. 4 Stunden gültig, und Refresh-Token) liegt in der Windows-Anmeldeinformationsverwaltung. Die Oberfläche sieht sie nie.
- Die App prüft die Anmeldung stündlich, wie Twitch es verlangt, und erneuert sie bei Bedarf. Ein Refresh-Token gilt nur einmal: Die App speichert sofort das neue.
- **Bei öffentlichen Clients läuft der Refresh-Token nach 30 Tagen ab.** Danach steht in der Übersicht „Anmeldung abgelaufen – bitte neu anmelden“. Neu anmelden dauert eine Minute. Bis dahin gelten die eigenen Titel/Spiel-Felder, und OBS erkennt weiter.
- **Abmelden** löscht die Anmeldung und widerruft sie bei Twitch.

## Wie die Live-Erkennung technisch läuft
- Die App hält eine WebSocket-Verbindung zu `eventsub.wss.twitch.tv`. Twitch schickt eine Begrüßung mit Sitzungs-ID. Innerhalb von 10 Sekunden abonniert die App `stream.online` und `stream.offline` für deinen Kanal.
- Twitch schickt regelmäßig ein **Keepalive**. Bleibt es aus, verbindet die App neu und abonniert neu.
- Bei Wartungen schickt Twitch eine neue Adresse (**session_reconnect**). Die App zieht um, die Abos bleiben.
- Beim Verbinden fragt die App einmal „läuft gerade ein Stream?“. Ein schon laufender Stream wird also erkannt. Dabei gelten dieselben Regeln wie bei OBS: nur einmal pro Stream, „zu spät“-Grenze.

## Noch nicht geprüft (echtes Twitch)
- ob Twitch beim Gerätecode **leere Rechte** annimmt (die App sendet `scopes=` leer). Falls nicht, kommt beim Anmelden eine Fehlermeldung, und ich ergänze ein harmloses Recht.
- Verzögerung zwischen deinem Live-Start und der Twitch-Meldung (laut Erfahrung Sekunden bis etwa eine Minute; OBS ist schneller).

## Begriffe
- **Device Code Flow (Gerätecode):** Anmeldung ohne eigenen Server. Die App zeigt einen Code, du bestätigst im Browser.
- **Öffentlicher Client (Public):** Twitch-Anwendung ohne Geheimnis, gedacht für Programme auf dem eigenen PC.
- **EventSub:** Twitchs Benachrichtigungen über Ereignisse, hier per WebSocket.
- **Access-/Refresh-Token:** kurzlebiger Zugangsschein bzw. Schein zum Erneuern.
- **Helix:** Twitchs Haupt-Schnittstelle (`api.twitch.tv/helix`). Die App nutzt nur Kanal-Infos, Stream-Stand und das Anlegen der Abos.
