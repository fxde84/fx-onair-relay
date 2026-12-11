---
baustein: meta
titel: Facebook & Instagram
geprueft: 2026-11-27
zeigen_wenn: posten=facebook | posten=instagram
quellen:
  - https://help.instagram.com/502981923235522
  - https://help.instagram.com/2358103564437429
  - https://www.facebook.com/business/help/connect-instgram-to-page
  - https://developers.facebook.com/documentation/development/register
  - https://developers.facebook.com/documentation/development/create-an-app
  - https://developers.facebook.com/documentation/development/build-and-test/app-modes
  - https://developers.facebook.com/documentation/facebook-login/guides/access-tokens
---

## Schritt: meta-ueberblick
titel: Was dich bei Meta erwartet
abschnitt: Bevor es losgeht
kontrollpunkt: –
begriffe: api, token, business-portfolio, systemnutzer

### Was machst du gerade?
Du verschaffst dir einen Überblick. Facebook und Instagram gehören beide zur Firma **Meta**. Damit die App dort für dich posten darf, richtest du in mehreren Etappen alles ein:

1. Facebook-Konto absichern
2. Instagram vorbereiten (nur wenn du auf Instagram posten willst)
3. Eine Facebook-Seite für deinen Kanal
4. Instagram mit der Seite verbinden (nur bei Instagram)
5. Ein „Business-Portfolio“ – deine Verwaltung bei Meta
6. Eine eigene „Meta-App“ – der Ausweis für FX OnAir Relay
7. Eine eigene Datenschutzerklärung (verlangt Meta – das Tutorial liefert ein Muster)
8. Ein „Roboter-Mitarbeiter“ (Systemnutzer), der den Schlüssel für die App bekommt

Plane etwa **60 bis 75 Minuten** ein. Du kannst jederzeit unterbrechen – die App merkt sich, wo du warst.

### Warum brauchst du das?
Meta lässt Programme nicht einfach mit deinem Passwort posten. Stattdessen bekommt die App einen eigenen Schlüssel, der genau das darf, was du erlaubst – und nicht mehr. Das ist sicherer für dich: Die App kennt nie dein Passwort, und du kannst den Schlüssel jederzeit wieder wegnehmen.

Dass es so viele Etappen sind, liegt an Meta: Die Werkzeuge sind eigentlich für Firmen gebaut. Du brauchst aber **kein Unternehmen** – ein Streamer reicht völlig, und alles ist kostenlos.

### So geht's
1. Nimm dir Zeit und mach die Einrichtung am **PC im Browser** (nicht am Handy). Nur die Instagram-Schritte gehen am Handy leichter.
2. Lies bei jedem Schritt kurz „Warum brauchst du das?“ – dann weißt du später, was du eingerichtet hast.
3. Wenn du einen Schritt schon erledigt hast, tippe auf **„Hab ich schon“**. Schritte mit einem Test in der App (z. B. „Schlüssel in die App eintragen und Facebook testen“) hakt die App selbst ab, sobald der Test geklappt hat – dort gibt es diesen Knopf nicht.
4. Klemmt es bei Meta (z. B. Meta sperrt etwas oder ein Menüpunkt fehlt bei dir): Du kannst den Meta-Teil **unterbrechen** und erst die anderen Plattformen fertig einrichten. Die App postet dort trotzdem.

### Woran erkenne ich, dass ich das schon habe?
Diesen Überblick brauchst du nur einmal.

### Typische Fehler
- **Alles auf einmal durchklicken, viele Konten oder Apps anlegen und wieder löschen:** Meta schützt sich mit automatischen Prüfungen gegen Bots. Viele Änderungen in kurzer Zeit können eine vorübergehende Sperre auslösen. Lieber ruhig Schritt für Schritt und nichts doppelt anlegen.
- **VPN eingeschaltet:** Wechselnde Standorte machen Meta misstrauisch. Während der Einrichtung VPN ausschalten.

## Schritt: meta-fb-konto
titel: Ein persönliches Facebook-Konto anlegen
abschnitt: Facebook-Konto
ueberspringen_wenn: fb_profil=ja
kontrollpunkt: –
link: fb-registrieren

### Was machst du gerade?
Du legst ein ganz normales, persönliches Facebook-Konto an – mit deinem echten Namen.

### Warum brauchst du das?
Bei Meta gehört alles einer echten Person: die Facebook-Seite, das Business-Portfolio, die Meta-App. Ohne persönliches Konto kannst du nichts davon anlegen. Was du privat auf Facebook machst, hat mit deiner Seite nichts zu tun – deine Zuschauer sehen dein Profil nicht.

### So geht's
1. Öffne **facebook.com** und klicke auf **„Neues Konto erstellen“**.
2. Gib deinen **echten Vor- und Nachnamen**, dein Geburtsdatum und deine E-Mail-Adresse oder Handynummer ein.
3. Bestätige den Code, den Facebook dir schickt.
4. Lade ein Profilbild hoch. Ein Konto ohne Bild und ohne Angaben wirkt auf Meta wie ein Fake-Konto.

### Woran erkenne ich, dass ich das schon habe?
Du kannst dich auf facebook.com anmelden und siehst dein eigenes Profil mit deinem Namen.

### Typische Fehler
- **Fantasiename oder Kanalname als Personenname:** Meta sperrt Konten, die nicht nach einer echten Person aussehen. Dein Kanalname kommt später auf die **Seite**, nicht ins Profil.
- **Ein zweites Konto „nur für den Stream“:** Mehrere persönliche Konten pro Person sind bei Meta verboten und führen oft zur Sperre.
- **Sieht bei dir anders aus?** Meta ändert die Anmeldeseite öfter. Es geht immer darum: Name, Geburtsdatum, E-Mail oder Handynummer – und dann den Code bestätigen.

## Schritt: meta-2fa
titel: Facebook-Konto mit Zwei-Faktor-Anmeldung absichern
abschnitt: Facebook-Konto
kontrollpunkt: –
hinweis: sicherheit
link: fb-sicherheit

### Was machst du gerade?
Du schaltest die **zweistufige Authentifizierung** ein. Beim Anmelden auf einem neuen Gerät brauchst du dann neben dem Passwort noch einen Code vom Handy.

### Warum brauchst du das?
Dein Facebook-Konto wird gleich der „Chef“ deiner Seite, deines Portfolios und deiner Meta-App. Wer es knackt, könnte in deinem Namen posten. Außerdem verlangt Meta die Zwei-Faktor-Anmeldung für manche Business-Funktionen, und Konten mit Zwei-Faktor wirken auf Meta vertrauenswürdiger.

### So geht's
1. Öffne die **Kontenübersicht** (Facebook → dein Profilbild oben rechts → „Einstellungen und Privatsphäre“ → „Einstellungen“ → „Kontenübersicht“).
2. Klicke auf **„Passwort und Sicherheit“** → **„Zweistufige Authentifizierung“**.
3. Wähle dein Facebook-Konto und am besten eine **Authentifizierungs-App** (z. B. Google Authenticator oder Microsoft Authenticator). SMS geht auch.
4. Folge den Anweisungen und bewahre die **Wiederherstellungscodes** gut auf (z. B. ausgedruckt).

### Woran erkenne ich, dass ich das schon habe?
Unter „Passwort und Sicherheit“ → „Zweistufige Authentifizierung“ steht bei deinem Facebook-Konto „Ein“.

### Typische Fehler
- **Wiederherstellungscodes nicht gespeichert:** Geht dein Handy verloren, kommst du sonst nicht mehr in dein Konto.
- **Sieht bei dir anders aus?** Die Kontenübersicht findest du auch direkt unter accountscenter.facebook.com.

## Schritt: meta-ig-konto
titel: Ein Instagram-Konto anlegen
abschnitt: Instagram vorbereiten
zeigen_wenn: posten=instagram
ueberspringen_wenn: ig_konto=privat | ig_konto=professionell
kontrollpunkt: –

### Was machst du gerade?
Du legst ein Instagram-Konto für deinen Kanal an.

### Warum brauchst du das?
Ohne Instagram-Konto gibt es nichts, wohin die App posten könnte. Nimm am besten deinen Kanalnamen als Benutzernamen, damit deine Zuschauer dich wiederfinden.

### So geht's
1. Instagram-App aufs Handy laden und öffnen.
2. **„Neues Konto erstellen“** antippen.
3. Handynummer oder E-Mail eingeben, Code bestätigen, Passwort und Benutzernamen wählen.
4. Profilbild und eine kurze Beschreibung hinzufügen (z. B. „Live auf Twitch – Link in der Bio“).

### Woran erkenne ich, dass ich das schon habe?
Du kannst dich in der Instagram-App anmelden und siehst dein Profil.

