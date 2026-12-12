---
baustein: obs
titel: Programm verbinden
geprueft: 2026-12-12
quellen:
  - https://obsproject.com/kb/remote-control-guide
  - https://stream-labs.github.io/streamlabs-desktop-api-docs/docs/index.html (Settings → Remote Control → QR-Code → Show details, Token)
  - https://docs.streamer.bot/guide/broadcasters/streamlabs-desktop (Port 59650)
  - https://docs.streamer.bot/guide/stream-apps/meld-studio („Allow remote connections“ unter Advanced)
  - doku/technik-an-tutorial-2026-12-12-meld-ohne-schalter.md (am PC geprüft: auf demselben PC geht es ohne den Schalter, Meld Studio 0.10.9.6)
  - https://sdapi01.vmix.com/help/TCPAPI.html (TCP-Port 8099 fest)
  - doku/technik-an-tutorial-2026-12-07-programme.md (Karte „Programm verbinden“, Meldungen, App 0.17.0)
  - doku/tutorial-recherche-programme.md (PRISM-Menü und Meld-Menüpfad noch nicht am PC bestätigt)
---

## Schritt: programm-finden
titel: Welches Programm hast du?
abschnitt: Programm wählen
zeigen_wenn: programm=weiss-nicht
kontrollpunkt: programm:gewaehlt

### Was machst du gerade?
Du findest heraus, mit welchem Programm du streamst, und wählst es in der App aus.

### Warum brauchst du das?
Mit **OBS Studio, Streamlabs Desktop, Meld Studio, PRISM Live Studio** und **vMix** verbindet sich die App direkt und merkt deinen Start in der Sekunde, in der du live gehst. Dafür muss sie wissen, welches davon du benutzt – jedes wird etwas anders verbunden. Solange du nichts gewählt hast, verbindet sie sich mit keinem Programm.

### So geht's
1. Öffne das Programm, in dem du deine Szenen baust und auf „Stream starten“ (oder „Live gehen“) klickst.
2. Schau in die **Titelleiste** oben im Fenster oder unter **„Hilfe“** → **„Über …“**. Dort steht der Name, z. B. „OBS 31.0.0“, „Streamlabs Desktop“, „Meld Studio“, „PRISM Live Studio“ oder „vMix“.
   OBS Studio und Streamlabs Desktop sehen sich ähnlich, sind aber zwei verschiedene Programme.
3. Unten auf **„Karte öffnen“** klicken – links öffnet sich die Karte **„Programm verbinden“**.
4. Dein Programm auswählen. Das Tutorial zeigt dir danach genau die Schritte für dieses Programm.
5. Streamst du im Browser, von der Konsole, vom Handy oder mit einem anderen Programm (z. B. XSplit)? Dann in der Karte **„Nur über Kanal“** wählen. Die App erkennt deinen Start dann über Twitch, YouTube oder Kick.

### Woran erkenne ich, dass ich das schon habe?
Die Karte „Programm verbinden“ zeigt dein Programm statt „Programm noch nicht gewählt“ – oder sie ist verschwunden, weil du „Nur über Kanal“ gewählt hast. Dieser Schritt verschwindet dann ebenfalls.

### Typische Fehler
- **Du benutzt mehrere Programme:** Wähl das, mit dem du meistens live gehst. Du kannst es in der Karte jederzeit wechseln.
- **Dein Programm steht nicht in der Liste:** Dann kann die App sich nicht direkt verbinden – nimm „Nur über Kanal“.
- **Falsch gewählt:** In der Karte „Programm verbinden“ einfach umstellen, oder oben in der Einrichtung mit dem Knopf **„Einrichtung“** die Fragen neu beantworten.

## Schritt: obs-websocket
titel: In OBS den WebSocket-Server einschalten
abschnitt: OBS Studio
zeigen_wenn: programm=obs
kontrollpunkt: –
begriffe: obs-websocket
hinweis: sicherheit

### Was machst du gerade?
Du schaltest in OBS Studio den eingebauten **WebSocket-Server** ein und kopierst sein Passwort.

### Warum brauchst du das?
Über den WebSocket-Server sagt OBS anderen Programmen Bescheid, was gerade passiert – zum Beispiel „Stream gestartet“. So merkt FX OnAir Relay **sofort**, dass du live gehst – egal ob auf Twitch, YouTube oder Kick, und auch beim Multistreaming.

