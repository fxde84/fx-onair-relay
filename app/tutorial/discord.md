---
baustein: discord
titel: Discord
geprueft: 2026-11-27
zeigen_wenn: posten=discord
quellen:
  - https://support.discord.com/hc/de/articles/228383668
---

## Schritt: dc-server
titel: Einen eigenen Discord-Server anlegen
abschnitt: Server und Kanal
zeigen_wenn: discord_server=keiner | discord_server=weiss-nicht
kontrollpunkt: –

### Was machst du gerade?
Du legst einen eigenen **Discord-Server** an – einen Treffpunkt für deine Community.

### Warum brauchst du das?
Die App postet deine Live-Meldung in einen Kanal auf einem Server. Ohne Server gibt es keinen Kanal. Viele Streamer nutzen ihren Server sowieso, damit Zuschauer sich auch außerhalb des Streams austauschen können.

### So geht's
1. In Discord links in der Serverleiste auf das **„+“** („Server hinzufügen“).
2. **„Eigenen erstellen“** → **„Für mich und meine Freunde“** oder **„Für einen Club oder eine Community“**.
3. Namen (z. B. deinen Kanalnamen) und ein Bild wählen → **„Erstellen“**.

### Woran erkenne ich, dass ich das schon habe?
Dein Server erscheint links in der Serverleiste.

### Typische Fehler
- **Sieht bei dir anders aus?** Statt „Eigenen erstellen“ steht manchmal „Erstelle meinen eigenen“.

## Schritt: dc-fremd
titel: Der Server gehört jemand anderem – was jetzt?
abschnitt: Server und Kanal
zeigen_wenn: discord_server=fremd | discord_server=fremd-adresse | discord_server=weiss-nicht
kontrollpunkt: –
hinweis: sicherheit

### Was machst du gerade?
Du klärst, wer den Webhook anlegt, wenn der Server z. B. einem Moderator oder Freund gehört.

### Warum brauchst du das?
Einen Webhook darf nur anlegen, wer das Recht **„Webhooks verwalten“** hat. Hast du es nicht, kann die Person mit dem Recht den Webhook für dich anlegen und dir die Adresse geben.

### So geht's
Zwei Möglichkeiten:
1. **Recht bekommen:** Bitte den Server-Besitzer, dir (bzw. deiner Rolle) das Recht **„Webhooks verwalten“** zu geben – am besten nur für den Kanal, in den gepostet werden soll (Kanal bearbeiten → „Berechtigungen“).
2. **Webhook anlegen lassen (am einfachsten):** Die Person legt den Webhook im gewünschten Kanal an (Anleitung in den nächsten Schritten) und schickt dir die Adresse **per Direktnachricht** – nie in einen öffentlichen Kanal. Hast du die Adresse schon, geht es direkt mit „Webhook-Adresse in die App eintragen“ weiter (Kanal- und Webhook-Schritte entfallen; falls sie dir noch angezeigt werden: „Hab ich schon“).
3. Willst du eine Rolle anpingen, bitte die Person auch um die **Rollen-ID** – oder lass den Ping einfach weg.

### Woran erkenne ich, dass ich das schon habe?
Eins von beiden:
- Du hast die fertige Webhook-Adresse vom Server-Team bekommen (per Direktnachricht).
- Du kannst **im Kanal, in den gepostet werden soll,** unter Zahnrad → „Integrationen“ → „WebHooks“ auf **„Neuer WebHook“** (bzw. **„WebHook erstellen“**) klicken. Nur das Menü zu sehen reicht nicht – du musst dort auch anlegen dürfen.

### Typische Fehler
- **Webhook-Adresse öffentlich gepostet:** Dann kann jeder in diesem Kanal Nachrichten erscheinen lassen. Webhook löschen und neu anlegen.
- **Sieht bei dir anders aus?** In den Rollen-Einstellungen heißt das Recht ebenfalls „Webhooks verwalten“ (englisch „Manage Webhooks“).

