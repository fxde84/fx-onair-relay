# Tutorial-Bausteine – so sind sie aufgebaut

Dieser Ordner enthält alle Texte des Einrichtungs-Tutorials. Die App liest sie ein. **Hier steht kein Programmcode** (außer dem Prüfskript). Wenn Meta, X oder Google ihre Seiten ändern, änderst du nur den Text hier.

Bauplan: `doku/tutorial-design.md` · Arbeitsteilung: `doku/tutorial-schnittstelle.md`

## Dateien

| Datei | Inhalt |
|---|---|
| `einstieg.md` | Die Fragen am Anfang. Aus den Antworten ergibt sich, welche Bausteine und Schritte gezeigt werden. |
| `willkommen.md` | Texte des Willkommens beim ersten Start, der Satz auf „Dein Setup“ und der Hinweis für Nutzer, bei denen die App schon postet. Kein Baustein (kein `---`-Kopf). |
| `begriffe.md` | Erklärungen für Fachbegriffe (für Erklär-Kästchen). |
| `meta.md`, `youtube.md`, `x.md`, `discord.md`, `twitch.md`, `kick.md`, `obs.md`, `kanal.md` | Die Bausteine, je Plattform einer. |
| `bilder.md` | Liste aller Screenshots: Kennung + was darauf zu sehen sein soll. Die Bilder selbst liegen in `bilder/`. |
| `links.md` | Neue Web-Adressen, die das Tutorial öffnet. |
| `datenschutz-vorlage.md` | Mustertext der Datenschutzerklärung für die eigene Meta-App, mit Formularfeldern (kein Baustein). |
| `datenschutz-vorlage-youtube.md` | Eigener Mustertext für den Google-/YouTube-Zugang, gleiches Format (kein Baustein). Kontrollpunkt `datenschutz:ausfuellen-youtube`. |
| `pruefen.py`, `test_pruefen.py` | Prüfskript und seine Tests. |

## Aufbau eines Bausteins

```
---
baustein: meta
titel: Facebook & Instagram
geprueft: 2026-11-27
zeigen_wenn: posten=facebook | posten=instagram
quellen:
  - https://…
---

## Schritt: ig-professionell
titel: Instagram auf „professionell“ umstellen
abschnitt: Instagram vorbereiten
ueberspringen_wenn: ig_konto=professionell
kontrollpunkt: –
link: ig-hilfe-professionell
hinweis: sicherheit

### Was machst du gerade?
### Warum brauchst du das?
### So geht's
1. …
   [[bild: ig-kontotyp]]
### Woran erkenne ich, dass ich das schon habe?
### Typische Fehler
```

**Kopf** (zwischen den `---`): `baustein`, `titel`, `geprueft` (Datum der letzten Prüfung gegen die echten Seiten), `quellen` (Liste), optional `zeigen_wenn`.

**Schritt** – direkt unter `## Schritt: <kennung>` stehen Zeilen `schlüssel: wert`, dann eine Leerzeile:

| Schlüssel | Pflicht | Bedeutung |
|---|---|---|
| `titel` | ja | Überschrift des Schritts |
| `kontrollpunkt` | ja | Prüfung der App nach dem Schritt, z. B. `testen:x`. `–` = keine. Mehrere mit Komma. Erlaubte Kennungen: `doku/tutorial-schnittstelle.md`. Ein Schritt mit Kontrollpunkt wird **nur** über den echten Zustand abgehakt (kein „Hab ich schon“, „Weiter“ blättert nur; seit App 0.18.1). Ohne Kontrollpunkt haken „Weiter“ und „Hab ich schon“ ab. Daher nur Kontrollpunkte setzen, die der Nutzer in der App erfüllen **kann**. |
| `abschnitt` | nein | Gruppiert Schritte (z. B. „Instagram vorbereiten“) |
| `ueberspringen_wenn` | nein | Schritt wird **nicht** gezeigt, wenn die Bedingung zutrifft |
| `zeigen_wenn` | nein | Schritt wird **nur** gezeigt, wenn die Bedingung zutrifft |
| ~~`bild`~~ | – | **Gibt es nicht mehr** (seit App 0.18.0). Bilder stehen als Marke im Text, siehe „Bilder im Text“. `pruefen.py` meldet das alte Feld als Fehler. |
| `link` | nein | Kennung aus `links.md` oder ein vorhandener App-Link (z. B. `x-konsole`). Mehrere mit Komma |
| `hinweis` | nein | `sicherheit` oder `kosten` → hervorgehobener Kasten |
| `begriffe` | nein | Kennungen aus `begriffe.md`, mit Komma getrennt → Erklär-Kästchen zu diesem Schritt |
| `pflicht` | nein | `ja` = „Weiter“ ist gesperrt, bis der Kontrollpunkt geklappt hat (abgehakt wird ohnehin nur über den Kontrollpunkt, siehe oben). Braucht einen Kontrollpunkt. Nur sparsam einsetzen (heute: Datenschutzerklärung) |

