# Premieren melden – Erklärung (Version 0.6.0, 27.11.2026)

Deine Entscheidung vom 27.11.: Premieren werden **beim Start** gemeldet und sind eine **eigene Meldung** mit eigenen Texten, eigenen Plattform-Haken und eigenem Discord-Kanal.

## Begriffe

| Begriff | Bedeutung |
|---|---|
| **Premiere** | Ein fertig hochgeladenes Video, das zu einer festen Zeit „wie live“ startet: mit Countdown, Live-Chat und gemeinsamem Zuschauen. Danach ist es ein normales Video. |
| **Ankündigung** | Sobald du eine Premiere planst, steht sie mit Countdown auf deinem Kanal. Das kann Tage vor dem Start sein. Die App postet hier **noch nicht**. |
| **UULF… / UUSH… / UULV…** | Automatische Listen jedes Kanals: UULF = normale Videos (dort stehen auch Premieren), UUSH = Shorts, UULV = Livestreams. Die App fragt UULF und UUSH ab. |
| **liveBroadcastContent** | Feld eines Videos bei YouTube: `upcoming` (geplant), `live` (läuft gerade), `none` (normales Video bzw. vorbei). |
| **liveStreamingDetails** | Zusatzdaten mit geplantem Start (`scheduledStartTime`), echtem Start (`actualStartTime`) und Ende (`actualEndTime`). Haben Premieren und Livestreams. |
| **vorgemerkt** | Die App hat eine geplante Premiere gesehen und wartet auf ihren Start. Steht in `videos.json` und bleibt auch nach einem Neustart der App erhalten. |

## So läuft es ab

1. Die App fragt wie bei Videos alle 5 Minuten nach (Einstellung „Nach neuen Videos fragen alle … Sekunden“).
2. Taucht in der Video-Liste ein Eintrag mit Premieren-Daten auf und ist er **geplant**, merkt sich die App ihn. Im Protokoll steht: „Premiere „…“ geplant (Datum, Uhrzeit) – wird beim Start gemeldet.“
3. **Kurz vor dem geplanten Start** fragt die App öfter nach, ab dem Start dann jede Minute, höchstens 30 Minuten lang. So kommt der Post etwa 1–2 Minuten nach dem Start raus, nicht erst nach 5 Minuten.
4. Sobald YouTube die Premiere als **läuft** meldet, postet die App mit den Vorlagen „Premiere“ auf die eingeschalteten Plattformen.
5. Danach ist die Premiere erledigt. Wenn sie endet und ein normales Video wird, kommt **kein** zweiter Post als „Neues Video“.

## Regeln, damit nichts Falsches rausgeht

- **Nur einmal:** Jede Premiere wird vor dem Posten gemerkt, auch über einen Neustart der App hinweg.
- **Zu spät:** Läuft die Premiere schon länger als 30 Minuten, wenn die App sie bemerkt (z. B. PC war aus), wird nur gemerkt und nicht gepostet.
- **Vorbei:** Ist die Premiere schon zu Ende, wird nichts gepostet. Im Protokoll steht dann „Stream-Aufzeichnung oder eine schon beendete Premiere“.
- **Nicht öffentlich:** Eine nicht gelistete oder private Premiere wird nicht gemeldet.
- **Abgesagt:** Wird eine geplante Premiere gelöscht oder privat gestellt, vergisst die App sie. Hat sie 24 Stunden nach dem geplanten Termin nicht begonnen, ebenso.
- **Livestream ≠ Premiere:** Hat die YouTube-Live-Erkennung dieselbe Video-ID als Stream gesehen, wird sie nie als Premiere gemeldet. So gibt es keinen Doppel-Post „Live“ und „Premiere“.
- **Erstes Einschalten:** Alles Vorhandene wird nur gemerkt. Bereits **geplante** Premieren werden trotzdem vorgemerkt und beim Start gemeldet.
- **Shorts:** YouTube erlaubt keine Shorts als Premiere. Ein Short mit Premieren-Daten wird nicht gemeldet.

## Wo einstellen

- **Einrichtung → 6 · YouTube:** Haken „Neue Videos, Shorts und Premieren melden“ (ein Haken für alle drei).
- **Einrichtung → 9 · Einschalten:** Tabelle, Spalte **Premiere**: je Plattform an/aus. Standard ist alles aus. Einschalten geht nur mit getestetem Zugang und nach einer Rückfrage.
- **Einrichtung → 2 · Discord:** „Premiere“ einem Discord-Kanal zuordnen.
- **Vorlagen → Premiere:** Texte je Plattform, Rolle/Ping für Discord. Platzhalter wie bei Videos: `{titel}`, `{link}` (youtu.be-Link), `{beschreibung}`, `{kanal}`, `{datum}`, `{uhrzeit}`. Instagram nimmt das Vorschaubild.
- **Übersicht → „So würde gepostet“** mit „Premiere“: zeigt die Texte, sendet nichts.

## Kosten (YouTube-Kontingent)

Wie bisher 2–3 von 10.000 Einheiten pro Abfrage. Rund um eine Premiere fragt die App höchstens 30 Minuten lang jede Minute nach. Das sind etwa 90 Einheiten pro Premiere.

## Was im Container nicht prüfbar war (am PC ausprobieren, Prüfliste Abschnitt 7)

- Steht eine **geplante** Premiere schon in der Liste UULF? Wenn nicht, sieht die App sie erst beim Start. Gepostet wird trotzdem, nur etwas später, je nach Abstand der Abfragen.
- Wie schnell YouTube nach dem Start `live` meldet.
- Ob die **Live-Erkennung** eine Premiere fälschlich als Live-Start meldet. Das darf nicht passieren. Falls doch, bitte melden.

## Im Code

- `app/livepost/videos.py`: `_premiere()` (geplant/läuft/vorbei), `_vormerken()`, `wartezeit()` (öfter nachfragen rund um den Start), `stream_ids` (Video-IDs der Live-Erkennung).
- `app/livepost/youtube.py`: `Waechter.ids` merkt sich die zuletzt gesehenen eigenen Streams.
- `app/livepost/einstellungen.py`: Meldungsart `premiere`, `VIDEO_ARTEN`.
- Tests: `tests/test_videos.py` (Abschnitt „Premieren“), `tests/test_einheiten.py` (Abstand der Abfragen).
