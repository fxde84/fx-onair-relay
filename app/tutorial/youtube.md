---
baustein: youtube
titel: YouTube
geprueft: 2026-12-02
zeigen_wenn: streamen=youtube
quellen:
  - https://support.google.com/cloud/answer/10311615
  - https://developers.google.com/identity/protocols/oauth2/native-app
  - https://support.google.com/cloud/answer/15544987
  - https://support.google.com/youtube/answer/2907883
  - https://support.google.com/youtube/answer/1646861
  - https://developers.google.com/youtube/terms/developer-policies (Abschnitt III: Datenschutzerklärung einer App mit YouTube-Zugriff)
  - doku/youtube-browser-anmeldung-0-7-0-erklaerung.md (Ablauf Anmeldung im Browser)
  - Live-Durchlauf 02.12.2026 am Bildschirm (Projekt, Branding, Veröffentlichen, Warnseite, Zustimmung, Anmeldung mit Brand-Kanal)
---

## Schritt: yt-ueberblick
titel: Was dich bei YouTube erwartet
abschnitt: Bevor es losgeht
kontrollpunkt: –
begriffe: api

### Was machst du gerade?
Du verschaffst dir einen Überblick. Damit die App merkt, dass du auf YouTube live bist, und den Titel deines Streams holen kann, richtest du bei Google einmalig einen **eigenen Zugang** ein:

1. Deine **Datenschutzerklärung** aus einem Muster erzeugen und als öffentliche **Seite** bereitstellen (kostenlos, Google Sites)
2. In der Google Cloud Console ein **Projekt** anlegen und die „YouTube Data API“ einschalten
3. Den **Zustimmungsbildschirm** einrichten und die App auf **„In Produktion“** stellen
4. Einen **Zugang („Client“)** für die App erzeugen
5. In der App **im Browser** bei YouTube anmelden

Plane etwa **30 Minuten** ein. Alles ist **kostenlos** – eine Kreditkarte brauchst du nicht.

### Warum brauchst du das?
YouTube sagt Programmen nicht von selbst Bescheid, wenn du live gehst. Die App fragt deshalb regelmäßig bei YouTube nach: „Ist der Kanal gerade live?“ Für diese Fragen braucht sie einen Zugang bei Google. Den legst du selbst an – so gehört er nur dir.

Die App bekommt dabei nur das Recht **„YouTube-Konto abrufen“**. Sie kann an deinem Kanal nichts ändern, nichts hochladen und nichts löschen.

Google verlangt für jede App, die in Produktion geht, die Adresse einer **Startseite** und einer **Datenschutzerklärung**. Beides kann dieselbe kostenlose Seite sein. Eine eigene Domain brauchst du nicht.

Dieser Weg funktioniert für **jeden Kanal**, auch wenn er an einem **Brand-Konto** hängt (das ist bei vielen Kanälen so). Ein „persönlicher Modus“ von Google, der weniger verlangt, ist dafür ungeeignet: Er lässt nur das eine Google-Konto zu, das die App angelegt hat, und scheitert bei Brand-Kanälen.

Wenn du mit OBS streamst, merkt die App den Start schon über OBS. YouTube liefert dann trotzdem den **Titel** deines Streams für die Posts.

### So geht's
1. Am PC im Browser arbeiten.
2. Mit **dem Google-Konto** anmelden, zu dem dein YouTube-Kanal gehört (oder das den Kanal verwaltet).

### Woran erkenne ich, dass ich das schon habe?
Diesen Überblick brauchst du nur einmal. Hast du dich früher schon bei YouTube angemeldet, steht in der App auf der Karte „YouTube“ „angemeldet“ (oder „verbunden“) und klappt der Test, läuft alles. Neu einrichten musst du nur, wenn du dich **neu anmeldest**.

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
   **Noch gar keinen Kanal?** Dann fordert YouTube dich auf, einen zu erstellen – oder du gehst auf youtube.com → Profilbild → **„Einstellungen“** → **„Kanäle hinzufügen oder verwalten“** → **„Kanal erstellen“**: Bild, Name und Alias (@Name) wählen → **„Kanal erstellen“**. Danach hier weiter.
2. Oben rechts auf **„Erstellen“** → **„Livestream starten“**.
3. Öffnet sich die Live-Steuerung, ist alles in Ordnung. Du musst nicht live gehen – einfach wieder schließen.
4. Fragt YouTube nach einer **Bestätigung** (z. B. Handynummer) oder zeigt eine Wartezeit an: bestätigen und die Wartezeit abwarten.
5. Notier dir **beides**: den **Namen** deines Kanals und seinen **@Namen** (Alias, z. B. `@deinname`). Beides siehst du in YouTube Studio, wenn du links oben auf dein Kanalbild klickst. Am Ende zeigt die App meist den **@Namen** an, nur wenn es keinen gibt den Namen – darum brauchst du beides zum Vergleichen.