**„Fast fertig“ in der App** (seit 0.18.1/0.18.2): Sind in einem Baustein nur noch Schritte mit Kontrollpunkt offen, zeigt die App oben einen dieser Sätze – Texte sollten nichts anderes versprechen:

| Fall (`fast_grund`) | Satz in der App |
|---|---|
| nur `testen:`-Schritte offen (`test`) | „Fast fertig – der Test in der App fehlt noch.“ |
| nur andere Kontrollpunkt-Schritte offen, z. B. Kanal (`app`) | „Fast fertig – in der App fehlt noch: ‹Titel des ersten offenen Schritts›.“ |
| nur Pflicht-Schritte offen (`datenschutz`) | „Fast fertig – die Datenschutzerklärung ist noch offen.“ |
| Pflicht- und andere Kontrollpunkt-Schritte offen (`beides`) | „Fast fertig – der Test in der App und die Datenschutzerklärung fehlen noch.“ |

Andere Felder sind nicht erlaubt (das Prüfskript meldet Tippfehler wie `ueberspringen_wen`). Jedes Feld nur einmal pro Schritt. Eine Bedingung ohne Inhalt (`zeigen_wenn:` und dann nichts) ist ein Fehler – Zeile dann ganz löschen.

Die fünf Überschriften `###` sind Pflicht, genau so geschrieben.

**Schritt-Kennungen** sind über alle Bausteine eindeutig (die App merkt sich damit den Fortschritt). Eine Kennung nie umbenennen, wenn das Tutorial schon ausgeliefert ist.

## Bedingungen

`frage=antwort` – Kennungen aus `einstieg.md`.
- ` | ` = **oder** (eine reicht), ` & ` = **und** (alle müssen passen). `&` bindet stärker: `a=1 & b=2 | c=3` heißt „(a=1 und b=2) oder c=3“.
- Eine Frage, die dem Nutzer nicht gestellt wurde, hat keine Antwort – Bedingungen mit ihr treffen dann nicht zu.
Bei Fragen mit Mehrfachauswahl heißt `posten=instagram`: „Instagram wurde angekreuzt“.
Beispiel: `ueberspringen_wenn: ig_konto=professionell`

„Weiß nicht“ (`weiss-nicht`) erfüllt nie eine Überspringen-Bedingung → im Zweifel wird mehr gezeigt, nicht weniger.

## Einstiegsfragen (`einstieg.md`)

```
## Frage: ig_konto
text: Ist dein Instagram-Konto privat oder professionell?
art: einfach
zeigen_wenn: posten=instagram

### Antworten
- keins: Ich habe noch kein Instagram-Konto
- privat: Privat
- professionell: Professionell (Creator oder Unternehmen)
- weiss-nicht: Weiß ich nicht

### Hilfe
**Wofür?** …

**Woran erkennst du es?** …
```

Erlaubte Felder einer Frage: `text`, `erklaerung`, `art`, `zeigen_wenn`, `wann` – jedes nur einmal.

Erlaubte Abschnitte einer Frage (seit 07.12.2026, Assistent mit Karten):
- `### Antworten` – `- kennung: Name` (Pflicht).
- `### Karten` – `- kennung | symbol | Unterzeile`, je Antwort höchstens eine Zeile. Bei `wann: start` Pflicht für **jede** Antwort, dazu das Feld `erklaerung` (Satz unter der Frage). Symbolnamen: `obs twitch youtube kick discord x facebook instagram monitor browser gamepad smartphone dots help` (die App bildet sie auf Tabler-Symbole ab).
- `### Hinweise` – `- wenn kennung: Satz`; die App zeigt den Satz unter den Karten, solange diese Antwort gewählt ist.
- `### Setup` (freiwillig, heute nur bei `programm`) – `- kennung: Text` für die Zeile „Live-Erkennung: <Text> · <Plattformen>“ auf „Dein Setup“. Ist der Abschnitt da, braucht jede Antwort einen Eintrag.
- `### Hilfe` – Text hinter dem ?-Knopf, gegliedert in „**Wofür?**“ und „**Woran erkennst du es?**“. Der alte Name `### So siehst du es nach` gilt als Fehler.

`willkommen.md`: Felder `titel`, `unterzeile`, `text`, `hinweis`, `ueberspringen_hinweis` (Satz unter „Überspringen“), `plan`, `hinweis_eingerichtet` (je eine Zeile `name: wert`, alle Pflicht) und `### Kacheln` mit `- symbol | Titel | Satz`. Referenz-Leser für die App: `pruefen.einstieg_lesen(ordner)`.

