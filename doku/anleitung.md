# FXDE84 Live-Posting – Anleitung

Stand: 27.11.2026, Version 0.6.0 (Erkennung: OBS, Twitch, YouTube, Kick, neue YouTube-Videos/Shorts/Premieren → Posts: Discord mit mehreren Kanälen, X, Facebook, Instagram)

## 1. Einmalig installieren

Python 3.13 ist schon da (wie bei der Werkzeuge-App). Eingabeaufforderung im Ordner `Live-Posting\app` öffnen und:

```
pip install -r requirements.txt
```

Das installiert pywebview (eigenes Fenster), keyring (Windows-Anmeldeinformationsverwaltung), pystray und Pillow (Symbol neben der Uhr).

## 2. Starten

**Desktop-Verknüpfung (einmalig):** Doppelklick auf **`app\Desktop-Verknuepfung-erstellen.bat`**. Danach liegt auf dem Desktop „FXDE84 Live-Posting“ mit eigenem Symbol (roter Live-Punkt), Start ohne Konsolenfenster. Dasselbe geht in der App unter Einstellungen → „Desktop-Verknüpfung erstellen“. Die Verknüpfung zeigt auf den aktuellen Programmordner – nach einem Verschieben des Ordners einfach neu anlegen.

Sonst: Doppelklick auf **`app\Start.bat`**. Das Fenster öffnet sich. Beim ersten Start landest du direkt in der **Einrichtung**.

- Fenster schließen = die App läuft im Hintergrund weiter (Symbol neben der Uhr). Rechtsklick auf das Symbol: **Fenster öffnen**, **Alles pausieren**, **Beenden**.
- Farbe des Symbols: grau = nicht live, rot = live, gelb = alles pausiert.
- Ein zweiter Doppelklick startet keine zweite App, sondern holt das Fenster nach vorn. Wichtig, sonst würde doppelt gepostet.

## 3. Einrichtung (Seite „Einrichtung“)

**Aufbau (ab 0.9.0):**
- **Erstes Öffnen:** Ein Fenster stellt drei Fragen: womit und wo du streamst und wo gepostet werden soll. Danach zeigt die Einrichtung nur die passenden **Karten**. „Später“ schließt das Fenster, dann siehst du alle Karten.
- **Links stehen die Karten**, eine je Plattform, dazu „Dein Kanal“, „Einschalten“ und „+ Plattform hinzufügen“. Ein Klick auf eine Karte öffnet ihre Felder und Knöpfe. Schließen mit ✕ oder Esc. Die rot umrandete Karte ist die nächste Pflicht.
- **Rechts steht das Tutorial**, freiwillig. Es erklärt Schritt für Schritt, was du tust und warum, mit Knöpfen „Zurück“, „Hab ich schon“, „Weiter“ und „Karte öffnen“.
  - **Fragen zu einer Plattform** stellt es erst, wenn du mit ihr anfängst (z. B. zu Instagram und Facebook).
  - **Test geklappt:** Klappt der Test einer Karte, gilt die ganze Plattform im Tutorial als erledigt.
  - **Ausblenden:** „Tutorial ausblenden“ schaltet es ab, die App merkt sich das.
- **Weitere Plattform:** „+ Plattform hinzufügen“ oder „Fragen neu beantworten“ öffnet die Fragen mit deinen bisherigen Antworten. Abwählen löscht keinen Zugang. Eingerichtete Plattformen behalten ihre Karte.
- **Datenschutzerklärung (Meta, YouTube):** Das Tutorial bietet ein **Formular**. Daraus entsteht dein Text zum Kopieren. Danach prüft „Seitenprüfung öffnen“ die veröffentlichte Seite. Dabei ruft die App die Adresse einmal lesend ab. Name und E-Mail aus dem Formular bleiben auf diesem PC, in den Einstellungen.

Die Karten im Einzelnen:

1. **OBS:** In OBS unter Werkzeuge → WebSocket-Servereinstellungen den Server aktivieren und das Passwort kopieren. In der App einfügen, **Speichern**, **Verbindung testen**.
2. **Discord:** Webhook im Kanal anlegen (Kanal bearbeiten → Integrationen → Webhooks) und die URL beim **Hauptkanal** einfügen. Dann **Speichern** und **Zugang testen**. Der Test postet nichts.
   **Weitere Kanäle (optional):** Unter „Weitere Kanäle“ Name (z. B. „Neue Videos“) und Webhook-URL eines anderen Kanals eintragen → **Kanal hinzufügen** → **Testen**. Darunter bei „Welche Meldung geht in welchen Kanal?“ für Live-Start, Neues Video und Neuer Short je einen Kanal wählen. Ein Kanal wird erst benutzt, wenn er getestet ist.
