---
baustein: x
titel: X (früher Twitter)
geprueft: 2026-12-11
zeigen_wenn: posten=x
quellen:
  - https://docs.x.com/x-api/getting-started/pricing
  - https://docs.x.com/x-api/getting-started/getting-access
  - https://docs.x.com/fundamentals/developer-apps
  - https://docs.x.com/fundamentals/authentication/faq
---

## Schritt: x-ueberblick
titel: Was dich bei X erwartet – und was es kostet
abschnitt: Bevor es losgeht
kontrollpunkt: –
begriffe: guthaben-x
hinweis: kosten
link: x-doku-preise

### Was machst du gerade?
Du verschaffst dir einen Überblick. Für X legst du in der **Entwicklerkonsole** (console.x.com) eine eigene kleine App an, gibst ihr das Recht zu posten, holst dir vier Schlüssel und lädst **Guthaben** auf. Plane etwa **15 Minuten** ein.

### Warum brauchst du das?
X lässt Programme **nur gegen Bezahlung** posten. Es gibt kein Abo – du lädst Guthaben auf, und jeder Post kostet einen kleinen Betrag (Stand November 2026, laut X):

| Post | Preis |
|---|---|
| ohne Link | ca. 0,015 $ (1,5 Cent) |
| **mit Link** | ca. **0,20 $** (20 Cent) |

Ein Beispiel: **20 Live-Posts** im Monat mit Link zu deinem Stream → etwa **4 $**. Ohne Link etwa 30 Cent. Meldest du über X auch neue YouTube-Videos, kommen diese Posts dazu.

Tipp: Mit einem **Bild** statt Link (Link nur im Profil) wird es deutlich günstiger. Die App zeigt dir beim Text unter „Vorlagen“ die Kosten jedes Posts an.

### So geht's
1. Überlege dir, ob dir X das wert ist. Wenn nicht: X einfach nicht ankreuzen – die anderen Plattformen funktionieren trotzdem.
2. Halte eine **Zahlungsmethode** bereit (z. B. Kreditkarte).

### Woran erkenne ich, dass ich das schon habe?
Diesen Überblick brauchst du nur einmal.

### Typische Fehler
- **Guthaben vergessen:** Ohne Guthaben meldet X beim Posten „Fehler 402“, und es wird nichts gepostet.
- **Preise geändert?** Die aktuellen Preise stehen immer auf der Preisseite von X (Knopf unten).

## Schritt: x-konsole
titel: In der X-Entwicklerkonsole anmelden
abschnitt: Deine X-App
ueberspringen_wenn: x_konsole=app-da
kontrollpunkt: –
link: x-konsole

### Was machst du gerade?
Du meldest dich mit deinem X-Konto in der **Entwicklerkonsole** an (console.x.com). Dort verwaltest du alles, was Programme auf X dürfen – und dein Guthaben.

### Warum brauchst du das?
Nur mit einem Entwicklerzugang darfst du eine App anlegen. X will wissen, wer hinter einer App steht und wofür sie gedacht ist.

### So geht's
1. **console.x.com** öffnen (Knopf unten) und mit dem **X-Konto anmelden, auf dem gepostet werden soll**.
2. Den **Developer Agreement** (Entwicklervereinbarung) lesen und zustimmen.
3. Kurz beschreiben, wofür du die Schnittstelle nutzt. Auf Englisch, z. B.: *„I am a streamer. I use my own desktop app to post one announcement on my own account when my live stream starts.“*

### Woran erkenne ich, dass ich das schon habe?
Du siehst nach dem Anmelden die Übersicht der Konsole (Dashboard) mit Bereichen für Apps und Guthaben.

### Typische Fehler
- **Mit dem falschen X-Konto angemeldet:** Die Schlüssel posten später immer auf dem Konto, mit dem du hier angemeldet bist. Erst abmelden, dann mit dem Stream-Konto anmelden.
- **Noch kein X-Konto?** Erst auf x.com ein Konto anlegen und ein paar Tage normal nutzen.
- **Sieht bei dir anders aus?** Die Konsole ist auf Englisch. „Developer Agreement“ = Entwicklervereinbarung, „Accept“ = zustimmen.