Das Passwort verhindert, dass fremde Programme OBS fernsteuern. Lass es eingeschaltet.

### So geht's
1. OBS Studio öffnen → Menü **„Werkzeuge“** → **„WebSocket-Servereinstellungen“**.
2. Häkchen bei **„WebSocket-Server aktivieren“** setzen.
3. Der **Server-Port** bleibt **4455**. **„Authentifizierung aktivieren“** angehakt lassen.
   [[bild: obs-websocket]]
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
abschnitt: OBS Studio
zeigen_wenn: programm=obs
kontrollpunkt: testen:obs
begriffe: test-knopf

### Was machst du gerade?
Du trägst das OBS-Passwort in die App ein und prüfst die Verbindung.

### Warum brauchst du das?
Erst mit dem Passwort darf FX OnAir Relay mit OBS sprechen. Sie hört dabei nur zu („Stream gestartet“, „Stream beendet“) und verändert in OBS nichts.

### So geht's
Unten auf **„Karte öffnen“** klicken – links öffnet sich die Karte **„Programm verbinden“**.

1. Bei **„Streaming-Programm“** muss **„OBS Studio“** stehen.
2. **Adresse** `127.0.0.1` und **Port** `4455` so lassen, wenn OBS auf demselben PC läuft.
3. **Server-Passwort** einfügen → **„Speichern“**.
4. OBS muss geöffnet sein → **„Verbindung testen“**.

### Woran erkenne ich, dass ich das schon habe?
Die Karte „Programm verbinden“ zeigt **„Verbunden“**. In der Übersicht steht im Kasten „Status“ bei der Live-Erkennung mit grünem Punkt „verbunden mit OBS …“.

### Typische Fehler
- **„Passwort stimmt nicht“:** In OBS neu kopieren – auf Leerzeichen achten.
- **„Keine Verbindung“:** OBS ist geschlossen, der WebSocket-Server ist aus, oder ein anderes Programm belegt den Port 4455.
- **OBS läuft auf einem anderen PC:** Statt `127.0.0.1` die Adresse des **Streaming-PCs in deinem Heimnetz** eintragen (steht bei „Verbindungsinformationen anzeigen“ als Server-IP, meist `192.168.…`).
- **Karte gelb „Getestet, gerade nicht verbunden“:** Der Test hat geklappt, aber OBS läuft gerade nicht. Starte OBS – die App verbindet sich von selbst. Bleibt die Verbindung länger als etwa 30 Sekunden weg, erscheint oben auf der Seite (Übersicht, Einrichtung und Vorlagen) ein gelbes Band „OBS ist nicht verbunden …“; es verschwindet, sobald OBS läuft. Die Zahl am Menüpunkt **„Einrichtung“** zählt das **nicht** als offen – du musst nichts neu einrichten.
- **Gelbes Band mit Fehlertext und „Karte öffnen“** (kommt sofort, nicht erst nach 30 Sekunden)**:** Die Verbindung klappt dauerhaft nicht, z. B. weil das Passwort in OBS geändert wurde. Auf „Karte öffnen“ klicken, das neue Passwort eintragen und erneut testen.


## Schritt: prism-websocket
titel: In PRISM den WebSocket-Server einschalten
abschnitt: PRISM Live Studio
zeigen_wenn: programm=prism
kontrollpunkt: –
begriffe: obs-websocket
hinweis: sicherheit

### Was machst du gerade?
Du schaltest in PRISM Live Studio den **WebSocket-Server** ein und kopierst sein Passwort.

### Warum brauchst du das?
PRISM Live Studio ist auf OBS aufgebaut und hat denselben WebSocket-Server. Über ihn sagt PRISM der App sofort Bescheid, wenn du live gehst – du musst nicht warten, bis Twitch, YouTube oder Kick es melden.

Das Passwort verhindert, dass fremde Programme PRISM fernsteuern. Lass es eingeschaltet.

### So geht's
1. PRISM Live Studio öffnen → Menü **„Werkzeuge“** → **„WebSocket-Servereinstellungen“** (englisch „Tools“ → „WebSocket Server Settings“).
2. Häkchen bei **„WebSocket-Server aktivieren“** setzen, Authentifizierung angehakt lassen → **„Übernehmen“**.
   [[bild: prism-websocket]]
