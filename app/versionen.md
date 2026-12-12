# Versionsverlauf – FX OnAir Relay

Neueste Version oben. Die App zeigt diese Liste unter dem Klick auf die Versionsnummer (rechts oben, bei seitlicher Navigation unten in der Seitenleiste).

## 0.21.4 – 12.12.2026
- **Streamlabs Desktop:** Fehlermeldungen und die Kurzfassung in der Karte „Programm verbinden“ nennen den Weg der aktuellen Fassung: Einstellungen → Mobil → Verbindungen zu Dritten → „Verbindungen von Drittanbietern zulassen“. Der alte Name „Remote Control“ steht für ältere Fassungen dabei.
- **Meld Studio:** In Meld musst du nichts mehr einschalten, wenn Meld auf demselben PC läuft wie die App. Der Schalter „Allow remote connections“ öffnet Meld für das ganze Netzwerk (ohne Passwort) und ist nur noch für Meld auf einem anderen PC nötig. Karte und Fehlermeldung sagen das so.

## 0.21.3 – 12.12.2026
- **„Weiß ich nicht“ beim Programm:** Die Karte „Programm verbinden“ sagt jetzt „Programm noch nicht gewählt“ statt OBS. Geöffnet fragt sie zuerst „Womit gehst du live?“ – OBS Studio, Streamlabs, Meld, PRISM, vMix oder **„Nur über Kanal“**. Nach der Wahl eines Programms kommen Adresse, Port und Passwort; „Nur über Kanal“ blendet die Karte aus (zurück über „Plattform hinzufügen“).
- Übersicht und Statusleiste zeigen in diesem Fall „Programm – noch nicht gewählt“ bzw. „keine Live-Erkennung“, kein „OBS“; das Hinweisband meldet nichts.

## 0.21.2 – 11.12.2026
- Wechselst du in der Karte „Programm verbinden“ das Programm (zum Beispiel von OBS Studio auf Streamlabs Desktop), zeigt das Tutorial jetzt die Schritte für das neue Programm.
- Vorbereitung: Die App unterscheidet jetzt, ob du ein Streaming-Programm gewählt hast, noch keines („Weiß ich nicht“) oder den Start nur über deinen Kanal erkennen lassen willst. Zu sehen ist das mit der nächsten Version – dann steht bei „Weiß ich nicht“ nicht mehr „OBS“.

## 0.21.1 – 11.12.2026
- Die Kurzfassung der Anleitung in einer geöffneten Karte ist jetzt immer zugeklappt – auch wenn das Tutorial rechts eingeklappt oder ausgeschaltet ist.
- Discord-Karte: „YouTube öffnen“ schließt die Discord-Karte und öffnet die YouTube-Karte (öffnete vorher wieder Discord).
- Übersicht, Vorschau „So würde gepostet“: zeigt nur die gewählten (oder eingerichteten) Post-Plattformen; Neues Video, Neuer Short und Premiere stehen nur zur Wahl, wenn bei YouTube „Neue Videos … melden“ an ist.

## 0.21.0 – 11.12.2026
- Das gelbe **Hinweisband** erscheint jetzt auch in der **Einrichtung** (oben im festen Kopf) und in den **Vorlagen** – nicht auf Protokoll und Einstellungen. Ein dauerhafter Fehler (z. B. falsches Passwort, abgelaufene Anmeldung) kommt sofort, „gerade nicht verbunden“ weiter erst nach 30 Sekunden. In der Einrichtung öffnet „Karte öffnen“ die Karte direkt.
- Einrichtung: Die Karten **Twitch, YouTube und Kick** werden gelb („Gerade nicht verbunden“), wenn ihre Live-Erkennung gerade keine Verbindung hat – wie das Streaming-Programm. Die Zahl an „Einrichtung“ steigt dadurch nicht.
- **Neues Video, Neuer Short und Premiere** erscheinen nur noch, wenn bei YouTube „Neue Videos, Shorts und Premieren melden“ angehakt ist: in der Discord-Zuordnung (mit Hinweis, wo man es einschaltet), auf der Karte „Einschalten“ und als Reiter in den Vorlagen. Gespeicherte Zuordnungen bleiben erhalten.
- Die Karten **„Einschalten“** und **„Dein Kanal“** zeigen nur noch die Plattformen, die du im Assistenten gewählt (oder schon eingerichtet) hast – wie die Übersicht. Ein schon gespeicherter Kanal-Link bleibt sichtbar.
- Auch die **Vorlagen** zeigen nur die Reiter der gewählten (oder eingerichteten) Post-Plattformen; „In andere Plattform kopieren“ bietet nur diese an.
- `{plattform}` folgt jetzt den Antworten im Assistenten: Wer z. B. nur auf Kick streamt, hat nicht mehr Twitch voreingestellt. Eine nicht gewählte Plattform bleibt nur, wenn für sie schon ein Link gespeichert ist.