## Schritt: x-app-anlegen
titel: Eine X-App anlegen
abschnitt: Deine X-App
ueberspringen_wenn: x_konsole=app-da
kontrollpunkt: –
begriffe: entwickler-app
link: x-konsole

### Was machst du gerade?
Du legst in der Konsole eine **App** an. Das ist kein Programm zum Installieren, sondern ein Eintrag bei X – der „Ausweis“ von FX OnAir Relay.

### Warum brauchst du das?
Zu jeder App gehören eigene Schlüssel und eigene Rechte. So kannst du später genau steuern, was FX OnAir Relay darf, und sie jederzeit wieder abschalten, ohne dein X-Konto anzufassen.

### So geht's
1. In der Konsole auf **„New App“** bzw. **„Create App“**.
2. **Name:** z. B. „FX OnAir Relay“ plus etwas Eigenes (Namen müssen bei X einmalig sein, z. B. „FX OnAir Relay deinname“).
3. **Beschreibung / Use case:** kurz auf Englisch, z. B. *„Posts a live stream announcement on my own account.“*
4. Erstellen. Zeigt X dir dabei schon Schlüssel an: **noch nicht** benutzen – die erzeugen wir gleich neu, nachdem die Rechte stimmen.

### Woran erkenne ich, dass ich das schon habe?
In der Konsole siehst du deine App in der Liste.

### Typische Fehler
- **Schlüssel direkt beim Anlegen kopiert und benutzt:** Diese Schlüssel haben oft nur Leserechte. Mit ihnen kann die App nicht posten (Fehler 403). Erst die Rechte umstellen, dann neu erzeugen.
- **Sieht bei dir anders aus?** Ältere Konsolen legen Apps innerhalb eines „Projects“ an. Dann erst „Project“ anlegen, darin die App.

## Schritt: x-rechte
titel: Der App das Recht zum Posten geben („Read and write“)
abschnitt: Deine X-App
kontrollpunkt: –

### Was machst du gerade?
Du stellst die Rechte deiner App von „nur lesen“ auf **„Read and write“** (lesen und schreiben).

### Warum brauchst du das?
Neue Apps dürfen bei X oft nur **lesen**. Zum Posten braucht die App das Recht **„Write“**. Mehr als das braucht sie nicht – Direktnachrichten bleiben tabu.

Das ist die **häufigste Falle** bei X: Die Schlüssel merken sich die Rechte von dem Moment, in dem sie erzeugt wurden. Wer erst Schlüssel erzeugt und danach die Rechte ändert, hat Schlüssel, die trotzdem nicht posten dürfen.

### So geht's
1. Links **„Apps“** → deine App öffnen → oben rechts **„Settings“**. Es öffnet sich die Seite **„Authentication settings“**.
2. **App permissions:** **„Read and write“** wählen (nicht „Read and write and Direct message“).
3. **Type of app:** **„Web app, automated app or bot“**.
4. „Request email from users“ bleibt aus.
   [[bild: x-rechte]]
5. **Website URL:** deine Kanal-Adresse, z. B. `https://www.twitch.tv/deinname`.
6. **Callback URI / Redirect URL:** `http://127.0.0.1` – eine Adresse auf deinem eigenen PC. Das Feld ist Pflicht, FX OnAir Relay benutzt es aber nicht. Trag hier keine fremde Website ein.
7. Unten **„Save changes“** und eine Rückfrage, falls sie kommt, bestätigen.

### Woran erkenne ich, dass ich das schon habe?
Unter „Settings“ ist bei „App permissions“ **„Read and write“** ausgewählt. Auf der Seite der App steht beim Access Token „Read and write“.

### Typische Fehler
- **Nur „Read“:** Die App kann dann nicht posten (Fehler 403).
- **„Read and write and Direct message“:** Funktioniert, gibt der App aber mehr Rechte als nötig.
- **Sieht bei dir anders aus?** In älteren Konsolen hieß der Bereich „User authentication settings“ mit „Set up“/„Edit“. Wichtig ist nur „Read and write“.