### Typische Fehler
- **Gleich viele Leute folgen oder viel posten:** Neue Konten werden von Instagram eine Weile beobachtet. Lass es ein paar Tage normal laufen.
- **Sieht bei dir anders aus?** Statt „Neues Konto erstellen“ heißt es manchmal „Registrieren“.

## Schritt: meta-ig-professionell
titel: Instagram auf „professionell“ umstellen
abschnitt: Instagram vorbereiten
zeigen_wenn: posten=instagram
ueberspringen_wenn: ig_konto=professionell
kontrollpunkt: –
begriffe: professionelles-konto
link: ig-hilfe-professionell

### Was machst du gerade?
Du machst aus deinem normalen Instagram-Konto ein **professionelles Konto** – genauer ein **Creator-Konto** (für Streamer, Künstler, Influencer).

**Vorher lesen:** Ein professionelles Konto ist immer **öffentlich**. Ist dein Konto bisher privat (mit Schloss), werden beim Wechsel alle alten Beiträge für alle sichtbar und alle offenen Follow-Anfragen angenommen. Schau dir vorher an, ob das für dich in Ordnung ist.

### Warum brauchst du das?
Instagram lässt Programme nur bei professionellen Konten posten. Bei normalen, persönlichen Konten geht das gar nicht. Das Umstellen ist kostenlos, und du bekommst sogar Extras: Statistiken, wer deine Beiträge sieht, und einen Kontakt-Knopf.

### So geht's
1. Instagram-App öffnen → unten rechts auf **dein Profilbild**.
2. Oben rechts die **drei Striche (☰)** antippen.
3. Unter **„Für Professionals“** auf **„Kontotyp und Tools“** → **„Zu professionellem Konto wechseln“**.
   Im Browser auf instagram.com geht es genauso: **„Mehr“** → **„Einstellungen“** → ganz unten bei **„Für Profis“** auf **„Profiltyp und Tools“** → **„Zu professionellem Profil wechseln“**.
   [[bild: ig-kontotyp]]
4. Eine **Kategorie** wählen, z. B. „Gaming-Video-Creator“ oder „Digital Creator“. Die Kategorie kannst du später auf deinem Profil auch ausblenden.
5. Als Kontotyp **„Creator“** wählen → „Weiter“.
6. Fragt Instagram nach einer **Facebook-Seite**: Hast du schon eine eigene Seite, kannst du sie hier verbinden. Sonst **„Überspringen“** – das machen wir später.
7. Die restlichen Schritte (Kontaktdaten usw.) sind freiwillig.

### Woran erkenne ich, dass ich das schon habe?
Auf deinem Profil steht ein **„Professional Dashboard“**, und unter „Kontotyp und Tools“ gibt es nicht mehr „Zu professionellem Konto wechseln“.
Im Browser siehst du es auf instagram.com unter **„Einstellungen“**: Im Bereich **„Deine Insights und Tools“** gibt es dann den Punkt **„Professionelles Profil“** mit deiner **Kategorie** (z. B. „Gaming-Video-Creator“).
[[bild: ig-profi-fertig]]

### Typische Fehler
- **Alte private Beiträge sind jetzt öffentlich:** Wenn du das nicht willst, kannst du zurück auf „persönlich“ wechseln – dann kann die App aber nicht auf Instagram posten.
- **„Creator“ oder „Unternehmen“?** Beides funktioniert mit der App. Creator passt für Streamer meistens besser.
- **Sieht bei dir anders aus?** Bei älteren App-Versionen steht „Zu professionellem Konto wechseln“ direkt unter „Einstellungen“ → „Konto“. Im Browser heißt es „Für Profis“ → „Profiltyp und Tools“ → „Zu professionellem Profil wechseln“.

## Schritt: meta-seite-fremd
titel: Die Seite gehört jemand anderem – oder du bist unsicher
abschnitt: Facebook-Seite
zeigen_wenn: fb_seite=fremd | fb_seite=weiss-nicht
kontrollpunkt: –

### Was machst du gerade?
Du klärst, ob es schon eine Facebook-Seite für deinen Kanal gibt und ob du über sie selbst bestimmen darfst. Das ist wichtig, wenn z. B. eine Agentur, ein Manager oder ein Freund die Seite angelegt hat – oder wenn du gar nicht weißt, ob es eine gibt.

### Warum brauchst du das?
Damit die App auf einer Seite posten darf, musst **du** auf dieser Seite **volle Kontrolle** haben – und die Seite muss später in **deinem** Business-Portfolio landen. Liegt die Seite im Portfolio von jemand anderem, kommst du an die nötigen Einstellungen nicht heran.

### So geht's
**Erst herausfinden, ob es eine Seite gibt:** Auf facebook.com links auf **„Seiten“**. Steht dort unter „Deine Seiten und Profile“ eine Seite für deinen Kanal, öffne sie → „Einstellungen“ → **„Seitenzugriff“**:
- Steht dort dein Name mit **„Vollständige Kontrolle“**: Die Seite gehört dir. Im nächsten Schritt („Seite anlegen“) **„Hab ich schon“** wählen.
- Steht dort jemand anderes oder du hast nur eingeschränkten Zugriff: weiter mit A oder B.
- Findest du keine Seite, aber du glaubst, jemand hat eine angelegt: frag nach (Agentur, Manager, Freund). Sonst weiter mit B.

Gehört die Seite jemand anderem, hast du zwei Möglichkeiten:

**A) Die vorhandene Seite übernehmen (sinnvoll, wenn sie schon viele Follower hat)**
1. Bitte die Person, die die Seite verwaltet, dir **„Facebook-Zugriff“ mit vollständiger Kontrolle** zu geben. Das geht dort unter Seite → „Einstellungen“ → „Seitenzugriff“ → „Neu hinzufügen“.
2. Liegt die Seite im **Business-Portfolio der Agentur**, gibt es zwei Wege: Die Agentur gibt die Seite an **dein** Portfolio ab (am einfachsten und sichersten), oder sie teilt die Seite als **Partner** mit deinem Portfolio. Ob ein geteilter Zugriff für den „Roboter-Mitarbeiter“ später reicht, hängt von den freigegebenen Rechten ab – im Zweifel gemeinsam mit der Agentur ausprobieren.
3. Im nächsten Schritt („Seite anlegen“) dann **„Hab ich schon“** wählen. Die Schritte danach (Instagram verbinden, Seite ins Portfolio aufnehmen) prüfst du für **genau diese** Seite. Ist dort etwas schon erledigt, ebenfalls „Hab ich schon“.

**B) Eine neue, eigene Seite anlegen**
Wenn du die alte Seite nicht brauchst oder nicht an sie herankommst, leg einfach eine neue an (nächster Schritt). Alle folgenden Schritte (Instagram verbinden, ins Portfolio aufnehmen) gelten dann für die **neue** Seite – das Tutorial zeigt sie dir deshalb alle an.

### Woran erkenne ich, dass ich das schon habe?
Auf facebook.com unter „Seiten“ siehst du die Seite bei „Deine Seiten und Profile“, und unter Seite → „Einstellungen“ → „Seitenzugriff“ steht dein Name mit **„Vollständige Kontrolle“**.

### Typische Fehler
- **Nur „Aufgabenzugriff“ oder „Teilzugriff“:** Damit kannst du zwar posten, aber nicht alle Einstellungen ändern, die du hier brauchst.
- **Sieht bei dir anders aus?** Ältere Seiten nennen das „Seitenrollen“ und „Admin“. Admin entspricht der vollen Kontrolle.

## Schritt: meta-seite-anlegen
titel: Eine Facebook-Seite für deinen Kanal anlegen
abschnitt: Facebook-Seite
ueberspringen_wenn: fb_seite=eigene
kontrollpunkt: –
begriffe: facebook-seite
link: fb-seite-erstellen

### Was machst du gerade?
Du legst eine **Facebook-Seite** an – einen öffentlichen Auftritt für deinen Kanal, getrennt von deinem privaten Profil.

### Warum brauchst du das?
Programme dürfen auf Facebook **nur auf Seiten** posten, nie auf persönliche Profile. Und auch für Instagram ist die Seite nötig: **Diese App** postet auf Instagram über die mit Instagram verbundene Facebook-Seite. Die App lädt das Bild für deinen Instagram-Post kurz unsichtbar auf die Seite und löscht es danach wieder.

Du willst gar nicht auf Facebook posten, nur auf Instagram? Dann brauchst du die Seite trotzdem – sie darf aber ganz leer bleiben. In der App kannst du Facebook später einfach ausgeschaltet lassen.

### So geht's
1. Auf facebook.com anmelden und **facebook.com/pages/create** öffnen (Knopf unten).
2. **Name der Seite:** dein Kanalname.
3. **Kategorie:** anfangen zu tippen, z. B. „Gaming-Video-Creator“ oder „Digital Creator“, und aus der Liste wählen.
   [[bild: fb-seite-anlegen]]