3. **X:** Auf console.x.com eine App mit „Read and write“ anlegen. Erst danach Access Token und Secret erzeugen. Die vier Werte einfügen, **Speichern**, **Zugang testen**. Guthaben bei X nicht vergessen.
4. **Facebook & Instagram:** Im Meta Business-Portfolio einen Systemnutzer-Token erzeugen (Rechte: pages_manage_posts, pages_read_engagement, pages_show_list, instagram_basic, instagram_content_publish), in der App einfügen und **Seiten suchen**. Seite wählen, „Instagram-Konto mit übernehmen“ anhaken (beim ersten Mal nicht vorausgewählt), **Übernehmen**, dann **Facebook testen** und **Instagram testen**. **Schlüssel erneuern** (z. B. nach 60 Tagen): neuen Token einfügen, Seiten suchen, dieselbe Seite übernehmen – Schalter und Test bleiben. Wählst du eine **andere** Seite, ist sie ungetestet und aus; ein Instagram-Zugang, der nicht zur neuen Seite gehört, wird entfernt. Der Systemnutzer-Token selbst wird nicht gespeichert, nur der Seiten-Token. Ausführlich: `doku/mvp2-meta-erklaerung.md`.
5. **Twitch (optional):** Auf dev.twitch.tv eine Anwendung mit **Client-Typ „Öffentlich“** anlegen, Client-ID einfügen, **Mit Twitch anmelden** und den Code auf twitch.tv/activate eingeben. Danach kommen {titel} und {spiel} automatisch aus deinem Kanal, und der Live-Start wird auch ohne OBS erkannt. Ausführlich: `doku/mvp3-twitch-erklaerung.md`.
6. **YouTube (optional):** Zusätzlich gibt es den Haken **„Neue Videos, Shorts und Premieren melden“** (siehe Abschnitt 5b).
    Eigenes Google-Projekt: neues Projekt, **„YouTube Data API v3“** aktivieren, in der Google Auth Platform Zielgruppe **„Extern“** und unter „Zielgruppe“ **„In Produktion“** (sonst läuft die Anmeldung nach 7 Tagen ab), Client vom Typ **„Desktopanwendung“**. Die Knöpfe im Schritt öffnen die passenden Google-Seiten. Client-ID und Clientschlüssel einfügen, **Im Browser anmelden**: Warnseite „Google hat diese App nicht überprüft“ → **Erweitert** → **„… öffnen (unsicher)“** (normal bei der eigenen App) → Kanal wählen → **Weiter**. Klappt die Anmeldung, aber der Kanal lässt sich nicht lesen (z. B. API nicht aktiviert), nennt die App den Grund; danach reicht **Testen**. Ab 0.7.0 gibt es keinen Code zum Abtippen mehr; ein alter Client vom Typ „Fernseher“ funktioniert nur noch, bis du dich neu anmeldest. Die App fragt dann regelmäßig nach, ob du live bist, und holt den Titel. Private Streams meldet sie absichtlich nicht. Ausführlich: `doku/mvp3b-youtube-kick-erklaerung.md`.
7. **Kick (optional):** Auf kick.com → Einstellungen → Entwickler eine App anlegen (keine Rechte nötig). Client-ID, Client-Secret und Kanalname einfügen, **Speichern**, **Testen**. Die App fragt regelmäßig nach und holt Titel und Kategorie.
8. **Dein Kanal:** Name und Links (Twitch/YouTube/Kick) eintragen. Wähle, welcher Link für `{link}` gilt. Twitch, YouTube und Kick tragen ihren Link bei der Anmeldung selbst ein, falls er leer ist.
9. **Einschalten:** Oben „Beim Live-Start posten“ je Plattform. Darunter eine Tabelle **„Neue Videos, Shorts und Premieren posten“**: je Plattform ein Haken für Video, Short und Premiere (nur mit getestetem Zugang, mit Rückfrage).
    Erst wenn ein Test geklappt hat, lässt sich eine Plattform einschalten. Die App fragt dabei noch einmal nach.

Die Zugangsdaten landen in der **Windows-Anmeldeinformationsverwaltung** (Systemsteuerung → Anmeldeinformationsverwaltung → Windows-Anmeldeinformationen, Einträge „FXDE84 Live-Posting“). Die App zeigt sie nie wieder an, nur „vorhanden/fehlt“.

## 4. Vorlagen