3. **Läuft OBS Studio auf demselben PC auch?** Dann in PRISM einen **anderen Port** eintragen, z. B. **4456** – beide können nicht denselben Port benutzen. Merk dir die Zahl.
4. **Achtung, bevor du weiterklickst:** Das nächste Fenster zeigt das Passwort und einen QR-Code. Wenn du gerade streamst oder deinen Bildschirm teilst: erst aufhören.
5. **„Verbindungsinformationen anzeigen“** → das **Passwort** kopieren.

### Woran erkenne ich, dass ich das schon habe?
In den WebSocket-Servereinstellungen von PRISM ist der Server aktiviert, und du kennst Port und Passwort.

### Typische Fehler
- **Sieht bei dir anders aus?** Das Menü in PRISM ist noch nicht an einem echten PC nachgeprüft. Steht der Punkt nicht unter „Werkzeuge“, schau in den **Einstellungen** von PRISM nach „WebSocket“. Findest du ihn gar nicht, wähle in der Einstiegsfrage „Anderes Programm“ – dann erkennt die App deinen Start über deinen Kanal.

## Schritt: prism-in-app
titel: PRISM in der App verbinden und testen
abschnitt: PRISM Live Studio
zeigen_wenn: programm=prism
kontrollpunkt: testen:obs
begriffe: test-knopf

### Was machst du gerade?
Du trägst Port und Passwort von PRISM in die App ein und prüfst die Verbindung.

### Warum brauchst du das?
Erst mit dem Passwort darf FX OnAir Relay mit PRISM sprechen. Sie hört dabei nur zu („Stream gestartet“, „Stream beendet“) und verändert in PRISM nichts.

### So geht's
Unten auf **„Karte öffnen“** klicken – links öffnet sich die Karte **„Programm verbinden“**.

1. Bei **„Streaming-Programm“** **„PRISM Live Studio“** wählen.
2. **Adresse** `127.0.0.1` lassen. **Port** wie in PRISM (meist `4455`, mit OBS daneben z. B. `4456`).
3. Das **Server-Passwort** einfügen → **„Speichern“**.
4. PRISM muss geöffnet sein → **„Verbindung testen“**.

### Woran erkenne ich, dass ich das schon habe?
Die Karte „Programm verbinden“ zeigt **„Verbunden“**. In der Übersicht steht im Kasten „Status“ bei der Live-Erkennung mit grünem Punkt „verbunden mit PRISM …“.

### Typische Fehler
- **„Das PRISM-WebSocket-Passwort stimmt nicht.“:** In PRISM neu kopieren – auf Leerzeichen achten.
- **„PRISM antwortet nicht …“:** PRISM ist geschlossen, der WebSocket-Server ist aus, oder der Port in der App passt nicht zu dem in PRISM.
- **Die App verbindet sich mit OBS statt mit PRISM:** Beide laufen und benutzen denselben Port. In PRISM einen anderen Port wählen (Schritt davor) und ihn in der App eintragen.
- **Karte gelb „Getestet, gerade nicht verbunden“:** Der Test hat geklappt, aber PRISM läuft gerade nicht. Starte PRISM – die App verbindet sich von selbst. Bleibt die Verbindung länger als etwa 30 Sekunden weg, erscheint oben auf der Seite (Übersicht, Einrichtung und Vorlagen) ein gelbes Band „PRISM ist nicht verbunden …“; es verschwindet, sobald PRISM läuft. Die Zahl am Menüpunkt **„Einrichtung“** zählt das **nicht** als offen – du musst nichts neu einrichten.
- **Gelbes Band mit Fehlertext und „Karte öffnen“** (kommt sofort, nicht erst nach 30 Sekunden)**:** Die Verbindung klappt dauerhaft nicht, z. B. weil das Passwort in PRISM geändert wurde. Auf „Karte öffnen“ klicken, das neue Passwort eintragen und erneut testen.


## Schritt: streamlabs-fernsteuerung
titel: In Streamlabs die Fernsteuerung öffnen und den Token kopieren
abschnitt: Streamlabs Desktop
zeigen_wenn: programm=streamlabs
kontrollpunkt: –
begriffe: token
hinweis: sicherheit