4. Optional eine kurze Beschreibung („Bio“).
5. Auf **„Seite erstellen“** klicken.
6. Profilbild und Titelbild hinzufügen (z. B. dein Kanal-Logo). Die übrigen Angaben kannst du überspringen.

### Woran erkenne ich, dass ich das schon habe?
Auf facebook.com links unter **„Seiten“** steht deine Seite bei „Deine Seiten und Profile“.

### Typische Fehler
- **Mehrere Seiten angelegt:** Kein Problem, aber merke dir, welche die richtige ist – später fragt die App danach.
- **Sieht bei dir anders aus?** Statt „Seiten“ links im Menü findest du es auch über das Menü-Symbol (neun Punkte oben rechts) → „Seite“ → „Neue Seite erstellen“.

## Schritt: meta-ig-verbinden
titel: Instagram mit der Facebook-Seite verbinden
abschnitt: Instagram mit der Seite verbinden
zeigen_wenn: posten=instagram
ueberspringen_wenn: ig_verbunden=ja & fb_seite=eigene
kontrollpunkt: –
link: meta-hilfe-ig-verbinden

### Was machst du gerade?
Du verbindest dein professionelles Instagram-Konto mit deiner Facebook-Seite.

### Warum brauchst du das?
Der Schlüssel, den die App später bekommt, gehört zur Facebook-Seite. Nur wenn Instagram mit dieser Seite verbunden ist, darf derselbe Schlüssel auch auf Instagram posten. Ohne Verbindung findet die App dein Instagram-Konto nicht.

### So geht's
1. Auf facebook.com oben rechts auf dein Profilbild → **zu deiner Seite wechseln**.
2. **„Einstellungen und Privatsphäre“** → **„Einstellungen“** → links im Bereich **„Berechtigungen“** auf **„Verknüpfte Konten“** → **„Instagram“**.
   [[bild: fb-verknuepfte-konten]]
3. **„Konto verbinden“** klicken und dich mit deinem Instagram-Konto anmelden.
4. Fragt Meta, ob Instagram-Nachrichten im Facebook-Postfach erscheinen dürfen: Das ist egal für die App – wähle, was dir lieber ist.

### Woran erkenne ich, dass ich das schon habe?
Unter Seite → „Einstellungen“ → „Verknüpfte Konten“ steht bei „Instagram“ **„Verbunden mit @deinname“**.

### Typische Fehler
- **„Nur professionelle Konten können verbunden werden“:** Erst den Schritt „Instagram auf professionell umstellen“ erledigen.
- **Instagram ist mit einer anderen (alten) Seite verbunden:** Bei der alten Seite unter „Verknüpfte Konten“ → „Instagram“ auf **„Kontoverknüpfung aufheben“**, dann hier verbinden. Ein Instagram-Konto kann nur mit **einer** Seite verbunden sein.
- **Sieht bei dir anders aus?** Es geht auch in der Instagram-App: Profil → „Profil bearbeiten“ → unter „Öffentliche Unternehmensinformationen“ → „Seite“ → deine Seite wählen.

## Schritt: meta-portfolio-anlegen
titel: Ein Business-Portfolio anlegen
abschnitt: Business-Portfolio
ueberspringen_wenn: meta_business=ja-seite-drin | meta_business=ja-seite-fehlt
kontrollpunkt: –
link: meta-business

### Was machst du gerade?
Du legst ein **Business-Portfolio** an – deine Verwaltung bei Meta unter business.facebook.com. Früher hieß das „Business Manager“.

### Warum brauchst du das?
Im Portfolio hängen Facebook-Seite, Instagram-Konto und deine Meta-App zusammen. Nur dort kannst du später den „Roboter-Mitarbeiter“ anlegen, dessen Schlüssel in der Regel **ohne festes Ablaufdatum** erzeugt werden kann. Ohne ihn müsstest du der App spätestens alle 60 Tage einen neuen Schlüssel geben, damit sie weiter postet.

Keine Sorge wegen des Wortes „Business“: Du brauchst kein Gewerbe und keine Firma. Als Name reicht dein Kanalname.

### So geht's
1. **business.facebook.com** öffnen und mit deinem Facebook-Konto anmelden.
2. Meta fragt, ob du ein Business-Portfolio erstellen möchtest → **„Erstellen“** (oder „Konto erstellen“).
3. **Name des Portfolios:** dein Kanalname. **Dein Name** und eine **E-Mail-Adresse**, unter der du erreichbar bist.
   [[bild: meta-portfolio-anlegen]]
4. Bestätigen und die E-Mail-Adresse über den Link in der Mail bestätigen.
5. Danach unter **„Einstellungen“** → **„Unternehmensinfo“** die Angaben möglichst vollständig ausfüllen (z. B. Website oder Kanal-Link).

### Woran erkenne ich, dass ich das schon habe?
Auf business.facebook.com siehst du oben links den Namen deines Portfolios, und links gibt es „Einstellungen“.

### Typische Fehler
- **Mehrere Portfolios anlegen, weil es beim ersten Mal hakt:** Meta begrenzt, wie viele Portfolios du anlegen darfst, und viele neue Portfolios wirken verdächtig. Lieber das vorhandene benutzen.
- **Unvollständige Angaben:** Ein leeres Portfolio mit neuer App und neuen Schlüsseln wirkt auf Meta schnell wie ein Bot. Echte Angaben schützen dich vor Einschränkungen.
- **Sieht bei dir anders aus?** Wenn Meta dich direkt in die „Meta Business Suite“ führt, findest du das Anlegen eines Portfolios auch oben links beim Portfolio-Namen → „Business-Portfolio erstellen“.

## Schritt: meta-portfolio-seite
titel: Deine Facebook-Seite ins Portfolio aufnehmen
abschnitt: Business-Portfolio
ueberspringen_wenn: meta_business=ja-seite-drin & fb_seite=eigene
kontrollpunkt: –
link: meta-business-einstellungen

### Was machst du gerade?
Du nimmst deine Facebook-Seite in dein Business-Portfolio auf.

### Warum brauchst du das?
Der „Roboter-Mitarbeiter“ kann später nur auf Dinge zugreifen, die in deinem Portfolio liegen. Ist die Seite nicht drin, kann er auch nicht auf ihr posten.

### So geht's
1. **business.facebook.com/settings** öffnen (Knopf unten) – das sind die Einstellungen deines Portfolios.
2. Links **„Konten“** → **„Seiten“**.
3. Oben rechts **„+ Hinzufügen“** → **„Vorhandene Facebook-Seite hinzufügen“** (nicht „Gemeinsamen Zugriff auf eine Facebook-Seite beantragen“ und nicht „Neue Facebook-Seite erstellen“).
   [[bild: meta-portfolio-seiten]]
4. Deine Seite auswählen oder ihren Namen eintippen → **„Seite hinzufügen“**.

**Teilt eine Agentur die Seite als Partner** mit deinem Portfolio (statt sie abzugeben), kannst du sie hier nicht selbst hinzufügen – sie erscheint nach der Freigabe von allein in der Liste. Dann ist dieser Schritt erledigt, sobald du sie dort siehst.

### Woran erkenne ich, dass ich das schon habe?
Unter „Einstellungen“ → „Konten“ → „Seiten“ steht deine Seite in der Liste – als eigene Seite oder als vom Partner geteilte Seite.

### Typische Fehler
- **„Diese Seite gehört bereits einem anderen Business-Portfolio“:** Dann liegt sie z. B. bei einer Agentur. Siehe Schritt „Die Seite gehört jemand anderem“: abgeben lassen oder als Partner teilen lassen.
- **Du siehst deine Seite nicht zur Auswahl:** Du hast auf der Seite nicht die volle Kontrolle. Prüfe unter Seite → „Einstellungen“ → „Seitenzugriff“.
- **Sieht bei dir anders aus?** In manchen Fassungen heißt der Bereich „Business-Einstellungen“ statt „Einstellungen“, und „Konten“ ist ein aufklappbarer Punkt.

## Schritt: meta-portfolio-instagram
titel: Dein Instagram-Konto ins Portfolio aufnehmen
abschnitt: Business-Portfolio
zeigen_wenn: posten=instagram
kontrollpunkt: –
link: meta-business-einstellungen

### Was machst du gerade?
Du nimmst auch dein Instagram-Konto in dein Business-Portfolio auf.

### Warum brauchst du das?
Genau wie bei der Seite: Was nicht im Portfolio liegt, kann der „Roboter-Mitarbeiter“ später nicht benutzen. Wichtig: **Aufnehmen ist nicht dasselbe wie verbinden.** Instagram muss im Portfolio sein **und** mit der Seite verbunden sein (das hast du schon erledigt).

### So geht's
1. **business.facebook.com/settings** öffnen.
2. Links **„Konten“** → **„Instagram-Profile“** (früher „Instagram-Konten“).
   [[bild: meta-portfolio-instagram]]
