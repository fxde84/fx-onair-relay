# Einstiegsfragen

Diese Fragen kommen ganz am Anfang. Aus den Antworten baut sich das Tutorial zusammen: Es zeigt nur die Bausteine und Schritte, die du wirklich brauchst.
„Weiß ich nicht“ ist immer in Ordnung – dann zeigt das Tutorial den Schritt lieber einmal zu viel.
Die Fragen lassen sich jederzeit neu starten.

## Frage: programm
text: Womit streamst du?
art: einfach

### Antworten
- obs: Mit OBS Studio
- anderes: Mit einem anderen Programm (z. B. Streamlabs Desktop) oder direkt von der Konsole/vom Handy
- weiss-nicht: Weiß ich nicht

### So siehst du es nach
OBS Studio erkennst du am Programmnamen „OBS Studio“ und dem runden Logo mit drei Punkten. Streamlabs Desktop sieht ähnlich aus, ist aber ein anderes Programm – schau in der Titelleiste nach. Wenn du ein anderes Programm nutzt, erkennt die App den Stream-Start trotzdem – dann über Twitch, YouTube oder Kick direkt. Bei „Weiß ich nicht“ zeigt dir das Tutorial beide Wege.

## Frage: streamen
text: Wo streamst du? (Mindestens eine ankreuzen. Mehrere, wenn du gleichzeitig auf mehreren Plattformen streamst.)
art: mehrfach

### Antworten
- twitch: Twitch
- youtube: YouTube
- kick: Kick

## Frage: posten
text: Wo soll die App für dich posten, wenn du live gehst? (Mindestens eine ankreuzen.)
art: mehrfach

### Antworten
- discord: Discord (in deinem Server)
- x: X (früher Twitter)
- facebook: Facebook (auf einer Facebook-Seite)
- instagram: Instagram

### So siehst du es nach
Gut zu wissen: Für Instagram braucht **diese App** auch eine Facebook-Seite – sie postet auf Instagram über die mit Instagram verbundene Facebook-Seite. Wenn du Instagram ankreuzt, zeigt dir das Tutorial deshalb auch die Facebook-Schritte – auch wenn du auf Facebook selbst nichts posten willst.

Gut zu wissen: **X kostet Geld.** X lässt Programme nur gegen Guthaben posten – etwa 1,5 Cent pro Post, mit Link etwa 20 Cent (Stand November 2026). Discord, Facebook und Instagram sind kostenlos.

## Frage: ig_konto
text: Was für ein Instagram-Konto hast du?
art: einfach
zeigen_wenn: posten=instagram

### Antworten
- keins: Ich habe noch kein Instagram-Konto
- privat: Ein ganz normales, persönliches Konto
- professionell: Ein professionelles Konto (Creator oder Unternehmen)
- weiss-nicht: Weiß ich nicht

### So siehst du es nach
In der Instagram-App: auf dein Profilbild unten rechts → oben rechts die drei Striche (☰) → unter „Für Professionals“ auf „Kontotyp und Tools“. Steht dort „Zu professionellem Konto wechseln“, hast du ein persönliches Konto. Siehst du auf deinem Profil ein „Professional Dashboard“, ist es schon professionell.

## Frage: fb_profil
text: Hast du ein persönliches Facebook-Konto (ein Profil mit deinem Namen)?
art: einfach
zeigen_wenn: posten=facebook | posten=instagram

### Antworten
- ja: Ja
- nein: Nein
- weiss-nicht: Weiß ich nicht

### So siehst du es nach
Kannst du dich auf facebook.com anmelden und siehst dein eigenes Profil mit deinem Namen, hast du eins. Auch wenn eine Agentur oder ein Freund deine Seite verwaltet: Du brauchst trotzdem ein **eigenes** persönliches Konto.

## Frage: fb_seite
text: Gibt es schon eine Facebook-Seite für deinen Kanal?
art: einfach
zeigen_wenn: posten=facebook | posten=instagram

### Antworten
- keine: Nein, noch keine
- eigene: Ja, und ich verwalte sie selbst (mit voller Kontrolle)
- fremd: Ja, aber jemand anderes hat sie angelegt oder verwaltet sie (z. B. Agentur, Manager, Freund)
- weiss-nicht: Weiß ich nicht

