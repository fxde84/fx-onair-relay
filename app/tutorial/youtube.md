---
baustein: youtube
titel: YouTube
geprueft: 2026-11-27
zeigen_wenn: streamen=youtube
quellen:
  - https://developers.google.com/youtube/v3/guides/auth/devices
  - https://developers.google.com/identity/protocols/oauth2/limited-input-device
  - https://support.google.com/cloud/answer/15549945
  - https://support.google.com/cloud/answer/15544987
  - https://support.google.com/youtube/answer/2907883
---

## Schritt: yt-ueberblick
titel: Was dich bei YouTube erwartet
abschnitt: Bevor es losgeht
kontrollpunkt: –

### Was machst du gerade?
Du verschaffst dir einen Überblick. Damit die App merkt, dass du auf YouTube live bist, und den Titel deines Streams holen kann, richtest du bei Google einmalig ein **eigenes Projekt** ein:

1. Ein Projekt in der „Google Cloud Console“ anlegen
2. Darin die „YouTube Data API“ einschalten
3. Einen Zustimmungsbildschirm einrichten und auf „In Produktion“ stellen
4. Einen Zugang („Client“) für die App erzeugen
5. In der App mit YouTube anmelden

Plane etwa **15 bis 20 Minuten** ein. Alles ist **kostenlos** – eine Kreditkarte brauchst du nicht.

### Warum brauchst du das?
YouTube sagt Programmen nicht von selbst Bescheid, wenn du live gehst. Die App fragt deshalb regelmäßig bei YouTube nach: „Ist der Kanal gerade live?“ Für diese Fragen braucht sie einen Zugang bei Google. Den legst du selbst an – so gehört er nur dir.

Die App bekommt dabei nur das Recht **„YouTube-Konto ansehen“**. Sie kann an deinem Kanal nichts ändern, nichts hochladen und nichts löschen.

Wenn du mit OBS streamst, merkt die App den Start schon über OBS. YouTube liefert dann trotzdem den **Titel** deines Streams für die Posts.

### So geht's
1. Am PC im Browser arbeiten.
2. Mit **dem Google-Konto** anmelden, zu dem dein YouTube-Kanal gehört.

### Woran erkenne ich, dass ich das schon habe?
Diesen Überblick brauchst du nur einmal.

### Typische Fehler
- **Mit dem falschen Google-Konto angemeldet:** Wer mehrere Google-Konten hat, landet schnell im falschen. Oben rechts auf das runde Profilbild klicken und prüfen.

## Schritt: yt-kanal
titel: Prüfen, ob dein YouTube-Kanal live streamen darf
abschnitt: Bevor es losgeht
kontrollpunkt: –
link: youtube-studio

### Was machst du gerade?
Du prüfst in **YouTube Studio**, dass es deinen Kanal gibt und dass Livestreams für ihn freigeschaltet sind.

### Warum brauchst du das?
Die App kann nur einen Kanal beobachten, der existiert und live gehen darf. Beim allerersten Mal kann es bei YouTube **bis zu 24 Stunden** dauern, bis Livestreams freigeschaltet sind. Besser, du weißt das vorher.

### So geht's
1. **studio.youtube.com** öffnen (Knopf unten) – mit dem Google-Konto deines Kanals.
2. Oben rechts auf **„Erstellen“** → **„Livestream starten“**.
3. Öffnet sich die Live-Steuerung, ist alles in Ordnung. Du musst nicht live gehen – einfach wieder schließen.
4. Fragt YouTube nach einer **Bestätigung** (z. B. Handynummer) oder zeigt eine Wartezeit an: bestätigen und die Wartezeit abwarten.
5. Merk dir den **genauen Namen deines Kanals** – den prüfst du am Ende in der App.

### Woran erkenne ich, dass ich das schon habe?
Du hast schon einmal auf YouTube live gestreamt.

### Typische Fehler
- **Mehrere Kanäle:** Oben rechts auf das Profilbild → „Konto wechseln“ → den richtigen Kanal wählen.
- **Sieht bei dir anders aus?** Statt „Erstellen“ steht manchmal ein Kamera-Symbol mit Plus.

## Schritt: yt-projekt
titel: Ein Projekt in der Google Cloud Console anlegen
abschnitt: Google-Projekt
ueberspringen_wenn: google_cloud=ja
kontrollpunkt: –
bild: yt-projekt-neu
link: google-projekt-neu