## 0.20.0 – 10.12.2026
- Tutorial in der Einrichtung:
  - Der Knopf **„Tutorial“** klappt jetzt nur den Text ein. Rechts bleibt eine schmale Leiste mit dem Logo und dem Stand jeder Plattform; der Name steht im Tooltip. Ein Klick auf ein Logo klappt das Tutorial wieder auf und zeigt diese Plattform.
  - Ganz aus (ohne Leiste) ist das Tutorial nur über Einstellungen → „Einrichtungs-Tutorial“. Dann schaltet der Knopf „Tutorial“ es wieder an.
  - **„Fertig“** im letzten Schritt springt zur nächsten offenen Plattform – auch zu einer, die weiter oben steht. Ist alles eingerichtet, klappt das Tutorial ein und es erscheint kurz „Alles eingerichtet ✔“.
- Die Zahl an „Einrichtung“ zählt ein getestetes Streaming-Programm nicht mehr als offen, nur weil es gerade nicht läuft. Die Karte bleibt dabei gelb („getestet, gerade nicht verbunden“).
- Übersicht: Ein gelbes **Hinweisband** unter der Einleitung meldet, wenn die Live-Erkennung länger als 30 Sekunden nicht verbunden ist – z. B. „OBS ist nicht verbunden. Starte OBS – die App verbindet sich von selbst.“ Es verschwindet von selbst, sobald die Verbindung steht. Bei einem dauerhaften Fehler (z. B. falsches Passwort) gibt es den Knopf „Karte öffnen“.

## 0.19.2 – 10.12.2026
- Vorbereitung für das einklappbare Tutorial: Die App merkt sich jetzt, ob der Inhalt des Tutorials eingeklappt ist (die Plattform-Leiste bleibt dabei sichtbar). Das gilt auch nach einem Neustart. Zu sehen ist es erst mit der nächsten Version der Oberfläche.
- Wohin die App beim Start geht, hängt weiter nur am Stand des Tutorials – nicht am Einklappen und nicht daran, ob dein Streaming-Programm gerade läuft.

## 0.19.1 – 08.12.2026
- Einrichtung: Öffnest du eine Karte, bleibt ihr Platz im Raster frei (gestrichelter Umriss). Die anderen Karten rutschen nicht mehr nach.

## 0.19.0 – 08.12.2026
- Einrichtung aufgeräumt:
  - Die Karten sind schmaler und höher, immer drei nebeneinander und mittig – auch wenn das Tutorial ausgeblendet ist.
  - Die Karten zeigen, ob eine Plattform beim Live-Start postet: **Eingeschaltet**, **Pausiert** oder **Nicht eingeschaltet**. Der Punkt oben rechts wird dann gelb.
  - Die Karte „Einschalten“ zeigt je Plattform „an“, „pausiert“, „aus“ oder „kein Zugang“.
  - Oben stehen zwei Knöpfe: **„Einrichtung“** (früher „Fragen neu beantworten“) und **„Tutorial“** zum Ein- und Ausblenden. „Tutorial ausblenden“ unten in der Tab-Leiste ist weg.
  - Der Kopf mit Titel und Knöpfen bleibt beim Scrollen stehen.
- Eine geöffnete Karte erscheint jetzt als kleineres, leicht durchscheinendes Fenster. Nur die Kartenfläche dahinter wird abgedunkelt; Tutorial, Knöpfe und Navigation bleiben bedienbar. Ein Klick daneben schließt das Fenster.
- Übersicht: Das Symbol bei „Bereit“ hat jetzt die App-Farbe statt Grün.