### Woran erkenne ich, dass ich das schon habe?
Du hast schon einmal auf YouTube live gestreamt.

### Typische Fehler
- **Mehrere Kanäle:** Oben rechts auf das Profilbild → „Konto wechseln“ → den richtigen Kanal wählen.
- **Sieht bei dir anders aus?** Statt „Erstellen“ steht manchmal ein Kamera-Symbol mit Plus.

## Schritt: yt-datenschutz-text
titel: Deine Datenschutzerklärung für YouTube ausfüllen
abschnitt: Google-Projekt
ueberspringen_wenn: datenschutz_seite=eigene
kontrollpunkt: datenschutz:ausfuellen-youtube
pflicht: ja
begriffe: datenschutzerklaerung

### Was machst du gerade?
Du füllst ein kurzes Formular aus. Die App macht daraus **deine eigene Datenschutzerklärung** für deinen YouTube-Zugang. Diesen Schritt kannst du nicht überspringen.

### Warum brauchst du das?
Google verlangt für jede App, die auf „In Produktion“ geht, einen Link zu einer Datenschutzerklärung. Bei Apps, die YouTube nutzen, muss darin außerdem stehen, dass die **YouTube-API-Dienste** genutzt werden, welche Daten abgerufen, gespeichert und weitergegeben werden, und wie man den Zugriff **widerrufen** kann. Dazu gehören Links zu den YouTube-Nutzungsbedingungen und zur Datenschutzerklärung von Google.

Weil die App bei allen Nutzern von FX OnAir Relay gleich arbeitet, ist der Text schon fertig und beschreibt genau, was sie mit deinem YouTube-Kanal macht. Nur deine persönlichen Angaben fehlen. Ein Muster mit Lücken darf nie veröffentlicht werden.

**Hast du den Meta-Teil schon gemacht?** Dann stehen Name, E-Mail-Adresse und Veröffentlichungsort schon im Formular. Prüfe sie und trage nur noch den Namen deines YouTube-Kanals und den Namen deiner Google-App ein.

### So geht's
Unten auf **„Formular öffnen“** klicken – links öffnet sich das Formular „Datenschutzerklärung (YouTube)“.

1. Alle Pflichtfelder ausfüllen: **Name**, **E-Mail-Adresse**, **Name deines YouTube-Kanals**, **Name deiner Google-App** (meist „FX OnAir Relay“, so nennst du sie später in der Google Cloud Console) und **wo du die Seite veröffentlichst** (vorausgefüllt: Google Sites).
2. **Anschrift** ist freiwillig. Ob du sie angeben musst, ist eine Rechtsfrage, die das Tutorial nicht für dich entscheiden kann – im Zweifel bei einer Beratungsstelle oder einem Anwalt nachfragen.
3. **„Text erzeugen“**. Die App prüft deine Angaben. Erst wenn alles stimmt, zeigt sie den fertigen Text.
4. Den Text durchlesen. Ändere nichts am Text selbst, sondern lieber die Angaben im Formular und erzeuge ihn neu.
5. **„Kopieren“** – im nächsten Schritt fügst du ihn ein.

**Freiwillig – lieber einen Generator nutzen?** Es gibt kostenlose Generatoren für Datenschutzerklärungen, zum Beispiel datenschutz-generator.de oder den von eRecht24. Das Tutorial hat sie nicht geprüft und empfiehlt sie nicht, es nennt sie nur als Beispiele. Wenn du einen nutzt, fülle das Formular hier trotzdem aus und füge im nächsten Schritt den Text aus dem Generator statt des Musters ein. Achte dann selbst darauf, dass diese Dinge im Text stehen: die Nutzung der **YouTube-API-Dienste** mit Links zu den **YouTube-Nutzungsbedingungen** und zur **Datenschutzerklärung von Google**, welche Daten du abrufst und speicherst, wie man den Zugriff bei Google **widerruft** (myaccount.google.com/permissions) und deine **E-Mail-Adresse** für Fragen und Löschung. Gib im Generator dieselbe E-Mail-Adresse und denselben Namen an wie hier.

**Wichtig:** Das ist ein Muster und keine Rechtsberatung. Was darüber hinaus für dich gilt (z. B. als Unternehmen), kann nur eine Fachperson sagen.

