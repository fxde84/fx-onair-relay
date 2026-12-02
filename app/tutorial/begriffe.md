# Begriffe

Kurze Erklärungen für Erklär-Kästchen. Ein Schritt verweist auf einen Begriff, die App zeigt ihn beim Antippen. Unter jeder Kennung steht `titel:` (Überschrift im Kästchen), dann eine Leerzeile, dann der Text.

## Begriff: api
titel: API (Schnittstelle)

Der **offizielle Zugang für Programme**. Statt dass du auf „Posten“ klickst, schickt die App den Beitrag über diesen Zugang direkt an X, Facebook usw. Die Plattformen bieten ihn ausdrücklich dafür an – aber nur mit einem Schlüssel.

## Begriff: token
titel: Token (Schlüssel)

Ein Schlüssel für die App, eine lange Zeichenkette. Er erlaubt genau die Aktionen, die du freigegeben hast – bei einem Post-Schlüssel also: in deinem Namen posten. Darum: nie weitergeben, nie in einen Chat kopieren, nie auf Screenshots zeigen. Die App legt ihn im Windows-Tresor ab und zeigt ihn nie wieder an.

## Begriff: secret
titel: Secret (geheimer Teil des Schlüssels)

Das „Passwort“ zu einem Schlüssel (z. B. „API Key Secret“). Genauso geheim halten wie den Schlüssel selbst.

## Begriff: entwickler-app
titel: Entwickler-App

Ein „Ausweis“ für die Live-Posting-App bei einer Plattform (Meta, X, Twitch, Google, Kick). Du legst ihn selbst an. Er gehört dir, und nur du kannst ihn benutzen. Es entstehen dabei keine Kosten (außer bei X fürs Posten).

## Begriff: professionelles-konto
titel: Professionelles Instagram-Konto

Ein Instagram-Konto der Art „Creator“ (für Streamer, Künstler) oder „Unternehmen“. Nur solche Konten lassen Programme posten. Es kostet nichts und du kannst jederzeit zurückwechseln. Achtung: Ein professionelles Konto ist immer öffentlich.

## Begriff: facebook-seite
titel: Facebook-Seite

Ein öffentlicher Auftritt auf Facebook, z. B. für deinen Kanal. Nicht dasselbe wie dein persönliches Profil: Eine Seite hat Follower statt Freunde. Du brauchst trotzdem ein persönliches Profil, um eine Seite anzulegen und zu verwalten – deine privaten Daten sieht auf der Seite aber niemand.

## Begriff: business-portfolio
titel: Business-Portfolio

Die Verwaltung bei Meta (früher „Business Manager“) unter business.facebook.com. Darin hängen Facebook-Seite, Instagram-Konto und deine Meta-App zusammen. Kostenlos. Du brauchst dafür kein Unternehmen – ein Streamer reicht.

## Begriff: meta-business-suite
titel: Meta Business Suite

Die Webseite business.facebook.com, auf der du dein Business-Portfolio verwaltest. Die Einstellungen findest du dort links unter „Einstellungen“.

## Begriff: systemnutzer
titel: Systemnutzer

Ein „Roboter-Mitarbeiter“ in deinem Business-Portfolio. Er ist für Programme gedacht. Für ihn kannst du in der Regel einen Schlüssel ohne festes Ablaufdatum erzeugen, und der hängt nicht an deinem persönlichen Login – darum postet die App auch noch in Monaten, ohne dass du dich neu anmelden musst. (Bietet Meta nur 60 Tage an, musst du den Schlüssel vor Ablauf erneuern.)

## Begriff: berechtigungen
titel: Berechtigungen

Was ein Schlüssel darf, z. B. „auf der Seite posten“ (`pages_manage_posts`) oder „auf Instagram veröffentlichen“ (`instagram_content_publish`). Nur das ankreuzen, was die App braucht – so kann ein Schlüssel im schlimmsten Fall wenig anrichten.

## Begriff: webhook
titel: Webhook

Eine geheime Adresse für einen Discord-Kanal. Wer eine Nachricht an diese Adresse schickt, lässt sie im Kanal erscheinen. Der einfachste Zugang von allen – aber trotzdem geheim halten.

## Begriff: geraetecode
titel: Gerätecode

Anmeldung wie beim Smart-TV: Die App zeigt dir einen kurzen Code, du öffnest eine Webseite (z. B. twitch.tv/activate), gibst den Code ein und stimmst zu. Dein Passwort tippst du nie in die App.

## Begriff: client-id
titel: Client-ID

Die „Nummer“ deiner Entwickler-App (z. B. bei Twitch, Google, Kick). Sie ist nicht geheim. Das zugehörige „Client Secret“ dagegen schon.

## Begriff: oauth-zustimmung
titel: Zustimmungsseite (OAuth)

Die Google-Seite, auf der du bestätigst: „Ja, diese App darf auf mein Konto zugreifen.“ Du siehst sie im Browser beim Anmelden. Weil Google deine eigene App nicht überprüft hat, steht dort eine Warnung „nicht überprüft“. Bei deiner eigenen App ist das normal.

## Begriff: windows-tresor
titel: Windows-Tresor

Die „Anmeldeinformationsverwaltung“ von Windows – ein sicherer Speicher, den auch Browser und andere Programme nutzen. Die App legt deine Schlüssel dort ab. Du findest sie unter Systemsteuerung → Anmeldeinformationsverwaltung → Windows-Anmeldeinformationen, Einträge „FXDE84 Live-Posting“.

## Begriff: test-knopf
titel: Test-Knopf

Prüft, ob ein Schlüssel funktioniert, ohne etwas zu posten. Die App liest dabei nur den Namen deiner Seite oder deines Kontos. Bei X kostet auch dieses Lesen etwas Guthaben (etwa 1 Cent pro Test).

## Begriff: obs-websocket
titel: OBS-WebSocket

Eine eingebaute Funktion von OBS Studio, über die andere Programme erfahren, wann du live gehst. Die App merkt so sofort, dass dein Stream startet.

## Begriff: guthaben-x
titel: Guthaben bei X

X lässt Programme nur gegen Bezahlung posten. Du lädst ein Guthaben auf, und jeder Post kostet einen kleinen Betrag. Ohne Guthaben postet die App nicht auf X.

## Begriff: datenschutzerklaerung
titel: Datenschutzerklärung

Ein öffentlicher Text, der sagt, welche Daten ein Programm verarbeitet, wozu, wohin sie gehen und wie man ihre Löschung verlangen kann. Meta verlangt für jede Meta-App die Internetadresse einer solchen Erklärung – und zwar deiner eigenen. Das Tutorial erzeugt sie aus einem Muster mit deinen Angaben.
