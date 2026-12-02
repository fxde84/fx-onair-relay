# Datenschutz-Vorlage (Mustertext für den eigenen Google-/YouTube-Zugang)

Diese Datei ist **kein Baustein**. Die App liest sie im Tutorial-Schritt `yt-datenschutz-text` (Kontrollpunkt `datenschutz:ausfuellen-youtube`). Sie funktioniert genauso wie `datenschutz-vorlage.md` (Meta) – gleiche Regeln, gleiches Formular, anderer Text:
1. Sie zeigt die Felder unten als Formular.
2. Erst wenn alle Pflichtfelder gültig ausgefüllt sind, erzeugt sie den fertigen Text (Knopf „Kopieren“) – vorher geht es im Tutorial nicht weiter.
3. Die Werte merkt sie sich.

**Felder mit gleicher Kennung in beiden Vorlagen** (`name`, `anschrift`, `email`, `anbieter`) werden übernommen: Wer die Meta-Vorlage schon ausgefüllt hat, sieht sie hier vorausgefüllt (änderbar). `youtube_kanal` und `google_app_name` sind absichtlich eigene Kennungen, weil sie etwas anderes bedeuten als `kanal` und `app_name` bei Meta.

Regeln (Referenz: `vorlage_fuellen()` in `pruefen.py`):
- `{{kennung}}` wird durch den Wert des Feldes ersetzt. `{{datum}}` setzt die App selbst ein (heutiges Datum, TT.MM.JJJJ).
- Pflichtfelder (`pflicht: ja`) dürfen nicht leer sein, dürfen keine eckigen oder geschweiften Klammern enthalten und nicht dem Beispiel im Feldtext entsprechen.
- `art: email` muss wie eine E-Mail-Adresse aussehen (etwas@etwas.de).
- Ist ein freiwilliges Feld (`pflicht: nein`) leer, entfernt die App die ganze Zeile, in der es steht.
- `vorschlag:` füllt das Feld am Anfang vor; der Nutzer kann es ändern.
- Der fertige Text ist schlichter Text ohne Markdown (wird in Google Sites oder eine eigene Website eingefügt).

Was Google von der Datenschutzerklärung einer App mit YouTube-Zugriff verlangt (YouTube API Services – Entwicklerrichtlinien, Abschnitt III, geprüft 02.12.2026), und wo es im Text steht:
- Hinweis, dass die App YouTube-API-Dienste nutzt, mit Verweis auf die YouTube-Nutzungsbedingungen → Abschnitt 1
- Verweis auf die Datenschutzerklärung von Google → Abschnitt 1 und 6
- Welche Daten abgerufen, gespeichert, genutzt und weitergegeben werden → Abschnitte 3 bis 6
- Wie man den Zugriff widerrufen kann (Sicherheitseinstellungen des Google-Kontos) → Abschnitt 7
- Kontakt für Fragen und Löschung → Abschnitte 2 und 7

Das ist ein Muster und keine Rechtsberatung. Der Tutorial-Schritt sagt das dem Nutzer ausdrücklich.

## Feld: name
text: Dein vollständiger Name – du bist für deine Google-App verantwortlich (z. B. Max Mustermann)
art: text
pflicht: ja

## Feld: anschrift
text: Deine Postanschrift, falls du sie angeben willst oder musst (z. B. Musterstraße 1, 12345 Musterstadt) – freiwillig
art: text
pflicht: nein

## Feld: email
text: E-Mail-Adresse für Datenschutz-Anfragen – sie wird öffentlich sichtbar und muss funktionieren (z. B. kontakt@beispiel.de)
art: email
pflicht: ja

## Feld: youtube_kanal
text: Name deines YouTube-Kanals
art: text
pflicht: ja

## Feld: google_app_name
text: Name deiner App bei Google (so, wie du sie in der Google Cloud Console angelegt hast)
art: text
pflicht: ja
vorschlag: Live-Posting

## Feld: anbieter
text: Wo veröffentlichst du diese Datenschutzerklärung?
art: text
pflicht: ja
vorschlag: Google Sites