### Woran erkenne ich, dass ich das schon habe?
Unter diesem Schritt steht **„✔ Datenschutz-Text (YouTube) erzeugt“**. Im Formular steht „Schon einmal erzeugt“ – „Text erzeugen“ zeigt ihn jederzeit wieder an, dann kannst du ihn neu kopieren.

### Typische Fehler
- **„Bitte ausfüllen“ beim Erzeugen:** Ein Pflichtfeld ist leer oder enthält noch das Beispiel (z. B. „Max Mustermann“).
- **E-Mail-Adresse, die du nie liest:** Löschanfragen kommen an diese Adresse. Nimm eine, die du wirklich abrufst – gern eine eigene nur für den Kanal.
- **Falschen Namen bei der Google-App eingetragen:** Der Name steht im Text, damit Zuschauer den Zugriff bei Google widerrufen können. Er muss so heißen, wie deine App bei Google heißt. Heißt sie bei dir anders (siehe nächster Schritt „Projekt“), ändere das Feld und erzeuge den Text neu.

## Schritt: yt-seite
titel: Eine öffentliche Seite für Datenschutz und Startseite
abschnitt: Google-Projekt
kontrollpunkt: –
begriffe: datenschutzerklaerung
link: google-sites

### Was machst du gerade?
Du stellst eine **öffentliche Webseite** ins Internet – kostenlos mit Google Sites. Ihre Adresse trägst du später bei Google als **Startseite** und als **Link zur Datenschutzerklärung** deiner App ein. Beides darf dieselbe Adresse sein.

**Hast du schon eine Datenschutzseite aus dem Meta-Teil dieses Tutorials?** Leg für YouTube trotzdem eine **eigene, zweite** Google-Site an. So steht auf jeder Seite nur der Text, der zu ihr gehört, und Google und Meta bekommen jeweils ihre eigene Adresse. Am besten gibst du beiden Seiten Namen, an denen du sie unterscheidest, z. B. „Datenschutz Meta“ und „Datenschutz YouTube“.

**Hast du eine eigene Website** mit Datenschutzerklärung, die du selbst ändern kannst? Dann ergänze dort den YouTube-Text (oder die Punkte aus dem Hinweis im letzten Schritt), nimm ihre Adresse und lass diesen Schritt aus. Als Domain brauchst du später deine eigene statt „google.com“.

### Warum brauchst du das?
Google lässt eine App nur dann auf „In Produktion“ stellen, wenn für sie eine Startseite und eine Datenschutzerklärung hinterlegt sind. Ein Profil bei Twitch oder YouTube zählt dafür nicht.

Auf der Seite steht der Text aus dem letzten Schritt („Deine Datenschutzerklärung für YouTube ausfüllen“). Er beschreibt, was deine App mit Daten macht. Ob du als Unternehmen mehr angeben musst, kann das Tutorial nicht für dich entscheiden; im Zweifel bei einer Beratungsstelle oder einem Anwalt nachfragen.

### So geht's
1. **sites.google.com/new** öffnen (Knopf unten) und mit deinem Google-Konto anmelden.
2. Es erscheint die Vorlagenübersicht „Neue Website anlegen“. Auf **„Leere Website“** klicken (das große Plus ganz links).
3. Oben links in „Name der Website eingeben“ einen Namen tippen, z. B. „Datenschutz YouTube“.
4. Im großen Titelbereich auf „Seitentitel“ klicken und **„Datenschutzerklärung“** schreiben (oder wie die erste Zeile deines Textes heißt).
5. Rechts im Reiter **„Einfügen“** auf **„Textfeld“** klicken, ins Textfeld klicken und deinen Text einfügen (**Strg + V**).
6. Oben rechts auf **„Veröffentlichen“**. Im Fenster „Im Web veröffentlichen“ bei **„Webadresse“** einen Namen wählen, z. B. `datenschutz-deinname`, und auf **„Veröffentlichen“** klicken. Das Angebot „Google Workspace testen“ brauchst du nicht.
   [[bild: google-sites-veroeffentlichen]]
7. Bei „Wer darf meine Website ansehen?“ steht schon **„Jeder“**. Lass es so.
8. Die Adresse der Seite notieren (beginnt mit `https://sites.google.com/view/…`).

### Woran erkenne ich, dass ich das schon habe?
Öffnest du die Adresse in einem **privaten Browserfenster** (Strg + Umschalt + N, ohne Anmeldung), siehst du deine Datenschutzerklärung. Unten links erscheint ein Cookie-Hinweis von Google. Das ist normal.