### Was machst du gerade?
Du holst dir in Streamlabs Desktop den **API-Token** – eine Art Passwort, mit dem andere Programme mit Streamlabs sprechen dürfen.

### Warum brauchst du das?
Über diese Fernsteuerung (englisch „Remote Control“) sagt Streamlabs der App sofort Bescheid, wenn du live gehst. Wer den Token kennt, kann Streamlabs fernsteuern – behandle ihn wie ein Passwort.

### So geht's
1. Streamlabs Desktop öffnen → das **Zahnrad** (Einstellungen; in neueren Fassungen oben rechts, in älteren unten links) → links **„Mobil“**.
2. Ganz nach unten scrollen bis **„Verbindungen zu Dritten“**.
   [[bild: streamlabs-remote-control]]
3. **Achtung, bevor du klickst:** Gleich erscheinen die Verbindungsinformationen mit dem Token. Wenn du gerade streamst oder deinen Bildschirm teilst: erst aufhören.
4. Den Schalter **„Verbindungen von Drittanbietern zulassen“** einschalten.
5. In den Verbindungsinformationen den **API-Token** kopieren und den **Port** merken (meist **59650**).
6. Mit **„Schließen“** das Einstellungsfenster schließen.

### Woran erkenne ich, dass ich das schon habe?
Unter „Mobil“ → „Verbindungen zu Dritten“ ist „Verbindungen von Drittanbietern zulassen“ eingeschaltet, und du siehst Port und API-Token.

### Typische Fehler
- **Schalter „Verbindungen von Drittanbietern zulassen“ aus:** Dann lässt Streamlabs die App nicht herein.
- **Sieht bei dir anders aus?** Ältere Fassungen hatten den Bereich als „Remote Control“ (Fernsteuerung) mit QR-Code und „Show details“, englische Fassungen nennen ihn „Mobile“ → „Third Party Connections“. Gesucht ist immer der API-Token mit dem Port.

## Schritt: streamlabs-in-app
titel: Streamlabs in der App verbinden und testen
abschnitt: Streamlabs Desktop
zeigen_wenn: programm=streamlabs
kontrollpunkt: testen:obs
begriffe: windows-tresor, test-knopf

### Was machst du gerade?
Du trägst den API-Token in die App ein und prüfst die Verbindung.

### Warum brauchst du das?
Mit dem Token darf FX OnAir Relay Streamlabs fragen, ob du live bist. Die App legt ihn im **Windows-Tresor** ab und zeigt ihn nie wieder an. Sie hört nur zu und verändert in Streamlabs nichts.

### So geht's
Unten auf **„Karte öffnen“** klicken – links öffnet sich die Karte **„Programm verbinden“**.

1. Bei **„Streaming-Programm“** **„Streamlabs Desktop“** wählen.
2. **Adresse** `127.0.0.1` und **Port** `59650` lassen (oder den Port aus Streamlabs eintragen).
3. Den Token in das Feld **„API-Token“** einfügen → **„Speichern“**.
4. Streamlabs muss geöffnet sein → **„Verbindung testen“**.

### Woran erkenne ich, dass ich das schon habe?
Die Karte „Programm verbinden“ zeigt **„Verbunden“**. In der Übersicht steht im Kasten „Status“ bei der Live-Erkennung mit grünem Punkt „verbunden mit Streamlabs …“.

### Typische Fehler
- **„Streamlabs hat den Token abgelehnt …“:** Den Token in Streamlabs neu kopieren (Schritt davor) und wieder einfügen.
- **„Der Token sieht nicht richtig aus (zu kurz oder mit Leerzeichen)“:** Beim Kopieren fehlt etwas, oder ein Leerzeichen ist dabei. Neu kopieren.
- **„Streamlabs antwortet nicht …“:** Streamlabs ist geschlossen, oder unter „Mobil“ → „Verbindungen zu Dritten“ ist „Verbindungen von Drittanbietern zulassen“ aus (Schritt davor).
- **„Streamlabs braucht den API-Token …“:** Das Feld war leer. Token einfügen, dann „Speichern“.
- **Karte gelb „Getestet, gerade nicht verbunden“:** Der Test hat geklappt, aber Streamlabs läuft gerade nicht. Starte Streamlabs – die App verbindet sich von selbst. Bleibt die Verbindung länger als etwa 30 Sekunden weg, erscheint oben auf der Seite (Übersicht, Einrichtung und Vorlagen) ein gelbes Band „Streamlabs ist nicht verbunden …“; es verschwindet, sobald Streamlabs läuft. Die Zahl am Menüpunkt **„Einrichtung“** zählt das **nicht** als offen – du musst nichts neu einrichten.
- **Gelbes Band mit Fehlertext und „Karte öffnen“** (kommt sofort, nicht erst nach 30 Sekunden)**:** Die Verbindung klappt dauerhaft nicht, z. B. weil sich der API-Token in Streamlabs geändert hat. Auf „Karte öffnen“ klicken, den neuen Token eintragen und erneut testen.


