# Tutorial-Bausteine – so sind sie aufgebaut

Dieser Ordner enthält alle Texte des Einrichtungs-Tutorials. Die App liest sie ein. **Hier steht kein Programmcode** (außer dem Prüfskript). Wenn Meta, X oder Google ihre Seiten ändern, änderst du nur den Text hier.

Bauplan: `doku/tutorial-design.md` · Arbeitsteilung: `doku/tutorial-schnittstelle.md`

## Dateien

| Datei | Inhalt |
|---|---|
| `einstieg.md` | Die Fragen am Anfang. Aus den Antworten ergibt sich, welche Bausteine und Schritte gezeigt werden. |
| `begriffe.md` | Erklärungen für Fachbegriffe (für Erklär-Kästchen). |
| `meta.md`, `youtube.md`, `x.md`, `discord.md`, `twitch.md`, `kick.md`, `obs.md`, `kanal.md` | Die Bausteine, je Plattform einer. |
| `bilder.md` | Liste aller Screenshots: Kennung + was darauf zu sehen sein soll. Die Bilder selbst liegen in `bilder/`. |
| `links.md` | Neue Web-Adressen, die das Tutorial öffnet. |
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
bild: ig-kontotyp
link: ig-hilfe-professionell
hinweis: sicherheit

### Was machst du gerade?
### Warum brauchst du das?
### So geht's
### Woran erkenne ich, dass ich das schon habe?
### Typische Fehler
```

**Kopf** (zwischen den `---`): `baustein`, `titel`, `geprueft` (Datum der letzten Prüfung gegen die echten Seiten), `quellen` (Liste), optional `zeigen_wenn`.

**Schritt** – direkt unter `## Schritt: <kennung>` stehen Zeilen `schlüssel: wert`, dann eine Leerzeile:

| Schlüssel | Pflicht | Bedeutung |
|---|---|---|
| `titel` | ja | Überschrift des Schritts |
| `kontrollpunkt` | ja | Prüfung der App nach dem Schritt, z. B. `testen:x`. `–` = keine. Mehrere mit Komma. Erlaubte Kennungen: `doku/tutorial-schnittstelle.md` |
| `abschnitt` | nein | Gruppiert Schritte (z. B. „Instagram vorbereiten“) |
| `ueberspringen_wenn` | nein | Schritt wird **nicht** gezeigt, wenn die Bedingung zutrifft |
| `zeigen_wenn` | nein | Schritt wird **nur** gezeigt, wenn die Bedingung zutrifft |
| `bild` | nein | Kennung aus `bilder.md` |
| `link` | nein | Kennung aus `links.md` oder ein vorhandener App-Link (z. B. `x-konsole`). Mehrere mit Komma |
| `hinweis` | nein | `sicherheit` oder `kosten` → hervorgehobener Kasten |
| `begriffe` | nein | Kennungen aus `begriffe.md`, mit Komma getrennt → Erklär-Kästchen zu diesem Schritt |

Andere Felder sind nicht erlaubt (das Prüfskript meldet Tippfehler wie `ueberspringen_wen`).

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

### So siehst du es nach
…
```

`art`: `einfach` (eine Antwort, braucht `weiss-nicht`) oder `mehrfach` (mehrere ankreuzbar).

## Begriffe, Bilder, Links

- `begriffe.md`: `## Begriff: <kennung>` + Text.
- `bilder.md`: `## Bild: <kennung>` + Beschreibung, was zu sehen sein soll.
- `links.md`: `- <kennung>: https://…`

## So änderst du einen Text

1. Datei öffnen, Text ändern. Kennungen (`## Schritt: …`, `## Frage: …`, die Antwort-Kennungen) nicht ändern.
2. `geprueft:` im Kopf auf das heutige Datum setzen, wenn du gegen die echte Seite geprüft hast.
3. Prüfen (unten).

## So prüfst du

In diesem Ordner: `python pruefen.py` → „alles in Ordnung“ oder eine Fehlerliste.
Vor der Auslieferung: `python pruefen.py --auslieferung` (prüft zusätzlich, ob jedes Bild als `bilder/<kennung>.png` vorliegt).
Tests des Prüfskripts: `python -m unittest test_pruefen -v`

Das Skript prüft: alle Bausteine vorhanden, Kopf vollständig und Datum gültig, nur bekannte Felder, Pflichtüberschriften vorhanden und nicht leer, Bedingungen passen zu `einstieg.md` (keine leeren Teile), Antworten eindeutig, keine Frage hängt von sich selbst ab, Kontrollpunkte/Bilder/Links/Begriffe existieren, Kennungen eindeutig, `weiss-nicht` bei Einfachfragen und nie zum Überspringen, Meta wird auch bei „nur Instagram“ gezeigt, nichts sieht aus wie ein echter Schlüssel oder eine Discord-Webhook-Adresse.

Die Tests enthalten außerdem feste **Nutzerwege** (z. B. „nur Twitch + Instagram, alles neu“, „Agentur-Seite“, „Weiß nicht“) und prüfen, welche Schritte dabei sichtbar sind.

## Für den Einbau: welche Schritte sieht ein Nutzer?

`pruefen.sichtbare_schritte(ordner, antworten)` liefert die Schritt-Kennungen in der Reihenfolge `obs, twitch, youtube, kick, discord, x, meta, kanal` – als Referenz für die Logik in der App:
- Baustein wird gezeigt, wenn sein `zeigen_wenn` fehlt oder zutrifft.
- Schritt wird gezeigt, wenn sein `zeigen_wenn` fehlt oder zutrifft **und** sein `ueberspringen_wenn` nicht zutrifft.
- Antworten: `{"programm": "obs", "posten": ["discord", "instagram"], …}` (Mehrfachfragen als Liste).
