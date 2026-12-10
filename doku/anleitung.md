# FX OnAir Relay – Anleitung

(bis Version 0.13.0 hieß die App „FXDE84 Live-Posting“)

Stand: 07.12.2026, Version 0.17.0 (Erkennung: OBS, PRISM, Streamlabs, Meld, vMix, Twitch, YouTube, Kick, neue YouTube-Videos/Shorts/Premieren → Posts: Discord mit mehreren Kanälen, X, Facebook, Instagram)

## 1. Einmalig installieren

Python 3.13 ist schon da (wie bei der Werkzeuge-App). Eingabeaufforderung im Ordner `Live-Posting\app` öffnen und:

```
pip install -r requirements.txt
```

Das installiert pywebview (eigenes Fenster), keyring (Windows-Anmeldeinformationsverwaltung), pystray und Pillow (Symbol neben der Uhr).

## 2. Starten

**Desktop-Verknüpfung (einmalig):** Doppelklick auf **`app\Desktop-Verknuepfung-erstellen.bat`**. Danach liegt auf dem Desktop „FX OnAir Relay“ mit eigenem Symbol (Logo-Zeichen in Mint), Start ohne Konsolenfenster. Dasselbe geht in der App unter Einstellungen → „Desktop-Verknüpfung erstellen“. Die Verknüpfung zeigt auf den aktuellen Programmordner – nach einem Verschieben des Ordners einfach neu anlegen.

Sonst: Doppelklick auf **`app\Start.bat`**. Das Fenster öffnet sich. Beim ersten Start landest du direkt in der **Einrichtung**.

- Fenster schließen = die App läuft im Hintergrund weiter (Symbol neben der Uhr). Rechtsklick auf das Symbol: **Fenster öffnen**, **Alles pausieren**, **Beenden**.
- Punkt unten rechts am Symbol: grau = nicht live, rot = live, bernstein = alles pausiert.
- Ein zweiter Doppelklick startet keine zweite App, sondern holt das Fenster nach vorn. Wichtig, sonst würde doppelt gepostet.

## 2a. Neuer Name ab 0.14.0 – was beim ersten Start passiert