### Was machst du gerade?
Du legst in der **Google Cloud Console** ein Projekt an. Ein Projekt ist wie ein Ordner bei Google, in dem alles für die Live-Posting-App zusammenliegt.

### Warum brauchst du das?
Google zählt, wie oft ein Programm bei YouTube nachfragt, und gibt jedem Projekt ein kostenloses Tagesbudget. Dafür muss es wissen, zu welchem Projekt die Fragen gehören. Ein eigenes Projekt nur für Live-Posting hält das sauber getrennt.

### So geht's
1. **console.cloud.google.com/projectcreate** öffnen (Knopf unten). Hast du schon Projekte, leg trotzdem ein eigenes für Live-Posting an – dann kommst du dir mit anderen Programmen nicht in die Quere.
2. Beim ersten Besuch: Land wählen und den **Nutzungsbedingungen zustimmen**.
3. **Projektname:** z. B. „Live-Posting“. „Organisation“/„Speicherort“ kannst du so lassen („Keine Organisation“).
4. **„Erstellen“**.
5. Oben links neben „Google Cloud“ prüfen, dass jetzt **„Live-Posting“** ausgewählt ist.

### Woran erkenne ich, dass ich das schon habe?
Oben links neben „Google Cloud“ steht der Name deines Projekts. Du kannst auch ein vorhandenes Projekt benutzen – ein eigenes ist aber übersichtlicher.

### Typische Fehler
- **Google will eine Zahlungsmethode oder ein „kostenloses Testguthaben“ einrichten:** Brauchst du nicht. Das Fenster schließen – die YouTube-Schnittstelle funktioniert ohne Abrechnung.
- **Sieht bei dir anders aus?** Ein neues Projekt kannst du auch oben über den Projektnamen → „Neues Projekt“ anlegen.

## Schritt: yt-api
titel: Die YouTube Data API einschalten
abschnitt: Google-Projekt
kontrollpunkt: –
bild: yt-api-aktivieren
link: youtube-api

### Was machst du gerade?
Du schaltest in deinem Projekt die **„YouTube Data API v3“** ein – die offizielle Schnittstelle, über die Programme mit YouTube sprechen.

### Warum brauchst du das?
Ein neues Projekt darf erst einmal mit keinem Google-Dienst reden. Du erlaubst ihm ausdrücklich nur YouTube.

### So geht's
1. Den Knopf unten öffnen – oder in der Google Cloud Console oben in die Suche **„YouTube Data API v3“** tippen.
2. Prüfen, dass oben dein Projekt „Live-Posting“ ausgewählt ist.
3. **„Aktivieren“** klicken.

### Woran erkenne ich, dass ich das schon habe?
Auf der Seite der „YouTube Data API v3“ steht **„Verwalten“** statt „Aktivieren“, bzw. „API aktiviert“.

### Typische Fehler
- **Im falschen Projekt aktiviert:** Oben den Projektnamen prüfen und notfalls im richtigen Projekt noch einmal aktivieren.
- **„YouTube Analytics API“ oder „YouTube Reporting API“ erwischt:** Es muss die **„YouTube Data API v3“** sein.
- **Sieht bei dir anders aus?** Du findest die API auch über das Menü (☰) → „APIs und Dienste“ → „Bibliothek“.

## Schritt: yt-zustimmung
titel: Den Zustimmungsbildschirm einrichten
abschnitt: Google-Projekt
kontrollpunkt: –
link: google-auth-platform

### Was machst du gerade?
Du richtest den **Zustimmungsbildschirm** ein. Das ist das Fenster, das du später beim Anmelden siehst: „Live-Posting möchte auf dein YouTube-Konto zugreifen – zulassen?“

### Warum brauchst du das?
Google zeigt bei jeder Anmeldung, **welche** App **was** möchte. Ohne diese Angaben lässt Google keine Anmeldung zu. Du füllst sie nur für dich selbst aus – niemand anderes sieht sie.

### So geht's
1. Den Knopf unten öffnen (**„Google Auth Platform“**) → **„Jetzt starten“** („Get started“).
2. **App-Informationen:** App-Name „Live-Posting“, **Nutzersupport-E-Mail:** deine E-Mail → „Weiter“.
3. **Zielgruppe:** **„Extern“** wählen → „Weiter“. („Intern“ gibt es nur für Firmen-Konten.)
4. **Kontaktdaten:** deine E-Mail → „Weiter“.
5. Der **Richtlinie für Nutzerdaten zustimmen** → **„Erstellen“**.

