# FX OnAir Relay

(bis Version 0.13.0 „FXDE84 Live-Posting“)

Windows-App für Streamer: Sie erkennt, wenn du **live gehst** und wenn auf deinem YouTube-Kanal ein **neues Video, ein Short oder eine Premiere** startet, und postet dann automatisch auf **Discord, X, Facebook und Instagram**.

> **Stand:** Version 0.14.0, in Entwicklung. Es gibt noch kein fertiges Programm zum Herunterladen (.exe/Installer). Das kommt mit dem ersten Release.

## Was die App kann

- **Live-Start erkennen:** über OBS (WebSocket), Twitch, YouTube und Kick. Titel und Kategorie kommen automatisch von dort.
- **Posten:** auf Discord (mehrere Kanäle, Rolle anpingen), X, eine Facebook-Seite und Instagram. Jede Plattform ist einzeln schaltbar.
- **Neue YouTube-Videos, Shorts und Premieren melden:** jede Art mit eigenen Texten und eigenem Discord-Kanal. Premieren werden beim Start gemeldet.
- **Vorlagen mit Platzhaltern:** `{titel}`, `{spiel}`, `{link}`, `{kanal}`, `{datum}` … Eigene Texte und Bilder je Plattform, mit Vorschau.
- **Sicher ausprobieren:** „So würde gepostet“ zeigt die Texte, ohne etwas zu senden. Jede Plattform lässt sich pausieren.
- **Nur einmal pro Stream:** kein zweiter Post nach einem Neustart von OBS oder der App.
- **Läuft im Hintergrund:** Symbol neben der Uhr, auf Wunsch mit Windows starten.
- **Hell und dunkel:** folgt Windows oder fest eingestellt.
- **Oberfläche auf Deutsch**, Einrichtung mit Test für jeden Zugang und einem freiwilligen **Schritt-für-Schritt-Tutorial** daneben (erklärt auch, *warum* man etwas tut). Es zeigt nur die Plattformen, die du nutzt.
- **Updates:** Die App sucht einmal am Tag nach einer neuen Version (abschaltbar), zeigt den Versionsverlauf ([`app/versionen.md`](app/versionen.md)) und installiert ein Update auf Knopfdruck, nachdem sie die Prüfsumme des Installers geprüft hat.

## Sicherheit und Datenschutz

- **Deine Zugänge bringst du selbst mit:** Discord-Webhook, X-App, Meta-App, Twitch, Google-Projekt, Kick-App. Es gibt **keinen Server** der App.
- Zugangsdaten liegen nur in der **Windows-Anmeldeinformationsverwaltung**, nie in einer Datei. Die Oberfläche zeigt nur „vorhanden“ oder „fehlt“.
- Eine Plattform postet nur, wenn ihr Zugang **erfolgreich getestet** ist, sie **ausdrücklich eingeschaltet** ist und **nicht pausiert** ist.
- Daten gehen nur an die Plattformen, die du einrichtest und einschaltest. Die App sammelt nichts und sendet nichts an den Entwickler. Die Update-Suche fragt nur bei GitHub nach der neuesten Version (dabei sieht GitHub deine IP-Adresse und die Versionsnummer).

## Für Entwickler

```
pip install -r app/requirements.txt
pythonw app/FX-OnAir-Relay.pyw
```

- Python 3.13, Oberfläche mit pywebview (HTML/CSS/JS in `app/ui/`), Logik in `app/livepost/`.
- Tests mit Attrappen für alle Netzanfragen (nichts geht wirklich hinaus): `bash tests/lauf.sh .` unter Linux oder WSL, siehe `tests/LIES-MICH.md`.
- Erklärungen zu Aufbau und Funktionen: `doku/`.

## Lizenz

Copyright (C) 2026 FXDE84

Dieses Programm ist freie Software: Du kannst es unter den Bedingungen der **GNU General Public License, Version 3** oder (nach deiner Wahl) jeder späteren Version, wie von der Free Software Foundation veröffentlicht, weitergeben und/oder verändern. Es wird in der Hoffnung verbreitet, dass es nützlich ist, aber **ohne jede Gewährleistung**. Den vollständigen Text findest du in [`LICENSE`](LICENSE).

**Namen und Logos:** Die Namen „FX OnAir Relay“ und „FXDE84“ sowie die Logos der App sind nicht Teil dieser Lizenz (GPL-3.0, Abschnitt 7 e). Wenn du eine veränderte Fassung weitergibst, gib ihr bitte einen eigenen Namen.
