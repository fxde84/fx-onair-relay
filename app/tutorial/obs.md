---
baustein: obs
titel: OBS Studio
geprueft: 2026-11-27
quellen:
  - https://obsproject.com/kb/remote-control-guide
---

## Schritt: obs-websocket
titel: In OBS den WebSocket-Server einschalten
abschnitt: Live-Erkennung über OBS
ueberspringen_wenn: programm=streamlabs | programm=meld | programm=xsplit | programm=prism | programm=vmix | programm=browser | programm=konsole | programm=handy | programm=anderes
kontrollpunkt: –
begriffe: obs-websocket
hinweis: sicherheit
bild: obs-websocket

### Was machst du gerade?
Du schaltest in OBS Studio den eingebauten **WebSocket-Server** ein und kopierst sein Passwort.

### Warum brauchst du das?
Über den WebSocket-Server sagt OBS anderen Programmen Bescheid, was gerade passiert – zum Beispiel „Stream gestartet“. So merkt FX OnAir Relay **sofort**, dass du live gehst – egal ob auf Twitch, YouTube oder Kick, und auch beim Multistreaming.

Das Passwort verhindert, dass fremde Programme OBS fernsteuern. Lass es eingeschaltet.

### So geht's
1. OBS Studio öffnen → Menü **„Werkzeuge“** → **„WebSocket-Servereinstellungen“**.
2. Häkchen bei **„WebSocket-Server aktivieren“** setzen.
3. Der **Server-Port** bleibt **4455**. **„Authentifizierung aktivieren“** angehakt lassen.
4. **„Übernehmen“**.
5. **Achtung, bevor du weiterklickst:** Das nächste Fenster zeigt das Passwort und einen **QR-Code**, der es enthält. Wenn du gerade streamst oder deinen Bildschirm teilst: erst aufhören.
6. **„Verbindungsinformationen anzeigen“** → beim **Server-Passwort** auf **„Kopieren“**.

### Woran erkenne ich, dass ich das schon habe?
In den WebSocket-Servereinstellungen ist „WebSocket-Server aktivieren“ angehakt.

### Typische Fehler
- **Menüpunkt fehlt:** Deine OBS-Version ist zu alt (der WebSocket ist erst ab OBS 28 eingebaut). OBS aktualisieren.
- **„Verbindungsinformationen anzeigen“ tut nichts:** OBS einmal neu starten.
- **Sieht bei dir anders aus?** Auf Englisch: „Tools“ → „WebSocket Server Settings“ → „Enable WebSocket server“ → „Show Connect Info“.

## Schritt: obs-in-app
titel: OBS in der App verbinden und testen
abschnitt: Live-Erkennung über OBS
ueberspringen_wenn: programm=streamlabs | programm=meld | programm=xsplit | programm=prism | programm=vmix | programm=browser | programm=konsole | programm=handy | programm=anderes
kontrollpunkt: testen:obs
begriffe: test-knopf

### Was machst du gerade?
Du trägst das OBS-Passwort in die App ein und prüfst die Verbindung.

### Warum brauchst du das?
Erst mit dem Passwort darf FX OnAir Relay mit OBS sprechen. Sie hört dabei nur zu („Stream gestartet“, „Stream beendet“) und verändert in OBS nichts.

### So geht's
Unten auf **„Karte öffnen“** klicken – links öffnet sich die Karte **„OBS verbinden“**.

1. **Adresse** `127.0.0.1` und **Port** `4455` so lassen, wenn OBS auf demselben PC läuft.
2. **Server-Passwort** einfügen → **„Speichern“**.
3. OBS muss geöffnet sein → **„Verbindung testen“**.

### Woran erkenne ich, dass ich das schon habe?
Die Karte „OBS verbinden“ zeigt **„verbunden“**. In der Übersicht steht im Kasten „Status“ bei der Live-Erkennung **OBS** mit grünem Punkt „verbunden mit OBS …“.

### Typische Fehler
- **„Passwort stimmt nicht“:** In OBS neu kopieren – auf Leerzeichen achten.
- **„Keine Verbindung“:** OBS ist geschlossen, der WebSocket-Server ist aus, oder ein anderes Programm belegt den Port 4455.
- **OBS läuft auf einem anderen PC:** Statt `127.0.0.1` die Adresse des **Streaming-PCs in deinem Heimnetz** eintragen (steht bei „Verbindungsinformationen anzeigen“ als Server-IP, meist `192.168.…`).

## Schritt: obs-anderes
titel: Du streamst ohne OBS – so erkennt die App deinen Stream
abschnitt: Live-Erkennung ohne OBS
ueberspringen_wenn: programm=obs
kontrollpunkt: –

### Was machst du gerade?
Du erfährst, wie die App deinen Stream-Start ohne OBS bemerkt.

### Warum brauchst du das?
Ohne OBS fragt die App direkt bei **Twitch, YouTube oder Kick** nach. Dafür musst du **mindestens eine** dieser Plattformen einrichten – die passenden Bausteine zeigt dir das Tutorial anhand deiner Antwort „Wo streamst du?“.

Unterschied zu OBS: Twitch meldet den Start nach Sekunden bis etwa einer Minute. YouTube und Kick werden regelmäßig abgefragt (Standard: jede Minute) – der Post kommt also etwas später.

### So geht's
1. Prüfe, dass bei „Wo streamst du?“ deine Plattform(en) angekreuzt sind.
2. Richte bei Twitch, YouTube bzw. Kick jeweils **„Live-Start erkennen“** ein.
3. Nutzt du **kein OBS**: In der App unter **„Einstellungen“ → „Programm“** das Häkchen **„Live-Erkennung über OBS eingeschaltet“** entfernen. Sonst wartet die App weiter auf OBS und meldet die Einrichtung als unvollständig.

### Woran erkenne ich, dass ich das schon habe?
Bei mindestens einer Plattform ist „Live-Start und -Ende erkennen“ eingeschaltet, und – ohne OBS – die OBS-Erkennung ist ausgeschaltet.

### Typische Fehler
- **Keine Plattform eingerichtet:** Dann bemerkt die App deinen Stream nie und postet nicht.