## Text
```text
Datenschutzerklärung – YouTube-Anbindung

Stand: {{datum}}

1. Worum es geht
Diese Datenschutzerklärung gilt für meine Google-App „{{google_app_name}}“. Ich nutze sie ausschließlich selbst, zusammen mit dem Programm „FXDE84 Live-Posting“ auf meinem eigenen PC. Die App fragt bei YouTube nach, ob mein YouTube-Kanal „{{youtube_kanal}}“ gerade live ist, und holt den Titel des Livestreams, damit ich ihn auf meinen eigenen Konten ankündigen kann.
Diese App nutzt die YouTube-API-Dienste. Mit der Nutzung gelten die Nutzungsbedingungen von YouTube (https://www.youtube.com/t/terms) und die Datenschutzerklärung von Google (https://policies.google.com/privacy).

2. Verantwortlich
{{name}}
{{anschrift}}
E-Mail: {{email}}

3. Auf welche Daten die App zugreift
Die App erhält von mir über die Anmeldung bei Google nur ein einziges Recht: meinen YouTube-Kanal lesend abzurufen („YouTube-Konto abrufen“). Sie kann nichts an meinem Kanal ändern, nichts hochladen und nichts löschen.
Abgerufen werden:
- Name, Kennung und Handle (@name) meines YouTube-Kanals,
- Titel, Kennung und Startzeit meines gerade laufenden Livestreams (private Livestreams werden nicht weitergemeldet).
Die App liest keine Kommentare, Chat-Nachrichten, Abonnenten, Zuschauerdaten, Statistiken oder Videos anderer Personen.
Zur Anmeldung nutzt sie außerdem die Zugangsdaten meiner eigenen Google-App (Client-ID und Client-Schlüssel) und Zugangsschlüssel (Token), die Google mir nach meiner Zustimmung ausstellt.

4. Wozu und auf welcher Grundlage
Zweck ist allein, meine eigenen Livestreams zu erkennen und auf meinen eigenen Konten anzukündigen. Die Daten werden nicht für Werbung, Profilbildung oder Auswertungen genutzt und nicht verkauft. Rechtsgrundlage ist mein berechtigtes Interesse, meine eigenen Inhalte anzukündigen (Art. 6 Abs. 1 lit. f DSGVO).

5. Wo die Daten liegen und wie lange
Es gibt keinen Server und keine Datenbank. Alles bleibt auf meinem PC:
- die Zugangsschlüssel (Token) in der Windows-Anmeldeinformationsverwaltung, bis ich mich in der App bei YouTube abmelde (die App widerruft dabei die Anmeldung bei Google) oder den Zugriff bei Google selbst widerrufe (siehe Abschnitt 7),
- die Client-ID und der Client-Schlüssel meiner eigenen Google-App in der Windows-Anmeldeinformationsverwaltung, damit ich mich wieder anmelden kann, bis ich in der App „Zugang ganz entfernen“ wähle,
- Name, Kennung und Handle meines Kanals in den Einstellungen der App; Name und Handle liest die App täglich neu bei YouTube ab, damit sie aktuell bleiben. Sie bleiben, bis ich mich in der App bei YouTube abmelde oder das Programm entferne,
- die Kennungen meiner eigenen Videos, die die App schon gesehen hat, damit sie kein Video doppelt ankündigt; eine Kennung wird automatisch gelöscht, wenn YouTube sie 30 Tage lang nicht mehr geliefert hat, und sofort mit „Zugang ganz entfernen“,
- ein Verlauf der Ankündigungen (Zeitpunkt, Plattform und der veröffentlichte Text – darin kann der Titel meines Streams stehen), der in einer Datei im Datenordner des Programms liegt; Einträge werden nach 30 Tagen automatisch gelöscht,
- ein Protokoll der Abläufe (ohne Zugangsschlüssel), das nach 30 Tagen automatisch gelöscht wird.
Verlauf und Protokoll kann ich in der App jederzeit sofort löschen („Verlauf und Protokoll jetzt löschen“).
Der Entwickler des Programms „FXDE84 Live-Posting“ erhält keine dieser Daten.

6. Weitergabe
Die Anfragen der App gehen an Google bzw. YouTube; dort gilt die Datenschutzerklärung von Google (https://policies.google.com/privacy). Sonst gebe ich die Daten nicht weiter. Unabhängig davon fragt das Programm einmal täglich bei GitHub nach einer neuen Version; dabei sieht GitHub nur meine IP-Adresse und die Programmversion, keine der oben genannten Daten. Das lässt sich in den Einstellungen des Programms abschalten. Der Titel und der Link meines Streams können in den Ankündigungen stehen, die ich selbst auf meinen eigenen Konten bei anderen Diensten veröffentliche (zum Beispiel Discord, X, Facebook oder Instagram); sie gehen dann an den jeweiligen Dienst.

7. Zugriff widerrufen und Löschung beantragen
Sie wollen den Zugriff der App auf Ihr Google-Konto beenden? In den Sicherheitseinstellungen Ihres Google-Kontos (https://myaccount.google.com/permissions) die App „{{google_app_name}}“ auswählen und „Zugriff entfernen“ wählen. Für meine eigene Nutzung geht das auch direkt in der App mit „Abmelden“ oder „Zugang ganz entfernen“.
Sie können außerdem jederzeit verlangen, dass ich Daten lösche, die diese App über Sie verarbeitet. Schreiben Sie dazu eine E-Mail an {{email}}. Ich lösche die Daten unverzüglich und bestätige Ihnen die Löschung.

8. Ihre Rechte
Sie haben nach der Datenschutz-Grundverordnung (DSGVO) das Recht auf Auskunft, Berichtigung, Löschung, Einschränkung der Verarbeitung, Datenübertragbarkeit und Widerspruch. Außerdem können Sie sich bei einer Datenschutz-Aufsichtsbehörde beschweren.

9. Diese Seite
Diese Seite wird bei {{anbieter}} bereitgestellt. Beim Aufruf verarbeitet der Anbieter technisch notwendige Daten (zum Beispiel Ihre IP-Adresse) nach seinen eigenen Datenschutzbestimmungen.
```