### Typische Fehler
- **Nur gespeichert, nicht veröffentlicht:** Änderungen erscheinen erst nach „Veröffentlichen“. Nach jeder Änderung erneut auf „Veröffentlichen“. Das Fenster „Im Web veröffentlichen“ kommt nur beim ersten Mal; danach steht neben dem Knopf ein kleiner Pfeil, und ein Klick auf „Veröffentlichen“ übernimmt die Änderungen.
- **Bearbeitungs-Adresse kopiert** (enthält `/edit` oder `/d/`): Das ist die Adresse zum Bearbeiten. Du brauchst die Adresse der veröffentlichten Seite (`sites.google.com/view/…`).
- **Sieht bei dir anders aus?** Google Sites ist manchmal auf Englisch: „Publish“ = Veröffentlichen, „Text box“ = Textfeld, „Blank site“ = Leere Website.

## Schritt: yt-projekt
titel: Ein Projekt in der Google Cloud Console anlegen
abschnitt: Google-Projekt
kontrollpunkt: –
link: google-projekt-neu

### Was machst du gerade?
Du legst in der **Google Cloud Console** ein Projekt an. Ein Projekt ist wie ein Ordner bei Google, in dem alles für FX OnAir Relay zusammenliegt.

### Warum brauchst du das?
Google zählt, wie oft ein Programm bei YouTube nachfragt, und gibt jedem Projekt ein kostenloses Tagesbudget. Dafür muss es wissen, zu welchem Projekt die Fragen gehören. Ein eigenes Projekt nur für FX OnAir Relay hält das sauber getrennt.

### So geht's
1. **console.cloud.google.com/projectcreate** öffnen (Knopf unten). Hast du schon Projekte, leg trotzdem ein eigenes für FX OnAir Relay an – dann kommst du dir mit anderen Programmen nicht in die Quere.
2. Beim ersten Besuch: Land wählen und den **Nutzungsbedingungen zustimmen**.
3. **Projektname:** z. B. „FX OnAir Relay“. „Organisation“/„Speicherort“ kannst du so lassen („Keine Organisation“).
   [[bild: yt-projekt-neu]]
4. **„Erstellen“**.
5. Oben links neben „Google Cloud“ prüfen, dass jetzt **„FX OnAir Relay“** ausgewählt ist.

### Woran erkenne ich, dass ich das schon habe?
Oben links neben „Google Cloud“ steht der Name eines Projekts, das **nur für FX OnAir Relay** da ist und das du **bearbeiten** darfst. Ein Projekt für etwas anderes oder eins, das jemand anderem gehört, zählt nicht – leg dann ein eigenes an.

**Wichtig:** Ein Projekt, das du im „persönlichen Modus“ angelegt hast (Name oft „personal-mode-app“), kannst du dafür **nicht** verwenden. Es lässt sich nicht umstellen und scheitert bei Brand-Kanälen. Leg ein neues Projekt an.

### Typische Fehler
- **Google will eine Zahlungsmethode oder ein „kostenloses Testguthaben“ einrichten:** Brauchst du nicht. Ein Banner „Starten Sie Ihren kostenlosen Testzeitraum“ kannst du mit „Ablehnen“ wegklicken. Die YouTube-Schnittstelle funktioniert ohne Abrechnung.
- **Sieht bei dir anders aus?** Ein neues Projekt kannst du auch oben über den Projektnamen → „Neues Projekt“ anlegen.

## Schritt: yt-api
titel: Die YouTube Data API einschalten
abschnitt: Google-Projekt
kontrollpunkt: –
link: youtube-api

### Was machst du gerade?
Du schaltest in deinem Projekt die **„YouTube Data API v3“** ein – die offizielle Schnittstelle, über die Programme mit YouTube sprechen.

### Warum brauchst du das?
Ein neues Projekt darf erst einmal mit keinem Google-Dienst reden. Du erlaubst ihm ausdrücklich nur YouTube. Ohne diesen Schritt antwortet YouTube der App nicht.

### So geht's
1. Den Knopf unten öffnen – oder in der Google Cloud Console oben in die Suche **„YouTube Data API v3“** tippen.
2. Prüfen, dass oben dein Projekt „FX OnAir Relay“ ausgewählt ist. Falls nicht: oben auf den Projektnamen klicken und es wählen.
   [[bild: yt-api-aktivieren]]
3. **„Aktivieren“** klicken.

### Woran erkenne ich, dass ich das schon habe?
Auf der Seite der „YouTube Data API v3“ steht **„Verwalten“** statt „Aktivieren“, bzw. der Status **„Aktiviert“** mit dem Knopf „API deaktivieren“.