`wann` sagt, **wann** die App die Frage stellt (seit 02.12.2026, Einbau in die Einrichtung):
- `wann: start` – im Einstiegs-Assistenten, eine Seite je Frage (heute: `programm`, `streamen`, `posten`). Fehlt `wann`, gilt `start`.
- `wann: meta` (bzw. `youtube`, `x`, `discord` …) – rechts im Tutorial zu Beginn dieses Bausteins. Mehrere Bausteine mit Komma (`wann: meta, youtube`): Die Frage kommt beim ersten der beiden und wird nicht wiederholt.
- Regeln (prüft `pruefen.py`): Start-Fragen hängen nur von Start-Fragen ab; eine Baustein-Frage nur von Start-Fragen oder Fragen desselben Bausteins; der Kopf eines Bausteins (`zeigen_wenn`) nur von Start-Fragen; die Schritte eines Bausteins nur von Start-Fragen und Fragen dieses Bausteins.
- Referenz für die App: `pruefen.fragen_fuer(ordner, antworten, wann)` liefert die sichtbaren Fragen für das Pop-up (`"start"`) bzw. einen Baustein.
`art`: `einfach` (eine Antwort, braucht `weiss-nicht`) oder `mehrfach` (mehrere ankreuzbar).
`zeigen_wenn` einer Frage darf nur von Fragen abhängen, die **weiter oben** stehen. Die App stellt die Fragen von oben nach unten.

## Datenschutz-Vorlagen (`datenschutz-vorlage.md` für Meta, `datenschutz-vorlage-youtube.md` für Google/YouTube)

~~~
## Feld: email
text: E-Mail-Adresse für Datenschutz-Anfragen (z. B. kontakt@beispiel.de)
art: email
pflicht: ja

## Text
```text
… E-Mail: {{email}} …
```
~~~

- Felder: `text` (Beschriftung, Beispiel in „(z. B. …)“), `art` (`text` oder `email`), `pflicht` (`ja`/`nein`), optional `vorschlag` (Vorbelegung).
- `{{kennung}}` im Text wird ersetzt; `{{datum}}` setzt die App selbst. Leeres freiwilliges Feld → ganze Zeile entfällt (darum steht es allein in seiner Zeile).
- Mindestens ein Pflichtfeld mit `art: email` (Meta und Google verlangen einen Kontakt für Löschanfragen).
- Felder mit **gleicher Kennung** in beiden Vorlagen (`name`, `anschrift`, `email`, `anbieter`) teilen ihren Wert: Die App füllt sie in der zweiten Vorlage vor. Darum müssen `art` und `pflicht` gleich sein (prüft `pruefen.py`). Was bei Meta und Google etwas anderes bedeutet, hat eine eigene Kennung (`kanal`/`youtube_kanal`, `app_name`/`google_app_name`).
- Die YouTube-Vorlage muss die Google-Pflichtpunkte enthalten (Hinweis auf YouTube-API-Dienste, Links zu YouTube-Nutzungsbedingungen und Google-Datenschutz, Widerruf unter myaccount.google.com/permissions) – `pruefen.py` meldet es, wenn einer fehlt.
- Referenz für die App: `vorlage_fuellen(ordner, werte, datei=…)` (Formular prüfen, Text erzeugen) und `seite_pruefen()` (veröffentlichte Seite prüfen) in `pruefen.py`.

## Begriffe, Bilder, Links

- `begriffe.md`: `## Begriff: <kennung>`, darunter `titel: <Überschrift im Erklär-Kästchen>`, eine Leerzeile, dann der Text (seit 02.12.2026).
- `bilder.md`: `## Bild: <kennung>` + Beschreibung, was zu sehen sein soll.
- `links.md`: `- <kennung>: https://…` (vollständige Adresse mit Host, nur `https`).
- Jede Kennung nur einmal. Alle drei Dateien müssen vorhanden sein.

## So änderst du einen Text

1. Datei öffnen, Text ändern. Kennungen (`## Schritt: …`, `## Frage: …`, die Antwort-Kennungen) nicht ändern.
2. `geprueft:` im Kopf auf das heutige Datum setzen (genau `JJJJ-MM-TT`), wenn du gegen die echte Seite geprüft hast.
3. Prüfen (unten).

## So prüfst du

In diesem Ordner: `python pruefen.py` → „alles in Ordnung“ oder eine Fehlerliste.
Vor der Auslieferung: `python pruefen.py --auslieferung` (prüft zusätzlich, ob jedes Bild als `bilder/<kennung>.png` vorliegt und als Marke im Text steht, ob irgendwo noch „OFFEN (…)“ steht und ob noch erst geplante Kontrollpunkte benutzt werden).
Tests des Prüfskripts: `python -m unittest test_pruefen -v`