## Schritt: meld-fernsteuerung
titel: Meld vorbereiten – meist ist nichts zu tun
abschnitt: Meld Studio
zeigen_wenn: programm=meld
kontrollpunkt: –
hinweis: sicherheit

### Was machst du gerade?
Du schaust nach, ob Meld Studio auf demselben PC läuft wie FX OnAir Relay. Dann musst du in Meld **nichts einschalten**.

### Warum brauchst du das?
Meld hat eine eingebaute Schnittstelle, über die es der App sofort Bescheid sagt, wenn du live gehst. Für Programme auf **deinem eigenen PC** ist sie immer offen – unter der Adresse `127.0.0.1` und dem Port **13376**. Die App liest darüber nur, ob du live bist, und ändert in Meld nichts.

### So geht's
1. Meld Studio öffnen. Läuft Meld auf diesem PC, ist hier nichts weiter zu tun – weiter zum nächsten Schritt.
2. Den Port **13376** brauchst du gleich in der App.

**Nur wenn Meld auf einem anderen PC läuft** (z. B. ein zweiter Streaming-PC):

3. Auf dem PC mit Meld: oben **„File“** → **„Preferences“** (auf Deutsch, falls vorhanden: „Datei“ → „Einstellungen“).
4. Links **„Advanced“** („Erweitert“) wählen.
5. Im Bereich **„WebChannel Server“** den Schalter **„Allow remote connections“** (Verbindungen von außen erlauben) einschalten.
   [[bild: meld-remote]]
6. Windows fragt danach, ob Meld durch die Firewall darf. Nur für dein privates Netzwerk erlauben.

**Wichtig zur Sicherheit:** Mit diesem Schalter ist Meld im **ganzen Netzwerk** erreichbar, **ohne Passwort** – jedes Gerät in deinem Netzwerk kann Meld dann steuern, nicht nur FX OnAir Relay. Meld rät selbst davon ab, das in öffentlichen Netzen (Café, Hotel) einzuschalten. Schalte ihn deshalb nur ein, wenn Meld wirklich auf einem anderen PC läuft.

### Woran erkenne ich, dass ich das schon habe?
Meld läuft auf demselben PC wie FX OnAir Relay – dann bist du hier schon fertig. Läuft Meld auf einem anderen PC, ist dort unter „Advanced“ „Allow remote connections“ eingeschaltet.

### Typische Fehler
- **Schalter eingeschaltet, obwohl Meld auf diesem PC läuft:** Nicht nötig – schalte ihn wieder aus. Er öffnet Meld nur unnötig für das ganze Netzwerk.
- **Sieht bei dir anders aus?** Gesucht ist der Schalter „Allow remote connections“ unter „WebChannel Server“ im Bereich „Advanced“ der Einstellungen (geprüft am 11.12.2026, Meld Studio auf Englisch).
- **Meld ist veraltet:** Meldet die App später „Meld meldet keinen Stream-Zustand“, Meld Studio aktualisieren.

## Schritt: meld-in-app
titel: Meld in der App verbinden und testen
abschnitt: Meld Studio
zeigen_wenn: programm=meld
kontrollpunkt: testen:obs
begriffe: test-knopf

### Was machst du gerade?
Du wählst Meld Studio in der App und prüfst die Verbindung.

### Warum brauchst du das?
Erst nach dem Test weiß die App sicher, dass sie Meld erreicht. Sie hört nur zu („Stream gestartet“, „Stream beendet“) und verändert in Meld nichts.