### Typische Fehler
- **Im falschen Projekt aktiviert:** Oben den Projektnamen prüfen und notfalls im richtigen Projekt noch einmal aktivieren.
- **„YouTube Analytics API“ oder „YouTube Reporting API“ erwischt:** Es muss die **„YouTube Data API v3“** sein.
- **Die App meldet später „YouTube Data API v3 nicht aktiviert“:** Dann hast du sie in einem anderen Projekt eingeschaltet, oder gar nicht. Dieser Schritt gehört in das Projekt, dessen Client du in der App einträgst.
- **Sieht bei dir anders aus?** Du findest die API auch über das Menü (☰) → „APIs und Dienste“ → „Bibliothek“.

## Schritt: yt-zustimmung
titel: Den Zustimmungsbildschirm einrichten
abschnitt: Google-Projekt
kontrollpunkt: –
begriffe: oauth-zustimmung
link: google-auth-platform

### Was machst du gerade?
Du richtest den **Zustimmungsbildschirm** ein. Das ist das Fenster, das du später beim Anmelden siehst: „FX OnAir Relay möchte auf dein YouTube-Konto zugreifen – zulassen?“ Dabei trägst du auch die Adresse deiner Seite aus dem Schritt „Eine öffentliche Seite für Datenschutz und Startseite“ ein.

### Warum brauchst du das?
Google zeigt bei jeder Anmeldung, **welche** App **was** möchte. Ohne diese Angaben lässt Google keine Anmeldung zu. Trag nur eine E-Mail-Adresse ein, die auch andere sehen dürfen: Sie steht auf der Zustimmungsseite.