## Schritt: x-schluessel
titel: Die vier Schlüssel erzeugen
abschnitt: Deine X-App
kontrollpunkt: –
begriffe: token, secret
hinweis: sicherheit

### Was machst du gerade?
Du erzeugst vier Werte, die FX OnAir Relay zum Posten braucht:

| Name bei X | Wofür |
|---|---|
| **API Key** (auch „Consumer Key“) | sagt X: „Hier ist die App FX OnAir Relay“ |
| **API Key Secret** | das Passwort dazu |
| **Access Token** | sagt X: „… und sie postet für dieses Konto“ |
| **Access Token Secret** | das Passwort dazu |

### Warum brauchst du das?
Mit diesen vier Werten darf die App auf deinem Konto posten – ohne dein X-Passwort zu kennen. Sie laufen nicht von selbst ab. Wenn du sie neu erzeugst, werden die alten sofort ungültig – auch in jedem anderen Programm, das dieselben Werte benutzt.

**Wichtig:** Diese Schlüssel sind wie ein Haustürschlüssel zu deinem X-Konto. Nie weitergeben, nie in einen Chat kopieren, nie auf dem Stream zeigen.

### So geht's
**Zuerst prüfen – bevor du irgendetwas erzeugst:**
- Postet FX OnAir Relay schon auf X (Test zeigt deinen X-Namen)? Dann bist du fertig – nichts neu erzeugen.
- Benutzt ein **anderes Programm** diese X-App schon (z. B. ein Bot oder ein Stream-Tool)? Dann **nichts** neu erzeugen, weder API Key noch Access Token – sonst hört das andere Programm sofort auf zu funktionieren. Hast du alle vier Werte noch und steht beim Access Token „Read and Write“: diese Werte nehmen. Sonst lieber eine **eigene, neue X-App** nur für FX OnAir Relay anlegen (Schritt „Eine X-App anlegen“) und dort weitermachen.

**Bei einer neuen App, die nur FX OnAir Relay benutzt:**
1. Links **„Apps“** → deine App öffnen. Der Reiter **„Keys & Tokens“** ist schon offen.
2. Im Bereich **„OAuth 1.0a keys“** bei **„Consumer Key“** auf **„Generate“** bzw. **„Regenerate“** → beide Werte (Key und Secret) kopieren und gleich in FX OnAir Relay einfügen.
3. Bei **„Access Token“** auf **„Generate“** bzw. **„Regenerate“** → beide Werte (Token und Secret) kopieren und einfügen. Das Access Token muss **nach** dem Umstellen auf „Read and write“ erzeugt sein.
4. Prüfen: Unter dem Access Token steht dein X-Name und **„Read and write“**.
   [[bild: x-schluessel]]

X zeigt die Werte nur einmal. Hast du einen verpasst und benutzt **nur FX OnAir Relay** diese App: einfach neu erzeugen.

### Woran erkenne ich, dass ich das schon habe?
In FX OnAir Relay steht auf der Karte „X“ **„getestet ✔“**, und der Test zeigt deinen X-Namen. Beim Access Token in der Konsole steht „Read and write“.

### Typische Fehler
- **Access Token wurde vor dem Umstellen auf „Read and write“ erzeugt:** Steht dort nur „Read“, auf „Regenerate“ klicken und die neuen Werte eintragen – aber nur, wenn kein anderes Programm diese App benutzt. Sonst eine eigene App für FX OnAir Relay anlegen.
- **Anderes Programm postet plötzlich nicht mehr:** Die Schlüssel wurden neu erzeugt, die alten sind ungültig. Die neuen Werte auch im anderen Programm eintragen – und künftig jedem Programm eine eigene X-App geben.
- **Bearer Token oder Client ID/Client Secret statt der vier Werte:** Die braucht FX OnAir Relay nicht (Bearer Token steht oben unter „App-only authentication“, Client ID/Secret unten unter „OAuth 2.0“). Es müssen API Key, API Key Secret, Access Token und Access Token Secret sein.
- **Sieht bei dir anders aus?** In älteren Konsolen hieß es „API Key and Secret“ statt „Consumer Key“ und „Keys and tokens“ statt „Keys & Tokens“.