## 0.18.2 – 08.12.2026
- Einrichtung, Tutorial: Beim Schritt „Programm verbinden“ steht jetzt der Name deines Programms, z. B. „Streamlabs-Test geklappt“ statt immer „OBS-Test geklappt“.
- Vorbereitet für den Baustein „Dein Kanal & Einschalten“: Fehlt dort nur noch etwas in der App (Kanal speichern oder eine Plattform einschalten), steht „Fast fertig – in der App fehlt noch: …“ mit dem offenen Schritt – nicht mehr „der Test fehlt“, denn da wird nichts getestet. Sichtbar, sobald die Tutorial-Texte dafür nachgezogen sind.

## 0.18.1 – 08.12.2026
- Einrichtung, Tutorial: Ein Schritt, den die App selbst prüfen kann (z. B. „Zugang testen“), wird **nur noch abgehakt, wenn der Test wirklich geklappt hat**. Bisher reichte „Weiter“ – dann stand „Alle Schritte erledigt ✔“, obwohl z. B. kein Discord-Webhook eingetragen war.
  - Bei diesen Schritten gibt es kein „Hab ich schon“ mehr. „Weiter“ blättert nur weiter. Daneben steht: „Wird von selbst abgehakt, sobald der Test geklappt hat.“
  - Fehlt nur noch der Test, zeigt der Tab den gelben Punkt und oben steht „Fast fertig – der Test in der App fehlt noch.“
  - Schritte außerhalb der App (z. B. Webhook in Discord anlegen) hakst du wie bisher mit „Weiter“ oder „Hab ich schon“ ab.
  - Ist eine Plattform schon eingerichtet und getestet, ist ihr Schritt sofort abgehakt – du musst nichts klicken.
  - Löschst du einen Zugang, ist sein Schritt wieder offen.

## 0.18.0 – 07.12.2026
- Einrichtung, Tutorial rechts neu:
  - Jede Plattform hat jetzt einen **Tab am rechten Rand**, mit Symbol, Namen und Stand: ✔ für fertig, „1/10“ für erledigte Schritte, ein gelber Punkt für „fast fertig“. Ein Klick wechselt, du landest wieder bei dem Schritt, an dem du warst.
  - Die Tabs gehen auch mit der Tastatur: Pfeiltasten, Enter oder Leertaste.
  - Unter den Tabs: „+ Plattform hinzufügen“, ganz unten „Tutorial ausblenden“.
  - Das Tutorial ist schmaler und liest sich leichter. Die Karten links haben mehr Platz.
  - Im schmalen Fenster stehen die Tabs als Reihe über dem Text.
  - „Alle Schritte“ ist anfangs zugeklappt.
- Screenshots stehen direkt im Text an der passenden Stelle, so breit wie der Text. Ein Klick vergrößert sie.
- Die vom Tutorial vorgeschlagene Karte hat keinen grünen Rahmen mehr. Das Schild „Tutorial …“ auf der Karte bleibt.
- „Dein Setup“ im Assistenten: Hat eine Plattform noch offene Fragen, steht dort „bis zu 23 Schritte“. Die Zeile „Live-Erkennung“ sagt, wie die App deinen Start erkennt.
- Behoben: Angeklickte Antworten auf die Fragen im Tutorial (z. B. bei Meta) gingen verloren, wenn sich die Spalte neu aufbaute, bevor du „Weiter“ geklickt hast.

## 0.17.0 – 07.12.2026
- Neu: Die App erkennt deinen Live-Start jetzt auch direkt über **Streamlabs Desktop, PRISM Live Studio, Meld Studio und vMix**, nicht nur über OBS.
  - Die Karte „OBS verbinden“ heißt jetzt **„Programm verbinden“**. Dort wählst du dein Programm. Hast du es in den Einstiegsfragen genannt, ist es schon gewählt.
  - Streamlabs braucht den API-Token (Einstellungen → Remote Control). PRISM braucht wie OBS das WebSocket-Passwort.
  - Meld und vMix haben kein Passwort, ein Klick auf „Verbindung testen“ reicht.
  - Die App liest nur, ob du live bist. Sie startet oder stoppt nie einen Stream.