Die App heißt jetzt **FX OnAir Relay**. Beim ersten Start von 0.14.0 zieht sie einmal alles um, du musst nichts tun:
- **Daten:** Einstellungen, Vorlagen, Bilder und Verlauf werden aus `…\FXDE84 Live-Posting\` nach `…\FX OnAir Relay\` **kopiert**. Der alte Ordner bleibt als Sicherung liegen. Du kannst ihn löschen, wenn alles läuft.
- **Zugänge:** Die Einträge in der Anmeldeinformationsverwaltung bekommen den neuen Namen „FX OnAir Relay“. Die alten Einträge löscht die App erst, wenn alle neuen zurückgelesen und gleich sind.
- **Autostart und Desktop-Verknüpfung:** zeigen danach auf `app\FX-OnAir-Relay.pyw`. Die alte Verknüpfung „FXDE84 Live-Posting“ verschwindet vom Desktop.
- Was umgezogen ist, steht im Protokoll und im Verlauf (Art „Einstellung“, beginnt mit „Umzug:“).
- **Läuft die alte Version noch**, startet die neue nicht und zeigt eine Meldung. Dann die alte über das Symbol neben der Uhr → **Beenden** schließen und die neue noch einmal starten.

## 2b. Übersicht (Startseite, neu aufgebaut in 0.16.0)

- **Oben:** ein kurzer Text, was die App macht und was die Übersicht zeigt.
- **Hinweisband (ab 0.20.0):** Ist eine eingerichtete und eingeschaltete Live-Erkennung länger als 30 Sekunden nicht verbunden, steht darunter ein gelber Kasten, z. B. „OBS ist nicht verbunden. Starte OBS – die App verbindet sich von selbst.“ Er verschwindet von selbst, sobald die Verbindung steht. Bei einem dauerhaften Fehler (z. B. falsches Passwort, abgelaufene Anmeldung) steht dort der Fehler und ein Knopf „Karte öffnen“.
- **Darunter drei gleich hohe Karten nebeneinander:**
  1. **Status:** ein Satz, was gerade los ist. **„Bereit“** heißt, die App wartet auf deinen Live-Start. **„Keine Live-Erkennung“** heißt, OBS und die anderen Quellen sind nicht verbunden. **„Live erkannt“** heißt, die Wartezeit läuft. **„Du bist live“** zeigt Titel und Dauer und darunter die Posts mit „ist angekommen“ / „fehlt“ / „Jetzt posten“. Unter „Live-Erkennung“ steht je Quelle eine Zeile mit Punkt und Zustand (OBS, Twitch, YouTube, Kick). Unter „Posten auf“ steht je Plattform eine Pille (der Zustand steht im Tooltip). Ist OBS getrennt, gibt es „OBS neu verbinden“.
  2. **Posten beim Live-Start:** eine Zeile je Plattform mit Zustand und zwei Schaltern. **Pause** sendet garantiert nichts. **An** postet beim Live-Start; beim Einschalten fragt die App nach.
  3. **Titel und Kategorie (Ersatz):** nur nötig, wenn Twitch, YouTube oder Kick keinen Titel liefern.
- **Darunter: Vorschau** („So würde gepostet“), die Plattformen nebeneinander. Es wird nichts gesendet.
- **Ganz unten:** YouTube-Videos, Shorts und Premieren, nur wenn die Video-Erkennung eingeschaltet ist.
- Auf großen Bildschirmen ist die Übersicht begrenzt breit und mittig. Wird das Fenster sehr schmal, stehen die Karten untereinander.

## 3. Einrichtung (Seite „Einrichtung“)

> Ab 0.15.0: Beim **ersten Start** kommt ein **Willkommen** und danach ein **Assistent** mit einer Frage pro Seite (Womit gehst du live? Wo streamst du? Wo sollen deine Posts hin?). Du wählst Karten mit Maus oder Tastatur, der **?-Knopf** zeigt die Hilfe. „Dein Setup“ zeigt am Ende, was du einrichtest und wie viele Schritte es sind; **„Los geht's“** öffnet die Einrichtung. **„Überspringen“** führt zur Übersicht – beim nächsten Start kommt der Assistent noch einmal, dann mit **„Nicht mehr anzeigen“**. Später öffnet die App die Einrichtung an der Stelle, an der du warst; ist alles fertig, die Übersicht. Ein- und ausschalten: Einstellungen → Programm → **„Einrichtungs-Tutorial“** (gleich wie „Tutorial ausblenden“). Wer die App schon benutzt hat, sieht kein Willkommen.
>
> Ab 0.13.0: Solange die Einstiegsfragen nicht beantwortet sind (z. B. „Überspringen“ geklickt), zeigt die Einrichtung nur die Karte **„Plattform hinzufügen“**. Schon eingerichtete Plattformen bleiben sichtbar. Das Tutorial zeigt dann nur den Hinweis mit **„Fragen beantworten“**. Die Übersicht zeigt nur Eingerichtetes, sonst „Noch keine Plattform gewählt – Einrichtung öffnen“.

**Aufbau (ab 0.9.0):**
- **Erster Start (ab 0.15.0):** Der Assistent stellt drei Fragen: womit und wo du streamst und wo gepostet werden soll. Danach zeigt die Einrichtung nur die passenden **Karten**.
- **Oben** stehen der Titel und zwei Knöpfe (ab 0.19.0, bleiben beim Scrollen stehen): **„Einrichtung“** öffnet die Einstiegsfragen mit deinen bisherigen Antworten, **„Tutorial“** klappt den Text des Tutorials ein und aus (farbig = offen; ab 0.20.0 bleibt eingeklappt rechts eine schmale Leiste mit den Logos). Eine Zahl an „Einrichtung“ in der Navigation zeigt, wie viele Pflicht-Karten noch offen sind; ein getestetes Programm, das gerade nur nicht läuft, zählt nicht (ab 0.20.0).
- **Links stehen die Karten** (ab 0.19.0 immer drei pro Reihe, schmal und hoch, als Block in der Mitte – auch ohne Tutorial; alle gleich groß), eine je Plattform, dazu „Dein Kanal“, „Einschalten“ und „Plattform hinzufügen“. Jede Karte zeigt ein Symbol, einen **Stand-Punkt** (grün = eingerichtet und eingeschaltet, gelb = angefangen oder eingerichtet, aber pausiert oder aus, grau = offen) und kurze Infos, z. B. den Webhook-Namen oder deinen Kanal. Ab 0.19.0 zeigen Discord, X und Facebook & Instagram zusätzlich **„Eingeschaltet“, „Pausiert“ oder „Nicht eingeschaltet“**, die Karte „Einschalten“ je Plattform „an“, „pausiert“, „aus“ oder „kein Zugang“. Ein Klick auf eine Karte öffnet sie als **Fenster** über der abgedunkelten Kartenfläche (ab 0.19.0 kleiner und leicht durchscheinend; Tutorial, Knöpfe und Navigation bleiben bedienbar); die Anleitung steht darin als zugeklappte **Kurzfassung** (aufgeklappt, wenn das Tutorial ausgeblendet ist). Schließen mit ✕, Esc oder einem Klick neben das Fenster. Solange die Karte offen ist, zeigt ein gestrichelter Umriss ihren Platz im Raster (ab 0.19.1). Das Schild „Tutorial: … von …“ auf einer Karte zeigt, wie weit du im Tutorial bist (ab 0.18.0 ohne farbigen Rahmen).
- **Rechts steht das Tutorial** (ab 0.18.0 höchstens etwa 48 rem breit, damit es sich gut liest), freiwillig. Es erklärt Schritt für Schritt, was du tust und warum, mit Knöpfen „Zurück“, „Hab ich schon“, „Weiter“ und „Karte öffnen“.
  - **Abhaken (ab 0.18.1):** Schritte, die die App selbst prüfen kann (z. B. „Zugang testen“), hakt nur der echte Test ab. Dort gibt es kein „Hab ich schon“, „Weiter“ blättert nur weiter („Wird von selbst abgehakt, sobald der Test geklappt hat.“). Fehlt nur noch der Test, zeigt der Tab einen gelben Punkt und oben steht „Fast fertig – der Test in der App fehlt noch.“ Schritte außerhalb der App hakst du wie bisher mit „Weiter“ oder „Hab ich schon“ ab. Fehlt nur noch etwas ohne Test (z. B. Kanal speichern, eine Plattform einschalten), steht dort „Fast fertig – in der App fehlt noch: …“ mit dem offenen Schritt (ab 0.18.2).
  - **Tabs am rechten Rand (ab 0.18.0):** einer je Plattform, mit Symbol, Namen und Stand (✔ fertig, „1/10“ erledigte Schritte, gelber Punkt = fast fertig). Ein Klick wechselt, du landest wieder beim Schritt, an dem du warst. Mit der Tastatur: Tab-Taste bis zur Leiste, dann Pfeiltasten und Enter oder Leertaste. Darunter „+ Plattform hinzufügen“, ganz unten „Tutorial ausblenden“. Im schmalen Fenster stehen die Tabs als Reihe über dem Text.
  - **Screenshots** stehen direkt im Text an der passenden Stelle, so breit wie der Text. Ein Klick vergrößert sie, Esc schließt.
  - **„Alle Schritte“** ist zugeklappt; aufklappen und einen Schritt anklicken springt dorthin.
  - **Fragen zu einer Plattform** stellt es erst, wenn du mit ihr anfängst (z. B. zu Instagram und Facebook).
  - **Test geklappt:** Klappt der Test einer Karte, gilt die ganze Plattform im Tutorial als erledigt.
  - **Einklappen (ab 0.20.0):** Knopf **„Tutorial“** oben. Rechts bleibt eine schmale Leiste mit Logo und Stand jeder Plattform (Name im Tooltip, „+“ = Plattform hinzufügen). Ein Klick auf ein Logo klappt das Tutorial bei dieser Plattform wieder auf. Die App merkt sich das, auch über einen Neustart.
  - **Ganz aus** (ohne Leiste): Einstellungen → „Einrichtungs-Tutorial“. Dann schaltet der Knopf „Tutorial“ es wieder an.
  - **„Fertig“** im letzten Schritt springt zur nächsten offenen Plattform, auch zu einer weiter oben. Ist alles eingerichtet, klappt das Tutorial ein und es erscheint kurz „Alles eingerichtet ✔“.
- **Weitere Plattform:** „Plattform hinzufügen“ oder der Knopf „Einrichtung“ (bis 0.18: „Fragen neu beantworten“) öffnet den Assistenten mit deinen bisherigen Antworten („Abbrechen“ ändert nichts). Fragen zu einer Plattform haben einen **?-Knopf** für die Hilfe. Ist schon etwas eingerichtet, steht oben im Tutorial ein Hinweis, worauf du bei neuen Schlüsseln achten musst. Abwählen löscht keinen Zugang. Eingerichtete Plattformen behalten ihre Karte.
- **Datenschutzerklärung (Meta, YouTube):** Das Tutorial bietet ein **Formular**. Daraus entsteht dein Text zum Kopieren. Danach prüft „Seitenprüfung öffnen“ die veröffentlichte Seite. Dabei ruft die App die Adresse einmal lesend ab. Name und E-Mail aus dem Formular bleiben auf diesem PC, in den Einstellungen.

Die Karten im Einzelnen:

1. **Programm verbinden (ab 0.17.0, vorher „OBS“):** Wähle dein Streaming-Programm: OBS Studio, PRISM Live Studio, Streamlabs Desktop, Meld Studio oder vMix. Die Kurzfassung in der Karte zeigt, was du im Programm einschaltest. Streamlabs braucht den API-Token (Einstellungen → Remote Control → QR-Code → Details anzeigen), PRISM wie OBS das WebSocket-Passwort, Meld und vMix nur „Verbindung testen“ (Meld: „Allow remote connections“ einschalten). Meld und vMix haben kein Passwort – jedes Programm auf dem PC kann sie steuern; die App liest nur. XSplit, Handy, Konsole und Browser erkennt die App über Twitch, YouTube oder Kick. Für OBS: In OBS unter Werkzeuge → WebSocket-Servereinstellungen den Server aktivieren und das Passwort kopieren. In der App einfügen, **Speichern**, **Verbindung testen**. Ab 0.16.1 verbindet sich die App erst mit OBS, wenn ein Passwort gespeichert ist oder „Verbindung testen“ geklappt hat. Vorher steht bei OBS grau „nicht eingerichtet“ und oben „keine Live-Erkennung“.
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

Die Zugangsdaten landen in der **Windows-Anmeldeinformationsverwaltung** (Systemsteuerung → Anmeldeinformationsverwaltung → Windows-Anmeldeinformationen, Einträge „FX OnAir Relay“). Die App zeigt sie nie wieder an, nur „vorhanden/fehlt“.

## 4. Vorlagen

Seite **Vorlagen** (ab 0.11.0 neu gestaltet): oben rechts die **Meldung** wählen (Live-Start, Neues Video, Neuer Short, Premiere), darunter die Plattform (Discord, X, Facebook, Instagram). Ein gelber Punkt am Reiter heißt: dort gibt es ungespeicherte Änderungen.
- **Werkzeugleiste** über dem Text: **Emoji** (alle Emojis, Suche auf Deutsch, z. B. „feuer“; „Zuletzt benutzt“ und Hautfarbe merkt sich die App), **Platzhalter** (Menü, fügt an der Schreibmarke ein) und – nur bei Discord – **B I U S Spoiler Zitat** (auch Strg+B, Strg+I, Strg+U). X, Facebook und Instagram können keine Formatierung; die Knöpfe sind dort grau.
- Im Text sind Platzhalter farbig hinterlegt, ein vertippter (unbekannter) Platzhalter ist gelb.
- **Textvarianten:** Mit **„+ Variante“** schreibst du bis zu fünf Fassungen. Beim Posten nimmt die App je Stream (bzw. je Video) zufällig eine, nie zweimal hintereinander dieselbe; innerhalb eines Streams bleibt es bei derselben, auch bei „Jetzt posten“. Protokoll und Verlauf nennen die Variante. „So würde gepostet“ zeigt Variante 1 und wie viele weitere es gibt.
- **In andere Plattform kopieren:** übernimmt alle Varianten in eine andere Plattform derselben Meldung (dort prüfen und speichern).
- Rechts die **Vorschau** (bleibt beim Scrollen stehen). Darunter der **Zeichenbalken**: grün, ab 90 % gelb, über dem Limit rot. Bei X zählt er wie X (ein Link zählt immer 23, ein Emoji 2) und zeigt die Kosten (mit Link ca. 0,20 $, ohne ca. 0,015 $).
- **Bild** und **Discord-Optionen** sind aufklappbare Bereiche (bei Instagram ist „Bild“ gleich offen, weil es Pflicht ist).
- Leere Platzhalter: Eine Zeile wie „🎮 {spiel}“ fällt ganz weg, wenn kein Spiel eingetragen ist.
- **Bild** (optional), je Plattform eigenes. Es wird sofort gespeichert. Bei X ersetzt ein Bild die Linkkarte.
- **Instagram braucht immer ein Bild** (JPEG oder PNG, Seitenverhältnis 4:5 bis 1,91:1, am besten quadratisch 1080 × 1080). Ohne Bild steht Instagram auf „kein Bild“ und postet nicht. Links sind auf Instagram nicht anklickbar, deshalb „Link in der Bio“.
- **Facebook:** mit Bild ein Foto-Beitrag, ohne Bild ein Beitrag mit Linkkarte.
- Discord: Rollen-ID und „Rolle anpingen“, je Meldung eigene. Gepingt wird nur genau diese Rolle, nie @everyone. Darunter steht, in welchen Discord-Kanal die Meldung geht.
- **Embed-Nachrichten (ab 0.13.0, vorher „Discord als Karte“):** Bereich **„Embed-Nachrichten“** bei Discord, Haken **„Als Embed-Nachricht senden“**, je Meldung eigens. Darunter ein Editor, der aussieht wie die Nachricht in Discord:
  - **Absender:** Name und Bild-Adresse. Leer = wie im Webhook eingestellt.
  - **Text über den Embeds** (optional). Der Rollen-Ping steht immer davor, weil er in einem Embed niemanden benachrichtigt.
  - **Bis zu 10 Embeds**, je Embed: Farbe, Autor (Name, Link, Bild), Titel und Titel-Link, Beschreibung, bis zu 25 Felder („nebeneinander“ stellt sie in eine Reihe), Vorschaubild oben rechts, großes Bild, Fußzeile mit Bild, Zeitstempel. Mit den Knöpfen rechts oben kannst du ein Embed verschieben, kopieren oder löschen.
  - **Bis zu 5 Link-Buttons** unter der Nachricht (Beschriftung und Adresse).
  - **Bilder:** kein Bild, dein eigenes Discord-Bild, bei Videos das Vorschaubild des Videos, oder eine Adresse.
  - **Platzhalter** gehen in jedes Feld, auch in Adressen (z. B. `{link}`). `{text}` setzt deine Textvariante ein, im Standard steht es in der Beschreibung. Felder, deren Platzhalter alle leer sind, fallen beim Senden weg.
  - Die Vorschau rechts zeigt genau, was gesendet würde. Bilder von Adressen zeigt sie nur als gekennzeichneten Platzhalter. Zu lange Teile werden darunter gemeldet und beim Senden gekürzt.
  - **„Standard-Design wiederherstellen“** setzt das Design auf die frühere Karte zurück.
- **Nach dem Stream (ab 0.12.0, nur Live-Start):** Haken **„Nach dem Stream die Nachricht ändern“** und darunter der Text, z. B. „⚫ {kanal} war live … Aufzeichnung: {link}“. Als Embed-Nachricht gibt es dafür ab 0.13.0 einen eigenen Reiter **„Nach dem Stream“** im Editor. Er startet als graue Kopie des Live-Designs, `{text}` ist dort der Text nach dem Stream. Neuer Platzhalter `{dauer}` (z. B. „2 Std. 15 Min.“). Die App ändert die Discord-Nachricht vom Live-Start, es kommt keine neue Nachricht dazu und der Ping fällt weg. Sie wartet damit, bis das Neustart-Fenster (Standard 20 Min.) ohne Neustart vorbei ist. War die App in dem Moment zu, holt sie es beim nächsten Start nach (bis 24 Stunden später). Klappt es nicht (z. B. Nachricht gelöscht), steht das in Protokoll und Verlauf, ein zweiter Versuch folgt nicht. X, Facebook und Instagram bleiben unverändert.
- Videos/Shorts/Premieren: zusätzlicher Platzhalter `{beschreibung}` (erste Zeile der Videobeschreibung). `{link}` ist der Link zum Video, Short bzw. zur Premiere. Bilder: Instagram nimmt automatisch das Vorschaubild des Videos, die anderen zeigen die Vorschau über den Link.
- **Speichern** nicht vergessen. „nicht gespeichert“ steht rot daneben.

**Titel und Kategorie (Ersatz)** (Übersicht, bis 0.10.0 „Nächster Stream“): Titel und Spiel für `{titel}` und `{spiel}`. Sind Twitch, YouTube oder Kick angemeldet, kommen sie automatisch von dort. Zuerst zählt die Plattform, deren Link `{link}` ist. Die Felder gelten nur, wenn keine Plattform etwas liefert.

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


- **So würde gepostet** (Übersicht → Vorschau): zeigt jede Plattform wie einen echten Post (ab 0.12.0) und darüber, ob sie posten würde. Es wird nichts gesendet. Daneben unter **„Ereignis“** wählen: Live-Start, Neues Video (mit dem zuletzt erkannten Video bzw. einem Beispiel), Neuer Short oder Premiere. Beim Live-Start siehst du dein eigenes Bild. Bei Videos kennt die App das Vorschaubild erst beim Posten. Wo eins hinkommt (Instagram, Discord-Karte), steht deshalb ein gestreifter Platzhalter mit der gelben Marke **„Beispielbild“**.
- **Pausieren** je Plattform (Übersicht) oder **Alles pausieren** (Symbol neben der Uhr): Es geht garantiert nichts an diese Plattform. Die Pause wird direkt vor dem Senden noch einmal geprüft. Hebst du „Alles pausieren“ wieder auf, bleiben Plattformen pausiert, die du vorher schon einzeln pausiert hattest.
- Zum echten Probelauf: In OBS einen kurzen Test-Stream starten und vor Ablauf der Wartezeit beenden. Die App zeigt „abgebrochen – nichts gepostet“.

### Testprofil: die App wie ein neuer Nutzer sehen (ab 0.11.2)

- **Starten:** Doppelklick auf `app\Testprofil-Start.bat`. Die App startet mit leerer Einrichtung, Tutorial und Standard-Vorlagen. Oben neben dem Namen steht **„Testprofil“**, die Fensterleiste sagt „FX OnAir Relay – Testprofil“.
- **Getrennt von deiner echten Einrichtung:** eigener Datenordner (`app\_testprofil\daten`) und eigene Zugangsdaten (in der Anmeldeinformationsverwaltung unter „FX OnAir Relay (Test)“). Deine echten Zugänge sieht das Testprofil nicht und ändert sie nicht. Es kann neben der normalen App laufen.
- **Gesperrt im Testprofil:** „Mit Windows starten“, „Desktop-Verknüpfung“ und „Update installieren“ – die würden sonst deine echte App ändern.
- **Achtung:** Verbindest du im Testprofil eine echte Plattform (zum Beispiel deinen Discord-Webhook) und gehst live, postet auch das Testprofil. Zum reinen Anschauen nichts verbinden oder die Plattform pausieren.
- **Wieder auf „neu“:** Test-App beenden (Symbol neben der Uhr → Beenden), dann Doppelklick auf `app\Testprofil-zuruecksetzen.bat`. Das löscht nur den Ordner `_testprofil` und die Test-Zugangsdaten.

## 7. Wenn etwas schiefgeht

- **Übersicht → Statusbereich** (oben) zeigt je Plattform „gepostet“, „Fehler“ (mit Grund) oder „unklar“.
- **Unklar** heißt: Die Verbindung brach beim Senden ab. Die Nachricht ist vielleicht angekommen. Die App sendet absichtlich nicht nochmal. Schau im Kanal nach und klick **ist angekommen** oder **fehlt**. Danach kannst du mit **Jetzt posten** nachholen.
- **Protokoll** (Knopf oben; ab 0.12.0 mit zwei Reitern **Protokoll | Verlauf**) zeigt jede Zeile, der Reiter „Verlauf“ die Ereignisse als Tabelle. Unter Einstellungen → Daten-Ordner liegen die Tagesdateien.
- **Windows-Benachrichtigung (ab 0.12.0):** Klappt ein Post nicht (Fehler, unklar, kein Zugang), zeigt Windows nach der Post-Runde eine Meldung, z. B. „Live-Start: bitte nachsehen – X: Fehler · gepostet: Discord“. Eine Meldung je Runde, nicht je Plattform. Einstellungen → Programm: abschaltbar, auf Wunsch auch, wenn alles gepostet wurde. Die Meldung braucht das Symbol neben der Uhr. Ein Klick darauf öffnet das Fenster nicht.
- Typische Meldungen: „OBS-WebSocket-Passwort stimmt nicht“, „X: Fehler 402 (kein Guthaben)“, „X: Fehler 403 (Rechte? … Access Token NEU erzeugen)“, „Discord kennt diesen Webhook nicht“.

## 8. Autostart

> **Navigation (ab 0.13.0):** Einstellungen → Programm → **„Navigation: oben | seitlich“**. Seitlich steht links eine Leiste mit Symbol und Name. Der Knopf « klappt sie auf Symbole ein, der Name steht dann im Tooltip. Die App merkt sich beides. Im schmalen Fenster (unter etwa 1050 Pixel) ist die Seitenleiste immer eingeklappt. Oben steht die Navigation dann in einer eigenen Zeile unter dem Titel.
> **Ab 0.16.0 ohne Kopfband:** Bei „seitlich“ gibt es oben keine Leiste mehr. Logo, Navigation, Live-Zustand („nicht live“ / „LIVE“) und Version stehen dann in der Seitenleiste. Ein Klick auf die Version öffnet „Versionen“. Eingeklappt zeigt die Leiste das Logo-Zeichen, den Live-Zustand als Punkt (Text im Tooltip) und die Versionsnummer.

Einstellungen → **Mit Windows starten**. Die App startet dann unsichtbar, nur mit dem Symbol neben der Uhr.

## 8a. Hell oder dunkel (ab 0.14.0)

Einstellungen → Programm → **Erscheinungsbild**: **wie Windows** (Standard; folgt Windows → Einstellungen → Personalisierung → Farben → „App-Modus“, auch während die App läuft), **hell** oder **dunkel**. Das Logo oben links wechselt mit.

## 8b. Version und Updates

- **Version:** Rechts oben steht die Version, z. B. `v0.8.0`. Ein Klick darauf öffnet **„Versionen“**: Was in jeder Version neu ist, und ob es eine neuere gibt.
- **Suche:** Die App fragt einmal am Tag bei GitHub nach der neuesten Version. Abschalten: Einstellungen → Programm → **„Einmal täglich nach Updates suchen“**. Von Hand: im Fenster „Versionen“ → **„Jetzt suchen“**. Dabei sieht GitHub nur deine IP-Adresse und den Programmnamen mit Version, keine Zugangsdaten und keine Daten aus der App.
- **Neue Version:** Neben der Versionsnummer erscheint **„Update“**.
  - Installierte Version: **„Herunterladen und installieren“**. Die App lädt den Installer, prüft seine Prüfsumme, startet ihn und beendet sich. Der Installer startet sie danach wieder. Während eines Streams geht das nicht.
  - Portable Version: **„Zur Download-Seite“**, ZIP laden und über den alten Ordner entpacken (der Ordner `daten\` bleibt).
- **Nach einem Update:** Die App zeigt einmal von selbst, was neu ist.

## 9. Wo liegt was

- Programm: `Live-Posting\app\`
- Daten (Einstellungen, Protokolle, Verlauf, Bilder, Stream-Stand, `videos.json` = bekannte und gemeldete Videos): `%APPDATA%\FX OnAir Relay\` (bis 0.13.0: `%APPDATA%\FXDE84 Live-Posting\`, bleibt als Sicherung). Liegt neben dem Programm eine Datei `portable.txt`, stattdessen im Unterordner `daten\` (portable Version).
- **Python aus dem Microsoft Store:** Windows legt die Daten dann heimlich in `%LOCALAPPDATA%\Packages\PythonSoftwareFoundation.Python…\LocalCache\Roaming\FX OnAir Relay\`. Einstellungen zeigt ab 0.12.0 diesen echten Ort, und **„Daten-Ordner öffnen“** öffnet ihn. Mit der fertigen .exe (MVP 4) entfällt die Umleitung.
- **Aufbewahrung und Löschen (ab 0.7.2):** Protokoll, Verlauf und gemerkte YouTube-Videos löscht die App nach **30 Tagen** von selbst. Den YouTube-Kanalnamen liest sie täglich neu. Sofort löschen: Einstellungen → **„Verlauf und Protokoll jetzt löschen“**. Zugänge ganz löschen: Einrichtung → **„Zugang löschen“**, bei YouTube und Twitch **„Zugang ganz entfernen“** (widerruft die Anmeldung und löscht auch Client-ID und Clientschlüssel), bei Kick **„Entfernen“**.
- Zugangsdaten: nur in der Windows-Anmeldeinformationsverwaltung. Das Testprofil hat eigene Einträge („FX OnAir Relay (Test)“) und eigene Daten in `app\_testprofil\`.