### Woran erkenne ich, dass ich das schon habe?
In der Google Auth Platform siehst du links die Punkte „Branding“, „Zielgruppe“ und „Clients“, und unter „Branding“ steht der Name „Live-Posting“.

### Typische Fehler
- **„Intern“ ist ausgegraut:** Das ist normal bei privaten Google-Konten – „Extern“ ist richtig.
- **Sieht bei dir anders aus?** Ältere Fassungen heißen „OAuth-Zustimmungsbildschirm“ (unter „APIs und Dienste“). Die Angaben sind dieselben.

## Schritt: yt-produktion
titel: Die App auf „In Produktion“ stellen
abschnitt: Google-Projekt
kontrollpunkt: –
bild: yt-zielgruppe-veroeffentlichen
link: google-zielgruppe

### Was machst du gerade?
Du stellst deine Google-App vom Status **„Testen“** auf **„In Produktion“**.

### Warum brauchst du das?
Im Status „Testen“ lässt Google jede Anmeldung **nach 7 Tagen** ablaufen. Dann würde die App nach einer Woche plötzlich nicht mehr merken, dass du live bist, und du müsstest dich ständig neu anmelden. „In Produktion“ heißt **nicht**, dass Google deine App prüft oder in einem Store veröffentlicht. Es heißt aber: Grundsätzlich **könnte** sich jedes Google-Konto bei deiner App anmelden – dafür bräuchte es allerdings deine Client-ID, und die gibst du niemandem.

### So geht's
1. In der Google Auth Platform links auf **„Zielgruppe“** („Audience“).
2. Unter „Veröffentlichungsstatus“ auf **„App veröffentlichen“** („Publish app“).
3. Die Rückfrage mit **„Bestätigen“** beantworten.

### Woran erkenne ich, dass ich das schon habe?
Unter „Zielgruppe“ steht beim Veröffentlichungsstatus **„In Produktion“**.

### Typische Fehler
- **Google verlangt eine Überprüfung („Verification“):** Für deine eigene App mit nur einem Nutzer musst du sie nicht beantragen. Die Live-Posting-App fragt nur das Recht „YouTube-Konto ansehen“ an. Du bekommst beim Anmelden nur einen Warnhinweis (siehe Schritt „In der App mit YouTube anmelden“).
- **Status „Testen“ gelassen:** Merkst du erst nach einer Woche, wenn die App „Anmeldung abgelaufen“ meldet. Dann hierher zurück, veröffentlichen und neu anmelden.
- **Sieht bei dir anders aus?** In der älteren Fassung steht der Knopf auf der Seite „OAuth-Zustimmungsbildschirm“ unter „Veröffentlichungsstatus“.

## Schritt: yt-client
titel: Einen Zugang („Client“) für die App erzeugen
abschnitt: Google-Projekt
kontrollpunkt: –
hinweis: sicherheit
bild: yt-client-typ
link: google-clients

### Was machst du gerade?
Du erzeugst einen **Client** – den Zugang, mit dem sich die Live-Posting-App bei Google meldet. Er besteht aus einer **Client-ID** und einem **Clientschlüssel**.

### Warum brauchst du das?
Die Client-ID sagt Google: „Diese Anfrage kommt von der App ‚Live-Posting‘ aus deinem Projekt.“ Als Typ wählst du **„Fernseher und Geräte mit begrenzter Eingabe“**. Das klingt seltsam, ist aber genau richtig: Damit funktioniert die Anmeldung **per Code** – wie beim Smart-TV. Du gibst dein Google-Passwort nie in die Live-Posting-App ein.

### So geht's
1. In der Google Auth Platform links auf **„Clients“** → **„Client erstellen“** („Create client“).
2. **Anwendungstyp:** **„Fernseher und Geräte mit begrenzter Eingabe“** („TVs and Limited Input devices“).
3. **Name:** z. B. „Live-Posting PC“ → **„Erstellen“**.
4. Jetzt erscheinen **Client-ID** und **Clientschlüssel**. Beide **sofort** kopieren und im letzten Schritt in die Live-Posting-App einfügen. Google zeigt den Clientschlüssel unter Umständen nur dieses eine Mal.

