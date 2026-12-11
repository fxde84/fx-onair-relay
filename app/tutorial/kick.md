---
baustein: kick
titel: Kick
geprueft: 2026-11-27
zeigen_wenn: streamen=kick
quellen:
  - https://help.kick.com/en/articles/7120898
  - https://docs.kick.com/getting-started/generating-tokens-oauth2-flow
---

## Schritt: kick-2fa
titel: Zwei-Faktor-Anmeldung bei Kick einschalten
abschnitt: Kick vorbereiten
kontrollpunkt: –
hinweis: sicherheit
link: kick-sicherheit

### Was machst du gerade?
Du schaltest bei Kick die **Zwei-Faktor-Anmeldung** (2FA) ein.

### Warum brauchst du das?
Kick lässt die Entwickler-Einstellungen erst zu, wenn 2FA aktiv ist. Außerdem schützt es deinen Kanal vor fremdem Zugriff.

### So geht's
1. **kick.com/settings/security** öffnen (Knopf unten).
2. **Bevor du klickst:** Gleich erscheint ein **geheimer QR-Code**. Wenn du gerade streamst oder deinen Bildschirm teilst: erst aufhören. Keinen Screenshot davon machen oder teilen.
3. **„Enable 2FA“** (2FA aktivieren).
4. Den QR-Code mit einer Authentifizierungs-App (z. B. Google Authenticator) scannen.
5. **„Continue Setup“** und den Code aus der App eingeben.

### Woran erkenne ich, dass ich das schon habe?
Auf der Sicherheitsseite steht „Remove 2FA“ (2FA entfernen) – dann ist es an.

### Typische Fehler
- **Handy gewechselt, Codes weg:** Vor einem Handywechsel die Authentifizierungs-App mit umziehen.
- **Sieht bei dir anders aus?** Die Seite findest du auch über dein Profilbild → „Settings“ → „Security“.

## Schritt: kick-app
titel: Eine Kick-App anlegen
abschnitt: Kick vorbereiten
kontrollpunkt: –
begriffe: entwickler-app, client-id, secret
hinweis: sicherheit
link: kick-entwickler

### Was machst du gerade?
Du legst in deinen Kick-Einstellungen unter **„Developer“** eine eigene App an und bekommst **Client-ID** und **Client-Secret**.

### Warum brauchst du das?
Kick kann zwar Nachrichten schicken, wenn du live gehst – aber nur an einen Server im Internet. FX OnAir Relay läuft auf deinem PC ohne eigenen Server. Die App fragt deshalb regelmäßig nach („Ist der Kanal live?“) und holt Titel und Kategorie. Für diese Fragen braucht sie einen eigenen Zugang. Sie meldet sich dabei **nicht** mit deinem Kick-Konto an und liest nur öffentliche Daten.

Das **Client-Secret** ist geheim – nicht weitergeben, nicht auf dem Stream zeigen.

### So geht's
1. **kick.com/settings/developer** öffnen (Knopf unten).
2. Unter **„Entwickler“** bei „KICK App“ auf **„+ Neu erstellen“**. (Kick erlaubt höchstens zwei Apps pro Konto.)
3. **Anwendungsname:** z. B. „FX OnAir Relay“. **App Beschreibung** (Pflicht): ein kurzer Satz, z. B. „Erkennt meinen Live-Start und kündigt ihn an.“
4. **Weiterleitungs-URL:** `http://localhost` (Pflichtfeld, wird nicht benutzt). „Webhooks aktivieren“ bleibt aus.
5. **Scopes:** nichts zusätzlich ankreuzen. „Benutzerinformationen lesen“ ist fest angehakt und lässt sich nicht abwählen – das ist in Ordnung.
   [[bild: kick-app]]
6. **„App erstellen“** und **Client-ID** und **Client-Secret** kopieren.

### Woran erkenne ich, dass ich das schon habe?
Unter „Developer“ steht deine App mit ihrer Client-ID.

### Typische Fehler
- **Reiter „Developer“ fehlt:** Erst 2FA einschalten, dann die Seite neu laden.
- **Rechte angekreuzt:** Schadet nicht, ist aber unnötig. Weniger ist sicherer.
- **Sieht bei dir anders aus?** Kick ist meist auf Englisch: „Create App“ = App erstellen, „Client Secret“ = geheimer Schlüssel.

## Schritt: kick-in-app
titel: Kick in der App eintragen und testen
abschnitt: In der App eintragen
kontrollpunkt: speichern:kick, testen:kick
begriffe: windows-tresor, test-knopf

### Was machst du gerade?
Du trägst Client-ID, Client-Secret und deinen Kanalnamen ein und lässt die App prüfen.

### Warum brauchst du das?
Mit diesen drei Angaben kann die App bei Kick nachsehen, ob **dein** Kanal live ist. Das Secret landet im Windows-Tresor und wird nie wieder angezeigt.

### So geht's
Unten auf **„Karte öffnen“** klicken – links öffnet sich die Karte **„Kick“**.

1. **Client-ID** und **Client-Secret** einfügen.
2. Ins Feld **„Kick-Kanal“** deinen Kanalnamen eintragen – so wie in deiner Kanal-Adresse (`kick.com/deinname` → `deinname`). Ein ganzer Link geht auch.
3. **„Speichern“**, dann **„Testen“**. Es erscheint dein Kanal.

### Woran erkenne ich, dass ich das schon habe?
Auf der Karte „Kick“ steht **„getestet ✔“** (oder **„verbunden“**), und der Test zeigt deinen Kanal.

### Typische Fehler
- **„Kanal nicht gefunden“:** Tippfehler im Kanalnamen – mit deiner Kanal-Adresse vergleichen.
- **Test schlägt mit „Zugang ungültig“ fehl:** Client-ID und Secret vertauscht oder unvollständig kopiert.
- **Karte gelb „Gerade nicht verbunden“:** Die Einrichtung ist in Ordnung, aber die App erreicht Kick gerade nicht – meist ist das Internet kurz weg. Die App versucht es von selbst weiter. Nach etwa 30 Sekunden erscheint oben ein gelbes Band; es verschwindet, sobald es wieder klappt. Die Zahl am Menüpunkt **„Einrichtung“** zählt das **nicht** als offen.