- XSplit, Handy, Konsole und Browser erkennt die App weiter über Twitch, YouTube oder Kick.
- Übersicht und Live-Marke zeigen den Namen deines Programms statt immer „OBS“.

## 0.16.1 – 07.12.2026
- Behoben: Die App hat sich beim Start immer mit OBS auf diesem PC verbunden, auch wenn du OBS gar nicht eingerichtet hast. Im Protokoll stand dann „OBS verlangt ein Passwort“ oder „OBS antwortet nicht“. Jetzt verbindet sie sich erst, wenn ein OBS-Passwort gespeichert ist oder „Verbindung testen“ geklappt hat.
- Geändert: Ohne Einrichtung steht in der Übersicht „Noch keine Live-Erkennung eingerichtet“, OBS ist grau, und die Live-Marke sagt „keine Live-Erkennung“.

## 0.16.0 – 07.12.2026
- Übersicht neu aufgebaut:
  - Oben ein kurzer Text, was die App macht.
  - Darunter drei gleich hohe Karten nebeneinander: **Status**, **Posten beim Live-Start** und **Titel und Kategorie (Ersatz)**.
  - Die Vorschau steht weiter darunter.
- Die Status-Karte zeigt jede Quelle mit ihrem Zustand, nicht mehr nur als Punkt.
- Seitliche Navigation ohne Kopfband: Logo, Live-Zustand und Version stehen dann in der Seitenleiste, auch eingeklappt.

## 0.15.0 – 07.12.2026
- Neu: **Willkommen** beim ersten Start – mit Logo, kurzer Erklärung und vier Kacheln. „Einrichtung starten“ oder „Überspringen“.
- Neu: **Einstiegs-Assistent** mit einer Frage pro Seite: Womit gehst du live? Wo streamst du? Wo sollen deine Posts hin?
  - Antworten als Karten mit Symbol und kurzer Zeile, mit Maus oder Tastatur (Tab, Leertaste, Enter).
  - Der ?-Knopf neben der Frage klappt die Hilfe auf. Zu X und Instagram gibt es gleich einen Hinweis.
  - „Dein Setup“ zeigt am Ende, was du einrichtest und wie viele Schritte es sind. „Los geht's“ öffnet die Einrichtung beim ersten Baustein.
- Neu: Beim Start geht die App dahin, wo du stehst: in die Einrichtung an die gemerkte Stelle, sonst auf die Übersicht. Hast du übersprungen, kommt der Assistent beim nächsten Start noch einmal – mit „Nicht mehr anzeigen“.
- Neu: Einstellungen → Programm → „Einrichtungs-Tutorial“ (an/aus, wie „Tutorial ausblenden“).
- Geändert: Das Pop-up „Ein paar Fragen vorab“ gibt es nicht mehr. „Plattform hinzufügen“ öffnet jetzt den Assistenten, mit deinen bisherigen Antworten.
- Geändert: Auch die späteren Fragen im Tutorial haben jetzt den ?-Knopf. Ist schon etwas eingerichtet, steht oben im Tutorial der Hinweis „Postet die App bei dir schon?“.
- Wer die App schon benutzt hat, sieht kein Willkommen.

## 0.14.0 – 07.12.2026
- Neuer Name: **FX OnAir Relay** (bisher „FXDE84 Live-Posting“), mit neuem Logo und neuem Symbol.
- Beim ersten Start zieht die App alles einmal um:
  - Einstellungen, Vorlagen, Bilder und Verlauf kommen in den neuen Datenordner. Der alte Ordner bleibt als Sicherung liegen.
  - Deine Zugänge im Windows-Tresor bekommen den neuen Namen. Die alten Einträge werden erst gelöscht, wenn alles übertragen ist.
  - Autostart und Desktop-Verknüpfung zeigen auf die neue App.
- Neu: hell und dunkel. Einstellungen → Programm → „Erscheinungsbild“: wie Windows (Standard), hell oder dunkel.
- Geändert: neue Farben (Graphit und Mint, im hellen Modus Grauweiß und Petrol). Rot gibt es nur für „live“, Fehler sind orange-rot.
- Geändert: Die Standardfarbe der Discord-Embeds ist jetzt Mint.
- Läuft die alte Version noch, startet die neue nicht und sagt dir das. Sonst würden beide posten.