3. Oben rechts **„+ Hinzufügen“**. Es öffnet sich das Fenster **„Add an Instagram profile“** (Instagram-Profil hinzufügen) → **„Add Instagram profile“**.
4. Mit deinem Instagram-Konto anmelden und bestätigen.

### Woran erkenne ich, dass ich das schon habe?
Unter „Einstellungen“ → „Konten“ → „Instagram-Profile“ steht dein Instagram-Name.

### Typische Fehler
- **„Persönliche Konten können nicht hinzugefügt werden“:** Erst auf professionell umstellen.
- **Das Konto gehört schon zu einem anderen Portfolio:** Ein Instagram-Konto kann nur in einem Portfolio sein. Im anderen Portfolio entfernen (dort vorher die Verbindung zur Seite trennen).
- **Sieht bei dir anders aus?** Manchmal taucht Instagram automatisch auf, sobald die verbundene Seite im Portfolio ist. Dann ist dieser Schritt schon erledigt.

## Schritt: meta-entwickler-registrieren
titel: Dich als Meta-Entwickler registrieren
abschnitt: Deine Meta-App
ueberspringen_wenn: meta_entwickler=ja
kontrollpunkt: –
link: meta-entwickler

### Was machst du gerade?
Du meldest dich im **Entwicklerbereich** von Meta an (developers.facebook.com). Klingt nach Programmieren – du programmierst aber nichts. Du brauchst den Bereich nur, um gleich deine eigene „Meta-App“ anzulegen.

### Warum brauchst du das?
Nur registrierte Entwickler dürfen Apps anlegen. Meta will dafür wissen, dass hinter der App eine echte, erreichbare Person steht – deshalb die Bestätigung per Handy und E-Mail.

### So geht's
1. **developers.facebook.com** öffnen. Bist du dort noch nicht angemeldet, erscheint **„Erste Schritte mit Meta for Developers“** – rechts auf **„Weiter mit Facebook“** klicken und mit deinem Facebook-Konto anmelden. Ist dein Konto noch nicht registriert, führt Meta dich danach durch die Registrierung (Knopf **„Jetzt starten“** bzw. „Get Started“).
   [[bild: meta-entwickler-start]]
2. Den **Plattform-Nutzungsbedingungen** zustimmen → „Weiter“.
3. **Handynummer** und **E-Mail-Adresse** eingeben. Meta schickt an beide einen Code – beide eingeben.
4. Bei der Frage nach deinem **Beruf** etwas Passendes wählen (z. B. „Creator“ oder „Sonstiges“). Das hat keine Auswirkungen.

### Woran erkenne ich, dass ich das schon habe?
Auf developers.facebook.com siehst du oben rechts **„Meine Apps“** („My Apps“) und kommst damit zu einer (vielleicht leeren) App-Liste.

### Typische Fehler
- **Kein Code per SMS:** Ein paar Minuten warten, Nummer mit Ländervorwahl (+49) prüfen, notfalls „Code erneut senden“.
- **Sieht bei dir anders aus?** Der Entwicklerbereich ist meist auf Englisch. Die wichtigsten Wörter: „Get Started“ = Jetzt starten, „Next“ = Weiter, „My Apps“ = Meine Apps.

## Schritt: meta-app-anlegen
titel: Deine eigene Meta-App anlegen
abschnitt: Deine Meta-App
kontrollpunkt: –
begriffe: entwickler-app
link: meta-app-erstellen

### Was machst du gerade?
Du legst deine eigene **Meta-App** an. Das ist kein Programm, das du installierst, sondern ein **Eintrag bei Meta**: eine Art Ausweis, unter dem FX OnAir Relay bei Facebook und Instagram anklopft.

### Warum brauchst du das?
Meta will wissen, **wer** da postet und **was** dieses Programm darf. Jeder Nutzer von FX OnAir Relay legt seine eigene Meta-App an. Das hat einen großen Vorteil: Die App gehört nur dir, niemand anderes kann damit etwas auf deinen Konten machen, und Meta muss sie nicht prüfen, weil nur du sie benutzt.

### So geht's
1. **developers.facebook.com/apps/creation** öffnen (Knopf unten) – oder „Meine Apps“ → **„App erstellen“** („Create App“).
2. **App-Details:** Name z. B. **„FX OnAir Relay“**, dazu deine E-Mail-Adresse → „Weiter“ („Next“).
3. **Anwendungsfälle** („Use cases“): Links unter „Filtern nach“ **„Content-Management“** wählen („Content management“). Dann ankreuzen:
   - **Immer:** **„Alles auf deiner Seite verwalten“** („Manage everything on your Page“).
   - **Nur wenn du auch auf Instagram posten willst**, zusätzlich: **„Messaging und Content auf Instagram verwalten“** („Manage messaging & content on Instagram“). Nur Facebook? Dann diesen **nicht** ankreuzen. Anwendungsfälle lassen sich später nicht mehr entfernen; hinzufügen geht aber jederzeit.
   → „Weiter“.
   [[bild: meta-app-anwendungsfaelle]]
4. **Unternehmen** („Business“): **dein Business-Portfolio** auswählen → „Weiter“.
5. **Anforderungen** („Requirements“): nur durchlesen → „Weiter“.
6. **Übersicht** („Overview“): prüfen → **„Go to dashboard“** (zum Dashboard).

### Woran erkenne ich, dass ich das schon habe?
Unter „Meine Apps“ steht deine App „FX OnAir Relay“. Öffnest du sie, siehst du links „Use cases“:
- **Nur Facebook:** dort steht „Manage everything on your Page“.
- **Mit Instagram:** zusätzlich „Manage messaging & content on Instagram“.

### Typische Fehler
- **Falschen Anwendungsfall gewählt:** Anwendungsfälle lassen sich später **nicht mehr entfernen**, nur passende hinzufügen. Hast du etwas ganz anderes gewählt (z. B. „Authenticate and request data from users with Facebook Login“), leg lieber eine neue App an und lösche die falsche – aber nur einmal, nicht mehrfach hintereinander.
- **Kein Portfolio zur Auswahl:** Erst den Schritt „Business-Portfolio anlegen“ erledigen. Wählst du „Ich möchte noch kein Portfolio verbinden“, kannst du später keinen Roboter-Mitarbeiter anlegen.
- **Sieht bei dir anders aus?** Meta ändert diesen Ablauf öfter. Wichtig sind nur drei Dinge: ein Name, der Anwendungsfall für die Seite (und ggf. für Instagram), und dein Portfolio.

## Schritt: meta-app-rechte
titel: Deiner App die nötigen Rechte geben
abschnitt: Deine Meta-App
kontrollpunkt: –

### Was machst du gerade?
Du legst fest, **was** deine Meta-App darf: **auf deiner Seite posten** – und wenn du willst, **auf Instagram veröffentlichen**. Jedes Recht hat einen technischen Namen. Für Facebook brauchst du die ersten drei, für Instagram zusätzlich die letzten zwei:

| Recht | Bedeutet |
|---|---|
| `pages_show_list` | deine Seiten auflisten |
| `pages_read_engagement` | Infos der Seite lesen (z. B. den Namen für den Test) |
| `pages_manage_posts` | auf der Seite posten |
| `instagram_basic` | dein Instagram-Konto erkennen |
| `instagram_content_publish` | auf Instagram veröffentlichen |

### Warum brauchst du das?
Ein Schlüssel kann später nur, was die App darf. Wir nehmen **nur so viel wie nötig** – kein Zugriff auf Werbung, Nachrichten oder Geld. Gerät der Schlüssel doch einmal in falsche Hände, kann damit wenig angerichtet werden.

### So geht's
1. In deiner App links auf **„Anwendungsfälle“** („Use cases“).
2. Bei **„Alles auf deiner Seite verwalten“** auf **„Anpassen“** („Customize“) → bei `pages_manage_posts` und `pages_read_engagement` auf **„+ Hinzufügen“** („Add“). `pages_show_list` ist schon dabei.
3. **Nur für Instagram:** Zurück zu „Anwendungsfälle“ → bei **„Messaging und Content auf Instagram verwalten“** auf **„Anpassen“**.
4. Links **„API-Einrichtung mit Facebook-Login“** wählen („API setup with Facebook login“ – nicht die Variante „mit Instagram-Login“!).
5. Bei `instagram_basic` und `instagram_content_publish` auf **„+ Hinzufügen“**.
   [[bild: meta-app-rechte]]

Eine **App-Prüfung** („App Review“) durch Meta brauchst du **nicht**: Die ist nur nötig, wenn fremde Leute deine App benutzen. Du benutzt sie nur selbst.

### Woran erkenne ich, dass ich das schon habe?
In deinen Anwendungsfällen steht bei den Rechten **„Bereit zum Testen“** („Ready for testing“) und statt „+ Hinzufügen“ ein Knopf **„Optionen“**.