Seite **Vorlagen**: oben die **Meldung** wählen (Live-Start, Neues Video, Neuer Short), darunter die Plattform (Discord, X, Facebook, Instagram):
- Text mit Platzhaltern. Ein Klick auf einen Platzhalter fügt ihn an der Schreibmarke ein.
- Rechts die **Vorschau**. Bei X siehst du auch den Zähler (wie X zählt, ein Link zählt immer 23) und die Kosten (mit Link ca. 0,20 $, ohne ca. 0,015 $).
- Leere Platzhalter: Eine Zeile wie „🎮 {spiel}“ fällt ganz weg, wenn kein Spiel eingetragen ist.
- **Bild** (optional), je Plattform eigenes. Es wird sofort gespeichert. Bei X ersetzt ein Bild die Linkkarte.
- **Instagram braucht immer ein Bild** (JPEG oder PNG, Seitenverhältnis 4:5 bis 1,91:1, am besten quadratisch 1080 × 1080). Ohne Bild steht Instagram auf „kein Bild“ und postet nicht. Links sind auf Instagram nicht anklickbar, deshalb „Link in der Bio“.
- **Facebook:** mit Bild ein Foto-Beitrag, ohne Bild ein Beitrag mit Linkkarte.
- Discord: Rollen-ID und „Rolle anpingen“, je Meldung eigene. Gepingt wird nur genau diese Rolle, nie @everyone. Darunter steht, in welchen Discord-Kanal die Meldung geht.
- Videos/Shorts/Premieren: zusätzlicher Platzhalter `{beschreibung}` (erste Zeile der Videobeschreibung). `{link}` ist der Link zum Video, Short bzw. zur Premiere. Bilder: Instagram nimmt automatisch das Vorschaubild des Videos, die anderen zeigen die Vorschau über den Link.
- **Speichern** nicht vergessen. „nicht gespeichert“ steht rot daneben.

**Nächster Stream** (Übersicht): Titel und Spiel für `{titel}` und `{spiel}`. Sind Twitch, YouTube oder Kick angemeldet, kommen sie automatisch von dort. Zuerst zählt die Plattform, deren Link `{link}` ist. Die Felder gelten nur, wenn keine Plattform etwas liefert.

## 5. Was beim Live-Gehen passiert

1. OBS meldet „Stream gestartet“ (sofort). Ohne OBS melden Twitch (Sekunden bis etwa 1 Minute), YouTube oder Kick (je nach Abfrage-Abstand, Standard 60 s). In der App steht oben „live · post in … s“.
   Melden mehrere Plattformen denselben Stream, gibt es trotzdem nur einen Post. Endet der Stream auf einer Plattform, während er auf einer anderen noch läuft, bleibt er „live“.
2. Nach der **Wartezeit** (Standard 60 s) postet die App auf alle eingeschalteten, nicht pausierten Plattformen.
3. Endest du den Stream vor Ablauf der Wartezeit, wird nichts gepostet (gut für Test-Streams). Startest du danach den echten Stream, gilt er als **neuer** Stream und wird normal gepostet – auch innerhalb der 20 Minuten. Meldet eine Plattform den Test-Stream erst verspätet, zeigt die Übersicht **Jetzt posten**.
4. **Nur einmal pro Stream:** Wurde schon gepostet und startest du innerhalb von 20 Minuten nach dem Ende neu (oder stürzt OBS ab), gilt das als derselbe Stream. Startet die App mitten im Stream neu, gilt das auch.
5. Läuft der Stream schon länger als 15 Minuten, wenn die App ihn bemerkt (z. B. App erst später gestartet), postet sie nicht automatisch. In der Übersicht gibt es dann **Jetzt posten**.

Alle Zeiten kannst du unter **Einstellungen** ändern.

## 5b. Neue YouTube-Videos, Shorts und Premieren

1. Voraussetzung: YouTube ist angemeldet (Einrichtung → 6). Dort den Haken **„Neue Videos, Shorts und Premieren melden“** setzen.
2. Beim ersten Mal merkt sich die App alle vorhandenen Videos. **Gepostet werden nur neue.**
3. Die App fragt alle 5 Minuten nach (einstellbar 120–3600 s). Ein neues Video wird also ein paar Minuten nach dem Veröffentlichen gemeldet – **die App muss dafür laufen.**
4. Gemeldet werden nur **öffentliche**, fertig verarbeitete Videos. Private, nicht gelistete und geplante Videos warten, bis sie öffentlich sind. **Stream-Aufzeichnungen** werden nicht gemeldet. Videos, die älter als 24 Stunden sind (z. B. PC war aus), werden nur gemerkt.
5. **Premieren** (ab 0.6.0) sind eine eigene Meldung: Sie gehen raus, **sobald die Premiere startet** – nicht schon bei der Ankündigung. Geplante Premieren merkt sich die App (auch über einen Neustart); kurz vor dem Start fragt sie jede Minute nach. Läuft eine Premiere schon über 30 Minuten oder ist sie vorbei, wird nichts gepostet. Nach dem Ende kommt kein zweiter Post als „Neues Video“. Ausführlich: `doku/premieren-erklaerung.md`.
6. Wohin: Einrichtung → 9 (Tabelle). Discord-Kanal: Einrichtung → 2. Texte: Vorlagen → Neues Video / Neuer Short / Premiere.
7. Übersicht → Karte **„YouTube-Videos, Shorts und Premieren“**: die letzten 5 mit Stand je Plattform. Hat etwas nicht geklappt: **„Nochmal senden“** (nur dort, wo es nicht geklappt hat). „Unklar“ bitte nachsehen und markieren.