## 0.13.0 – 07.12.2026
- Neu: Embed-Nachrichten für Discord (Vorlagen → Discord → „Embed-Nachrichten“) mit sichtbarem Editor im Discord-Look:
  - Absender-Name und -Bild, Text über den Embeds.
  - Bis zu 10 Embeds mit Farbe, Autor, Titel und Link, Beschreibung, bis zu 25 Feldern, Vorschaubild, großem Bild, Fußzeile und Zeitstempel.
  - Bis zu 5 Link-Buttons.
  - Platzhalter in allen Feldern, {text} setzt deine Textvariante ein.
  - Beim Live-Start gibt es ein eigenes Design „Nach dem Stream“.
- Neu: Navigation wahlweise seitlich und auf Symbole einklappbar (Einstellungen → Programm).
- Geändert: Solange die Einstiegsfragen offen sind, zeigt die Einrichtung nur „Plattform hinzufügen“ und das Tutorial nur einen Hinweis. Übersicht und „Posten beim Live-Start“ zeigen dann nur schon Eingerichtetes.
- Geändert: Einstellungen mittig. Im schmalen Fenster steht die Navigation in einer eigenen Zeile unter dem Titel.

## 0.12.0 – 07.12.2026
- Neu: Discord-Nachrichten als Karte – Titel mit Link, dein Text, Kategorie, großes Bild, violette Leiste. Einzeln einschaltbar für Live-Start, Videos, Shorts und Premieren (Vorlagen → Discord-Optionen).
- Neu: Nach dem Stream ändert die App die Discord-Nachricht vom Live-Start, z. B. „war live – Aufzeichnung“, ohne den Rollen-Ping. Das passiert erst, wenn das Neustart-Fenster vorbei ist. Neuer Platzhalter {dauer}.
- Neu: Windows-Benachrichtigung, wenn ein Post nicht klappt (auf Wunsch auch, wenn alles gepostet wurde). Einstellungen → Programm.
- Neu: „So würde gepostet“ zeigt jede Plattform wie einen echten Post. Bei Videos steht ein gekennzeichnetes Beispielbild für das Vorschaubild. Die Auswahl heißt jetzt „Ereignis“.
- Neu: Die Übersicht zeigt alle Verbindungen – Quellen und Plattformen, die du in den Einstiegsfragen gewählt oder schon eingerichtet hast.
- Geändert: Protokoll und Verlauf liegen unter einem Knopf, mit zwei Reitern. Die Einstellungen stehen untereinander.
- Behoben: „Daten-Ordner öffnen“ meldete mit Python aus dem Microsoft Store „Pfad nicht verfügbar“. Die App öffnet jetzt den Ordner, in dem Windows die Daten wirklich ablegt.

## 0.11.2 – 06.12.2026
- Neu: Testprofil zum Ausprobieren – „Testprofil-Start.bat“ startet die App wie bei einem neuen Nutzer, mit eigenem Datenordner und eigenen Zugangsdaten. Die echte Einrichtung bleibt unberührt, beide können gleichzeitig laufen. Oben steht „Testprofil“; Autostart, Desktop-Verknüpfung und Update-Installation sind dort gesperrt.
- Neu: „Testprofil-zuruecksetzen.bat“ setzt das Testprofil wieder auf „neu“.

## 0.11.1 – 03.12.2026
- Behoben: Nach dem Schließen ins Symbol neben der Uhr blieb das Fenster beim Zurückholen grau und reagierte nicht (Fehler seit 0.1.0, Ursache in pywebview unter Windows). Das Fenster wird jetzt anders ausgeblendet.