## Schritt: dc-kanal
titel: Einen Kanal für Live-Meldungen wählen
abschnitt: Server und Kanal
ueberspringen_wenn: discord_server=fremd-adresse
kontrollpunkt: –

### Was machst du gerade?
Du entscheidest, in welchem Kanal deine Live-Meldungen erscheinen sollen – z. B. ein eigener Kanal „#live“ oder „#ankündigungen“.

### Warum brauchst du das?
Ein Webhook gehört immer zu **genau einem** Kanal. Ein eigener Kanal nur für Live-Meldungen hat Vorteile: Zuschauer können nur diesen Kanal auf „Benachrichtigen“ stellen und verpassen keinen Stream.

### So geht's
1. Vorhandenen Kanal wählen – oder neben „Textkanäle“ auf **„+“** → Name z. B. „live“ → **„Kanal erstellen“**.
2. Optional: Kanal bearbeiten → „Berechtigungen“ → bei **@everyone** „Nachrichten senden“ ausschalten. Dann können nur die App (und du) dort schreiben.

### Woran erkenne ich, dass ich das schon habe?
Du hast einen Kanal, in dem die Meldungen erscheinen sollen.

### Typische Fehler
- **Posten in den allgemeinen Chat:** Geht, aber dort gehen Meldungen schnell unter.
- **Bot-Tools wie MEE6 posten zusätzlich:** Schalte deren Live-Meldung ab, sonst erscheinen zwei Meldungen pro Stream.

## Schritt: dc-webhook
titel: Einen Webhook anlegen und die Adresse kopieren
abschnitt: Webhook
ueberspringen_wenn: discord_server=fremd-adresse
kontrollpunkt: –
begriffe: webhook
hinweis: sicherheit
link: discord-webhooks

### Was machst du gerade?
Du legst für deinen Kanal einen **Webhook** an und kopierst seine Adresse.

### Warum brauchst du das?
Ein Webhook ist eine geheime Adresse: Wer eine Nachricht an diese Adresse schickt, lässt sie in deinem Kanal erscheinen. FX OnAir Relay braucht keinen Bot, kein Konto und kein Passwort – nur diese Adresse. Das ist der einfachste Zugang von allen.

Halte die Adresse trotzdem geheim: Wer sie kennt, kann in diesem einen Kanal Nachrichten erscheinen lassen.

### So geht's
1. Mit der Maus auf den Kanal → **Zahnrad** („Kanal bearbeiten“).
2. **„Integrationen“** → **„WebHooks“** → **„Neuer WebHook“**. Hat der Kanal noch keinen, heißt der Knopf **„WebHook erstellen“**. Discord legt den Webhook sofort an, mit einem Fantasienamen wie „Spidey Bot“.
3. Den neuen Webhook aufklappen: **Name** (z. B. „Live“ oder dein Kanalname) und **Bild** wählen, unten **„Änderungen speichern“**. So erscheinen deine Meldungen.
4. Prüfen, dass oben der **richtige Kanal** ausgewählt ist.
   [[bild: dc-webhook]]
5. **„WebHook-URL kopieren“**.

### Woran erkenne ich, dass ich das schon habe?
Unter „Integrationen“ → „WebHooks“ steht dein Webhook beim richtigen Kanal.

### Typische Fehler
- **„Integrationen“ fehlt:** Dir fehlt das Recht „Webhooks verwalten“ (siehe „Der Server gehört jemand anderem“).
- **Falscher Kanal:** Beim Webhook den Kanal umstellen – die Adresse bleibt gleich.
- **Sieht bei dir anders aus?** Auf dem Handy: Kanal lange drücken → „Kanal bearbeiten“ → „Integrationen“. Am PC geht es einfacher.

## Schritt: dc-rolle
titel: Optional – eine Rolle anpingen
abschnitt: Webhook
kontrollpunkt: –

### Was machst du gerade?
Du holst dir die **Rollen-ID** einer Rolle (z. B. „Live-Benachrichtigung“), damit die App bei jeder Meldung genau diese Rolle anpingt.

