# Desktop-Verknüpfung – wie sie entsteht

Stand: 24.11.2026

## Anlegen
- Einmalig Doppelklick auf `app\Desktop-Verknuepfung-erstellen.bat`. Ein Konsolenfenster zeigt „Desktop-Verknüpfung angelegt: …“, dann eine Taste drücken.
- Oder in der App: Einstellungen → „Desktop-Verknüpfung erstellen“.
- Gibt es die Verknüpfung schon, wird sie ersetzt. Nach dem Verschieben des Projektordners einfach neu anlegen.

## Was dahintersteckt
- Die Verknüpfung „FXDE84 Live-Posting.lnk“ startet `pythonw.exe` mit `FXDE84-Live-Posting.pyw`. `pythonw` heißt: ohne schwarzes Konsolenfenster.
- Angelegt wird sie über **PowerShell** mit dem Windows-Baustein **WScript.Shell**. Das ist der übliche Weg, mit dem Windows selbst Verknüpfungen schreibt.
- Den Desktop-Ordner fragt die App bei Windows ab. Das klappt auch, wenn OneDrive den Desktop verschoben hat.
- Das Symbol ist `app\live-posting.ico`: roter Live-Punkt auf Schwarz, in 7 Größen von 16 bis 256 Pixel. Es erscheint auch im Fenster und in der Taskleiste.
- Der Autostart nutzt dieselbe Startlogik, nur mit `--versteckt` (dann nur das Symbol neben der Uhr).

## Begriffe
- **Verknüpfung (.lnk):** kleine Datei, die auf ein Programm zeigt und Startwerte, Arbeitsordner und Symbol speichert.
- **.ico:** Windows-Symboldatei mit mehreren Größen, damit das Symbol überall scharf ist.
- **PowerShell:** in Windows eingebaute Befehlszeile. Die App ruft sie einmal kurz im Hintergrund auf.
- **pythonw.exe:** Python ohne Konsolenfenster, für Programme mit eigener Oberfläche.

## Später (MVP 4)
Mit der .exe-Fassung legt der Installer die Verknüpfung selbst an (Desktop und Startmenü). Die .bat braucht es dann nicht mehr.