### Typische Fehler
- **„API setup with Instagram login“ gewählt:** Dann fehlen `instagram_basic`/`instagram_content_publish`, und die App findet Instagram nicht über deine Seite. Pro App geht nur eine der beiden Varianten – im Zweifel neue App anlegen.
- **`pages_manage_posts` nicht gefunden:** Das Recht kommt aus dem Anwendungsfall für die **Seite**, nicht aus dem Instagram-Anwendungsfall.
- **Sieht bei dir anders aus?** Auf Englisch heißt es „Use cases“, „Customize“ und „Add“; manchmal steht statt „Anpassen“ ein Stift-Symbol.

## Schritt: meta-datenschutz-text
titel: Deine Datenschutzerklärung ausfüllen
abschnitt: Datenschutzerklärung
ueberspringen_wenn: datenschutz_seite=eigene
kontrollpunkt: datenschutz:ausfuellen
pflicht: ja
begriffe: datenschutzerklaerung

### Was machst du gerade?
Du füllst ein kurzes Formular aus. Die App macht daraus **deine eigene Datenschutzerklärung** für deine Meta-App. Diesen Schritt kannst du nicht überspringen.

### Warum brauchst du das?
Damit deine Zuschauer deine Posts sehen, muss deine Meta-App gleich auf „Live“. Das erlaubt Meta nur mit der Adresse einer Datenschutzerklärung. Meta verlangt, dass es **deine eigene** ist und dass darin steht, welche Daten deine App verarbeitet, wozu, und wie man ihre Löschung verlangen kann – mit einer funktionierenden E-Mail-Adresse.

Weil die Meta-App bei allen Nutzern von FX OnAir Relay gleich arbeitet, ist der Text schon fertig. Nur deine persönlichen Angaben fehlen – und genau die musst du hier eintragen. Ein Muster mit Lücken darf nie veröffentlicht werden.

### So geht's
Unten auf **„Formular öffnen“** klicken – links öffnet sich das Formular „Datenschutzerklärung (Meta)“.

1. Alle Pflichtfelder ausfüllen: **Name**, **E-Mail-Adresse**, **Name deiner Seite/deines Kanals**, **Name deiner Meta-App** (meist „FX OnAir Relay“) und **wo du die Seite veröffentlichst** (vorausgefüllt: Google Sites).
2. **Anschrift** ist freiwillig. Ob du sie angeben musst, ist eine Rechtsfrage, die das Tutorial nicht für dich entscheiden kann – im Zweifel bei einer Beratungsstelle oder einem Anwalt nachfragen.
3. **„Text erzeugen“**. Die App prüft deine Angaben. Erst wenn alles stimmt, zeigt sie den fertigen Text.
4. Den Text durchlesen. Stimmt etwas nicht für dich (z. B. nutzt du kein Instagram): Angaben ändern und neu erzeugen – den Text selbst änderst du erst beim Veröffentlichen, falls nötig.
5. **„Kopieren“** – im nächsten Schritt fügst du ihn ein.

**Freiwillig – lieber einen Generator nutzen?** Es gibt kostenlose Generatoren für Datenschutzerklärungen, zum Beispiel datenschutz-generator.de oder den von eRecht24. Das Tutorial hat sie nicht geprüft und empfiehlt sie nicht, es nennt sie nur als Beispiele. Wenn du einen nutzt, fülle das Formular hier trotzdem aus und füge beim Veröffentlichen den Text aus dem Generator statt des Musters ein. Achte dann selbst darauf, dass diese Dinge im Text stehen: welche Daten deine Meta-App verarbeitet, wozu, wie man die Löschung verlangt, und deine **E-Mail-Adresse** dafür. Gib im Generator dieselbe E-Mail-Adresse und denselben Namen an wie hier.

**Wichtig:** Das ist ein Muster und keine Rechtsberatung. Es beschreibt genau, was FX OnAir Relay mit deiner Meta-App macht. Was darüber hinaus für dich gilt (z. B. als Unternehmen), kann nur eine Fachperson sagen.

### Woran erkenne ich, dass ich das schon habe?
Unter diesem Schritt steht **„✔ Datenschutz-Text erzeugt“**. Im Formular steht „Schon einmal erzeugt“ – „Text erzeugen“ zeigt ihn jederzeit wieder an, dann kannst du ihn neu kopieren.

### Typische Fehler
- **„Bitte ausfüllen“ beim Erzeugen:** Ein Pflichtfeld ist leer oder enthält noch das Beispiel (z. B. „Max Mustermann“).
- **E-Mail-Adresse, die du nie liest:** Meta verlangt eine funktionierende Adresse für Löschanfragen. Nimm eine, die du wirklich abrufst – gern eine eigene nur für den Kanal.
- **Text bearbeitet und dabei Angaben gelöscht:** Lieber im Formular ändern und neu erzeugen.

## Schritt: meta-datenschutz-seite
titel: Die Datenschutzerklärung kostenlos veröffentlichen (Google Sites)
abschnitt: Datenschutzerklärung
ueberspringen_wenn: datenschutz_seite=eigene
kontrollpunkt: –
link: google-sites

### Was machst du gerade?
Du stellst deine Datenschutzerklärung als **öffentliche Webseite** ins Internet – kostenlos mit Google Sites und deinem Google-Konto.

### Warum brauchst du das?
Meta braucht eine **Internetadresse**, die jeder ohne Anmeldung öffnen kann – auch Metas automatische Prüfprogramme. Ein Text auf deinem PC oder in einem privaten Dokument reicht nicht.

### So geht's
1. **sites.google.com/new** öffnen (Knopf unten) und mit deinem Google-Konto anmelden.
2. Meist öffnet sich direkt eine neue, leere Website. Falls nicht: oben unter **„Neue Website anlegen“** die leere Vorlage (großes Plus) wählen.
3. Oben links den Namen der Website eintragen, z. B. „Datenschutz Meta“. (Für YouTube legst du später eine eigene, zweite Seite an.)
4. Auf der Seite oben in den Titelbereich **„Datenschutzerklärung“** schreiben.
5. Rechts unter **„Einfügen“** auf **„Textfeld“** klicken, ins Textfeld klicken und den kopierten Text einfügen (**Strg + V**).
6. Oben auf **„Veröffentlichen“** → eine **Webadresse** wählen (z. B. `datenschutz-deinname`) → **„Veröffentlichen“**.
   [[bild: google-sites-veroeffentlichen]]
7. Im Fenster „Im Web veröffentlichen“ steht bei „Wer darf meine Website ansehen?“ schon **„Jeder“** – das ist richtig. Steht dort etwas anderes: auf **„Verwalten“** klicken, oder oben auf **„Teilen“** → neben **„Veröffentlichte Website“** **„Öffentlich“** wählen → **„Fertig“**.
8. Die Adresse der veröffentlichten Seite kopieren (beginnt mit `https://sites.google.com/view/…`). Du brauchst sie im nächsten Schritt.

### Woran erkenne ich, dass ich das schon habe?
Öffnest du die Adresse in einem **privaten Browserfenster** (ohne Anmeldung), siehst du deine Datenschutzerklärung mit deinem Namen.

### Typische Fehler
- **Seite nur „Eingeschränkt“ sichtbar:** Dann sieht Meta nur eine Anmeldeseite. Unter „Teilen“ auf „Öffentlich“ stellen.
- **Nur gespeichert, nicht veröffentlicht:** Änderungen erscheinen erst nach „Veröffentlichen“. Nach jeder Änderung erneut auf „Veröffentlichen“. Das Fenster „Im Web veröffentlichen“ kommt nur beim ersten Mal; danach steht neben dem Knopf ein kleiner Pfeil, und ein Klick auf „Veröffentlichen“ übernimmt die Änderungen.
- **Bearbeitungs-Adresse kopiert** (enthält `/edit`): Das ist die Adresse zum Bearbeiten. Du brauchst die Adresse der veröffentlichten Seite (`sites.google.com/view/…`).
- **Sieht bei dir anders aus?** Google Sites ist manchmal auf Englisch: „Publish“ = Veröffentlichen, „Share“ = Teilen, „Public“ = Öffentlich, „Text box“ = Textfeld.

## Schritt: meta-datenschutz-pruefen
titel: Die Adresse deiner Datenschutzerklärung prüfen lassen
abschnitt: Datenschutzerklärung
kontrollpunkt: datenschutz:pruefen
pflicht: ja
link: meta-sharing-debugger

### Was machst du gerade?
Du gibst der App die Adresse deiner Datenschutzerklärung. Sie ruft die Seite einmal ab und prüft sie. Diesen Schritt kannst du nicht überspringen.