Das Skript prüft: alle Bausteine und die drei Register (`bilder.md`, `begriffe.md`, `links.md`) vorhanden, Kopf vollständig und Datum gültig (`JJJJ-MM-TT`), nur bekannte Felder (bei Schritten, im Kopf und bei Fragen) und jedes nur einmal, Pflichtüberschriften vorhanden und nicht leer, Bedingungen passen zu `einstieg.md` (keine leeren Teile, keine leeren Bedingungen), Antworten eindeutig, Fragen hängen nur von früheren Fragen ab, `wann` passt (Pop-up/Baustein, siehe oben), Kontrollpunkte/Bilder/Links/Begriffe existieren und ihre Kennungen sind eindeutig, Links haben `https://` und einen Host, `pflicht: ja` nur mit Kontrollpunkt, Datenschutz-Vorlage passt (jeder Platzhalter hat ein Feld, jedes Feld wird benutzt, E-Mail-Pflichtfeld vorhanden), Schritt-Kennungen eindeutig, `weiss-nicht` bei Einfachfragen und nie zum Überspringen, Meta wird auch bei „nur Instagram“ gezeigt, nichts sieht aus wie ein echter Schlüssel oder eine Discord-Webhook-Adresse. Bei einem Fund nennt es Datei, Zeile und Schritt – nie den Wert selbst, auch nicht in anderen Meldungen.

Die Tests enthalten außerdem feste **Nutzerwege** (z. B. „nur Twitch + Instagram, alles neu“, „Multistream, alles vorhanden“, „Agentur-Seite“, „nur Facebook“, „Weiß nicht“) und vergleichen dabei die **vollständige** Liste der sichtbaren Fragen und Schritte in ihrer Reihenfolge.

## Für den Einbau: welche Schritte sieht ein Nutzer?

`pruefen.sichtbare_fragen(ordner, antworten)` liefert die Fragen, die gestellt werden: von oben nach unten; eine Frage kommt, wenn ihr `zeigen_wenn` fehlt oder zu den Antworten der vorher gestellten Fragen passt.

`pruefen.sichtbare_schritte(ordner, antworten)` liefert die Schritt-Kennungen in der Reihenfolge `obs, twitch, youtube, kick, discord, x, meta, kanal` – als Referenz für die Logik in der App:
- Antworten auf Fragen, die (nicht mehr) gestellt werden, zählen nicht. Beispiel: Jemand antwortet erst „eigene Seite“ und „Instagram verbunden: ja“, ändert dann die Seite auf „keine“ – dann gilt „verbunden: ja“ nicht mehr.
- Baustein wird gezeigt, wenn sein `zeigen_wenn` fehlt oder zutrifft.
- Schritt wird gezeigt, wenn sein `zeigen_wenn` fehlt oder zutrifft **und** sein `ueberspringen_wenn` nicht zutrifft.
- Antworten: `{"programm": "obs", "posten": ["discord", "instagram"], …}` (Mehrfachfragen als Liste).

## Bilder im Text (Bildmarke, seit 07.12.2026)

Eine Zeile, die **nur** aus `[[bild: <kennung>]]` besteht, zeigt das Bild `bilder/<kennung>.png` genau an dieser Stelle (in jedem der fünf Abschnitte möglich, auch mehrmals je Schritt):

```
2. Projektname eintragen, z. B. „FX OnAir Relay“.
   [[bild: yt-projekt-neu]]
3. Auf „Erstellen“ klicken.
```

So zeigt die App sie an (seit 0.18.0):
- **Direkt unter einem Listenpunkt** (ohne Leerzeile): Das Bild steht **in** diesem Punkt, die Liste läuft danach weiter. Steht der Punkt in einer Unterliste oder hat er eingerückte Folgezeilen, kommt die Marke nach der letzten davon.
- **Nach einem Absatz:** Das Bild steht als eigener Block in voller Breite.
- Fehlt die PNG noch, zeigt die App an dieser Stelle **nichts**.

Faustregel: Das Bild steht nach dem Punkt, an dem der Bildschirm so aussieht wie auf dem Bild.

`pruefen.py` prüft: Kennung steht in `bilder.md`, Marke allein auf ihrer Zeile, kein altes Feld `bild:` mehr. Mit `--auslieferung` zusätzlich: Jedes Bild aus `bilder.md` steht mindestens einmal als Marke im Text. Gesetzt seit 07.12.2026 (30 Marken, 29 Bilder; Plan `doku/tutorial-bildmarken-2026-12-07.md`).