## 0.11.0 – 03.12.2026
- Neu: Vorlagen-Seite neu gestaltet – Editor mit Werkzeugleiste, Platzhalter-Menü, farbig hinterlegte Platzhalter (vertippte gelb), Zeichenbalken und Vorschau, die beim Scrollen stehen bleibt.
- Neu: Emoji-Auswahl mit allen Emojis, Suche auf Deutsch („feuer“ → 🔥), „Zuletzt benutzt“ und Hautfarbe. Funktioniert ohne Internet.
- Neu: Formatierung für Discord per Knopf oder Strg+B/I/U: fett, kursiv, unterstrichen, durchgestrichen, Spoiler, Zitat – die Vorschau zeigt sie.
- Neu: Bis zu fünf Textvarianten je Vorlage. Die App nimmt bei jedem Stream (und jedem Video) zufällig eine, nie zweimal hintereinander dieselbe.
- Neu: Vorlage mit einem Klick in eine andere Plattform kopieren; ein Punkt am Reiter zeigt ungespeicherte Änderungen.
- Behoben: Ein sehr langer X-Text ohne Leerzeichen ließ die Vorschau (und das Posten) hängen.

## 0.10.1 – 02.12.2026
- Geändert: Die Übersicht ist auf großen Bildschirmen begrenzt breit und mittig, mit mehr Luft zwischen den Karten.
- Geändert: „Bereit“ ist eine kompakte Zeile; die Pillen zeigen nur Programm und Status-LED (Details beim Darüberfahren). „Neu verbinden“ erscheint nur, wenn OBS nicht verbunden ist.
- Geändert: „Nächster Stream“ heißt jetzt „Titel und Kategorie (Ersatz)“ – die Felder gelten nur, wenn Twitch, YouTube oder Kick keinen Titel liefern.
- Geändert: „Probe“ heißt jetzt „Vorschau“, steht unter den beiden Karten und zeigt die Plattformen nebeneinander.

## 0.10.0 – 02.12.2026
- Neu: Die Übersicht beginnt mit einem großen Statusbereich: „Bereit“, „Live erkannt – Post in … s“ oder „Du bist live“ mit Dauer, dazu je Quelle (OBS, Twitch, YouTube, Kick) eine Pille mit Verbindungsstand. Die Posts des laufenden Streams stehen direkt darunter.
- Geändert: Links „Nächster Stream“ und „Probe“, rechts „Posten beim Live-Start“ als Liste mit einer Zeile je Plattform (Symbol, Zustand, Schalter Pause und An). Die Karte „Einschalten“ in der Einrichtung nutzt dieselben Zeilen.

## 0.9.3 – 02.12.2026
- Geändert: Einrichtung neu aufgeteilt – links die Karten (40 %), rechts das Tutorial (60 %). Die Karten sind gleich groß, drei pro Reihe, mit Symbol, farbigem Stand-Punkt (grün eingerichtet, gelb angefangen, grau offen) und kurzen Infos, z. B. Webhook-Name oder Kanal.
- Geändert: Im Tutorial steht der Screenshot neben dem Text; im schmalen Fenster darunter. Ein Klick vergrößert ihn wie bisher.
- Geändert: In einer geöffneten Karte steht die Anleitung als zugeklappte „Kurzfassung“. Ist das Tutorial ausgeblendet, ist sie gleich aufgeklappt.

## 0.9.2 – 02.12.2026
- Geändert: Neuer Look – Nachtblau und Violett, runde Ecken, Schrift Sora (liegt der App bei, sonst Segoe UI), keine Großbuchstaben-Überschriften mehr.
- Geändert: Menü und Reiter als Pillen, der aktive Eintrag ist violett hinterlegt. Rot gibt es nur noch für „live“.
- Geändert: In schmalen Fenstern (ab 900 Pixel Breite) bleibt die Kopfzeile einzeilig.

## 0.9.1 – 02.12.2026
- Geändert: Die Erklär-Kästchen im Tutorial zeigen den Namen des Begriffs als Überschrift (z. B. „Business-Portfolio“).

## 0.9.0 – 02.12.2026
- Neu: Einrichtungs-Tutorial direkt in der Einrichtung. Links stehen kompakte Karten (ein Klick öffnet die Felder), rechts erklärt das Tutorial Schritt für Schritt, was zu tun ist und warum.
- Neu: Beim ersten Öffnen der Einrichtung drei kurze Fragen (womit und wo du streamst, wo gepostet werden soll). Danach zeigt die Einrichtung nur die Karten, die du brauchst. Weitere Plattformen kommen über „Plattform hinzufügen“ dazu.
- Neu: Klappt der Test einer Plattform, gilt ihr Tutorial-Teil automatisch als erledigt. Das Tutorial lässt sich ausblenden.
- Neu: Formular für die eigene Datenschutzerklärung (Meta und YouTube) mit fertigem Mustertext zum Kopieren, und eine Prüfung der veröffentlichten Seite.
- Neu: Findet „Seiten suchen“ eine Facebook-Seite ohne verbundenes Instagram, sagt die App das deutlich.