### Warum brauchst du das?
Trägst du bei Meta eine Seite ein, die nicht erreichbar ist oder noch Lücken aus dem Muster enthält, kann Meta deine App später beanstanden oder einschränken. Die App prüft deshalb vorher:
- Die Seite ist **öffentlich erreichbar** (ohne Anmeldung, Adresse mit `https://`).
- Darauf steht „Datenschutzerklärung“ bzw. „Datenschutz“.
- Hast du den Text im vorigen Schritt erzeugt: Dein **Name** und deine **E-Mail-Adresse** stehen darauf, und es sind **keine Lücken** wie `{{name}}` mehr übrig.

### So geht's
Unten auf **„Seitenprüfung öffnen“** klicken – links öffnet sich „Datenschutz-Seite prüfen“.

1. Die Adresse deiner Datenschutzerklärung in das Feld **„Adresse der veröffentlichten Datenschutzerklärung“** einfügen (z. B. `https://sites.google.com/view/…` oder die Seite auf deiner eigenen Website).
2. **„Prüfen“**.
3. Erst bei **„Datenschutzerklärung geprüft“** geht es weiter. Diese geprüfte Adresse trägst du im Schritt „Deine App ‚live‘ schalten“ bei Meta ein.

Eigene Website? Prüfe selbst, ob deine Datenschutzerklärung deine Meta-App und FX OnAir Relay schon beschreibt. Wenn nicht: Erzeuge den Mustertext trotzdem (Schritt „Deine Datenschutzerklärung ausfüllen“, zu finden in der Liste **„Alle Schritte“** im Tutorial) und übernimm ihn als eigenen Abschnitt.

Optional: Mit dem **Sharing Debugger** von Meta (Knopf unten) siehst du, ob Metas Prüfprogramm die Seite abrufen kann – dort sollte als Antwortcode **200** stehen.

### Woran erkenne ich, dass ich das schon habe?
Unter diesem Schritt steht **„✔ Datenschutz-Seite geprüft“**. In der Seitenprüfung steht „Datenschutzerklärung geprüft ✔“ mit Datum und darüber deine Adresse.

### Typische Fehler
- **„Seite nicht erreichbar“ oder „Anmeldung nötig“:** Die Seite ist nicht öffentlich oder nicht veröffentlicht (Google Sites: „Teilen“ → „Öffentlich“, dann „Veröffentlichen“).
- **„Es sind noch Lücken im Text“:** Du hast eine alte oder leere Fassung veröffentlicht. Text neu erzeugen, einfügen, erneut veröffentlichen.
- **„Name oder E-Mail fehlen auf der Seite“:** Du hast den Text gekürzt oder andere Angaben eingetragen als im Formular. Seite und Formular angleichen.
- **Bearbeitungs-Adresse eingetragen:** Adressen mit `/edit` oder `docs.google.com/…/edit` gehen nicht – es muss die veröffentlichte Adresse sein.

## Schritt: meta-app-live
titel: Deine App „live“ schalten
abschnitt: Deine Meta-App
kontrollpunkt: –

### Was machst du gerade?
Du schaltest deine App vom **Entwicklungsmodus** in den **Live-Modus**.

### Warum brauchst du das?
Jede neue Meta-App startet im Entwicklungsmodus – einer Art Testumgebung. Dort gilt eine Regel, die viele überrascht: **Alles, was die App postet, sehen nur Leute mit einer Rolle in der App** – also nur du. Deine Zuschauer würden deine Live-Meldungen nie sehen. Erst im Live-Modus sind die Posts für alle sichtbar.

Für den Live-Modus verlangt Meta ein paar Angaben, vor allem die Adresse einer **Datenschutzerklärung**.

### So geht's
1. In deiner App links unten auf **„App-Einstellungen“** → **„Allgemeines“** („App settings“ → „Basic“).
2. **„URL zur Datenschutzrichtlinie“** („Privacy Policy URL“): die Adresse eintragen, die die App im Schritt „Die Adresse deiner Datenschutzerklärung prüfen lassen“ als **geprüft** anzeigt.
3. Falls verlangt: **„Löschung der Userdaten“** („User data deletion“) – dort **„URL für Anleitung zur Datenlöschung“** wählen und **dieselbe Adresse** eintragen. Der Mustertext erklärt im Abschnitt „Löschung beantragen“, wie man die Löschung per E-Mail anfordert. **Kategorie** wählen (z. B. „Unternehmen und Seiten“) und ein **App-Symbol** hochladen (z. B. dein Logo, 1024 × 1024).
4. **„Änderungen speichern“** („Save changes“).
5. Links auf **„Veröffentlichen“** („Publish“) → die Anwendungsfälle durchgehen, bis nichts mehr fehlt → unten rechts **„Veröffentlichen“** („Go live“). Bei älteren App-Dashboards gibt es stattdessen oben einen Schalter **„App Mode: Development / Live“**.
   [[bild: meta-app-veroeffentlichen]]

### Woran erkenne ich, dass ich das schon habe?
Links neben **„Veröffentlichen“** steht **„Veröffentlicht“**. Ältere Dashboards zeigen oben **„Live“** statt „Development“.

### Typische Fehler
- **Schalter lässt sich nicht umstellen:** Meta zeigt dann, was fehlt – meistens die Datenschutz-Adresse. Sie muss öffentlich erreichbar sein; nimm genau die in der App geprüfte Adresse.
- **Meta meldet später „ungültige Datenschutzrichtlinien-URL“:** Die Seite ist nicht mehr öffentlich oder wurde gelöscht. Seite wieder veröffentlichen und in der App erneut „Prüfen“.
- **App bleibt im Entwicklungsmodus:** Die Tests in FX OnAir Relay klappen trotzdem, aber deine Posts sieht niemand außer dir. Prüfe den ersten echten Facebook- **und** Instagram-Post mit einem Konto, das **keine Rolle in deiner App** hat (z. B. ein Freund) oder abgemeldet im privaten Browserfenster.
- **Sieht bei dir anders aus?** Der Schalter „App Mode“ gehört zu älteren Dashboards. Bei Apps mit Anwendungsfällen heißt der Weg „Publish“ → „Go live“.

## Schritt: meta-systemnutzer
titel: Einen „Roboter-Mitarbeiter“ (Systemnutzer) anlegen
abschnitt: Schlüssel für die App
kontrollpunkt: –
link: meta-business-einstellungen

### Was machst du gerade?
Du legst in deinem Business-Portfolio einen **Systemnutzer** an – einen „Roboter-Mitarbeiter“, der nur für Programme da ist.

### Warum brauchst du das?
Würde die App mit **deinem** persönlichen Login posten, liefe der Schlüssel nach einiger Zeit ab, und bei jeder Passwortänderung wäre er weg. Für einen Systemnutzer kannst du in der Regel einen Schlüssel **ohne festes Ablaufdatum** erzeugen, und er hängt nicht an deinem Passwort. So postet die App auch in Monaten noch – ohne dass du etwas tun musst. (Bietet Meta dir nur 60 Tage an, erklärt der Schritt „Den Schlüssel erzeugen“, was dann zu tun ist.) Und du kannst ihn jederzeit wieder löschen, ohne dass dein eigenes Konto betroffen ist.

### So geht's
1. **business.facebook.com/settings** öffnen.
2. Links **„Nutzer“** → **„Systemnutzer“**.
3. **„+ Hinzufügen“**. Den Nutzungsbedingungen zustimmen, falls gefragt.
4. **Name des Systemnutzers:** z. B. „FX OnAir Relay“. **Systemnutzerrolle:** **„Employee“** (Mitarbeiter) – nicht „Admin“. Er bekommt nur Zugriff auf das, was du ihm gleich ausdrücklich gibst.
   [[bild: meta-systemnutzer-anlegen]]
5. **„Create system user“** (Systemnutzer erstellen).

### Woran erkenne ich, dass ich das schon habe?
Unter „Nutzer“ → „Systemnutzer“ steht „FX OnAir Relay“ (oder der Name, den du gewählt hast).

### Typische Fehler
- **Punkt „Systemnutzer“ fehlt oder ist ausgegraut:** Deine Meta-App muss zum Portfolio gehören. Prüfe unter „Konten“ → „Apps“, ob sie dort steht. Wenn nicht: „+ Hinzufügen“ → App-ID eintragen (steht in deiner App unter „App settings“ → „Basic“).
- **Meta bietet dir gar keine Systemnutzer an:** Nicht jedes Portfolio bekommt sie sofort, und Meta knüpft manche Funktionen an Bestätigungen. Dann hier anhalten, die anderen Plattformen fertig einrichten und es in ein paar Tagen erneut versuchen – oder den Schritt „Wenn Meta dich bremst“ lesen.
- **„Admin“ gewählt:** Funktioniert auch, darf aber alles im Portfolio. „Mitarbeiter“ ist sicherer.
- **Sieht bei dir anders aus?** In manchen Fassungen heißt es „Systembenutzer“ oder steht auf Englisch „System users“.