## Schritt: x-guthaben
titel: Guthaben aufladen und ein Ausgabenlimit setzen
abschnitt: Guthaben
kontrollpunkt: –
hinweis: kosten
link: x-konsole

### Was machst du gerade?
Du lädst in der Konsole ein kleines **Guthaben** auf und setzt eine **Obergrenze**, wie viel höchstens verbraucht werden darf.

### Warum brauchst du das?
Ohne Guthaben postet X nichts. Die Obergrenze schützt dich: Selbst wenn etwas schiefgeht (z. B. ein Schlüssel in falsche Hände gerät), kann nie mehr als dein Limit abgebucht werden. Die Live-Meldung postet die App ohnehin nur **einmal pro Stream**. Meldest du über X auch neue Videos oder Shorts, kommen diese Posts dazu.

### So geht's
1. In der Konsole links unter **„Billing“** auf **„Credits“**.
2. Über **„Buy credits“** eine Zahlungsmethode hinterlegen und einen kleinen Betrag kaufen, z. B. **5 $**. Laut X gibt es nach dem ersten Kauf zurzeit einen Bonus.
3. Ein **Ausgabenlimit pro Abrechnungszeitraum** setzen: bei **„Spend cap“** auf **„Manage spend cap“**, z. B. 5 $. Ist es erreicht, blockiert X weitere Anfragen bis zum nächsten Zeitraum.
   [[bild: x-guthaben]]
4. **Automatisches Aufladen** („Auto recharge“) nur einschalten, wenn du willst – sonst lädst du einfach von Hand nach.

### Woran erkenne ich, dass ich das schon habe?
In der Konsole siehst du ein Guthaben größer als 0.

### Typische Fehler
- **Fehler 402 beim Posten:** Guthaben aufgebraucht – nachladen.
- **Limit zu niedrig:** Wenn du viele Streams im Monat hast, reicht 1 $ nicht lange. Rechne mit etwa 20 Cent pro Stream (mit Link).
- **Sieht bei dir anders aus?** X baut die Konsole öfter um. Such nach „Billing“, „Credits“ oder „Usage“.

## Schritt: x-in-app
titel: Schlüssel in die App eintragen und testen
abschnitt: In der App eintragen
kontrollpunkt: testen:x
begriffe: windows-tresor, test-knopf

### Was machst du gerade?
Du trägst die vier Werte in FX OnAir Relay ein und lässt sie prüfen.

### Warum brauchst du das?
Die App legt die Werte im **Windows-Tresor** ab und zeigt sie danach nie wieder an. Der Test prüft, ob X die Schlüssel annimmt. Er **postet nichts** – er liest nur deinen X-Konto-Namen. Auch dieses Lesen kostet bei X Guthaben: laut aktueller X-Preisliste etwa **1 Cent pro Test** (Stand November 2026). Also nicht dauernd auf „Testen“ klicken.

### So geht's
Unten auf **„Karte öffnen“** klicken – links öffnet sich die Karte **„X“**.

1. **API Key**, **API Key Secret**, **Access Token** und **Access Token Secret** in die vier Felder einfügen.
2. **„Speichern“**.
3. **„Zugang testen“**. Es erscheint dein X-Name.

### Woran erkenne ich, dass ich das schon habe?
Auf der Karte „X“ steht **„getestet ✔“**, und der Test zeigt deinen X-Namen.

### Typische Fehler
- **Werte vertauscht** (z. B. API Key ins Access-Token-Feld): Test schlägt fehl – Felder prüfen.
- **Leerzeichen am Anfang oder Ende mitkopiert:** Neu kopieren.
- **Test klappt, aber Posten gibt Fehler 403:** Die Schlüssel haben nur Leserechte. Schritt „Die vier Schlüssel erzeugen“ – Access Token neu erzeugen.
- **Test klappt, Posten gibt Fehler 402:** Kein Guthaben.
