"""Oberfläche im Browser (Playwright, Chromium ohne Fenster): Seiten, Einrichtungs-Assistent, Vorlagen mit Vorschau,
Schalter, Trockenlauf, Protokoll. Prüft auch: keine Konsolenfehler, Passwortfelder leeren sich, „GEHEIM“ nie im Fenster."""
import time
from hilfe import *
from playwright.sync_api import sync_playwright

frisch()
basis, schl = adresse(); URL = f"{basis}/index.html#schluessel={schl}"
fehler = []
with sync_playwright() as pw:
    b = pw.chromium.launch(args=["--no-proxy-server"]); s = b.new_page(viewport={"width": 1280, "height": 900})
    s.on("console", lambda m: fehler.append(m.text) if m.type == "error" else None)
    s.on("pageerror", lambda e: fehler.append(str(e)))
    s.goto(URL); s.wait_for_timeout(1500)
    pruefe("ohne Zugänge öffnet sich die Einrichtung", s.is_visible("#s-einrichtung"))
    pruefe("Schritt 1 (OBS) ist als Nächstes markiert", s.get_attribute('[data-schritt="obs"]', "class").count("naechster") == 1)
    pruefe("Menü zeigt 3 offene Pflicht-Schritte (OBS, eine Plattform, Kanal)", s.inner_text("#ei-offen") == "3")
    pruefe("beim ersten Öffnen kommt das Fragen-Pop-up", s.is_visible("#tf-popup"))
    popup_zu(s)
    pruefe("Pop-up weggeklickt: alle Karten sichtbar", all(s.is_visible(f'#ei-schritte > [data-schritt="{k}"]') for k in ("obs", "discord", "x", "meta", "twitch", "youtube", "kick", "stream", "an", "neu")))
    pruefe("Pop-up weggeklickt: Hinweis im Tutorial mit Knopf zu den Fragen", s.is_visible("#tf-ohne-antworten") and "Beantworte die Fragen" in s.inner_text("#tf-ohne-antworten"))
    karte(s, "obs")
    pruefe("Anleitung für OBS sichtbar (Karte offen)", "WebSocket-Servereinstellungen" in s.inner_text('#ei-lb-inhalt [data-schritt="obs"]'))

    # OBS
    s.fill("#ei-obs-port", str(OBS_PORT)); s.fill("#ei-obs-passwort", OBS_PW)
    s.click('[data-speichern="obs"]'); s.wait_for_timeout(700)
    pruefe("OBS: Passwortfeld nach dem Speichern leer", s.input_value("#ei-obs-passwort") == "")
    pruefe("OBS: „Gespeichert. Jetzt testen.“", "Jetzt testen" in s.inner_text("#ei-obs-ergebnis"))
    s.click('[data-testen="obs"]'); s.wait_for_function("document.querySelector('#ei-obs-ergebnis').className.includes('ok') && !document.querySelector('#ei-obs-ergebnis').textContent.includes('Teste')", timeout=15000)
    pruefe("OBS-Test zeigt die OBS-Version", "OBS 31.0.0" in s.inner_text("#ei-obs-ergebnis"), s.inner_text("#ei-obs-ergebnis"))
    s.wait_for_function("document.querySelector('#ei-obs-stand').textContent === 'verbunden'", timeout=15000)
    pruefe("OBS: Stand „verbunden“", True)

    # Discord: erst falsch, dann richtig
    karte(s, "discord")
    s.fill("#ei-discord-webhook", "https://example.com/nix"); s.click('[data-speichern="discord"]'); s.wait_for_timeout(500)
    pruefe("Discord: falsche Adresse -> Fehlermeldung am Schritt", "Webhook-Adresse" in s.inner_text("#ei-discord-ergebnis") and "fehler" in s.get_attribute("#ei-discord-ergebnis", "class"))
    s.fill("#ei-discord-webhook", HOOK); s.click('[data-speichern="discord"]'); s.wait_for_timeout(700)
    pruefe("Discord: Feld leer, Stand „vorhanden – bitte testen“", s.input_value("#ei-discord-webhook") == "" and "bitte testen" in s.inner_text("#ei-discord-stand"))
    s.click('[data-testen="discord"]'); s.wait_for_function("document.querySelector('#ei-discord-stand').textContent.includes('getestet')", timeout=15000)
    pruefe("Discord getestet", "Live-Bot" in s.inner_text("#ei-discord-ergebnis"))

    # X
    karte(s, "x")
    for k, v in X.items(): s.fill(f"#ei-x-{k}", v)
    s.click('[data-speichern="x"]'); s.wait_for_timeout(700)
    pruefe("X: alle vier Felder nach dem Speichern leer", all(s.input_value(f"#ei-x-{k}") == "" for k in X))
    s.click('[data-testen="x"]'); s.wait_for_function("document.querySelector('#ei-x-stand').textContent.includes('getestet')", timeout=15000)
    pruefe("X getestet mit @Name", "@fxde84_test" in s.inner_text("#ei-x-ergebnis"))

    # Kanal
    karte(s, "stream")
    s.fill("#ei-kanal", "FXDE84"); s.fill('#ei-links input[data-link="twitch"]', "https://twitch.tv/fxde84")
    s.click("#ei-stream-speichern"); s.wait_for_timeout(2500)
    pruefe("alle Schritte erledigt: keine Zahl mehr am Menü", s.is_hidden("#ei-offen"))
    karte(s, "an")
    pruefe("Schalter jetzt aktivierbar", s.is_enabled('#ei-schalter [data-an="discord"]'))

    # Übersicht: Einschalten mit Rückfrage
    s.click('[data-seite="uebersicht"]'); s.wait_for_timeout(300)
    s.click('#ue-plattformen [data-an="discord"]'); s.wait_for_selector("#dialog:not([hidden])")
    pruefe("Einschalten fragt nach", "automatisch auf Discord" in s.inner_text("#dl-text"))
    s.click("#dl-nein"); s.wait_for_timeout(300)
    pruefe("Abbrechen: bleibt aus", not s.is_checked('#ue-plattformen [data-an="discord"]') and not api("zustand")["plattformen"]["discord"]["an"])
    for p in ("discord", "x"):
        s.click(f'#ue-plattformen [data-an="{p}"]'); s.wait_for_selector("#dialog:not([hidden])"); s.click("#dl-ja"); s.wait_for_timeout(500)
    z = api("zustand")
    pruefe("beide eingeschaltet und bereit", z["plattformen"]["discord"]["bereit"] and z["plattformen"]["x"]["bereit"])
    pruefe("Karte zeigt „bereit“", "bereit" in s.inner_text('[data-zustand="x"]'))
    s.click('#ue-plattformen [data-pause="x"]'); s.wait_for_timeout(500)
    pruefe("Pause per Schalter", api("zustand")["plattformen"]["x"]["pause"] and "pausiert" in s.inner_text('[data-zustand="x"]'))
    s.click('#ue-plattformen [data-pause="x"]'); s.wait_for_timeout(500)

    # Nächster Stream + Trockenlauf
    s.fill("#ns-titel", "Großer Icon-Stream"); s.fill("#ns-spiel", "Art"); s.click("#ns-speichern"); s.wait_for_timeout(400)
    netz_leeren(); s.click("#trocken-knopf"); s.wait_for_selector('[data-trocken="x"]')
    pruefe("Trockenlauf zeigt beide Texte", "Großer Icon-Stream" in s.inner_text('[data-trocken="discord"]') and "würde posten" in s.inner_text('[data-trocken="x"]'))
    pruefe("Trockenlauf sendet nichts", netz() == [], netz())

    # Vorlagen
    s.click('[data-seite="vorlagen"]'); s.wait_for_timeout(800)
    pruefe("Vorlagen: Discord-Vorlage geladen", "{kanal}" in s.input_value("#vo-text"))
    pruefe("Vorschau Discord gefüllt", "FXDE84 ist jetzt live" in s.inner_text("#vo-vorschau") and "Großer Icon-Stream" in s.inner_text("#vo-vorschau"))
    pruefe("Fett (**…**) in der Discord-Vorschau als <b>", s.locator("#vo-vorschau b").count() >= 1)
    s.fill("#vo-text", "Jetzt live: "); s.click('[data-ph="titel"]'); s.wait_for_timeout(600)
    pruefe("Platzhalter-Knopf fügt {titel} ein", s.input_value("#vo-text") == "Jetzt live: {titel}", s.input_value("#vo-text"))
    pruefe("Vorschau folgt dem ungespeicherten Text", "Jetzt live: Großer Icon-Stream" in s.inner_text("#vo-vorschau"))
    pruefe("„nicht gespeichert“ angezeigt", "nicht gespeichert" in s.inner_text("#vo-meldung"))
    s.click('.reiter-knopf[data-vorlage="x"]'); s.wait_for_selector("#dialog:not([hidden])")
    pruefe("Reiterwechsel mit ungespeichertem Text fragt nach", "nicht gespeichert" in s.inner_text("#dl-text"))
    s.click("#dl-nein"); s.click("#vo-speichern"); s.wait_for_timeout(500)
    pruefe("Vorlage gespeichert", api("einstellungen")["plattformen"]["discord"]["text"] == "Jetzt live: {titel}")
    s.click('.reiter-knopf[data-vorlage="x"]'); s.wait_for_timeout(800)
    pruefe("X-Reiter: Discord-Kasten ausgeblendet", s.is_hidden("#vo-discord-extra"))
    pruefe("X: Zähler und Kosten", "/ 280 Zeichen" in s.inner_text("#vo-zaehler") and "0,200 $" in s.inner_text("#vo-hinweise"), s.inner_text("#vo-hinweise"))
    s.fill("#vo-text", "x " * 200 + "https://twitch.tv/fxde84"); s.wait_for_timeout(700)
    pruefe("X: zu langer Text -> Hinweis „gekürzt“", "gekürzt" in s.inner_text("#vo-hinweise"))
    s.click("#vo-zuruecksetzen"); s.wait_for_timeout(500)
    # Bild wählen
    import io
    from PIL import Image
    pfad = AUS / "test.png"; Image.new("RGB", (120, 80), (200, 0, 0)).save(pfad)
    s.set_input_files("#vo-bild-datei", str(pfad)); s.wait_for_function("!document.querySelector('#vo-bild-mini').hidden", timeout=5000)
    try: s.wait_for_function("document.querySelectorAll('#vo-vorschau img').length === 1", timeout=5000)   # Vorschau lädt nach dem Mini-Bild neu
    except Exception: pass
    pruefe("Bild gewählt: Mini-Bild und Vorschau-Bild", s.locator("#vo-vorschau img").count() == 1)
    s.click("#vo-bild-weg"); s.wait_for_timeout(600)
    pruefe("Bild entfernt", s.is_hidden("#vo-bild-mini") and s.locator("#vo-vorschau img").count() == 0)

    # Live-Anzeige
    s.click('[data-seite="uebersicht"]'); api("einstellungen_speichern", {"wartezeit": 2}); obs("start")
    s.wait_for_function("document.querySelector('#live-marke').textContent.includes('post in') || document.querySelector('#live-marke').textContent === 'LIVE'", timeout=8000)
    pruefe("Kopf zeigt live / Wartezeit", True)
    s.wait_for_function("document.querySelector('#live-marke').textContent === 'LIVE'", timeout=10000)
    s.wait_for_selector('[data-post="x"]', timeout=10000); s.wait_for_timeout(2200)
    pruefe("Übersicht zeigt die Posts", "gepostet" in s.inner_text("#ue-sitzung"), s.inner_text("#ue-sitzung"))
    obs("stop"); s.wait_for_timeout(2500)
    pruefe("nach dem Ende: „nicht live“", s.inner_text("#live-marke").lower() == "nicht live")

    # Protokoll, Verlauf, Einstellungen
    pruefe("Zahl neuer Protokollzeilen am Menü", s.is_visible("#pr-neu"))
    s.click('[data-seite="protokoll"]'); s.wait_for_timeout(500)
    pruefe("Protokoll zeigt Posts", "Discord: gepostet" in s.inner_text("#pr-inhalt") and s.is_hidden("#pr-neu"))
    s.check("#pr-nur-fehler"); pruefe("Filter blendet Info-Zeilen aus", s.locator('#pr-inhalt div[data-art="info"]:visible').count() == 0); s.uncheck("#pr-nur-fehler")
    s.click('[data-seite="verlauf"]'); s.wait_for_timeout(500)
    pruefe("Verlauf zeigt Live-Start und Posts", "Live-Start" in s.inner_text("#vl-inhalt") and "X: gepostet" in s.inner_text("#vl-inhalt"))
    s.click('[data-seite="einstellungen"]'); s.wait_for_timeout(500)
    pruefe("Einstellungen geladen", s.input_value("#es-wartezeit") == "2" and "Version" in s.inner_text("#es-info"))
    s.fill("#es-wartezeit", "-5"); s.click("#es-speichern"); s.wait_for_timeout(400)
    pruefe("ungültige Wartezeit: Fehlermeldung", "erlaubt" in s.inner_text("#es-meldung"))
    s.fill("#es-wartezeit", "90"); s.check("#es-autostart"); s.click("#es-speichern"); s.wait_for_timeout(600)
    pruefe("Einstellungen gespeichert, Autostart an", api("einstellungen")["wartezeit"] == 90 and api("zustand")["autostart"])

    s.click("#es-verknuepfung"); s.wait_for_function("document.querySelector('#es-vk-meldung').textContent.includes('angelegt')", timeout=10000)
    pruefe("Knopf „Desktop-Verknüpfung erstellen“ legt an", (AUS / "verknuepfung.json").is_file())
    pruefe("Einstellungen: Hinweis „nach 30 Tagen“ zu Protokoll und Verlauf", "30 Tagen" in s.inner_text("#s-einstellungen"))
    s.click("#es-daten-loeschen"); s.wait_for_selector("#dialog:not([hidden])")
    pruefe("„Verlauf und Protokoll löschen“ fragt nach", "protokoll löschen" in s.inner_text("#dl-titel").lower(), s.inner_text("#dl-titel"))
    s.click("#dl-nein"); s.wait_for_timeout(300)
    pruefe("… Abbrechen löscht nichts", api("verlauf", 5) != [])
    s.click("#es-daten-loeschen"); s.wait_for_selector("#dialog:not([hidden])"); s.click("#dl-ja")
    s.wait_for_function("document.querySelector('#es-daten-meldung').textContent.includes('Gelöscht')", timeout=5000)
    pruefe("… Ja löscht Verlauf und Protokoll", api("verlauf", 5) == [])
    pruefe("„GEHEIM“ nie im Fenster", "GEHEIM" not in s.content())
    b.close()
pruefe("keine Fehler in der Browser-Konsole", not fehler, fehler)
pruefe("„GEHEIM“ in keiner Datei der App-Daten", not geheim_suchen(), geheim_suchen())
fertig()