## Schritt: meta-systemnutzer-zuweisen
titel: Dem Roboter-Mitarbeiter App und Seite (und ggf. Instagram) geben
abschnitt: Schlüssel für die App
kontrollpunkt: –

### Was machst du gerade?
Du gibst dem Systemnutzer Zugriff auf genau das, was er braucht:
- **Nur Facebook:** zwei Dinge – deine **Meta-App** und deine **Facebook-Seite**.
- **Mit Instagram:** drei Dinge – zusätzlich dein **Instagram-Konto**.

### Warum brauchst du das?
Ein neuer Systemnutzer darf erst einmal gar nichts. Nur was du ihm hier zuweist, kann er später benutzen. So bleibt alles andere in deinem Portfolio (z. B. Werbekonten) für ihn tabu.

### So geht's
1. Unter „Nutzer“ → „Systemnutzer“ auf deinen Systemnutzer klicken.
2. **„Assets zuweisen“** („Assign assets“).
3. **Apps** → deine App „FX OnAir Relay“ → **„App verwalten“** / **„Vollständige Kontrolle“** einschalten → „Änderungen speichern“.
4. Noch einmal **„Assets zuweisen“** → **Seiten** → deine Seite → **„Inhalte“** (Inhalte erstellen/verwalten) einschalten → speichern. Mehr braucht es normalerweise nicht.
5. **Nur bei Instagram:** noch einmal **„Assets zuweisen“** → **Instagram-Konten** → dein Konto → **„Inhalte“** einschalten → speichern. Nur Facebook? Diesen Punkt auslassen.
6. Seite neu laden und prüfen, dass App und Seite (und bei Instagram das Instagram-Konto) beim Systemnutzer stehen.
   [[bild: meta-systemnutzer-assets]]

### Woran erkenne ich, dass ich das schon habe?
Klickst du auf den Systemnutzer, siehst du in seiner Liste die App (mit voller Kontrolle) und die Seite (mit „Inhalte“) – und, wenn du Instagram nutzt, auch das Instagram-Konto.

### Typische Fehler
- **App nicht zugewiesen:** Dann kannst du im nächsten Schritt keinen Schlüssel für die App erzeugen.
- **Seite nur mit „Einblicke“ oder „Nachrichten“:** Dann darf die App nicht posten. Es muss „Inhalte“ dabei sein.
- **Instagram-Test klappt, aber das Veröffentlichen schlägt mit einem Rechte-Fehler fehl:** Mehr Kontrolle für den Systemnutzer hilft hier meist nicht. Prüfe der Reihe nach:
  1. Hat der Schlüssel `instagram_content_publish`? Wenn nicht: neuen Schlüssel erzeugen (Schritt „Den Schlüssel erzeugen“).
  2. Verlangt Meta eine Bestätigung der Seite? Siehe Schritt „Schlüssel in die App eintragen und Facebook testen“.
  3. Erst wenn beides nicht hilft: Meta nennt in seiner Doku für Zugänge mit Seitenrolle aus einem Business-Portfolio zusätzlich das Recht `ads_read` (Werbedaten nur lesen). Im Test des Entwicklers hat Instagram ohne dieses Recht funktioniert – füge es also nicht vorsorglich hinzu.
- **Sieht bei dir anders aus?** Die Rechte heißen je nach Fassung „Teilzugriff“/„Vollständige Kontrolle“ oder einzelne Schalter wie „Inhalte“, „Nachrichten“, „Einblicke“.

## Schritt: meta-token
titel: Den Schlüssel (Token) erzeugen
abschnitt: Schlüssel für die App
kontrollpunkt: –
begriffe: token, berechtigungen
hinweis: sicherheit

### Was machst du gerade?
Du lässt Meta einen **Schlüssel** (Token) für deinen Systemnutzer erzeugen. Das ist eine lange Zeichenkette, die mit „EAA…“ beginnt.

### Warum brauchst du das?
Mit diesem Schlüssel meldet sich FX OnAir Relay bei Meta an. Er verbindet alles, was du bisher eingerichtet hast: deine App (was darf gepostet werden), deinen Systemnutzer (wer postet) und deine Seite (wohin).

**Wichtig:** Der Schlüssel ist wie ein Haustürschlüssel. Wer ihn hat, kann auf deiner Seite posten. Gib ihn niemandem, kopiere ihn in keinen Chat und zeige ihn auf keinem Stream oder Screenshot.

### So geht's
1. Beim Systemnutzer oben rechts auf **„Token generieren“** („Generate token“). Es öffnet sich ein Fenster mit vier Schritten.
2. **App auswählen:** deine App „FX OnAir Relay“ wählen → „Weiter“.
3. **Ablaufdatum:** **„Nie“** („Never“) wählen – nicht „60 Tage (empfohlen)“ → „Weiter“. „Nie“ heißt: Es gibt kein festes Ablaufdatum. Ungültig wird der Schlüssel trotzdem, wenn du ihn löschst, Rechte entziehst oder Meta die App sperrt.
4. **Berechtigungen:** die Liste aufklappen (über das Suchfeld kannst du nach `pages_` und `instagram_` filtern) und ankreuzen: `pages_show_list`, `pages_read_engagement`, `pages_manage_posts` – und **nur wenn du Instagram nutzt** zusätzlich `instagram_basic`, `instagram_content_publish`.
   [[bild: meta-token-erzeugen]]
5. **„Token generieren“**.
6. Den Schlüssel mit **„Kopieren“** in die Zwischenablage nehmen und **sofort** im nächsten Schritt in FX OnAir Relay einfügen. Meta zeigt ihn dir nur dieses eine Mal.

### Woran erkenne ich, dass ich das schon habe?
Einen Schlüssel siehst du nicht wieder – nur ob es einen gibt. Hast du ihn schon in FX OnAir Relay eingetragen und dort hat der Test geklappt, bist du fertig. Sonst einfach einen neuen erzeugen.

### Typische Fehler
- **Rechte sind nicht anklickbar oder fehlen in der Liste:** Sie sind in deiner App noch nicht hinzugefügt (Schritt „Deiner App die nötigen Rechte geben“).
- **Ablauf „60 Tage“ gewählt:** Dann hört die App nach zwei Monaten auf zu posten. Neuen Schlüssel mit „Nie“ erzeugen.
- **Meta bietet nur „60 Tage“ an:** Dann den Schlüssel mit 60 Tagen erzeugen und dir einen Kalendereintrag machen: Kurz vor Ablauf einen neuen Schlüssel erzeugen und in der App erneuern. Der Ablauf **„Später: Schlüssel erneuern“** (Schritt „Schlüssel in die App eintragen und Facebook testen“) ist kurz: Schalter und Tests bleiben erhalten. Wichtig: Nutzt du Instagram, den Haken **„Instagram-Konto mit übernehmen“** gesetzt lassen – sonst behält Instagram den alten Schlüssel.
- **Schlüssel in eine Textdatei gespeichert:** Lieber nicht. FX OnAir Relay speichert ihn sicher im Windows-Tresor – eine Kopie brauchst du nicht.
- **Sieht bei dir anders aus?** Statt „Nie“ steht manchmal „Läuft nie ab“ oder „Never“.

## Schritt: meta-in-app
titel: Schlüssel in die App eintragen und Facebook testen
abschnitt: In der App eintragen
kontrollpunkt: meta:seiten_suchen, meta:seite_waehlen, testen:facebook
begriffe: windows-tresor, test-knopf

### Was machst du gerade?
Du gibst FX OnAir Relay den Schlüssel. Sie sucht damit selbst deine Seite (und dein Instagram-Konto) und prüft, ob Facebook funktioniert.

### Warum brauchst du das?
Erst jetzt kommt alles zusammen. Die App holt sich mit deinem Schlüssel einen eigenen **Seiten-Schlüssel**, der nur für deine eine Seite gilt, und speichert nur diesen im Windows-Tresor. Den Schlüssel, den du eingefügt hast, speichert sie nicht.

Den Facebook-Zugang braucht die App **immer** – auch wenn du nur auf Instagram posten willst (für das Hilfsbild).

### So geht's
Unten auf **„Karte öffnen“** klicken – links öffnet sich die Karte **„Facebook & Instagram“**.

**Zum ersten Mal einrichten:**
1. Den Schlüssel in das Feld **„Systemnutzer- oder Nutzer-Token“** einfügen.
2. **„Seiten suchen“** klicken.
3. **Die richtige Seite** in der Liste wählen (die erste ist schon ausgewählt – genau hinschauen). Darunter steht der Haken **„Instagram-Konto mit übernehmen (falls verbunden)“**. Beim ersten Einrichten ist er **nicht** gesetzt:
   - **Nur Facebook:** Haken so lassen.
   - **Mit Instagram:** Haken **setzen**. Bei der Seite muss „Instagram: @deinname“ stehen.