## 6. Ausprobieren ohne zu posten

Schritt für Schritt für Twitch, YouTube und Kick: `doku/pruefliste-twitch-youtube-kick.md`.


- **So würde gepostet** (Übersicht): zeigt die fertigen Texte und ob jede Plattform posten würde. Es wird nichts gesendet. Daneben die Meldung wählen: Live-Start, Neues Video (mit dem zuletzt erkannten Video bzw. einem Beispiel) oder Neuer Short.
- **Pausieren** je Plattform (Übersicht) oder **Alles pausieren** (Symbol neben der Uhr): Es geht garantiert nichts an diese Plattform. Die Pause wird direkt vor dem Senden noch einmal geprüft. Hebst du „Alles pausieren“ wieder auf, bleiben Plattformen pausiert, die du vorher schon einzeln pausiert hattest.
- Zum echten Probelauf: In OBS einen kurzen Test-Stream starten und vor Ablauf der Wartezeit beenden. Die App zeigt „abgebrochen – nichts gepostet“.

## 7. Wenn etwas schiefgeht

- **Übersicht → Aktueller Stream** zeigt je Plattform „gepostet“, „Fehler“ (mit Grund) oder „unklar“.
- **Unklar** heißt: Die Verbindung brach beim Senden ab. Die Nachricht ist vielleicht angekommen. Die App sendet absichtlich nicht nochmal. Schau im Kanal nach und klick **ist angekommen** oder **fehlt**. Danach kannst du mit **Jetzt posten** nachholen.
- **Protokoll** zeigt jede Zeile. Unter Einstellungen → Daten-Ordner liegen die Tagesdateien.
- Typische Meldungen: „OBS-WebSocket-Passwort stimmt nicht“, „X: Fehler 402 (kein Guthaben)“, „X: Fehler 403 (Rechte? … Access Token NEU erzeugen)“, „Discord kennt diesen Webhook nicht“.

## 8. Autostart

Einstellungen → **Mit Windows starten**. Die App startet dann unsichtbar, nur mit dem Symbol neben der Uhr.

## 8b. Version und Updates

- **Version:** Rechts oben steht die Version, z. B. `v0.8.0`. Ein Klick darauf öffnet **„Versionen“**: Was in jeder Version neu ist, und ob es eine neuere gibt.
- **Suche:** Die App fragt einmal am Tag bei GitHub nach der neuesten Version. Abschalten: Einstellungen → Programm → **„Einmal täglich nach Updates suchen“**. Von Hand: im Fenster „Versionen“ → **„Jetzt suchen“**. Dabei sieht GitHub nur deine IP-Adresse und den Programmnamen mit Version, keine Zugangsdaten und keine Daten aus der App.
- **Neue Version:** Neben der Versionsnummer erscheint **„Update“**.
  - Installierte Version: **„Herunterladen und installieren“**. Die App lädt den Installer, prüft seine Prüfsumme, startet ihn und beendet sich. Der Installer startet sie danach wieder. Während eines Streams geht das nicht.
  - Portable Version: **„Zur Download-Seite“**, ZIP laden und über den alten Ordner entpacken (der Ordner `daten\` bleibt).
- **Nach einem Update:** Die App zeigt einmal von selbst, was neu ist.

## 9. Wo liegt was

- Programm: `Live-Posting\app\`
- Daten (Einstellungen, Protokolle, Verlauf, Bilder, Stream-Stand, `videos.json` = bekannte und gemeldete Videos): `%APPDATA%\FXDE84 Live-Posting\`. Liegt neben dem Programm eine Datei `portable.txt`, stattdessen im Unterordner `daten\` (portable Version).
- **Aufbewahrung und Löschen (ab 0.7.2):** Protokoll, Verlauf und gemerkte YouTube-Videos löscht die App nach **30 Tagen** von selbst. Den YouTube-Kanalnamen liest sie täglich neu. Sofort löschen: Einstellungen → **„Verlauf und Protokoll jetzt löschen“**. Zugänge ganz löschen: Einrichtung → **„Zugang löschen“**, bei YouTube und Twitch **„Zugang ganz entfernen“** (widerruft die Anmeldung und löscht auch Client-ID und Clientschlüssel), bei Kick **„Entfernen“**.
- Zugangsdaten: nur in der Windows-Anmeldeinformationsverwaltung.