### Woran erkenne ich, dass ich das schon habe?
Unter „Clients“ steht ein Eintrag vom Typ „Fernseher und Geräte mit begrenzter Eingabe“. Ist der Clientschlüssel nicht mehr zu sehen, kannst du beim Client einen neuen Schlüssel hinzufügen.

### Typische Fehler
- **Typ „Desktop-App“ oder „Webanwendung“ gewählt:** Damit klappt die Anmeldung per Code nicht. Neuen Client mit dem richtigen Typ anlegen.
- **Clientschlüssel weitergegeben oder gezeigt:** Bei diesem Client-Typ ist er zwar weniger kritisch, trotzdem nicht in Chats oder auf Streams zeigen.
- **Sieht bei dir anders aus?** In der älteren Fassung: „APIs und Dienste“ → „Anmeldedaten“ → „Anmeldedaten erstellen“ → „OAuth-Client-ID“.

## Schritt: yt-in-app
titel: In der App mit YouTube anmelden
abschnitt: In der App eintragen
kontrollpunkt: anmelden:youtube, testen:youtube
bild: yt-nicht-ueberprueft
link: google-geraet

### Was machst du gerade?
Du gibst der Live-Posting-App Client-ID und Clientschlüssel und meldest dich dann per Code bei YouTube an.

### Warum brauchst du das?
Mit der Anmeldung erlaubst du deiner eigenen Google-App, deinen YouTube-Kanal **anzusehen** – und nur das. Danach kann die Live-Posting-App selbst nachsehen, ob du live bist, und den Titel deines Streams holen. Die Anmeldung bleibt bestehen; du musst sie nicht wiederholen.

### So geht's
1. In der Live-Posting-App **Client-ID** und **Clientschlüssel** einfügen.
2. **„Mit YouTube anmelden“** klicken. Die App zeigt einen kurzen **Code**.
3. **google.com/device** öffnen (Knopf in der App oder unten), den Code eingeben.
4. Prüfe, dass oben auf der Seite der Name **deiner** Google-App („Live-Posting“) steht – bestätige nur Codes, die du gerade selbst in der Live-Posting-App gestartet hast.
5. Das Google-Konto wählen – und, falls gefragt, den **richtigen Kanal** (wenn du mehrere Kanäle hast).
6. Es erscheint **„Google hat diese App nicht überprüft“**. Das ist bei deiner eigenen App normal: auf **„Erweitert“** → **„Weiter zu Live-Posting (unsicher)“**.
7. Den Zugriff **„YouTube-Konto ansehen“** zulassen.
8. Zurück in der Live-Posting-App auf **„Testen“**. Der Test zeigt den Namen deines Kanals – vergleiche ihn **genau** mit dem Namen aus YouTube Studio.

Optional: Die App kann auch **neue Videos, Shorts und Premieren** melden. Das schaltest du in der Einrichtung bei YouTube ein; wohin gemeldet wird, legst du unter „Einschalten“ fest.

Während der Anmeldung: Den angezeigten Code und das Protokoll der App nicht teilen oder auf dem Stream zeigen.

### Woran erkenne ich, dass ich das schon habe?
Bei YouTube steht „vorhanden“, und der Test zeigt deinen Kanalnamen.

### Typische Fehler
- **„Diese App ist blockiert“ statt „nicht überprüft“:** Du bist mit einem Konto angemeldet, für das ein Administrator (z. B. Schule, Firma) fremde Apps sperrt. Mit deinem privaten Google-Konto anmelden.
- **Falscher Kanal:** Abmelden in der App und beim Anmelden den richtigen Kanal (z. B. dein Brand-Konto) wählen.
- **Nach 7 Tagen „Anmeldung abgelaufen“:** Die Google-App steht noch auf „Testen“ – Schritt „In Produktion“ nachholen und neu anmelden.
- **Privater Test-Stream:** Über YouTube meldet die App private Streams nie – „nicht gelistete“ aber schon. Und **OBS** meldet jeden Stream-Start, egal wie er bei YouTube eingestellt ist. Für einen Probelauf deshalb vorher alle Plattformen pausieren (siehe „Plattformen einschalten“).
- **Sieht bei dir anders aus?** Die Warnung heißt manchmal „Diese App wurde nicht von Google überprüft“, der Link „Erweiterte Einstellungen“ oder „Advanced“.
