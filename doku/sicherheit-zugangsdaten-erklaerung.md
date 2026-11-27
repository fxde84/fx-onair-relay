# Wie die App Zugangsdaten schützt

Stand: 24.11.2026 (Version 0.1.0)

## Kurz
Schlüssel, Secrets, Tokens, die Webhook-Adresse und das OBS-Passwort landen **nicht in einer Datei**, sondern in der **Windows-Anmeldeinformationsverwaltung**. Die App zeigt sie nach dem Speichern nie wieder an. Sie schreibt sie nicht ins Protokoll und schickt sie nur an den Dienst, zu dem sie gehören. Der Chat sieht sie nicht.

## Der Weg eines Schlüssels
1. Du tippst oder fügst ihn ins App-Fenster ein. Das Feld ist ein Passwortfeld (Punkte statt Zeichen).
2. „Speichern“ schickt ihn an den Programmteil auf deinem PC (nur über 127.0.0.1, also nicht übers Netz; jede Anfrage braucht einen Zufallsschlüssel, der bei jedem Start neu entsteht).
3. Der Programmteil legt ihn über das Paket **keyring** in der Windows-Anmeldeinformationsverwaltung ab (Einträge „FXDE84 Live-Posting“, z. B. `x.api_key`).
4. Das Eingabefeld wird sofort geleert.
5. Ab dann sieht die Oberfläche nur noch „vorhanden“ oder „fehlt“.

## Wohin er beim Posten geht
| Zugang | geht an | was genau übertragen wird |
|---|---|---|
| X (4 Werte) | nur api.x.com | Die beiden **Secrets gehen nie über die Leitung**. Mit ihnen wird jede Anfrage unterschrieben (OAuth 1.0a). Übertragen werden der API Key, das Access Token und die Unterschrift. |
| Discord-Webhook | nur discord.com | Die Adresse selbst ist der Schlüssel und wird beim Senden an Discord benutzt. |
| OBS-Passwort | nur OBS auf deinem PC | Das **Passwort wird nie gesendet**. OBS schickt zwei Zufallswerte, die App antwortet mit einem daraus berechneten Nachweis (SHA-256). |

## Was im Code zusätzlich aufpasst
- **Protokoll und Verlauf:** Jeder Wert aus dem Tresor wird vor dem Schreiben durch „[verborgen]“ ersetzt, auch in Fehlermeldungen. Dasselbe gilt für Webhook-Adressen und `token=…`-Teile.
- **Einstellungen (JSON):** enthalten keine Geheimnisse, nur Texte, Zeiten und „getestet am …“.
- **Tests:** Alle Testwerte enthalten „GEHEIM“. Die Tests suchen danach in allen Dateien der App, in jeder Antwort an die Oberfläche, im Protokoll und im Fenster. Ein einziger Fund lässt den Test scheitern.

## Warum der Chat die Werte nicht sieht
- Du gibst sie im App-Fenster ein, nicht im Chat.
- Der Zugriff des Chats auf deinen PC reicht nur in den freigegebenen Projektordner. Die Anmeldeinformationsverwaltung liegt außerhalb, und dort liegt keine Datei mit Schlüsseln.
- Die Projektregel aus START-HIER.md gilt weiter: Echte Zugangsdaten gehören nie in den Chat und nie in den Projektordner.

## Grenzen (ehrlich)
- Die Anmeldeinformationsverwaltung verschlüsselt die Einträge und bindet sie an **dein Windows-Konto**. Programme, die unter deinem Konto laufen, können sie trotzdem abfragen. Das gilt für die App selbst, aber auch für Schadsoftware auf deinem Konto. Ein guter Virenschutz und ein Windows-Kennwort bleiben wichtig.
- Wer an deinem entsperrten PC sitzt, kann über die App posten. Er sieht die Schlüssel aber nicht.

## Vergleich mit einer .env-Datei
| | .env-Datei | Anmeldeinformationsverwaltung |
|---|---|---|
| Speicherform | Klartext | verschlüsselt, an dein Konto gebunden |
| Kann versehentlich mitwandern | ja (Kopie, ZIP, Cloud-Sync, Git, für den Chat freigegebener Ordner) | nein, liegt nicht im Dateisystem |
| Lesbar mit Notepad | ja | nein |

## Empfehlungen
1. Werte aus deiner bestehenden .env per Kopieren & Einfügen direkt ins App-Fenster übertragen, nie über den Chat.
2. Die .env **nicht** in den Live-Posting-Ordner kopieren.
3. Falls ein Schlüssel jemals im Chat, in einer geteilten Datei oder in einem Screenshot war: in der X-Konsole neu erzeugen bzw. den Discord-Webhook neu anlegen.
4. Ansehen oder löschen kannst du die Einträge unter Systemsteuerung → Anmeldeinformationsverwaltung → Windows-Anmeldeinformationen → „FXDE84 Live-Posting“, oder in der App über „Zugang löschen“.

## Begriffe
- **Windows-Anmeldeinformationsverwaltung (Credential Manager):** eingebauter Tresor von Windows für Passwörter und Schlüssel.
- **keyring:** Python-Paket, das diesen Tresor (unter Windows) bzw. den passenden Tresor anderer Systeme anspricht.
- **OAuth 1.0a / Signatur:** Verfahren, bei dem jede Anfrage mit den geheimen Schlüsseln „unterschrieben“ wird. Der Empfänger prüft die Unterschrift, die Geheimnisse selbst werden nicht mitgeschickt.
- **127.0.0.1:** dein eigener PC. Verbindungen dorthin verlassen den Rechner nicht.
- **.env-Datei:** einfache Textdatei mit Einträgen wie `NAME=wert`.