## 0.8.0 – 02.12.2026
- Neu: Die Versionsnummer steht rechts oben. Ein Klick darauf zeigt diesen Versionsverlauf und den Stand der Update-Suche.
- Neu: Die App sucht einmal am Tag bei GitHub nach einer neuen Version und zeigt dann „Update“ neben der Versionsnummer. Abschaltbar unter Einstellungen.
- Neu: „Herunterladen und installieren“ für die installierte Version: Die App lädt den Installer, prüft seine Prüfsumme, startet ihn und beendet sich. Während eines Streams geht das nicht.
- Neu: Nach einem Update zeigt die App einmal, was neu ist.

## 0.7.2 – 02.12.2026
- Neu: Protokoll, Verlauf und gemerkte YouTube-Videos werden nach 30 Tagen automatisch gelöscht.
- Neu: Der YouTube-Kanalname wird täglich neu gelesen.
- Neu: „Zugang ganz entfernen“ bei Twitch und YouTube.
- Neu: „Verlauf und Protokoll jetzt löschen“ unter Einstellungen.

## 0.7.1 – 02.12.2026
- Geändert: Die YouTube-Einrichtung führt über ein normales Google-Projekt (Zielgruppe „Extern“, Status „In Produktion“, Client „Desktopanwendung“). Das klappt auch mit Brand-Kanälen.
- Neu: Knöpfe in der YouTube-Einrichtung öffnen direkt die passenden Google-Seiten.
- Behoben: Bricht die YouTube-Anmeldung nach dem Zustimmen ab, schließt „Testen“ sie ab, ohne neue Anmeldung.
- Geändert: Klarere Hinweise beim Warten auf die Google-Anmeldung.

## 0.7.0 – 01.12.2026
- Geändert: YouTube-Anmeldung im Browser statt mit Gerätecode. Bestehende Anmeldungen laufen weiter.

## 0.6.2 – 27.11.2026
- Behoben: Nach einem abgebrochenen Test-Stream wird der echte Stream gleich danach normal gepostet.
- Behoben: „Alles pausieren“ und wieder Aufheben lässt einzeln pausierte Plattformen pausiert.

## 0.6.1 – 27.11.2026
- Geändert: Twitch- und Google-Anmeldecodes stehen nicht mehr im Protokoll.
- Behoben: Beim Erneuern des Meta-Zugangs mit derselben Seite bleiben Facebook und Instagram eingeschaltet.
- Neu: Nach „Übernehmen“ der Facebook-Seite zeigt die App, was mit Facebook und Instagram passiert ist.

## 0.6.0 – 27.11.2026
- Neu: YouTube-Premieren als eigene Meldung, gepostet beim Start der Premiere.

## 0.5.0 – 26.11.2026
- Neu: Mehrere Discord-Kanäle, je Meldung wählbar.
- Neu: Meldungen für neue YouTube-Videos und Shorts, mit eigenen Texten je Plattform.
- Neu: Platzhalter {beschreibung} für Video-Meldungen.

## 0.4.0 – 24.11.2026
- Neu: Live-Erkennung über YouTube und Kick, Titel und Kategorie von dort.

## 0.3.0 – 24.11.2026
- Neu: Live-Erkennung über Twitch, Titel und Kategorie von Twitch.

## 0.2.0 – 24.11.2026
- Neu: Posten auf einer Facebook-Seite und auf Instagram.

## 0.1.0 – 24.11.2026
- Erste Version: Live-Erkennung über OBS, Posten auf Discord und X.
- Vorlagen mit Platzhaltern und Vorschau, eigenes Bild je Plattform.
- Einrichtungs-Assistent mit Test je Zugang, Trockenlauf „So würde gepostet“, Pause je Plattform.
- Läuft im Hintergrund mit Symbol neben der Uhr, Autostart mit Windows, Desktop-Verknüpfung, Protokoll und Verlauf.