### So geht's
Unten auf **„Karte öffnen“** klicken – links öffnet sich die Karte **„Programm verbinden“**.

1. Bei **„Streaming-Programm“** **„Meld Studio“** wählen.
2. **Adresse** `127.0.0.1` und **Port** `13376` lassen. Ein Passwort gibt es nicht – das Feld fehlt deshalb.
   Läuft Meld auf einem anderen PC, trägst du bei „Adresse“ dessen Adresse in deinem Netzwerk ein (z. B. `192.168.178.20`).
3. Meld muss geöffnet sein → **„Verbindung testen“**.

### Woran erkenne ich, dass ich das schon habe?
Die Karte „Programm verbinden“ zeigt **„Verbunden“**. In der Übersicht steht im Kasten „Status“ bei der Live-Erkennung mit grünem Punkt „verbunden mit Meld …“.

### Typische Fehler
- **„Meld antwortet nicht …“:** Läuft Meld Studio? Starte es und teste erneut. Auf demselben PC muss in Meld nichts eingeschaltet werden. Nur wenn Meld auf einem anderen PC läuft: Dort muss „Allow remote connections“ an sein (Schritt davor), und bei „Adresse“ steht die Adresse dieses PCs.
- **„Meld hat nicht wie erwartet geantwortet – ist das wirklich der Port von Meld Studio?“:** Im Feld „Port“ steht eine andere Zahl. `13376` eintragen.
- **„Meld meldet keinen Stream-Zustand … Bitte Meld Studio aktualisieren.“:** Deine Meld-Version ist zu alt.
- **Karte gelb „Getestet, gerade nicht verbunden“:** Der Test hat geklappt, aber Meld läuft gerade nicht. Starte Meld – die App verbindet sich von selbst. Bleibt die Verbindung länger als etwa 30 Sekunden weg, erscheint oben auf der Seite (Übersicht, Einrichtung und Vorlagen) ein gelbes Band „Meld ist nicht verbunden …“; es verschwindet, sobald Meld läuft. Die Zahl am Menüpunkt **„Einrichtung“** zählt das **nicht** als offen – du musst nichts neu einrichten.
- **Gelbes Band mit Fehlertext und „Karte öffnen“** (kommt sofort, nicht erst nach 30 Sekunden)**:** Die Verbindung klappt dauerhaft nicht. Auf „Karte öffnen“ klicken, den Fehlertext lesen, Adresse und Port prüfen und erneut testen.


## Schritt: vmix-in-app
titel: vMix in der App verbinden und testen
abschnitt: vMix
zeigen_wenn: programm=vmix
kontrollpunkt: testen:obs
begriffe: test-knopf
hinweis: sicherheit

### Was machst du gerade?
Du wählst vMix in der App und prüfst die Verbindung.

### Warum brauchst du das?
vMix hat eine eingebaute Schnittstelle, über die es anderen Programmen sagt, ob gerade gestreamt wird. In vMix musst du dafür **nichts einschalten**. So merkt die App deinen Start sofort.

**Wichtig zur Sicherheit:** Diese Schnittstelle von vMix hat **kein Passwort** und ist immer an. Jedes Programm auf deinem PC – und je nach Firewall auch Geräte in deinem Heimnetz – kann vMix darüber steuern. Die App selbst liest nur, ob du live bist, und ändert nichts. Wenn Windows beim ersten Start von vMix fragt, ob es Verbindungen in **öffentlichen** Netzwerken erlauben soll: nein.

### So geht's
Unten auf **„Karte öffnen“** klicken – links öffnet sich die Karte **„Programm verbinden“**.

1. Bei **„Streaming-Programm“** **„vMix“** wählen.
2. **Adresse** `127.0.0.1` und **Port** `8099` lassen. Ein Passwort gibt es nicht – das Feld fehlt deshalb.
3. vMix muss geöffnet sein → **„Verbindung testen“**.

### Woran erkenne ich, dass ich das schon habe?
Die Karte „Programm verbinden“ zeigt **„Verbunden“**. In der Übersicht steht im Kasten „Status“ bei der Live-Erkennung mit grünem Punkt „verbunden mit vMix …“.

