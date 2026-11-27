# Neue YouTube-Videos automatisch posten – geht das? (Erklärung, 26.11.2026)

Kurz: **Ja.** Die App kann neben dem Live-Start auch neue YouTube-Videos melden und auf Discord, X, Facebook und Instagram posten. So kann sie MEE6 für Live-Ankündigungen **und** Video-Ankündigungen ersetzen.

> **Nachtrag 26.11., 23:30:** Gebaut in Version 0.5.0 – Umsetzung und Entscheidungen in `mvp5-videos-discord-kanaele-erklaerung.md`. Dieses Dokument ist die Einschätzung vor dem Bauen.

## Wie MEE6 das macht und warum die App es anders macht
- MEE6 läuft auf einem Server im Internet. YouTube kann so einen Server bei jedem neuen Video sofort anstoßen (Fachbegriff **WebSub**, früher „PubSubHubbub“).
- Die App läuft auf deinem PC, ohne öffentlichen Server (Weg a). Darum muss sie **nachfragen** – genau wie beim YouTube-Live-Start (Polling).
- Folge: Ein neues Video wird nicht in der ersten Sekunde gemeldet, sondern beim nächsten Nachfragen (z. B. alle 5 Minuten). Für eine Video-Ankündigung reicht das.
- Folge 2: **Die App muss laufen.** Ist der PC aus, merkt sie das Video erst beim nächsten Start (dann kann sie es nachholen oder nur anzeigen – Entscheidung beim Bauen).

## Zwei Wege, ein neues Video zu erkennen
1. **Über die YouTube-API mit deiner bestehenden YouTube-Anmeldung** (empfohlen als Hauptweg)
   - Jeder Kanal hat eine automatische Liste „alle Uploads“. Es gibt sie auch als Variante **nur normale Videos (ohne Shorts)** und **nur Shorts** (Listen-Kennungen beginnen mit `UULF` bzw. `UUSH` statt `UC`).
   - Eine Abfrage kostet 1 Einheit von 10.000 am Tag. Alle 5 Minuten = 288 Einheiten – neben der Live-Abfrage kein Problem.
   - Für ein neu gefundenes Video holt die App einmal die Details (1 Einheit): öffentlich oder nicht, Premiere, Aufzeichnung eines Livestreams, Vorschaubild.
2. **Über den öffentlichen RSS-Feed des Kanals** (ohne Anmeldung, ohne Kontingent)
   - Adresse: `https://www.youtube.com/feeds/videos.xml?channel_id=<Kanal-ID>` – enthält die neuesten 15 Videos, mit Shorts.
   - Nachteil: gilt als unzuverlässig (zeitweise Fehler 404, Verzögerungen). Darum nur als Ersatz, wenn die API nicht geht.

## Was die App dabei beachten muss (sonst gibt es Fehl-Posts)
- **Beim ersten Einschalten nichts posten:** Alle vorhandenen Videos gelten als „schon bekannt“. Nur danach neu hochgeladene zählen.
- **Nur öffentliche Videos:** Private und nicht gelistete Videos werden nicht gemeldet. Geplante Videos erst, wenn sie veröffentlicht sind.
- **Aufzeichnung nach dem Livestream:** Nach einem YouTube-Stream erscheint die Aufzeichnung als Video. Die wurde schon als Live-Start gepostet → **nicht nochmal** posten (die App erkennt sie an den Live-Daten des Videos).
- **Premieren:** zählen als Video – posten, wenn die Premiere beginnt (oder als Live-Start behandeln – Entscheidung). → Entschieden am 27.11.: eigene Meldung „Premiere“, gepostet beim Start (Version 0.6.0, `doku/premieren-erklaerung.md`).
- **Shorts:** mitposten, nicht posten oder mit eigener Vorlage – Entscheidung.
- **Nur einmal pro Video:** Gepostete Video-IDs werden gemerkt (wie „nur einmal pro Stream“).
- Pausen, Trockenlauf „So würde gepostet“ und „Plattform erst nach erfolgreichem Test an“ gelten genauso.

## Was gepostet würde
- Eigene Vorlagen je Plattform für „Neues Video“, getrennt von den Live-Vorlagen. Platzhalter z. B. `{titel}`, `{link}` (Video-Link), `{kanal}`, `{datum}`, evtl. `{beschreibung}` (gekürzt).
- **Bild:** das Vorschaubild (Thumbnail) des Videos. Discord zeigt bei YouTube-Links ohnehin eine Vorschau mit Bild. Instagram braucht zwingend ein Bild – das Vorschaubild (16:9) passt in Instagrams erlaubtes Seitenverhältnis.
- **Discord:** ein eigener Webhook für Videos ist möglich – dann landen Live und Videos in verschiedenen Kanälen. Oder derselbe Webhook, dann alles in einem Kanal (das wäre die gewünschte Verschlankung).

## Was es nicht kann / Grenzen
- Kein sofortiges Melden wie bei MEE6, sondern im Abstand des Nachfragens.
- Ohne laufende App kein Post.
- Videos auf Twitch (VODs, Clips) oder Kick sind damit nicht gemeint – das wäre ein eigenes Thema.

## Begriffe
- **Polling (Nachfragen):** in festen Abständen fragen „gibt es was Neues?“.
- **WebSub / Push:** YouTube meldet sich selbst bei einem Server – braucht eine öffentlich erreichbare Adresse.
- **RSS-Feed:** öffentliche Liste der neuesten Einträge als Datei, die Programme lesen können.
- **Uploads-Liste (`UU…`, `UULF…`, `UUSH…`):** automatische Playlists jedes Kanals: alle Uploads / nur Videos / nur Shorts.
- **Kontingent:** Tagesbudget der YouTube-API (10.000 Einheiten).
- **Thumbnail:** Vorschaubild eines Videos.
- **Video-ID:** die Kennung in `youtube.com/watch?v=<ID>`; daran merkt sich die App, was schon gepostet wurde.
