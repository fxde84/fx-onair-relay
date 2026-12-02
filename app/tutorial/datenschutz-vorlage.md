# Datenschutz-Vorlage (Mustertext für die eigene Meta-App)

Diese Datei ist **kein Baustein**. Die App liest sie im Tutorial-Schritt `meta-datenschutz-text` (Kontrollpunkt `datenschutz:ausfuellen`):
1. Sie zeigt die Felder unten als Formular.
2. Erst wenn alle Pflichtfelder gültig ausgefüllt sind, erzeugt sie den fertigen Text (Knopf „Kopieren“) – vorher geht es im Tutorial nicht weiter.
3. Die Werte merkt sie sich, damit `datenschutz:pruefen` später die veröffentlichte Seite damit vergleichen kann.

Regeln (Referenz: `vorlage_fuellen()` in `pruefen.py`):
- `{{kennung}}` wird durch den Wert des Feldes ersetzt. `{{datum}}` setzt die App selbst ein (heutiges Datum, TT.MM.JJJJ).
- Pflichtfelder (`pflicht: ja`) dürfen nicht leer sein, dürfen keine eckigen oder geschweiften Klammern enthalten und nicht dem Beispiel im Feldtext entsprechen.
- `art: email` muss wie eine E-Mail-Adresse aussehen (etwas@etwas.de).
- Ist ein freiwilliges Feld (`pflicht: nein`) leer, entfernt die App die ganze Zeile, in der es steht.
- `vorschlag:` füllt das Feld am Anfang vor; der Nutzer kann es ändern.
- Der fertige Text ist schlichter Text ohne Markdown (wird in Google Sites oder eine eigene Website eingefügt).

Das ist ein Muster und keine Rechtsberatung. Der Tutorial-Schritt sagt das dem Nutzer ausdrücklich.

## Feld: name
text: Dein vollständiger Name – du bist für deine Meta-App verantwortlich (z. B. Max Mustermann)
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

## Feld: kanal
text: Name deiner Facebook-Seite bzw. deines Kanals
art: text
pflicht: ja

## Feld: app_name
text: Name deiner Meta-App (so, wie du sie bei Meta angelegt hast)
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
Datenschutzerklärung

Stand: {{datum}}

1. Worum es geht
Diese Datenschutzerklärung gilt für meine Meta-App „{{app_name}}“. Ich nutze sie ausschließlich selbst, zusammen mit dem Programm „FXDE84 Live-Posting“ auf meinem eigenen PC. Die App veröffentlicht automatisch eine Meldung auf meiner Facebook-Seite „{{kanal}}“ und – falls eingerichtet – auf meinem Instagram-Konto, wenn ich einen Livestream starte oder ein neues Video veröffentliche.

2. Verantwortlich
{{name}}
{{anschrift}}
E-Mail: {{email}}

3. Welche Daten verarbeitet werden
Über die offizielle Schnittstelle von Meta verarbeitet die App:
- Name und ID meiner Facebook-Seite und meines Instagram-Kontos,
- einen Zugangsschlüssel (Token) für meine Facebook-Seite,
- Text und Bild der Beiträge, die ich veröffentliche.
Die App liest keine Kommentare, Nachrichten, Follower-Listen oder sonstigen Daten anderer Personen.

4. Wozu und auf welcher Grundlage
Zweck ist allein, meine eigenen Livestreams und Videos auf meiner Facebook-Seite und meinem Instagram-Konto anzukündigen. Die Daten werden nicht für Werbung, Profilbildung oder Auswertungen genutzt und nicht verkauft. Rechtsgrundlage ist mein berechtigtes Interesse, meine eigenen Inhalte anzukündigen (Art. 6 Abs. 1 lit. f DSGVO).

5. Wo die Daten liegen und wie lange
Es gibt keinen Server und keine Datenbank. Alles bleibt auf meinem PC:
- der Zugangsschlüssel in der Windows-Anmeldeinformationsverwaltung, bis ich den Zugang in der App lösche,
- Name und ID von Seite und Instagram-Konto in den Einstellungen der App, bis ich den Zugang lösche oder das Programm entferne,
- ein Verlauf der Beiträge (Zeitpunkt, Plattform und der veröffentlichte Text), der in einer Datei im Datenordner des Programms liegt; Einträge werden nach 30 Tagen automatisch gelöscht,
- ein Protokoll der Abläufe (ohne Zugangsschlüssel), das nach 30 Tagen automatisch gelöscht wird.
Verlauf und Protokoll kann ich in der App jederzeit sofort löschen („Verlauf und Protokoll jetzt löschen“).
Der Entwickler des Programms „FXDE84 Live-Posting“ erhält keine dieser Daten.

6. Weitergabe
Die Beiträge werden an Meta Platforms Ireland Ltd. übermittelt, damit sie auf Facebook und Instagram erscheinen. Dort gelten zusätzlich die Datenschutzrichtlinien von Meta. Eine weitere Weitergabe findet nicht statt. Unabhängig davon fragt das Programm einmal täglich bei GitHub nach einer neuen Version; dabei sieht GitHub nur meine IP-Adresse und die Programmversion, keine der oben genannten Daten. Das lässt sich in den Einstellungen des Programms abschalten.

7. Löschung beantragen
Sie können jederzeit verlangen, dass ich Daten lösche, die diese App über Sie verarbeitet. Schreiben Sie dazu eine E-Mail an {{email}}. Ich lösche die Daten unverzüglich und bestätige Ihnen die Löschung. Veröffentlichte Beiträge kann ich zusätzlich direkt auf Facebook und Instagram löschen.

8. Ihre Rechte
Sie haben nach der Datenschutz-Grundverordnung (DSGVO) das Recht auf Auskunft, Berichtigung, Löschung, Einschränkung der Verarbeitung, Datenübertragbarkeit und Widerspruch. Außerdem können Sie sich bei einer Datenschutz-Aufsichtsbehörde beschweren.

9. Diese Seite
Diese Seite wird bei {{anbieter}} bereitgestellt. Beim Aufruf verarbeitet der Anbieter technisch notwendige Daten (zum Beispiel Ihre IP-Adresse) nach seinen eigenen Datenschutzbestimmungen.
```