### Typische Fehler
- **„vMix antwortet nicht …“:** vMix ist geschlossen. Erst vMix starten, dann testen.
- **Port geändert?** Den Port 8099 kann man in vMix nicht umstellen. Steht in der App etwas anderes, `8099` eintragen.
- **Karte gelb „Getestet, gerade nicht verbunden“:** Der Test hat geklappt, aber vMix läuft gerade nicht. Starte vMix – die App verbindet sich von selbst. Bleibt die Verbindung länger als etwa 30 Sekunden weg, erscheint oben auf der Seite (Übersicht, Einrichtung und Vorlagen) ein gelbes Band „vMix ist nicht verbunden …“; es verschwindet, sobald vMix läuft. Die Zahl am Menüpunkt **„Einrichtung“** zählt das **nicht** als offen – du musst nichts neu einrichten.
- **Gelbes Band mit Fehlertext und „Karte öffnen“** (kommt sofort, nicht erst nach 30 Sekunden)**:** Die Verbindung klappt dauerhaft nicht. Auf „Karte öffnen“ klicken, den Fehlertext lesen, Adresse und Port prüfen und erneut testen.


## Schritt: obs-anderes
titel: Erkennung über deinen Kanal
abschnitt: Live-Erkennung über deinen Kanal
ueberspringen_wenn: programm=obs | programm=prism | programm=streamlabs | programm=meld | programm=vmix
kontrollpunkt: –

### Was machst du gerade?
Du erfährst, wie die App deinen Stream-Start bemerkt, wenn sie sich nicht direkt mit deinem Programm verbinden kann – zum Beispiel bei XSplit, beim Streamen im Browser, von der Konsole oder vom Handy.

### Warum brauchst du das?
Dann fragt die App direkt bei **Twitch, YouTube oder Kick** nach. Dafür musst du **mindestens eine** dieser Plattformen einrichten – die passenden Bausteine zeigt dir das Tutorial anhand deiner Antwort „Wo streamst du?“.

Unterschied zur direkten Verbindung: Twitch meldet den Start nach Sekunden bis etwa einer Minute. YouTube und Kick werden regelmäßig abgefragt (Standard: jede Minute) – der Post kommt also etwas später.

### So geht's
1. Prüfe, dass bei „Wo streamst du?“ deine Plattform(en) angekreuzt sind.
2. Auf den Karten Twitch, YouTube bzw. Kick bleibt der Haken **„Live-Start und -Ende … erkennen“** gesetzt (nach der Anmeldung ist er schon an).
3. Verbindet sich die App mit **keinem** Streaming-Programm: In der App unter **„Einstellungen“** → **„Programm“** das Häkchen **„Live-Erkennung über das Streaming-Programm (OBS, Streamlabs …) eingeschaltet“** entfernen → **„Speichern“**. Dann versucht die App nicht weiter, ein Programm zu erreichen.

Hast du bei der Einstiegsfrage „Weiß ich nicht“ gewählt? Dann siehst du zusätzlich den Schritt **„Welches Programm hast du?“**. Sobald du dort ein Programm wählst, zeigt dir das Tutorial dessen Schritte; mit „Nur über Kanal“ bleibt es bei diesem Weg.

### Woran erkenne ich, dass ich das schon habe?
Bei mindestens einer Plattform ist „Live-Start und -Ende … erkennen“ angehakt, und in der Übersicht steht im Kasten „Status“ bei dieser Plattform ein grüner Punkt.

### Typische Fehler
- **Keine Plattform eingerichtet:** Dann bemerkt die App deinen Stream nie und postet nicht.
- **Konsole oder Handy:** Funktioniert genauso – die App schaut bei der Plattform nach, egal womit du streamst. Der PC mit FX OnAir Relay muss dabei an sein.
- **Gelbes Band „Twitch: Live-Erkennung gerade nicht möglich …“** (oder YouTube, Kick) **oben auf der Seite** (Übersicht, Einrichtung und Vorlagen)**:** Die App erreicht die Plattform seit über 30 Sekunden nicht. In der Einrichtung ist die Karte der Plattform dann gelb: **„Gerade nicht verbunden“**. Oft löst sich das von selbst, z. B. wenn das Internet kurz weg war. Steht **„Karte öffnen“** dabei, klappt es dauerhaft nicht (z. B. Anmeldung abgelaufen) – dieses Band kommt sofort: Karte öffnen und neu anmelden bzw. erneut testen.
