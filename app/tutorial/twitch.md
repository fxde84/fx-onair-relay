---
baustein: twitch
titel: Twitch
geprueft: 2026-11-27
zeigen_wenn: streamen=twitch
quellen:
  - https://dev.twitch.tv/docs/authentication/register-app
  - https://dev.twitch.tv/docs/api/get-started
---

## Schritt: tw-2fa
titel: Zwei-Faktor-Anmeldung bei Twitch einschalten
abschnitt: Twitch vorbereiten
kontrollpunkt: –
hinweis: sicherheit
link: twitch-sicherheit

### Was machst du gerade?
Du schaltest bei Twitch die **Zwei-Faktor-Anmeldung** (2FA) ein: Beim Anmelden auf einem neuen Gerät brauchst du dann zusätzlich einen Code vom Handy.

### Warum brauchst du das?
Twitch lässt nur Konten mit Zwei-Faktor-Anmeldung Apps registrieren. Und es schützt deinen Kanal: Selbst wenn jemand dein Passwort errät, kommt er ohne dein Handy nicht hinein.

### So geht's
1. Auf twitch.tv oben rechts auf dein Profilbild → **„Einstellungen“** → Reiter **„Sicherheit und Privatsphäre“**.
2. Unter „Sicherheit“ auf **„Zwei-Faktor-Authentifizierung einrichten“**.
3. Handynummer eingeben, Code bestätigen und – wenn angeboten – eine Authentifizierungs-App (z. B. Google Authenticator) verbinden.

### Woran erkenne ich, dass ich das schon habe?
Unter „Sicherheit und Privatsphäre“ steht bei der Zwei-Faktor-Authentifizierung „Aktiviert“ bzw. „Deaktivieren“.

### Typische Fehler
- **Ohne 2FA:** Die Entwicklerkonsole lässt dich keine Anwendung registrieren.
- **Sieht bei dir anders aus?** Der Knopf heißt manchmal „2FA einrichten“ oder steht auf Englisch „Set Up Two-Factor Authentication“.

## Schritt: tw-app
titel: Eine Twitch-Anwendung registrieren
abschnitt: Twitch vorbereiten
kontrollpunkt: –
begriffe: entwickler-app, client-id
link: twitch-konsole

### Was machst du gerade?
Du registrierst in der **Twitch-Entwicklerkonsole** (dev.twitch.tv) eine eigene **Anwendung** und kopierst ihre **Client-ID**.

### Warum brauchst du das?
Twitch will wissen, welches Programm nach deinen Kanaldaten fragt. Mit der Anwendung kann die App merken, wann du live gehst, und **Titel** und **Spiel** deines Streams holen – auch wenn OBS nicht läuft oder die App auf einem anderen PC läuft. Die App liest dabei nur Dinge, die ohnehin öffentlich sind; sie kann an deinem Kanal nichts ändern.

### So geht's
1. **dev.twitch.tv/console** öffnen (Knopf unten) und mit deinem Twitch-Konto anmelden.
2. **„Anwendungen“** → **„Ihre Anwendung registrieren“** („Register Your Application“).
3. **Name:** z. B. „FX OnAir Relay deinname“ (muss bei Twitch einmalig sein).
4. **OAuth-Umleitungs-URL:** `http://localhost` → „Hinzufügen“. Die App benutzt die Adresse nicht, aber das Feld ist Pflicht.
5. **Kategorie:** „Application Integration“.
6. **Client-Typ:** **„Öffentlich“** („Public“) – wichtig! FX OnAir Relay meldet sich per Code an und braucht dafür kein Client-Secret; ein „öffentlicher“ Client passt genau dazu.
   [[bild: tw-app]]
7. **„Erstellen“**. Danach bei deiner Anwendung auf **„Verwalten“** und die **Client-ID** kopieren.

### Woran erkenne ich, dass ich das schon habe?
Unter „Anwendungen“ steht deine Anwendung; bei „Verwalten“ siehst du die Client-ID und den Client-Typ „Öffentlich“.

### Typische Fehler
- **Client-Typ „Vertraulich“ gewählt:** Dann verlangt Twitch bei der Anmeldung zusätzlich ein Client-Secret. FX OnAir Relay schickt keins – die Anmeldung scheitert. Den Typ kann man nachträglich nicht ändern – neue Anwendung mit „Öffentlich“ anlegen.
- **„Name bereits vergeben“:** Etwas Eigenes anhängen.
- **Client Secret erzeugt:** Brauchst du nicht. Die Client-ID ist nicht geheim, ein Secret gibt es bei „Öffentlich“ nicht.
- **Sieht bei dir anders aus?** Die Konsole ist oft auf Englisch: „Applications“ = Anwendungen, „Manage“ = Verwalten, „Client Type: Public“ = Öffentlich.

## Schritt: tw-in-app
titel: In der App mit Twitch anmelden
abschnitt: In der App eintragen
kontrollpunkt: anmelden:twitch, testen:twitch
begriffe: geraetecode, test-knopf
link: twitch-aktivieren

### Was machst du gerade?
Du trägst die Client-ID ein und meldest dich per Code bei Twitch an.

### Warum brauchst du das?
Mit der Anmeldung erlaubst du deiner eigenen Twitch-Anwendung, über deinen Kanal Bescheid zu sagen, wenn du live gehst. Dein Twitch-Passwort tippst du dabei nie in FX OnAir Relay – du bestätigst nur einen Code auf der Twitch-Seite.

### So geht's
Unten auf **„Karte öffnen“** klicken – links öffnet sich die Karte **„Twitch“**.

1. **Client-ID** in das Feld einfügen.
2. **Bevor du klickst:** Gleich erscheint ein Anmelde-Code. Wenn du gerade streamst oder deinen Bildschirm teilst: erst aufhören. Den Code niemandem zeigen oder schicken.
3. **„Mit Twitch anmelden“** klicken. Die App zeigt einen kurzen **Code**.
4. **twitch.tv/activate** öffnen (Knopf **„twitch.tv/activate öffnen“** unter dem Code), den Code eingeben. Prüfe, dass der Name **deiner** Anwendung angezeigt wird, und bestätige nur Codes, die du gerade selbst gestartet hast → **„Autorisieren“**.
5. Zurück in der App auf **„Testen“**. Es erscheint dein Kanalname.
6. Darunter auswählen, wofür Twitch genutzt wird: **„Live-Start und -Ende auch über Twitch erkennen“** und/oder **„Titel und Kategorie für {titel}/{spiel} von Twitch holen“**. Beide Haken und **„Twitch benutzen“** sind nach der Anmeldung schon gesetzt.

### Woran erkenne ich, dass ich das schon habe?
Auf der Karte „Twitch“ steht **„angemeldet“** (oder **„verbunden“**), und der Test zeigt deinen Kanalnamen.

### Typische Fehler
- **Code abgelaufen:** Der Code gilt nur ein paar Minuten. Einfach noch einmal „Mit Twitch anmelden“.
- **Mit dem falschen Twitch-Konto autorisiert:** In der App abmelden, auf twitch.tv mit dem Stream-Konto anmelden und neu verbinden.
- **Karte gelb „Gerade nicht verbunden“:** Die Einrichtung ist in Ordnung, aber die App erreicht Twitch gerade nicht – meist ist das Internet kurz weg. Die App versucht es von selbst weiter. Nach etwa 30 Sekunden erscheint oben ein gelbes Band; es verschwindet, sobald es wieder klappt. Die Zahl am Menüpunkt **„Einrichtung“** zählt das **nicht** als offen.