4. **„Übernehmen“**. Unter dem Knopf steht jetzt, was die App gemacht hat. Beim ersten Mal ist Facebook (und Instagram) danach **ungetestet und ausgeschaltet** – die Meldung ist gelb. Das ist Absicht: Die App postet erst, wenn du getestet und eingeschaltet hast.
5. **„Facebook testen“**. Der Test postet nichts, er liest nur den Namen deiner Seite.
6. **Vergleiche genau:** Ist es die richtige Seite?
7. Mit Instagram: weiter zum nächsten Schritt („Instagram testen“).

**Später: Schlüssel erneuern** (z. B. nach 60 Tagen) – die Seite bleibt dieselbe:
1. Neuen Schlüssel einfügen → „Seiten suchen“ → **dieselbe Seite** wählen.
2. Nutzt du Instagram: Der Haken **„Instagram-Konto mit übernehmen“** ist jetzt schon gesetzt – **lass ihn drin**. Ohne Haken bekäme Instagram den neuen Schlüssel nicht, behielte den alten und fiele aus, sobald der abläuft.
3. **„Übernehmen“**. Die Meldung lautet „Schlüssel erneuert, Einstellungen bleiben“. Schalter („an“) und Test bleiben erhalten – du musst nichts neu einschalten.
4. Zur Sicherheit einmal „Facebook testen“ (und „Instagram testen“).

**Später: Seite wechseln** (andere Facebook-Seite oder anderes Instagram-Konto):
1. Schlüssel einfügen → „Seiten suchen“ → die **neue** Seite wählen. Haken „Instagram-Konto mit übernehmen“ setzen, wenn die neue Seite ein Instagram-Konto hat und du es nutzen willst – sonst rausnehmen.
2. **„Übernehmen“**. Die App setzt Facebook (und Instagram) jetzt auf **„nicht getestet“** und **„aus“**; bis du getestet und wieder eingeschaltet hast, postet sie dort nichts. Ein bisheriger Instagram-Zugang, der **nicht zur neuen Seite gehört**, wird dabei automatisch entfernt – das steht in der gelben Meldung unter dem Knopf.
3. „Facebook testen“ und die Seite vergleichen. Nutzt du Instagram: „Instagram testen“ und den **@Namen** vergleichen.
4. Auf der Karte **„Einschalten“** bei Facebook (und Instagram) den Schalter **„An“** wieder einschalten. In der Übersicht prüfen, dass dort wieder **„bereit“** steht – und unter „Einschalten“ auch die Haken für Video- oder Short-Meldungen, falls du die nutzt.

### Woran erkenne ich, dass ich das schon habe?
Auf der Karte steht **„Facebook getestet ✔“**, und der Test zeigt den Namen deiner Seite.

### Typische Fehler
- **„Keine Seite gefunden“:** Die Seite ist dem Systemnutzer nicht zugewiesen, oder `pages_show_list` fehlt beim Schlüssel.
- **Falsche Seite übernommen:** Noch einmal „Seiten suchen“ und die richtige wählen – dann wie bei „Später: Seite wechseln“ weiter (ab Punkt 3).
- **Nur Facebook gewollt, aber Instagram mit übernommen:** Ist nicht schlimm, solange Instagram unter „Einschalten“ aus bleibt. Sauberer: in der Einrichtung „Instagram-Zugang löschen“.
- **Fehler 190:** Der Schlüssel ist ungültig – neu erzeugen.
- **Fehler 10 oder 200:** Ein Recht fehlt. Prüfe die Rechte beim Schlüssel und die Zuweisung „Inhalte“ bei der Seite.
- **Test klappt, aber der erste echte Post scheitert mit einem Hinweis auf eine Bestätigung der Seite** („Page Publishing Authorization“): Meta will bestätigt haben, wer die Seite betreibt. Auf facebook.com bei der Seite der Benachrichtigung folgen und die Bestätigung durchführen.

## Schritt: meta-in-app-instagram
titel: Instagram in der App testen
abschnitt: In der App eintragen
zeigen_wenn: posten=instagram
kontrollpunkt: testen:instagram

### Was machst du gerade?
Du prüfst, ob die App beim Übernehmen der Seite auch **dein** Instagram-Konto gefunden hat.

### Warum brauchst du das?
Die App postet auf Instagram über die Seite. Sie nimmt dabei genau das Instagram-Konto, das mit der Seite verbunden ist. Ist es das falsche (z. B. ein altes Zweitkonto), landen deine Meldungen dort.

### So geht's
1. **„Instagram testen“**. Der Test postet nichts, er liest nur den Namen deines Instagram-Kontos.
2. **Vergleiche genau** den angezeigten **@Namen** mit deinem Instagram-Profil.
3. Steht dort ein anderes Konto: Auf Facebook bei der Seite unter „Verknüpfte Konten“ das richtige Instagram-Konto verbinden. Dann im vorigen Schritt noch einmal „Seiten suchen“ → Seite wählen → Haken **„Instagram-Konto mit übernehmen“ setzen** → „Übernehmen“. Die App ersetzt dabei das alte Instagram-Konto durch das neue (steht in der gelben Meldung). Danach noch einmal „Instagram testen“ und Instagram auf der Karte „Einschalten“ wieder auf **„An“** stellen. „Instagram-Zugang löschen“ brauchst du dafür nicht.

### Woran erkenne ich, dass ich das schon habe?
Auf der Karte steht **„Instagram getestet ✔“**, und der Test zeigt deinen Instagram-@Namen.

### Typische Fehler
- **Seite gefunden, aber kein Instagram** (bei der Seite steht „kein Instagram-Konto verbunden“): Instagram ist nicht mit dieser Seite verbunden, nicht im Portfolio oder dem Systemnutzer nicht zugewiesen – oder die Instagram-Rechte fehlen beim Schlüssel. Geh die Schritte „Instagram mit der Seite verbinden“ und „Dem Roboter-Mitarbeiter … geben“ noch einmal durch.
- **„Instagram testen“ meldet „Kein Zugang eingetragen“:** Beim Übernehmen war der Haken „Instagram-Konto mit übernehmen“ nicht gesetzt (beim ersten Einrichten ist er nicht vorausgewählt). Im vorigen Schritt noch einmal „Seiten suchen“ → „Übernehmen“ mit Haken.
- **Instagram-Test klappt, Facebook ist aber pausiert:** Dann postet auch Instagram nicht (Hilfsbild). Facebook nicht pausieren, nur ausgeschaltet lassen.

## Schritt: meta-sperre
titel: Wenn Meta dich bremst oder sperrt
abschnitt: Falls etwas klemmt
kontrollpunkt: –
begriffe: meta-business-suite

### Was machst du gerade?
Nichts – diesen Schritt liest du nur, wenn Meta dich während oder nach der Einrichtung **bremst**: eine Bestätigung verlangt, eine Funktion sperrt oder dein Portfolio „einschränkt“.

### Warum brauchst du das?
Meta prüft automatisch, ob hinter Konten echte Menschen stehen. Eine Einrichtung wie diese – neues Portfolio, neue App, neuer Systemnutzer, neue Schlüssel an einem Tag – kann für diese Prüfungen wie ein Bot aussehen, obwohl alles erlaubt ist. FX OnAir Relay nutzt ausschließlich die **offizielle Schnittstelle** von Meta. Das ist ausdrücklich erlaubt.

### So geht's
1. **Ruhe bewahren und nichts neu anlegen.** Kein zweites Konto, kein zweites Portfolio, keine neue App. Das macht es schlimmer.
2. Verlangt Meta eine **Bestätigung** (Ausweis, Selfie-Video, Code): ehrlich ausführen.
3. Ist dein Portfolio **eingeschränkt**: In der Meta Business Suite unter **„Kontoqualität“** die Einschränkung öffnen → **„Überprüfung anfordern“**. Erklär kurz und ehrlich: „Ich bin Streamer. Ich nutze die offizielle Graph API über meine eigene Meta-App, um beim Stream-Start einen Beitrag auf meiner eigenen Seite zu posten. Keine Werbung, keine Automatisierung von Klicks.“
4. Bis zur Entscheidung in FX OnAir Relay **Facebook und Instagram pausieren**. Discord und X laufen normal weiter.
5. Zwei-Faktor-Anmeldung an, Portfolio-Angaben vollständig – das hilft bei der Überprüfung.

### Woran erkenne ich, dass ich das schon habe?
Unter „Kontoqualität“ steht keine offene Einschränkung, und der Facebook-Test in der App klappt.

### Typische Fehler
- **Mehrfach Überprüfung anfordern oder viele Testposts machen:** Lieber einmal sauber anfragen und abwarten (oft einige Tage).
- **Sieht bei dir anders aus?** „Kontoqualität“ heißt manchmal „Account Quality“ oder liegt unter „Hilfe“ → „Kontoqualität“.