### So geht's
1. Den Knopf unten öffnen (**„Google Auth Platform“**). Oben links muss dein Projekt „FX OnAir Relay“ stehen. Dann **„Erste Schritte“** (hieß früher „Jetzt starten“).
2. Die Einrichtung hat vier Schritte. **App-Information:** Anwendungsname „FX OnAir Relay“, bei **Nutzersupport-E-Mail** deine E-Mail wählen → „Weiter“.
3. **Zielgruppe:** **„Extern“** wählen → „Weiter“. („Intern“ gibt es nur für Firmen-Konten.)
4. **Kontaktdaten:** deine E-Mail → „Weiter“.
5. **Fertig:** der Richtlinie für Nutzerdaten zustimmen (Kästchen) → **„Erstellen“**. Unten erscheint „OAuth-Konfiguration erstellt“.
6. Links auf **„Branding“** klicken und zu **„Anwendungsdomain“** scrollen.
7. **Startseite der Anwendung:** die Adresse deiner Seite (`https://sites.google.com/view/…`).
8. **Link zur Datenschutzerklärung der Anwendung:** **dieselbe** Adresse. „Link zu den Nutzungsbedingungen“ bleibt leer.
9. Unter **„Autorisierte Domains“** auf **„Domain hinzufügen“** klicken und **`google.com`** eintragen (ohne „https://“ und ohne „sites.“). Hast du eine **eigene Website**, trägst du deren Domain ein, z. B. `meinedomain.de`.
10. Unten **„Speichern“**. Unten erscheint „Branding-Änderungen gespeichert“.

### Woran erkenne ich, dass ich das schon habe?
In der Google Auth Platform siehst du links die Punkte „Branding“, „Zielgruppe“ und „Clients“. Unter „Branding“ stehen dein Anwendungsname „FX OnAir Relay“, die beiden Adressen und die autorisierte Domain.

### Typische Fehler
- **„Domain fehlt: …“ in Rot unter „Autorisierte Domains“:** Trag die Domain deiner Adresse dort ein. Für eine Seite auf `sites.google.com` ist das `google.com`. `sites.google.com` allein nimmt Google nicht an („Ungültige Domain: muss eine private Top-Level-Domain sein“). „Speichern“ bleibt ausgegraut, bis die Meldung weg ist.
- **„Intern“ ist ausgegraut:** Das ist normal bei privaten Google-Konten – „Extern“ ist richtig.
- **Rechts steht „Ihr Branding muss überprüft werden, bevor es Nutzern angezeigt werden kann“ mit dem Knopf „Branding überprüfen“:** Das betrifft nur Logo und Namen auf der Zustimmungsseite. Du brauchst den Knopf nicht; die Anmeldung funktioniert auch so.
- **Sieht bei dir anders aus?** Ältere Fassungen heißen „OAuth-Zustimmungsbildschirm“ (unter „APIs und Dienste“). Die Angaben sind dieselben.

## Schritt: yt-produktion
titel: Die App auf „In Produktion“ stellen
abschnitt: Google-Projekt
kontrollpunkt: –
link: google-zielgruppe

### Was machst du gerade?
Du stellst deine Google-App vom Status **„Test“** auf **„In Produktion“**.

### Warum brauchst du das?
Im Status „Test“ lässt Google jede Anmeldung **nach 7 Tagen** ablaufen. Dann würde die App nach einer Woche plötzlich nicht mehr merken, dass du live bist, und du müsstest dich ständig neu anmelden. „In Produktion“ heißt **nicht**, dass Google deine App prüft oder in einem Store veröffentlicht. Es heißt aber: Grundsätzlich **kann** sich dann jedes Google-Konto bei deiner Google-App anmelden – die Client-ID ist kein Geheimnis und schützt davor nicht. Für dich ist das harmlos: Wer sich dort anmeldet, gibt nur **seinen eigenen** Kanal zum Ansehen frei, nicht deinen. Er sieht dabei deinen App-Namen und deine Support-E-Mail-Adresse.

### So geht's
1. In der Google Auth Platform links auf **„Zielgruppe“**.
2. Unter „Veröffentlichungsstatus“ steht **„Test“**. Klick auf **„App veröffentlichen“** und die Rückfrage mit **„Bestätigen“** beantworten.
   [[bild: yt-zielgruppe-veroeffentlichen]]
3. Der Status springt auf **„In Produktion“**. Daneben steht jetzt „Zurück zum Test“ – den brauchst du nicht.

### Woran erkenne ich, dass ich das schon habe?
Unter „Zielgruppe“ steht beim Veröffentlichungsstatus **„In Produktion“**, der Nutzertyp ist **„Extern“**.

### Typische Fehler
- **„App veröffentlichen“ ist ausgegraut:** Darunter steht, dass erst die Konfiguration auf der Seite „Branding“ abgeschlossen sein muss. Meist fehlen **Startseite** und **Link zur Datenschutzerklärung** oder die **autorisierte Domain**. Im vorigen Schritt nachtragen, „Speichern“, dann diese Seite neu laden (F5).
- **Google verlangt eine Überprüfung („Verification“):** Für deine eigene App mit nur einem Nutzer musst du sie nicht beantragen. FX OnAir Relay fragt nur das Recht „YouTube-Konto abrufen“ an. Du bekommst beim Anmelden nur einen Warnhinweis (siehe Schritt „In der App mit YouTube anmelden“).
- **Status „Test“ gelassen:** Merkst du erst nach einer Woche, wenn die App „Anmeldung abgelaufen“ meldet. Dann hierher zurück, veröffentlichen und neu anmelden.

## Schritt: yt-client
titel: Einen Zugang („Client“) für die App erzeugen
abschnitt: Google-Projekt
kontrollpunkt: –
begriffe: client-id, secret
hinweis: sicherheit
link: google-clients

### Was machst du gerade?
Du erzeugst einen **Client** – den Zugang, mit dem sich FX OnAir Relay bei Google meldet. Er besteht aus einer **Client-ID** und einem **Clientschlüssel**.

### Warum brauchst du das?
Die Client-ID sagt Google: „Diese Anfrage kommt von der App ‚FX OnAir Relay‘ aus deinem Projekt.“ Als Typ wählst du **„Desktopanwendung“**: Das ist der Typ für Programme auf dem PC. Die App öffnet damit zum Anmelden deinen Browser, du gibst dein Google-Passwort nie in die App ein.

### So geht's
1. In der Google Auth Platform links auf **„Clients“** → **„Client erstellen“** („OAuth-Client erstellen“).
2. **Anwendungstyp:** **„Desktopanwendung“**. Nicht „Fernseher und Geräte mit begrenzter Eingabe“, das war der alte Weg.
   [[bild: yt-client-typ]]
3. **Name:** z. B. „FX OnAir Relay PC“. Das Kästchen **„Diesen Client für einen KI-basierten Agenten verwenden“** bleibt **leer**. Dann **„Erstellen“**.
4. Es erscheint ein Fenster mit **Client-ID** und **Clientschlüssel**. Kopiere beide Werte und füge sie in FX OnAir Relay bei YouTube ein. **Schließ das Fenster erst, wenn beide in der App stehen:** Google warnt dort, dass du den Schlüssel danach nicht mehr ansehen oder herunterladen kannst. Schreib die Werte nicht in einen Chat und zeig sie nicht auf einem Stream. Danach „Ok“.

### Woran erkenne ich, dass ich das schon habe?
Unter „Clients“ steht ein Eintrag vom Typ „Desktopanwendung“. Ist der Clientschlüssel nicht mehr zu sehen, schau unter „Clients“ beim Client, ob du einen neuen Schlüssel hinzufügen kannst. Sonst legst du einen neuen Client mit denselben Schritten an.

### Typische Fehler
- **Kästchen „KI-basierter Agent“ angehakt:** Das braucht die App nicht. Lass es leer; hast du es angehakt, lege den Client neu an.
- **Falschen Anwendungstyp gewählt** (z. B. „Fernseher und Geräte mit begrenzter Eingabe“ oder „Webanwendung“): Damit klappt die Anmeldung im Browser nicht. Neuen Client mit dem Typ „Desktopanwendung“ anlegen.
- **Clientschlüssel weitergegeben oder gezeigt:** Bei PC-Programmen gilt er laut Google nicht als echtes Geheimnis, trotzdem nicht in Chats oder auf Streams zeigen.
- **Sieht bei dir anders aus?** In der älteren Fassung: „APIs und Dienste“ → „Anmeldedaten“ → „Anmeldedaten erstellen“ → „OAuth-Client-ID“.

## Schritt: yt-in-app
titel: In der App mit YouTube anmelden
abschnitt: In der App eintragen
kontrollpunkt: anmelden:youtube, testen:youtube
begriffe: oauth-zustimmung, test-knopf

### Was machst du gerade?
Du gibst FX OnAir Relay Client-ID und Clientschlüssel und meldest dich dann **im Browser** bei YouTube an.

### Warum brauchst du das?
Mit der Anmeldung erlaubst du deiner eigenen Google-App, deinen YouTube-Kanal **anzusehen** – und nur das. Danach kann FX OnAir Relay selbst nachsehen, ob du live bist, und den Titel deines Streams holen. Die Anmeldung bleibt bestehen; du musst sie nicht wiederholen.

Dein Google-Passwort gibst du nur auf der Google-Seite im Browser ein, nie in FX OnAir Relay.

### So geht's
Unten auf **„Karte öffnen“** klicken – links öffnet sich die Karte **„YouTube“**.

1. In FX OnAir Relay bei YouTube **Client-ID** und **Clientschlüssel** einfügen.
2. **Bevor du klickst:** Gleich öffnet sich dein Browser mit deinem Google-Konto (Name, E-Mail). Wenn du gerade streamst oder deinen Bildschirm teilst: erst aufhören.
3. **„Im Browser anmelden“** klicken. Die Google-Seite öffnet sich. Passiert nichts, auf **„Google-Anmeldeseite nochmal öffnen“** klicken.
4. Prüfe, dass die Seite von Google kommt, und bestätige nur eine Anmeldung, die du gerade selbst in FX OnAir Relay gestartet hast.
5. Google zeigt **„Konto oder Brand-Konto auswählen“**: oben dein persönliches Google-Konto (Name und E-Mail), darunter ein Eintrag mit dem Namen deines Kanals und dem Zusatz „YouTube“ (das Brand-Konto), außerdem „Anderes Konto verwenden“. **Wähle den Eintrag, zu dem dein YouTube-Kanal gehört:** hängt dein Kanal am Brand-Konto, das Brand-Konto; sonst dein persönliches Konto. Das Konto, mit dem du das Projekt angelegt hast, muss den Kanal verwalten.
6. Google zeigt die Warnseite **„Google hat diese App nicht überprüft“**. Das ist bei deiner eigenen App normal. Klick auf **„Erweitert“** und dann auf **„FX OnAir Relay öffnen (unsicher)“**. Prüfe vorher, dass dort dein App-Name und deine eigene E-Mail-Adresse stehen und dass du die Anmeldung gerade selbst gestartet hast.
   [[bild: yt-nicht-ueberprueft]]
7. Die Zustimmungsseite zeigt „FX OnAir Relay möchte auf Ihr Google-Konto zugreifen“ mit **„YouTube-Konto abrufen“**. Ein oranger Kasten wiederholt die Warnung („nicht von Google überprüft“), ein blauer erklärt Links zur Datenschutzerklärung. Bestätige mit **„Weiter“** (nicht „Abbrechen“). Danach zeigt der Browser „FX OnAir Relay“ mit „✔ YouTube: angemeldet als @…“. Das Fenster kannst du schließen. Die App zeigt „Angemeldet als …“.
8. In FX OnAir Relay auf **„Testen“**. Der Test zeigt meist den **@Namen** deines Kanals (nur wenn es keinen gibt, den Kanalnamen). Vergleiche ihn **genau** mit dem, was du dir in YouTube Studio notiert hast.

Optional: Die App kann auch **neue Videos, Shorts und Premieren** melden. Das schaltest du auf der Karte „YouTube“ mit dem Haken **„Neue Videos, Shorts und Premieren melden“** ein. Erst danach erscheinen die Teile dafür: auf der Karte „Einschalten“ der Bereich „Neue Videos, Shorts und Premieren posten“, auf der Karte „Discord“ die Zeilen Neues Video, Neuer Short und Premiere, und unter „Vorlagen“ die passenden Reiter.

### Woran erkenne ich, dass ich das schon habe?
Auf der Karte „YouTube“ steht **„angemeldet“** (oder **„verbunden“**), und der Test zeigt den @Namen (oder Namen) deines Kanals. Das gilt auch, wenn du dich früher noch mit einem Code angemeldet hast: Die alte Anmeldung läuft weiter und wird ganz normal erneuert. Einen Client vom Typ „Desktopanwendung“ brauchst du erst, wenn du dich **neu** anmeldest.

### Typische Fehler
- **Der Browser öffnet sich nicht:** Auf „Google-Anmeldeseite nochmal öffnen“ klicken. Die App wartet bis zu 10 Minuten auf deine Zustimmung und meldet dann „abgelaufen“ – dann einfach noch einmal „Im Browser anmelden“.
- **Google zeigt einen Fehler wie „invalid_request“ oder „redirect_uri_mismatch“:** Die Client-ID gehört nicht zu einem Client vom Typ „Desktopanwendung“ (z. B. noch ein alter Client vom Typ „Fernseher“). Neuen Client im Schritt „Einen Zugang („Client“) für die App erzeugen“ erstellen und in der App eintragen.
- **Google meldet „Zugriff blockiert“ mit „Fehler 403: client_user_mismatch“ („This client is restricted to personal use only“):** Dein Projekt wurde im „persönlichen Modus“ angelegt. Der lässt nur ein einziges Google-Konto zu und scheitert bei Brand-Kanälen. Er lässt sich nicht umstellen. Leg ein **neues Projekt** mit den Schritten ab „Ein Projekt in der Google Cloud Console anlegen“ an.
- **Die App meldet „Zu diesem Google-Konto gibt es keinen YouTube-Kanal“:** Du hast bei „Konto oder Brand-Konto auswählen“ das Konto gewählt, an dem der Kanal nicht hängt. In der App „Im Browser anmelden“ noch einmal klicken und den anderen Eintrag wählen.
- **Die App meldet „Die YouTube Data API v3 ist in deinem Google-Projekt nicht aktiviert“:** Die Anmeldung hat geklappt, aber der Schritt „Die YouTube Data API einschalten“ fehlt oder gilt für ein anderes Projekt. Dort in der Google Cloud Console im richtigen Projekt auf „Aktivieren“ klicken, dann in der App noch einmal „Im Browser anmelden“. Bis dahin zeigt die App „nicht angemeldet“.
- **„Diese App ist blockiert“:** Du bist mit einem Konto angemeldet, für das ein Administrator (z. B. Schule, Firma) fremde Apps sperrt. Mit deinem privaten Google-Konto anmelden.
- **Falscher Kanal:** Abmelden in der App und beim Anmelden den richtigen Eintrag wählen.
- **Karte gelb „Gerade nicht verbunden“:** Die Einrichtung ist in Ordnung, aber die App erreicht YouTube gerade nicht – meist ist das Internet kurz weg. Die App versucht es von selbst weiter. Nach etwa 30 Sekunden erscheint oben ein gelbes Band; es verschwindet, sobald es wieder klappt. Die Zahl am Menüpunkt **„Einrichtung“** zählt das **nicht** als offen.
- **Nach 7 Tagen „Anmeldung abgelaufen“:** Die Google-App steht noch auf „Test“. Unter „Zielgruppe“ auf **„App veröffentlichen“** stellen und neu anmelden.
- **Privater Test-Stream:** Über YouTube meldet die App private Streams nie – „nicht gelistete“ aber schon. Und **OBS** meldet jeden Stream-Start, egal wie er bei YouTube eingestellt ist. Für einen Probelauf deshalb vorher alle Plattformen pausieren (siehe „Plattformen einschalten“).
- **Sieht bei dir anders aus?** Die Google-Seiten ändern gelegentlich ihre Namen. Der Zustimmungsknopf heißt „Weiter“, manchmal auch „Allow“ oder „Zulassen“.