### So siehst du es nach
Ein **Profil** ist dein persönliches Facebook-Konto (mit deinem Namen, deinen Freunden). Eine **Seite** ist ein öffentlicher Auftritt, z. B. für deinen Kanal – ohne Freunde, mit Followern. Auf facebook.com links im Menü auf „Seiten“ klicken: Steht dort unter „Deine Seiten und Profile“ eine Seite, hast du Zugriff darauf. Ob du sie voll verwaltest, siehst du auf der Seite unter „Einstellungen“ → „Seitenzugriff“.

## Frage: ig_verbunden
text: Ist dein Instagram-Konto schon mit deiner eigenen Facebook-Seite verbunden?
art: einfach
zeigen_wenn: posten=instagram & fb_seite=eigene

### Antworten
- ja: Ja
- nein: Nein
- weiss-nicht: Weiß ich nicht

### So siehst du es nach
Auf facebook.com zu deiner Seite wechseln → „Einstellungen“ → „Verknüpfte Konten“ → „Instagram“. Steht dort dein Instagram-Name, ist es verbunden. Keine Sorge, wenn du es nicht findest: Die App prüft das später ohnehin selbst.

## Frage: meta_business
text: Hast du schon ein „Business-Portfolio“ bei Meta (früher „Business Manager“)?
art: einfach
zeigen_wenn: posten=facebook | posten=instagram

### Antworten
- keins: Nein, noch nie gehört
- ja-seite-drin: Ja, und meine eigene Facebook-Seite ist darin
- ja-seite-fehlt: Ja, aber meine Seite ist (noch) nicht darin (oder ich weiß nicht, welche Seite ich nehme)
- weiss-nicht: Weiß ich nicht

### So siehst du es nach
business.facebook.com öffnen. Fragt Meta dich, ob du ein Business-Portfolio erstellen willst, hast du noch keins. Sonst: links „Einstellungen“ → „Konten“ → „Seiten“ – dort siehst du, ob deine Seite drin ist.

## Frage: meta_entwickler
text: Warst du schon einmal im Entwicklerbereich von Meta (developers.facebook.com) und hast dich dort registriert?
art: einfach
zeigen_wenn: posten=facebook | posten=instagram

### Antworten
- nein: Nein
- ja: Ja, ich bin dort registriert
- weiss-nicht: Weiß ich nicht

### So siehst du es nach
developers.facebook.com öffnen und oben rechts auf „Meine Apps“ klicken. Kommt stattdessen eine Seite zum Registrieren („Jetzt starten“), bist du noch nicht registriert.

## Frage: x_konsole
text: Warst du schon einmal in der Entwicklerkonsole von X (console.x.com)?
art: einfach
zeigen_wenn: posten=x

### Antworten
- nein: Nein
- app-da: Ja, und ich habe dort schon eine App angelegt
- weiss-nicht: Weiß ich nicht

### So siehst du es nach
console.x.com öffnen und mit deinem X-Konto anmelden. Siehst du dort eine App mit Namen, hast du schon eine. Ob sie posten darf, prüft das Tutorial trotzdem mit dir.

## Frage: discord_server
text: In welchen Discord-Server soll gepostet werden?
art: einfach
zeigen_wenn: posten=discord

### Antworten
- eigener: In meinen eigenen Server (ich habe ihn angelegt oder bin Admin)
- fremd: In einen Server, den jemand anderes verwaltet (z. B. ein Moderator)
- keiner: Ich habe noch keinen Discord-Server
- weiss-nicht: Weiß ich nicht

### So siehst du es nach
Hast du den Server selbst angelegt, ist es deiner. Sonst: Wer dir die Rechte gegeben hat, weiß es. Ob du im gewünschten Kanal Webhooks anlegen darfst, siehst du erst im Kanal selbst (Zahnrad → „Integrationen“ → „Webhooks“).

## Frage: google_cloud
text: Hast du schon ein Projekt in der „Google Cloud Console“?
art: einfach
zeigen_wenn: streamen=youtube

### Antworten
- nein: Nein, noch nie gehört
- ja: Ja, ich habe dort schon ein Projekt
- weiss-nicht: Weiß ich nicht

### So siehst du es nach
console.cloud.google.com öffnen (mit dem Google-Konto deines YouTube-Kanals). Oben links neben „Google Cloud“ steht der Projektname. Steht dort „Projekt auswählen“ und die Liste ist leer, hast du noch keins. Tipp: Auch wenn du schon Projekte hast, ist ein eigenes Projekt nur für Live-Posting übersichtlicher.