### Warum brauchst du das?
Mit einem Ping werden alle mit dieser Rolle erwähnt. Ob sie dann eine Benachrichtigung aufs Handy bekommen, hängt von ihren eigenen Discord-Einstellungen ab (z. B. Server stummgeschaltet). Die App pingt **nur genau diese eine Rolle**, nie @everyone – so nervst du niemanden, der das nicht will.

### So geht's
1. In Discord unten links **Zahnrad** (Benutzereinstellungen) → **„Erweitert“** → **„Entwicklermodus“** einschalten.
2. Servereinstellungen → **„Rollen“** → Rechtsklick auf die Rolle → **„Rollen-ID kopieren“**.
3. Die ID trägst du später in der App ein: **„Vorlagen“** → Reiter **„Discord“** → Bereich **„Embed-Nachrichten“** aufklappen → Feld **„Rollen-ID zum Anpingen“**, dann den Haken **„Rolle beim Live-Start anpingen“** setzen.

### Woran erkenne ich, dass ich das schon habe?
Du hast eine lange Zahl kopiert (die Rollen-ID). Wenn du keinen Ping willst: diesen Schritt einfach überspringen.

### Typische Fehler
- **„Rollen-ID kopieren“ fehlt:** Der Entwicklermodus ist noch aus.
- **Ping kommt nicht an:** Ob ein Webhook eine Rolle anpingen darf, hängt von den Einstellungen der Rolle und des Servers ab. Der Test in der App prüft das nicht – das siehst du erst beim ersten echten Post. Klappt es nicht, frag den Server-Admin. Ändere nicht einfach serverweite Rechte (z. B. „Allen erlauben, diese Rolle zu @erwähnen“): Dann dürfte jeder diese Rolle anpingen.

## Schritt: dc-in-app
titel: Webhook-Adresse in die App eintragen und testen
abschnitt: In der App eintragen
kontrollpunkt: testen:discord
begriffe: windows-tresor, test-knopf

### Was machst du gerade?
Du gibst FX OnAir Relay die Webhook-Adresse und lässt sie prüfen.

### Warum brauchst du das?
Die App legt die Adresse im **Windows-Tresor** ab und zeigt sie nie wieder an. Der Test fragt nur Name und Kanal des Webhooks ab – er **postet nichts**.

### So geht's
Unten auf **„Karte öffnen“** klicken – links öffnet sich die Karte **„Discord“**.

1. Die Adresse in das Feld **„Webhook-URL“** (unter „Hauptkanal“) einfügen.
2. **„Speichern“**.
3. **„Zugang testen“**. Es erscheinen der **Name** des Webhooks und die **Kanal-ID** (eine lange Zahl). Prüfe, dass es der richtige Webhook ist. Bei einem fremden Server: dem Server-Team die **Kanal-ID** schicken – das Team sieht dann eindeutig, ob es der richtige Kanal ist (Rechtsklick auf den Kanal → „Kanal-ID kopieren“, mit Entwicklermodus).

Weiter unten auf der Karte steht **„Welche Meldung geht in welchen Kanal?“**. Für den Anfang reicht der Hauptkanal bei **„Live-Start“**. Die Zeilen **Neues Video**, **Neuer Short** und **Premiere** erscheinen erst, wenn du auf der Karte „YouTube“ **„Neue Videos, Shorts und Premieren melden“** angehakt hast.

### Woran erkenne ich, dass ich das schon habe?
Auf der Karte „Discord“ steht **„getestet ✔“**, und der Test zeigt Name und Kanal-ID des Webhooks.

### Typische Fehler
- **„Discord kennt diesen Webhook nicht“:** Der Webhook wurde gelöscht oder die Adresse ist unvollständig kopiert. Neu kopieren.
- **Adresse beginnt nicht mit `https://discord.com/api/webhooks/`:** Dann hast du etwas anderes kopiert (z. B. einen Einladungslink).
