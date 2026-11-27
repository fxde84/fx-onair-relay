# Instagram-Bild über die Facebook-Seite – und Ordner (Alben)

Stand: 24.11.2026. Gebaut in MVP 2 (Version 0.2.0), mit Attrappen getestet; Details in mvp2-meta-erklaerung.md.

## Warum der Umweg
Instagram holt das Bild für einen Post selbst aus dem Internet (`image_url`). Die App hat keinen eigenen Server. Darum lädt sie das Bild zuerst auf deine Facebook-Seite und gibt dessen Facebook-Adresse an Instagram weiter.

## Wie es gedacht ist (Variante a)
1. Die App lädt das Bild **unveröffentlicht** hoch: `POST /{seite}/photos` mit `published=false`. Es erscheint weder im Feed noch in einem Album, Besucher sehen es nicht.
2. Die App liest die Bildadresse ab (`GET /{foto-id}?fields=images`).
3. Instagram bekommt diese Adresse: erst den Container anlegen, dann `media_publish`, wie in der Werkzeuge-App.
4. **Vorschlag:** Nach erfolgreichem Instagram-Post löscht die App das Hilfsbild wieder (`DELETE /{foto-id}`). Instagram hat das Bild dann schon übernommen, auf der Seite bleibt nichts zurück.

## Ordner (Alben) auf der Facebook-Seite
- Auf der Seite selbst kannst du Alben anlegen und sortieren, von Hand in Facebook bzw. in der Meta Business Suite.
- **Über die Schnittstelle kann die App keine Alben anlegen.** Meta erlaubt für Seiten-Alben kein Erstellen, Ändern oder Löschen per API (Doku „Page Albums“).
- Die App könnte Bilder in ein **von dir angelegtes** Album hochladen (`POST /{album-id}/photos`). Dann wären sie aber im Album sichtbar. Ob „unveröffentlicht“ in einem Album zuverlässig geht, ist nicht geprüft.
- Für Variante a braucht es kein Album: Unveröffentlichte Hilfsbilder tauchen nirgends auf, und mit dem Löschen danach bleibt nichts liegen.
- Ordnung hält die App selbst: Im **Verlauf** steht je Stream, welches Bild auf welcher Plattform gepostet wurde.

## Begriffe
- **Graph API:** die Schnittstelle von Meta für Facebook und Instagram.
- **Unveröffentlichtes Foto:** liegt bei Facebook, gehört zur Seite, ist aber nicht öffentlich sichtbar.
- **Container (Instagram):** ein vorbereiteter Post. Instagram lädt dabei das Bild von der Adresse. `media_publish` veröffentlicht ihn dann.
- **Album:** Ordner für Fotos auf einer Facebook-Seite.
