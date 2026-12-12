"""Oberfläche im Browser (Playwright, Chromium ohne Fenster): Seiten, Einrichtungs-Assistent, Vorlagen mit Vorschau,
Schalter, Trockenlauf, Protokoll. Prüft auch: keine Konsolenfehler, Passwortfelder leeren sich, „GEHEIM“ nie im Fenster."""
import time
from hilfe import *
from playwright.sync_api import sync_playwright

KARTEN_JS = """() => [...document.querySelectorAll('#ei-schritte > .schritt')].filter(e => e.offsetParent).map(e => { const r = e.getBoundingClientRect();
  return {k: e.dataset.schritt, x: Math.round(r.left), y: Math.round(r.top), b: Math.round(r.width), h: Math.round(r.height), sw: e.scrollWidth, cw: e.clientWidth}; })"""
def gleich_gross(ks): return len(ks) > 3 and all(abs(k["b"] - ks[0]["b"]) <= 1 and abs(k["h"] - ks[0]["h"]) <= 1 for k in ks)
frisch()
basis, schl = adresse(); URL = f"{basis}/index.html#schluessel={schl}"
fehler = []
with sync_playwright() as pw:
    b = pw.chromium.launch(args=["--no-proxy-server"]); s = b.new_page(viewport={"width": 1280, "height": 900}, color_scheme="dark")   # Windows dunkel
    s.on("console", lambda m: fehler.append(m.text) if m.type == "error" else None)
    s.on("pageerror", lambda e: fehler.append(str(e)))
    emoji_anfragen = []; s.on("request", lambda r: emoji_anfragen.append(r.url) if "emoji-de.json" in r.url else None)
    s.goto(URL); s.wait_for_timeout(1500)
    pruefe("0.15: beim ersten Start kommt das Willkommen", s.is_visible("#assistent") and s.get_attribute("#assistent", "data-seite") == "willkommen")
    pruefe("Look: Hintergrund Graphit (dunkel, wie Windows)", s.evaluate("getComputedStyle(document.body).backgroundColor") == "rgb(16, 20, 23)")
    pruefe("Look: Schrift Sora ist geladen", s.evaluate("document.fonts.check('500 14px Sora')") is True)
    popup_zu(s); s.wait_for_timeout(300)
    pruefe("0.15: „Überspringen“ → Übersicht", s.is_visible("#s-uebersicht"))
    pruefe("0.16.1: ohne eingerichtetes OBS sagt die Live-Marke „keine Live-Erkennung“ statt „OBS nicht verbunden“", s.inner_text("#live-marke").lower() == "keine live-erkennung", s.inner_text("#live-marke"))
    s.click('[data-seite="einrichtung"]'); s.wait_for_timeout(400)
    pruefe("0.15: Klick auf „Einrichtung“ öffnet den Assistenten nicht von selbst", s.is_hidden("#assistent"))
    k0 = s.evaluate("() => [...document.querySelectorAll('#ei-schritte > .schritt')].filter(e => e.offsetParent).map(e => e.dataset.schritt)")
    pruefe("0.13: Fragen übersprungen → Einrichtung zeigt nur „Plattform hinzufügen“", k0 == ["neu"], k0)
    pruefe("0.13: … Tutorial zeigt nur den Hinweis (kein Plan, kein Fuß)", s.is_visible("#tf-ohne-antworten") and s.locator("#tf-tabs").count() == 0 and s.locator("#tf-plattform").count() == 0)
    s.click('[data-seite="uebersicht"]'); s.wait_for_timeout(600)
    pruefe("0.13: … Übersicht ohne Pillen und Plattformzeilen, mit Hinweis", s.is_visible("#ue-keine-plattform")
           and s.evaluate("() => [...document.querySelectorAll('#ue-statusbereich .status-pille')].filter(e => e.offsetParent).length") == 0)
    s.click("#ue-keine-plattform a"); s.wait_for_timeout(300)
    pruefe("0.13: Hinweis öffnet die Einrichtung", s.is_visible("#s-einrichtung"))
    s.click('#ei-schritte > [data-schritt="neu"]'); s.wait_for_timeout(300)
    pruefe("0.15: „Plattform hinzufügen“ öffnet den Assistenten ab der Programmfrage", s.is_visible("#assistent") and s.get_attribute("#assistent", "data-seite") == "frage-programm"); popup_zu(s)
    api("tutorial_antworten", {"programm": "obs", "streamen": ["twitch", "youtube", "kick"], "posten": ["discord", "x", "facebook", "instagram"]}, "start")
    s.reload(); s.wait_for_timeout(1500); popup_zu(s)
    pruefe("0.18.0: kein grüner Rahmen mehr – keine Karte als „naechster“ markiert", s.locator(".schritt.naechster").count() == 0)
    pruefe("Menü zeigt 3 offene Pflicht-Schritte (OBS, eine Plattform, Kanal)", s.inner_text("#ei-offen") == "3")
    bs = s.evaluate("""() => {
      const cs = (sel, p) => { const e = document.querySelector(sel); return e ? getComputedStyle(e)[p] : null; };
      const lm = document.querySelector('#live-marke'); const alt = lm.className;
      lm.className = 'live-marke live'; const live = getComputedStyle(lm).backgroundColor, liveText = getComputedStyle(lm).color;
      const rotSonst = [...document.querySelectorAll('body *')].filter(e => e !== lm && getComputedStyle(e).backgroundColor === 'rgb(255, 135, 150)').map(e => e.id || e.className);
      lm.className = 'live-marke wartet'; const wartet = getComputedStyle(lm).backgroundColor; lm.className = alt;
      const m = document.createElement('span'); m.className = 'meldung fehler'; document.body.appendChild(m); const fehl = getComputedStyle(m).color; m.remove();
      return {knopf: cs('.knopf', 'borderTopLeftRadius'), feld: cs('#ei-kanal', 'borderTopLeftRadius'), dialog: cs('#dialog .dialog', 'borderTopLeftRadius'),
        nav: cs('.nav-knopf', 'borderTopLeftRadius'), navAktiv: cs('.nav-knopf.aktiv', 'backgroundColor'), reiter: cs('.reiter-knopf', 'borderTopLeftRadius'),
        karte: cs('.karte', 'borderTopLeftRadius'), schritt: cs('#ei-schritte > .schritt', 'borderTopLeftRadius'), tutorial: cs('#tf', 'borderTopLeftRadius'),
        marke: cs('#live-marke', 'borderTopLeftRadius'), knopfRot: cs('.knopf-rot', 'backgroundColor'), live, liveText, wartet, fehl, rotSonst};
    }""")
    pruefe("Look: Knöpfe rund (12 px)", bs["knopf"] == "12px", bs["knopf"])
    pruefe("Look: Eingabefelder rund (10 px)", bs["feld"] == "10px", bs["feld"])
    pruefe("Look: Dialoge als Fläche (14 px)", bs["dialog"] == "14px", bs["dialog"])
    pruefe("Look: Navigation und Reiter als Pillen (20 px)", bs["nav"] == "20px" and bs["reiter"] == "20px", (bs["nav"], bs["reiter"]))
    pruefe("Look: aktiver Menüpunkt in der Auswahlfarbe (Dunkles Petrol)", bs["navAktiv"] == "rgb(32, 59, 56)", bs["navAktiv"])
    pruefe("Look: Karten 16 px, Tutorial-Spalte 14 px", bs["karte"] == "16px" and bs["schritt"] == "16px" and bs["tutorial"] == "14px", (bs["karte"], bs["schritt"], bs["tutorial"]))
    pruefe("Look: Live-Marke als Pille", bs["marke"] == "20px", bs["marke"])
    pruefe("Look: Hauptknopf in Mint", bs["knopfRot"] == "rgb(101, 225, 205)", bs["knopfRot"])
    pruefe("Look: Live-Marke „live“ in Live-Rot mit dunkler Schrift", bs["live"] == "rgb(255, 135, 150)" and bs["liveText"] == "rgb(16, 20, 23)", (bs["live"], bs["liveText"]))
    pruefe("Look: Live-Marke „wartet“ in Bernstein", bs["wartet"] == "rgb(244, 204, 126)", bs["wartet"])
    pruefe("Look: Fehlertext in Orange-Rot, nicht in Live-Rot", bs["fehl"] == "rgb(255, 160, 102)", bs["fehl"])
    pruefe("Look: Live-Rot als Fläche nur an der Live-Marke", not bs["rotSonst"], bs["rotSonst"])
    sy = s.evaluate("""() => { if (typeof symbol !== 'function') return null;
      const namen = ['obs', 'discord', 'x', 'facebook', 'instagram', 'twitch', 'youtube', 'kick', 'kanal', 'einschalten', 'plus'];
      return {alle: namen.map(n => { const e = symbol(n); return e && e.tagName.toLowerCase() === 'svg' && e.getAttribute('width') === '20' && e.getAttribute('aria-hidden') === 'true'
        && (e.getAttribute('stroke') === 'currentColor' || e.getAttribute('fill') === 'currentColor') && e.querySelector('path, circle, rect, polyline, line') !== null ? n : null; }).filter(Boolean),
        fremd: symbol('gibt-es-nicht'), neu: symbol('x') !== symbol('x')}; }""")
    pruefe("Symbole: symbol() kennt alle elf Namen (SVG, 20 px, currentColor, aria-hidden)", sy is not None and len(sy["alle"]) == 11, sy)
    pruefe("Symbole: unbekannter Name gibt null", sy is not None and sy["fremd"] is None)
    pruefe("Symbole: jeder Aufruf liefert ein neues Element", sy is not None and sy["neu"] is True)
    pruefe("Emoji: Daten erst beim Öffnen der Auswahl geladen (beim Start keine Anfrage)", emoji_anfragen == [], emoji_anfragen)
    es = s.evaluate("""async () => { if (typeof emojiDaten !== 'function') return null; const d = await emojiDaten();
      const z = q => emojiSuchen(d, q).map(e => e.z); return {feuer: z('feuer'), gl1: z('gluehbirne'), gl2: z('Glühbirne'), leer: z(''), n: d.emojis.length}; }""")
    pruefe("Emoji-Suche: „feuer“ findet 🔥 (zuerst)", es is not None and es["feuer"][:1] == ["🔥"], es and es["feuer"][:5])
    pruefe("Emoji-Suche: „gluehbirne“ und „Glühbirne“ finden 💡", es is not None and "💡" in es["gl1"] and "💡" in es["gl2"])
    pruefe("Emoji-Suche: leere Suche liefert nichts", es is not None and es["leer"] == [])
    ed = s.evaluate("""() => { if (typeof formatieren !== 'function') return null; const f = '👨🏽‍🚒';
      const e1 = einfuegen('ab', 1, 1, f), f1 = formatieren('hallo welt', 0, 5, 'fett'), f2 = formatieren(f1.text, f1.anfang, f1.ende, 'fett');
      return {e1, flen: f.length, f1, f2, sp: formatieren('ab', 1, 1, 'spoiler'), zi: formatieren('a\\nb', 0, 3, 'zitat'), zi2: formatieren('> a\\n> b', 0, 7, 'zitat'),
        ku: formatieren('x', 0, 1, 'kursiv').text, un: formatieren('x', 0, 1, 'unter').text, du: formatieren('x', 0, 1, 'durch').text,
        hv: hervorhebenTeile('Hi {titel} {tittel}', ['titel']).map(t => t.art), hvt: hervorhebenTeile('Hi {titel}', ['titel']).map(t => t.text).join(''),
        st: [zeichenStufe(253, 280), zeichenStufe(281, 280), zeichenStufe(100, 280), zeichenStufe(252, 280)],
        vo: [variantenOrdnen(['', 'B', ' ', 'C']), variantenOrdnen(['']), variantenOrdnen([]), variantenOrdnen(['1', '2', '3', '4', '5', '6']).length]}; }""")
    pruefe("Editor: Emoji mit Hautfarbe/ZWJ einfügen, Schreibmarke dahinter", ed is not None and ed["e1"]["text"] == "a👨🏽‍🚒b" and ed["e1"]["anfang"] == ed["e1"]["ende"] == 1 + ed["flen"], ed and ed["e1"])
    pruefe("Editor: fett umschließt die Markierung, Markierung bleibt auf dem Wort", ed is not None and ed["f1"] == {"text": "**hallo** welt", "anfang": 2, "ende": 7}, ed and ed["f1"])
    pruefe("Editor: nochmal fett entfernt es wieder", ed is not None and ed["f2"]["text"] == "hallo welt" and ed["f2"]["anfang"] == 0 and ed["f2"]["ende"] == 5, ed and ed["f2"])
    pruefe("Editor: ohne Markierung Zeichen einfügen, Schreibmarke dazwischen", ed is not None and ed["sp"] == {"text": "a||||b", "anfang": 3, "ende": 3}, ed and ed["sp"])
    pruefe("Editor: Zitat an jeder Zeile, nochmal entfernt", ed is not None and ed["zi"]["text"] == "> a\n> b" and ed["zi2"]["text"] == "a\nb", ed and (ed["zi"], ed["zi2"]))
    pruefe("Editor: kursiv, unterstrichen, durchgestrichen", ed is not None and (ed["ku"], ed["un"], ed["du"]) == ("*x*", "__x__", "~~x~~"), ed and (ed["ku"], ed["un"], ed["du"]))
    pruefe("Editor: Platzhalter bekannt/unbekannt erkannt, Text vollständig", ed is not None and ed["hv"] == ["text", "ph", "text", "fremd"] and ed["hvt"] == "Hi {titel}", ed and ed["hv"])
    pruefe("Editor: Zeichenstufen ok/warn/zu-lang (warn ab 90 %)", ed is not None and ed["st"] == ["warn", "zu-lang", "ok", "warn"], ed and ed["st"])
    pruefe("Editor: Varianten ordnen (leere weg, mind. eine, höchstens 5)", ed is not None and ed["vo"] == [["B", "C"], [""], [""], 5], ed and ed["vo"])
    ks = s.evaluate(KARTEN_JS)
    pruefe("Karten: alle sichtbaren Karten gleich breit und hoch", gleich_gross(ks), ks)
    pruefe("Karten: drei pro Reihe (erste drei oben bündig, vierte tiefer)", len(ks) > 3 and ks[0]["y"] == ks[1]["y"] == ks[2]["y"] and ks[3]["y"] > ks[0]["y"], ks[:4])
    an = s.evaluate("""() => { const g = document.querySelector('#ei-spalten').getBoundingClientRect().width;
      return {links: document.querySelector('#ei-bereich').getBoundingClientRect().width / g, rechts: document.querySelector('#tf').getBoundingClientRect().width / g,
        rund: getComputedStyle(document.querySelector('#ei-schritte > .schritt')).borderTopLeftRadius}; }""")
    pruefe("Karten: Kartenfläche 40 %, Tutorial 60 %", abs(an["links"] - 0.40) <= 0.03 and abs(an["rechts"] - 0.60) <= 0.03, an)
    pruefe("Karten: Rundung 16 px", an["rund"] == "16px", an["rund"])
    ki = s.evaluate("""() => [...document.querySelectorAll('#ei-schritte > .schritt:not(.karte-neu)')].filter(e => e.offsetParent).every(e =>
      e.querySelector('.schritt-kopf svg.symbol') && e.querySelector('.stand-punkt') && e.querySelector('.karten-info'))""")
    pruefe("Karten: jede Karte mit Symbol, Stand-Punkt und Info", ki is True)
    vorher = [(k["k"], k["b"], k["h"]) for k in ks]; tut = []
    for _ in range(3):
        s.click("#ei-tutorial-knopf"); s.wait_for_selector("#tf-panel", state="detached"); aus = s.evaluate(KARTEN_JS)
        s.click("#ei-tutorial-knopf"); s.wait_for_selector("#tf-panel"); ein = s.evaluate(KARTEN_JS)
        tut.append((sum(1 for k in aus if k["y"] == aus[0]["y"]), gleich_gross(aus), [(k["k"], k["b"], k["h"]) for k in ein] == vorher))
    pruefe("Karten: Tutorial dreimal ein-/ausgeklappt – Größe und Reihenfolge bleiben, auch eingeklappt drei pro Reihe (0.20.0)", all(n == 3 and g and same for n, g, same in tut), tut)
    pruefe("Karten: Discord vor dem Test „offen“", s.evaluate("kartenInfo('discord', Z).punkt") == "offen")
    sk = s.evaluate("""() => { if (typeof statusKopf !== 'function') return null; const t = Math.floor(Date.now() / 1000);
      const leer = {twitch: {}, youtube: {}, kick: {}};
      return [statusKopf({...leer, obs: {verbunden: true}, sitzung: null}), statusKopf({...leer, obs: {verbunden: false}, sitzung: null}),
        statusKopf({...leer, obs: {verbunden: true}, sitzung: {status: 'wartet', wartet_noch: 12, ende: null, start: t}}),
        statusKopf({...leer, obs: {verbunden: true}, sitzung: {status: 'gepostet', ende: null, start: t - 300, posts: {}}}),
        statusKopf({...leer, obs: {verbunden: false}, twitch: {verbunden: true}, sitzung: {status: 'gepostet', ende: t - 60, start: t - 900}}),
        statusKopf({...leer, obs: {verbunden: false, text: 'nicht eingerichtet'}, sitzung: null})]; }""")
    pruefe("Statusbereich: statusKopf ohne Sitzung, OBS verbunden → „Bereit“", sk is not None and sk[0] == {"art": "bereit", "titel": "Bereit", "unter": "Die App wartet auf deinen Live-Start"}, sk and sk[0])
    pruefe("Statusbereich: nichts verbunden → „Keine Live-Erkennung“", sk is not None and sk[1] == {"art": "getrennt", "titel": "Keine Live-Erkennung", "unter": "OBS ist nicht verbunden"}, sk and sk[1])
    pruefe("0.16.1: Statusbereich: OBS nicht eingerichtet → „Noch keine Live-Erkennung eingerichtet“", sk is not None and sk[5]["unter"] == "Noch keine Live-Erkennung eingerichtet", sk and sk[5])
    pruefe("Statusbereich: Sitzung wartet → „Live erkannt“, „Post in 12 s“", sk is not None and sk[2] == {"art": "wartet", "titel": "Live erkannt", "unter": "Post in 12 s"}, sk and sk[2])
    pruefe("Statusbereich: laufende Sitzung → „Du bist live“ mit Dauer", sk is not None and sk[3]["art"] == "live" and sk[3]["titel"] == "Du bist live" and "5 Min" in sk[3]["unter"], sk and sk[3])
    pruefe("Statusbereich: beendete Sitzung, Twitch verbunden → wieder „Bereit“", sk is not None and sk[4]["art"] == "bereit", sk and sk[4])
    ids = s.evaluate("""() => ['ue-obs-text', 'ue-obs-punkt', 'ue-twitch-zeile', 'ue-twitch-punkt', 'ue-twitch-text', 'ue-youtube-zeile', 'ue-youtube-punkt', 'ue-youtube-text',
      'ue-kick-zeile', 'ue-kick-punkt', 'ue-kick-text', 'ue-sitzung', 'ue-obs-neu'].filter(i => !document.querySelector('#ue-statusbereich #' + i))""")
    pruefe("Statusbereich: alle bisherigen Kennungen stecken im neuen Bereich", ids == [], ids)
    pruefe("Statusbereich: OBS-Pille ist eine .status-pille, Rundung 16 px am Bereich", s.evaluate("""() => !!document.querySelector('#ue-obs-punkt').closest('.status-pille')
      && getComputedStyle(document.querySelector('#ue-statusbereich')).borderTopLeftRadius === '16px'"""))
    pruefe("alle Plattformen gewählt: alle Karten sichtbar", all(s.is_visible(f'#ei-schritte > [data-schritt="{k}"]') for k in ("obs", "discord", "x", "meta", "twitch", "youtube", "kick", "stream", "an", "neu")))
    pruefe("alle Plattformen gewählt: kein Hinweis mehr, Tutorial mit Plan", not s.is_visible("#tf-ohne-antworten") and s.locator("#tf-tabs [role=tab]").count() > 0)
    karte(s, "obs")
    kf = '#ei-lb-inhalt [data-schritt="obs"] details.kurzfassung'
    pruefe("Kurzfassung der OBS-Anleitung da und zugeklappt (Karte offen, Tutorial sichtbar)", s.locator(kf).count() == 1 and s.get_attribute(kf, "open") is None
           and "WebSocket-Servereinstellungen" in s.text_content(kf))
    lb = s.evaluate("({lb: document.querySelector('#ei-lightbox').getBoundingClientRect().right, tf: document.querySelector('#tf').getBoundingClientRect().left})")
    pruefe("Lightbox deckt nur die Kartenfläche ab, Tutorial bleibt sichtbar", lb["lb"] <= lb["tf"] and s.is_visible("#tf"), lb)
    s.click("#ei-tutorial-knopf"); s.wait_for_selector("#tf-panel", state="detached"); s.wait_for_timeout(200)
    pruefe("0.21.1 Tutorial eingeklappt: Kurzfassung bleibt zugeklappt (Wunsch des Nutzers: immer zu)", s.get_attribute(kf, "open") is None)
    s.evaluate("tfMerken({zu: false})"); s.wait_for_selector("#tf-panel"); s.wait_for_timeout(200)
    pruefe("Tutorial wieder aufgeklappt (bei offener Karte): Kurzfassung wieder zu", s.get_attribute(kf, "open") is None)
    karte_zu(s); s.click("#ei-tutorial-knopf"); s.wait_for_selector("#tf-panel", state="detached"); karte(s, "obs")
    pruefe("0.21.1 Karte bei eingeklapptem Tutorial geöffnet: Kurzfassung zu", s.get_attribute(kf, "open") is None)
    karte_zu(s); s.click("#ei-tutorial-knopf"); s.wait_for_selector("#tf-panel"); karte(s, "obs")
    pruefe("alle Karten mit Anleitung haben eine Kurzfassung", s.evaluate("""() => ['obs', 'discord', 'x', 'meta', 'twitch', 'youtube', 'kick'].every(k =>
      document.querySelector(`[data-schritt="${k}"] details.kurzfassung > ol.anleitung`) && !document.querySelector(`[data-schritt="${k}"] > ol.anleitung`))"""))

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
    test_klicken(s, "discord")
    pruefe("Discord getestet", "getestet" in s.inner_text("#ei-discord-stand") and "Live-Bot" in s.inner_text("#ei-discord-ergebnis"),
           (s.inner_text("#ei-discord-stand"), s.inner_text("#ei-discord-ergebnis")))
    kd = s.evaluate("kartenInfo('discord', Z)")
    pruefe("Karten: Discord nach dem Test mit Webhook-Namen, noch nicht eingeschaltet → gelb (0.19.0)", kd["punkt"] == "warn" and any("Live-Bot" in z for z in kd["zeilen"])
           and kd["zeilen"][-1] == "Nicht eingeschaltet" and len(kd["zeilen"]) <= 2, kd)

    # X
    karte(s, "x")
    for k, v in X.items(): s.fill(f"#ei-x-{k}", v)
    s.click('[data-speichern="x"]'); s.wait_for_timeout(700)
    pruefe("X: alle vier Felder nach dem Speichern leer", all(s.input_value(f"#ei-x-{k}") == "" for k in X))
    test_klicken(s, "x")
    pruefe("X getestet mit @Name", "getestet" in s.inner_text("#ei-x-stand") and "@fxde84_test" in s.inner_text("#ei-x-ergebnis"),
           (s.inner_text("#ei-x-stand"), s.inner_text("#ei-x-ergebnis")))

    # Kanal
    karte(s, "stream")
    s.fill("#ei-kanal", "FXDE84"); s.fill('#ei-links input[data-link="twitch"]', "https://twitch.tv/fxde84")
    s.click("#ei-stream-speichern"); s.wait_for_timeout(2500)
    pruefe("alle Schritte erledigt: keine Zahl mehr am Menü", s.is_hidden("#ei-offen"))
    karte_zu(s); breit = s.evaluate(KARTEN_JS)
    karte(s, "stream"); s.fill("#ei-kanal", "K" * 100); s.click("#ei-stream-speichern"); s.wait_for_timeout(1500); karte_zu(s)
    lang = s.evaluate(KARTEN_JS); st = next(k for k in lang if k["k"] == "stream")
    pruefe("Karten: Kanalname mit 100 Zeichen – Karte gleich breit, nichts ragt heraus", "K" * 30 in s.inner_text('#ei-schritte > [data-schritt="stream"]')
      and [k["b"] for k in lang] == [k["b"] for k in breit] and st["sw"] <= st["cw"], (st, breit[:1]))
    karte(s, "stream"); s.fill("#ei-kanal", "FXDE84"); s.click("#ei-stream-speichern"); s.wait_for_timeout(1500)
    karte(s, "an")
    pruefe("Schalter jetzt aktivierbar", s.is_enabled('#ei-schalter [data-an="discord"]'))

    # Übersicht: Einschalten mit Rückfrage
    s.click('[data-seite="uebersicht"]'); s.wait_for_timeout(300)
    an8 = s.evaluate("""() => { const r = q => document.querySelector(q).getBoundingClientRect();
      return {sb: r('#ue-statusbereich'), pf: r('#ue-posten'), ns: r('#ue-ersatz'), ein: r('.ue-einleitung'),
        reihe: [...document.querySelectorAll('.ue-karten > .karte')].map(k => k.id), titel: document.querySelector('#ue-statusbereich h2').textContent,
        text: document.querySelector('#ue-einleitung-text').textContent}; }""")
    pruefe("Übersicht 0.16: drei Karten in der Reihenfolge Status – Posten – Ersatztitel", an8["reihe"] == ["ue-statusbereich", "ue-posten", "ue-ersatz"] and an8["titel"] == "Status", an8["reihe"])
    pruefe("Übersicht 0.16: nebeneinander auf gleicher Höhe (1280 px)", an8["sb"]["right"] <= an8["pf"]["left"] and an8["pf"]["right"] <= an8["ns"]["left"]
           and abs(an8["sb"]["top"] - an8["pf"]["top"]) <= 1 and abs(an8["pf"]["top"] - an8["ns"]["top"]) <= 1, an8)
    pruefe("Übersicht 0.16: kurzer Text über App und Übersicht oberhalb der Karten", an8["ein"]["bottom"] <= an8["sb"]["top"]
           and "FX OnAir Relay" in an8["text"] and "live" in an8["text"] and 120 <= len(an8["text"]) <= 400, an8["text"])
    zl = s.evaluate("""() => [...document.querySelectorAll('#ue-plattformen > [data-plattform]')].map(z => [z.dataset.plattform,
      !!z.querySelector('svg.symbol'), !!z.querySelector('input[data-an]'), !!z.querySelector('input[data-pause]'), !!z.querySelector('[data-zustand]')])""")
    pruefe("Übersicht: jede Plattformzeile mit Symbol, Schalter An und Pause, Zustand", len(zl) == 4 and all(all(z[1:]) for z in zl), zl)
    pruefe("Übersicht: YouTube-Bereich fehlt ohne Video-Erkennung", s.is_hidden("#ue-videos"))
    kb = s.evaluate("""() => { const b = document.querySelector('#ue-statusbereich'), o = document.querySelector('#ue-obs-zeile');
      return {art: b.dataset.art, hoch: b.getBoundingClientRect().height, text: document.querySelector('#ue-obs-text').offsetParent !== null, titel: o.title,
        sitzung: document.querySelector('#ue-sitzung').offsetParent !== null, neu: document.querySelector('#ue-obs-neu').offsetParent !== null,
        unter: document.querySelector('#ue-status-unter').offsetParent !== null}; }""")
    pl = s.evaluate("""() => [...document.querySelectorAll('#ue-statusbereich .status-pille')].filter(e => e.offsetParent).map(e => e.querySelector('b').textContent)""")
    pruefe("UI 0.12: ohne Einstiegsfragen alle Verbindungen – vier Quellen und vier Post-Plattformen", pl == ["OBS", "Twitch", "YouTube", "Kick", "Discord", "X", "Facebook", "Instagram"], pl)
    pruefe("UI 0.12: nicht eingerichtete Quelle grau mit „nicht eingerichtet“", "nicht eingerichtet" in (s.get_attribute("#ue-kick-zeile", "title") or "")
           and s.get_attribute("#ue-kick-punkt", "class").strip() == "punkt", s.get_attribute("#ue-kick-zeile", "title"))
    pruefe("UI 0.12: Post-Plattform-Pille mit Zustand im Tooltip", "Discord:" in (s.get_attribute('[data-pille="discord"]', "title") or ""))
    pruefe("Übersicht 0.16: Status-Karte „Bereit“ mit Untertitel und Zustandstext je Quelle, ohne Sitzung und „Neu verbinden“",
           kb["art"] == "bereit" and kb["text"] and "verbunden" in kb["titel"] and not kb["sitzung"] and not kb["neu"] and kb["unter"], kb)
    mi = s.evaluate("""() => { const r = q => document.querySelector(q).getBoundingClientRect();
      return {ns: r('#ue-ersatz'), pf: r('.ue-rechts'), vs: r('#ue-vorschau'), titel: document.querySelector('#ue-vorschau h2').textContent,
        ers: document.querySelector('#ue-ersatz h2').textContent}; }""")
    mi["sb"] = s.evaluate("() => document.querySelector('#ue-statusbereich').getBoundingClientRect().toJSON()")
    pruefe("Übersicht 0.16: die drei Karten gleich hoch und höher als früher (mind. 27rem)", abs(mi["ns"]["height"] - mi["pf"]["height"]) <= 1
           and abs(mi["sb"]["height"] - mi["pf"]["height"]) <= 1 and mi["pf"]["height"] >= 432, mi)
    pruefe("Übersicht 0.16: „Vorschau“ bleibt darunter, so breit wie die drei Karten", mi["titel"] == "Vorschau" and mi["vs"]["top"] >= max(mi["ns"]["bottom"], mi["pf"]["bottom"], mi["sb"]["bottom"])
           and abs(mi["vs"]["left"] - mi["sb"]["left"]) <= 1 and abs(mi["vs"]["right"] - mi["ns"]["right"]) <= 1, mi)
    pruefe("Übersicht 0.10.1: „Nächster Stream“ heißt jetzt „Titel und Kategorie (Ersatz)“", mi["ers"] == "Titel und Kategorie (Ersatz)", mi["ers"])
    s.set_viewport_size({"width": 1920, "height": 1080}); s.wait_for_timeout(300)
    gb = s.evaluate("""() => { const r = document.querySelector('.ue-karten').getBoundingClientRect(), h = document.querySelector('.haupt').getBoundingClientRect();
      return {breit: r.width, links: r.left - h.left, rechts: h.right - r.right}; }""")
    s.set_viewport_size({"width": 1280, "height": 900}); s.wait_for_timeout(300)
    pruefe("Übersicht 0.16: die Karten im Vollbild begrenzt breit (höchstens 1250 px) und mittig", gb["breit"] <= 1250 and abs(gb["links"] - gb["rechts"]) <= 20, gb)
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
    api("einstellungen_speichern", {"plattformen": {"x": {"varianten": ["Zweite X-Variante {titel}"]}}})
    netz_leeren(); s.click("#trocken-knopf"); s.wait_for_selector('[data-trocken="x"]')
    pruefe("Trockenlauf zeigt beide Texte", "Großer Icon-Stream" in s.inner_text('[data-trocken="discord"]') and "würde posten" in s.inner_text('[data-trocken="x"]'))
    pruefe("Trockenlauf sendet nichts", netz() == [], netz())
    pruefe("Vorschau: Hinweis auf weitere Textvariante bei X, nicht bei Discord", "1 weitere Variante" in s.inner_text('[data-trocken="x"]')
           and "weitere Variante" not in s.inner_text('[data-trocken="discord"]'), s.inner_text('[data-trocken="x"]'))
    pruefe("UI 0.12: Auswahl heißt „Ereignis“", s.inner_text('label[for="trocken-art"]') == "Ereignis")
    pruefe("UI 0.12: Trockenlauf im Plattform-Look – je Plattform ein nachgebauter Post mit Symbol", all(s.locator(f'[data-trocken="{p}"] .vorschau.{p}').count() == 1
           and s.locator(f'[data-trocken="{p}"] .trocken-kopf svg.symbol').count() == 1 for p in ("discord", "x", "facebook", "instagram")))
    pruefe("UI 0.12: Live ohne eigenes Bild – kein Beispielbild, Instagram warnt", s.locator("#trocken-ergebnis .vorschau-beispielbild").count() == 0
           and "Ohne Bild postet Instagram nicht" in s.inner_text('[data-trocken="instagram"]'))
    api("einstellungen_speichern", {"plattformen": {"x": {"varianten": []}}})
    tv = s.evaluate("""() => [...document.querySelectorAll('#trocken-ergebnis [data-trocken]')].map(e => Math.round(e.getBoundingClientRect().top))""")
    pruefe("Vorschau: Ergebnisse der Plattformen nebeneinander (erste zwei auf einer Höhe)", len(tv) >= 2 and tv[0] == tv[1], tv)

    # Vorlagen
    s.click('[data-seite="vorlagen"]'); s.wait_for_timeout(800)
    pruefe("Vorlagen: Discord-Vorlage geladen", "{kanal}" in s.input_value("#vo-text"))
    pruefe("Vorschau Discord gefüllt", "FXDE84 ist jetzt live" in s.inner_text("#vo-vorschau") and "Großer Icon-Stream" in s.inner_text("#vo-vorschau"))
    pruefe("Fett (**…**) in der Discord-Vorschau als <b>", s.locator("#vo-vorschau b").count() >= 1)
    if s.get_attribute("#vo-discord-extra", "open") is None: s.click("#vo-discord-extra > summary")
    pruefe("UI 0.12: Discord-Optionen – Karte aus, „nach dem Stream ändern“ aus mit Standardtext", not s.is_checked("#vo-karte") and not s.is_checked("#vo-ende-an")
           and "{kanal}" in s.input_value("#vo-ende-text") and s.is_disabled("#vo-ende-text"))
    s.check("#vo-karte"); s.wait_for_timeout(700)
    pruefe("UI 0.12: Karte in der Vorschau – Titel, Kategorie, Fußzeile", s.locator("#vo-vorschau .vorschau-karte").count() == 1
           and "Großer Icon-Stream" in s.inner_text("#vo-vorschau .vk-titel") and "Art" in s.inner_text("#vo-vorschau .vk-feld"), s.inner_text("#vo-vorschau"))
    s.check("#vo-ende-an"); s.fill("#vo-ende-text", "Vorbei: {titel} ({dauer})"); s.wait_for_timeout(800)
    pruefe("UI 0.12: Vorschau nach dem Stream mit Beispiel-Dauer, grau, ohne Ping", "Vorbei: Großer Icon-Stream (2 Std. 15 Min.)" in s.inner_text("#vo-ende-vorschau")
           and s.locator("#vo-ende-vorschau .vorschau-karte.ende").count() == 1 and s.locator("#vo-ende-vorschau .ping").count() == 0, s.inner_text("#vo-ende-vorschau"))
    s.click("#vo-speichern"); s.wait_for_timeout(700)
    dc = api("einstellungen")["plattformen"]["discord"]
    pruefe("UI 0.12: Karte und Text nach dem Stream gespeichert", dc["karte"] and dc["ende_aendern"] and dc["ende_text"] == "Vorbei: {titel} ({dauer})", dc)
    # 0.13.0: Embed-Editor
    pruefe("UI 0.13: Bereich heißt „Embed-Nachrichten“, Editor sichtbar bei Embed", "Embed-Nachrichten" in s.inner_text("#vo-discord-extra > summary") and s.is_visible("#vo-embed-bereich")
           and s.locator("#vo-embed .eb-embed").count() == 1 and s.inner_text("#vo-embed-tab-haupt") == "Live-Start" and s.is_visible('[data-embed="ende"]'))
    pruefe("UI 0.13: Standard-Design im Editor (Titel {titel}, Beschreibung {text}, Feld Kategorie, großes Bild = eigenes)", s.input_value("#vo-embed .eb-titel") == "{titel}"
           and s.input_value("#vo-embed .eb-beschreibung") == "{text}" and s.input_value("#vo-embed .eb-feld-name") == "Kategorie"
           and s.input_value('#vo-embed .eb-bildwahl.gross select') == "eigenes")
    s.fill("#vo-embed .eb-titel", "Mein {titel}"); s.fill("#vo-embed .eb-name", "{kanal} Bot"); s.wait_for_timeout(900)
    pruefe("UI 0.13: Titel und Absender sofort in der Vorschau (Platzhalter gefüllt)", "Mein Großer Icon-Stream" in s.inner_text("#vo-vorschau .vk-titel")
           and "FXDE84 Bot" in s.inner_text("#vo-vorschau .absender"), s.inner_text("#vo-vorschau"))
    pruefe("UI 0.13: Änderung im Editor = „nicht gespeichert“", "nicht gespeichert" in s.inner_text("#vo-meldung"))
    s.click("#vo-embed .eb-plus"); s.locator("#vo-embed .eb-feld-name").nth(1).fill("Kanal"); s.locator("#vo-embed .eb-feld-wert").nth(1).fill("{kanal}"); s.wait_for_timeout(900)
    pruefe("UI 0.13: neues Feld in der Vorschau", s.locator("#vo-vorschau .vk-feld").count() == 2 and "FXDE84" in s.locator("#vo-vorschau .vk-feld").nth(1).inner_text())
    s.select_option("#vo-embed .eb-bildwahl.mittel select", "url"); s.locator("#vo-embed .eb-bildwahl.mittel .eb-url").fill("https://example.org/{kanal}.png"); s.wait_for_timeout(900)
    pruefe("UI 0.13: Vorschaubild per Adresse – gekennzeichneter Platzhalter, keine Fremdanfrage", s.locator("#vo-vorschau .vk-thumb .vorschau-beispielbild.adresse").count() == 1
           and s.get_attribute("#vo-vorschau .vk-thumb .vorschau-beispielbild", "title") == "https://example.org/FXDE84.png")
    s.click("#eb-embed-neu"); s.locator("#vo-embed .eb-embed").nth(1).locator(".eb-beschreibung").fill("Zweites Embed"); s.wait_for_timeout(900)
    pruefe("UI 0.13: zweites Embed in Editor und Vorschau", s.locator("#vo-embed .eb-embed").count() == 2 and s.locator("#vo-vorschau .vorschau-karte").count() == 2)
    s.click("#eb-knopf-neu"); s.fill("#vo-embed .eb-knopf-text", "Zum Stream"); s.wait_for_timeout(900)
    pruefe("UI 0.13: Link-Button in der Vorschau", "Zum Stream" in s.inner_text("#vo-vorschau .vk-knoepfe"))
    s.locator("#vo-embed .eb-embed").nth(1).locator('[aria-label="Embed nach oben"]').click(); s.wait_for_timeout(900)
    pruefe("UI 0.13: Embed nach oben verschoben", s.locator("#vo-embed .eb-embed").nth(0).locator(".eb-beschreibung").input_value() == "Zweites Embed")
    s.locator("#vo-embed .eb-embed").nth(0).locator('[aria-label="Embed löschen"]').click(); s.wait_for_timeout(900)
    pruefe("UI 0.13: Embed gelöscht", s.locator("#vo-embed .eb-embed").count() == 1 and s.locator("#vo-vorschau .vorschau-karte").count() == 1)
    s.fill("#vo-embed .eb-titel", "t" * 300); s.wait_for_timeout(900)
    pruefe("UI 0.13: zu langer Titel – Hinweis", "Titel zu lang" in s.inner_text("#vo-embed-hinweise"))
    s.fill("#vo-embed .eb-titel", "Mein {titel}"); s.wait_for_timeout(400)
    s.click('[data-embed="ende"]'); s.wait_for_timeout(900)
    pruefe("UI 0.13: Reiter „Nach dem Stream“ – Kopie des Live-Designs, grau, Fußzeile „Stream beendet“", s.input_value("#vo-embed .eb-titel") == "Mein {titel}"
           and s.input_value("#vo-embed .eb-fuss-text") == "Stream beendet" and s.locator("#vo-embed .eb-knopf").count() == 0)
    s.fill("#vo-embed .eb-titel", "War live: {titel}"); s.wait_for_timeout(900)
    pruefe("UI 0.13: Vorschau nach dem Stream nutzt das eigene Design", "War live: Großer Icon-Stream" in s.inner_text("#vo-ende-vorschau"), s.inner_text("#vo-ende-vorschau"))
    s.click('[data-embed="haupt"]'); s.wait_for_timeout(500)
    pruefe("UI 0.13: zurück zum Live-Design, Eingaben erhalten", s.input_value("#vo-embed .eb-titel") == "Mein {titel}")
    s.click("#vo-speichern"); s.wait_for_timeout(800)
    dc = api("einstellungen")["plattformen"]["discord"]
    pruefe("UI 0.13: Designs gespeichert", dc["nachricht"]["embeds"][0]["titel"] == "Mein {titel}" and dc["nachricht"]["name"] == "{kanal} Bot"
           and dc["nachricht"]["knoepfe"][0]["text"] == "Zum Stream" and dc["ende_nachricht"]["embeds"][0]["titel"] == "War live: {titel}", dc.get("nachricht"))
    s.click("#vo-embed-standard"); s.wait_for_timeout(700)
    pruefe("UI 0.13: Standard-Design wiederherstellen", s.input_value("#vo-embed .eb-titel") == "{titel}" and "nicht gespeichert" in s.inner_text("#vo-meldung"))
    s.click("#vo-zuruecksetzen"); s.wait_for_timeout(900)
    pruefe("UI 0.13: Änderungen verwerfen lädt das gespeicherte Design", s.input_value("#vo-embed .eb-titel") == "Mein {titel}")
    s.click('[data-seite="uebersicht"]'); s.wait_for_timeout(300); s.select_option("#trocken-art", "live"); s.click("#trocken-knopf"); s.wait_for_timeout(1200)
    pruefe("UI 0.13: „So würde gepostet“ zeigt das Embed-Design", "Mein Großer Icon-Stream" in s.inner_text('[data-trocken="discord"]') and "Zum Stream" in s.inner_text('[data-trocken="discord"]'))
    api("einstellungen_speichern", {"plattformen": {"discord": {"nachricht": None, "ende_nachricht": None}}})
    s.click('[data-seite="vorlagen"]'); s.wait_for_timeout(500)
    api("einstellungen_speichern", {"plattformen": {"discord": {"karte": False, "ende_aendern": False}}})
    s.click('.reiter-knopf[data-vorlage="x"]'); s.wait_for_timeout(300); s.click('.reiter-knopf[data-vorlage="discord"]'); s.wait_for_timeout(600)
    pruefe("Vorlagen 0.11: Platzhalter stecken im Menü (zu)", s.is_hidden("#vo-ph-menue") and s.locator("#vo-ph-menue [data-ph]").count() >= 9)
    s.fill("#vo-text", "Jetzt live: "); s.click("#vo-ph-knopf"); s.click('[data-ph="titel"]'); s.wait_for_timeout(600)
    pruefe("Vorlagen 0.11: Menü schließt nach der Wahl", s.is_hidden("#vo-ph-menue"))
    pruefe("Vorlagen 0.11: Reiter mit Symbol, Punkt bei ungespeicherter Änderung", s.locator(".reiter-knopf svg.symbol").count() == 4
           and "ungespeichert" in s.get_attribute('.reiter-knopf[data-vorlage="discord"]', "class"))
    pruefe("Platzhalter-Knopf fügt {titel} ein", s.input_value("#vo-text") == "Jetzt live: {titel}", s.input_value("#vo-text"))
    pruefe("Vorschau folgt dem ungespeicherten Text", "Jetzt live: Großer Icon-Stream" in s.inner_text("#vo-vorschau"))
    pruefe("„nicht gespeichert“ angezeigt", "nicht gespeichert" in s.inner_text("#vo-meldung"))
    s.click('.reiter-knopf[data-vorlage="x"]'); s.wait_for_selector("#dialog:not([hidden])")
    pruefe("Reiterwechsel mit ungespeichertem Text fragt nach", "nicht gespeichert" in s.inner_text("#dl-text"))
    s.click("#dl-nein"); s.click("#vo-speichern"); s.wait_for_timeout(500)
    pruefe("Vorlage gespeichert", api("einstellungen")["plattformen"]["discord"]["text"] == "Jetzt live: {titel}")
    pruefe("Vorlagen 0.11: nach dem Speichern kein Punkt mehr", "ungespeichert" not in s.get_attribute('.reiter-knopf[data-vorlage="discord"]', "class"))
    s.fill("#vo-text", "Hi {titel} {tittel}"); s.wait_for_timeout(200)
    pruefe("Vorlagen 0.11: Platzhalter im Textfeld farbig, unbekannte gelb", s.inner_text("#vo-hervor mark.ph") == "{titel}" and s.inner_text("#vo-hervor mark.fremd") == "{tittel}")
    s.fill("#vo-text", "hallo welt"); s.evaluate("document.querySelector('#vo-text').setSelectionRange(0, 5)"); s.click('[data-format="fett"]')
    pruefe("Vorlagen 0.11: Knopf B macht die Markierung fett", s.input_value("#vo-text") == "**hallo** welt", s.input_value("#vo-text"))
    s.fill("#vo-text", "abc"); s.focus("#vo-text"); s.keyboard.press("Control+a"); s.keyboard.press("Control+i")
    pruefe("Vorlagen 0.11: Strg+I macht kursiv", s.input_value("#vo-text") == "*abc*", s.input_value("#vo-text"))
    s.click("#vo-variante-neu"); s.wait_for_timeout(200)
    pruefe("Vorlagen 0.11: „+ Variante“ öffnet eine leere Variante 2", s.locator("#vo-varianten [data-variante]").count() == 2 and s.input_value("#vo-text") == ""
           and "aktiv" in s.get_attribute('#vo-varianten [data-variante="2"]', "class"))
    s.fill("#vo-text", "Zweite {titel}"); s.click('#vo-varianten [data-variante="1"]'); s.wait_for_timeout(200)
    pruefe("Vorlagen 0.11: Variante 1 behält ihren (ungespeicherten) Text", s.input_value("#vo-text") == "*abc*")
    s.fill("#vo-text", "Jetzt live: {titel}"); s.click("#vo-speichern"); s.wait_for_timeout(600)
    pruefe("Vorlagen 0.11: zwei Varianten gespeichert", api("einstellungen")["plattformen"]["discord"]["text"] == "Jetzt live: {titel}"
           and api("einstellungen")["plattformen"]["discord"]["varianten"] == ["Zweite {titel}"], api("einstellungen")["plattformen"]["discord"])
    for _ in range(3): s.click("#vo-variante-neu"); s.fill("#vo-text", "mehr")
    pruefe("Vorlagen 0.11: höchstens 5 Varianten („+ Variante“ verschwindet)", s.locator("#vo-varianten [data-variante]").count() == 5 and s.is_hidden("#vo-variante-neu"))
    s.click("#vo-zuruecksetzen"); s.wait_for_timeout(300)
    pruefe("Vorlagen 0.11: Verwerfen stellt die gespeicherten zwei Varianten wieder her", s.locator("#vo-varianten [data-variante]").count() == 2)
    s.click('#vo-varianten [data-variante="2"]'); s.click("#vo-variante-weg"); s.wait_for_selector("#dialog:not([hidden])"); s.click("#dl-ja"); s.wait_for_timeout(200)
    s.click("#vo-speichern"); s.wait_for_timeout(600)
    pruefe("Vorlagen 0.11: Variante gelöscht und gespeichert", api("einstellungen")["plattformen"]["discord"]["varianten"] == [] and s.locator("#vo-varianten [data-variante]").count() == 1)
    # Emoji-Auswahl
    s.fill("#vo-text", "Hallo "); s.click("#vo-emoji-knopf"); s.wait_for_selector("#emoji-auswahl:not([hidden]) .emoji-knopf", timeout=5000)
    s.fill("#emoji-suche", "feuer"); s.wait_for_timeout(200)
    pruefe("Emoji: Suche „feuer“ zeigt 🔥 zuerst, alle Knöpfe mit deutschem Namen", s.get_attribute("#emoji-auswahl .emoji-knopf", "data-emoji") == "🔥"
           and s.evaluate("[...document.querySelectorAll('#emoji-auswahl .emoji-knopf')].every(k => k.getAttribute('aria-label'))"))
    s.click("#emoji-auswahl .emoji-knopf")
    pruefe("Emoji: Klick fügt an der Schreibmarke ein, Auswahl bleibt offen", s.input_value("#vo-text") == "Hallo 🔥" and s.is_visible("#emoji-auswahl"), s.input_value("#vo-text"))
    zweit = s.evaluate("document.querySelectorAll('#emoji-auswahl .emoji-knopf')[1].dataset.emoji")
    s.focus("#emoji-auswahl .emoji-knopf"); s.keyboard.press("ArrowRight"); s.keyboard.press("Enter")
    pruefe("Emoji: Pfeil rechts + Enter fügt das nächste Emoji ein", s.input_value("#vo-text") == "Hallo 🔥" + zweit, s.input_value("#vo-text"))
    s.keyboard.press("Escape"); s.wait_for_timeout(200)
    pruefe("Emoji: Esc schließt die Auswahl", s.is_hidden("#emoji-auswahl"))
    s.wait_for_timeout(600)
    pruefe("Emoji: zuletzt benutzt gespeichert", api("einstellungen")["emoji"]["zuletzt"][:2] == [zweit, "🔥"], api("einstellungen")["emoji"]["zuletzt"][:3])
    s.click("#vo-emoji-knopf"); s.wait_for_selector("#emoji-auswahl:not([hidden]) .emoji-knopf")
    pruefe("Emoji: beim Öffnen zuerst „Zuletzt benutzt“", "aktiv" in (s.get_attribute('#emoji-auswahl [data-gruppe="zuletzt"]', "class") or "")
           and s.get_attribute("#emoji-auswahl .emoji-knopf", "data-emoji") == zweit)
    s.click('#emoji-haut [data-haut="3"]'); s.fill("#emoji-suche", "erhobene Hand"); s.wait_for_timeout(300)
    pruefe("Emoji: Hautfarbe 3 – ✋ erscheint als ✋🏽", s.get_attribute("#emoji-auswahl .emoji-knopf", "data-emoji") == "✋🏽", s.get_attribute("#emoji-auswahl .emoji-knopf", "data-emoji"))
    s.keyboard.press("Escape"); s.wait_for_timeout(600)
    pruefe("Emoji: Hautfarbe gemerkt", api("einstellungen")["emoji"]["hautfarbe"] == 3)
    # Discord-Vorschau mit Formatierung
    s.fill("#vo-text", "*k* __u__ ~~d~~ ||s||\n> z"); s.wait_for_timeout(700)
    pruefe("Discord-Vorschau: kursiv, unterstrichen, durchgestrichen, Spoiler, Zitat", all(s.locator(f"#vo-vorschau {q}").count() >= 1 for q in ("i", "u", "s", ".spoiler", "blockquote")),
           s.inner_html("#vo-vorschau")[:300])
    # In andere Plattform kopieren
    s.click("#vo-zuruecksetzen"); s.wait_for_timeout(300); dtext = s.input_value("#vo-text")
    s.click("#vo-kopieren-knopf")
    pruefe("Kopieren: Menü mit den drei anderen Plattformen", s.locator("#vo-kopieren-menue [data-kopieren]").count() == 3 and s.locator('#vo-kopieren-menue [data-kopieren="discord"]').count() == 0)
    s.click('#vo-kopieren-menue [data-kopieren="x"]'); s.wait_for_selector("#dialog:not([hidden])"); s.click("#dl-ja"); s.wait_for_timeout(300)
    pruefe("Kopieren: X-Reiter bekommt den Punkt (ungespeichert)", "ungespeichert" in s.get_attribute('.reiter-knopf[data-vorlage="x"]', "class"))
    s.click('.reiter-knopf[data-vorlage="x"]'); s.wait_for_timeout(700)
    pruefe("Kopieren: auf X steht jetzt der Discord-Text", s.input_value("#vo-text") == dtext, s.input_value("#vo-text"))
    s.fill("#vo-text", "🔥"); s.wait_for_timeout(700)
    pruefe("X zählt ein Emoji doppelt", s.inner_text("#vo-zaehler").startswith("2 / 280"), s.inner_text("#vo-zaehler"))
    s.click("#vo-zuruecksetzen"); s.click('.reiter-knopf[data-vorlage="discord"]'); s.wait_for_timeout(600)
    s.fill("#vo-text", "\n".join(f"Zeile {i} {{titel}}" for i in range(40))); s.wait_for_timeout(200)
    sc = s.evaluate("(() => { const t = document.querySelector('#vo-text'); t.scrollTop = t.scrollHeight; t.dispatchEvent(new Event('scroll')); return [t.scrollTop, document.querySelector('#vo-hervor').scrollTop]; })()")
    pruefe("Vorlagen 0.11: langer Text – farbige Ebene scrollt mit", sc[0] > 0 and sc[0] == sc[1], sc)
    s.click("#vo-zuruecksetzen"); s.wait_for_timeout(300)
    s.set_viewport_size({"width": 1920, "height": 1080}); s.wait_for_timeout(300)
    vb = s.evaluate("document.querySelector('#s-vorlagen').getBoundingClientRect().width")
    s.set_viewport_size({"width": 1280, "height": 900}); s.wait_for_timeout(300)
    pruefe("Vorlagen 0.11: im Vollbild höchstens 1200 px breit", vb <= 1200, vb)
    s.click('.reiter-knopf[data-vorlage="x"]'); s.wait_for_timeout(800)
    pruefe("X-Reiter: Discord-Kasten ausgeblendet", s.is_hidden("#vo-discord-extra"))
    pruefe("Vorlagen 0.11: Formatierung bei X ausgegraut", s.locator('[data-format]').count() == 6 and s.locator('[data-format]:disabled').count() == 6
           and "keine Formatierung" in (s.get_attribute('[data-format="fett"]', "title") or ""))
    s.fill("#vo-text", "a" * 260); s.wait_for_timeout(700); b1 = s.get_attribute("#vo-balken", "class")
    s.fill("#vo-text", "a" * 300); s.wait_for_timeout(700); b2 = s.get_attribute("#vo-balken", "class")
    pruefe("Vorlagen 0.11: Zeichenbalken X gelb ab 90 %, rot über 280", "warn" in b1 and "zu-lang" in b2, (b1, b2))
    s.click("#vo-zuruecksetzen"); s.wait_for_timeout(700)
    pruefe("X: Zähler und Kosten", "/ 280 Zeichen" in s.inner_text("#vo-zaehler") and "0,200 $" in s.inner_text("#vo-hinweise"), s.inner_text("#vo-hinweise"))
    s.fill("#vo-text", "x " * 200 + "https://twitch.tv/fxde84"); s.wait_for_timeout(700)
    pruefe("X: zu langer Text -> Hinweis „gekürzt“", "gekürzt" in s.inner_text("#vo-hinweise"))
    s.click("#vo-zuruecksetzen"); s.wait_for_timeout(500)
    # Bild wählen
    import io
    from PIL import Image
    pfad = AUS / "test.png"; Image.new("RGB", (120, 80), (200, 0, 0)).save(pfad)
    s.click("#vo-bild-kasten > summary")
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
    pruefe("Statusbereich im Live-Zustand: „Du bist live“", s.get_attribute("#ue-statusbereich", "data-art") == "live" and "Du bist live" in s.inner_text("#ue-statusbereich")
           and s.locator("#ue-statusbereich [data-post]").count() >= 1 and s.locator("#ue-statusbereich #ue-status").count() == 1, s.inner_text("#ue-statusbereich"))
    obs("stop"); s.wait_for_timeout(2500)
    pruefe("nach dem Ende: „nicht live“", s.inner_text("#live-marke").lower() == "nicht live")
    pruefe("Statusbereich nach dem Ende: „Bereit“", s.get_attribute("#ue-statusbereich", "data-art") == "bereit" and "Bereit" in s.inner_text("#ue-status-titel"))
    lp = s.evaluate("""() => { const z = document.querySelector('#ue-twitch-zeile'), b = document.querySelector('#ue-statusbereich');
      z.hidden = false; document.querySelector('#ue-twitch-text').textContent = 'T'.repeat(100);
      const r = z.getBoundingClientRect(), rb = b.getBoundingClientRect(); const e = {sw: b.scrollWidth, cw: b.clientWidth, rechts: r.right, rand: rb.right, quer: document.documentElement.scrollWidth};
      z.hidden = true; return e; }""")
    pruefe("Statusbereich: Pille mit 100 Zeichen sprengt den Bereich nicht", lp["sw"] <= lp["cw"] and lp["rechts"] <= lp["rand"] and lp["quer"] <= 1280, lp)
    # Live mit Fehlern: X ohne Guthaben (Fehler → „Jetzt posten“), Discord 500 (unklar → „ist angekommen“ / „fehlt“)
    api("einstellungen_speichern", {"neustart_fenster": 0}); time.sleep(1.1); schalter("x-402"); schalter("discord-500"); obs("start")
    s.wait_for_selector('#ue-statusbereich [data-post="discord"] button:has-text("fehlt")', timeout=15000); s.wait_for_timeout(500)
    schalter("x-402", False); schalter("discord-500", False)
    kn = s.evaluate("""() => ['ist angekommen', 'fehlt'].map(t => [...document.querySelectorAll('#ue-statusbereich [data-post="discord"] button')].find(b => b.textContent === t))
      .concat([document.querySelector('#ue-statusbereich [data-jetzt="x"]')]).map(b => { if (!b) return null; b.scrollIntoView(); const r = b.getBoundingClientRect();
        const oben = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2); return !b.disabled && r.width > 0 && (oben === b || b.contains(oben)); })""")
    pruefe("Live mit unklarem Post: „ist angekommen“, „fehlt“ und „Jetzt posten“ sichtbar und klickbar", kn == [True, True, True], kn)
    s.click('#ue-statusbereich [data-jetzt="x"]'); s.wait_for_selector("#dialog:not([hidden])"); s.click("#dl-nein")
    s.click('#ue-statusbereich [data-post="discord"] button:has-text("fehlt")'); s.wait_for_timeout(1200)
    pruefe("… „fehlt“ markiert den Discord-Post als Fehler", api("zustand")["sitzung"]["posts"]["discord"]["s"] == "fehler")
    obs("stop"); s.wait_for_timeout(2500); api("einstellungen_speichern", {"neustart_fenster": 20})

    # Protokoll, Verlauf, Einstellungen
    pruefe("Zahl neuer Protokollzeilen am Menü", s.is_visible("#pr-neu"))
    s.click('[data-seite="protokoll"]'); s.wait_for_timeout(500)
    pruefe("Protokoll zeigt Posts", "Discord: gepostet" in s.inner_text("#pr-inhalt") and s.is_hidden("#pr-neu"))
    s.check("#pr-nur-fehler"); pruefe("Filter blendet Info-Zeilen aus", s.locator('#pr-inhalt div[data-art="info"]:visible').count() == 0); s.uncheck("#pr-nur-fehler")
    # 0.12.0: Protokoll und Verlauf hinter einem Knopf, zwei Reiter
    pruefe("nur noch ein Menüknopf für Protokoll und Verlauf", s.locator('[data-seite="verlauf"]').count() == 0 and s.locator('#s-verlauf').count() == 0)
    pruefe("Reiter Protokoll aktiv, Verlauf verborgen", "aktiv" in (s.get_attribute('[data-pr="protokoll"]', "class") or "") and s.is_hidden("#pr-teil-verlauf") and s.is_visible("#pr-teil-protokoll"))
    pruefe("Reiter mit Rollen für Bildschirmleser", s.get_attribute('[data-pr="verlauf"]', "role") == "tab" and s.get_attribute('[data-pr="protokoll"]', "aria-selected") == "true")
    s.click('[data-pr="verlauf"]'); s.wait_for_timeout(500)
    pruefe("Reiter Verlauf zeigt Live-Start und Posts", s.is_visible("#vl-inhalt") and s.is_hidden("#pr-teil-protokoll")
           and "Live-Start" in s.inner_text("#vl-inhalt") and "X: gepostet" in s.inner_text("#vl-inhalt"))
    pruefe("… Filter und Ordner-Knopf nur beim Protokoll", s.is_hidden("#pr-ordner") and s.is_hidden("#pr-nur-fehler"))
    pruefe("… Menüknopf bleibt markiert", "aktiv" in (s.get_attribute('[data-seite="protokoll"]', "class") or ""))
    s.click('[data-seite="uebersicht"]'); s.wait_for_timeout(200); s.click("#protokoll-leiste"); s.wait_for_timeout(300)
    pruefe("Leiste unten öffnet den Reiter Protokoll", s.is_visible("#pr-teil-protokoll") and s.is_hidden("#pr-teil-verlauf"))
    s.click('[data-pr="verlauf"]'); s.wait_for_timeout(200); s.click('[data-seite="protokoll"]'); s.wait_for_timeout(300)
    pruefe("Menüknopf merkt sich den zuletzt gewählten Reiter nicht – öffnet das Protokoll", s.is_visible("#pr-teil-protokoll"))
    s.click('[data-seite="einstellungen"]'); s.wait_for_timeout(500)
    pruefe("Einstellungen geladen", s.input_value("#es-wartezeit") == "2" and "Version" in s.inner_text("#es-info"))
    s.fill("#es-wartezeit", "-5"); s.click("#es-speichern"); s.wait_for_timeout(400)
    pruefe("ungültige Wartezeit: Fehlermeldung", "erlaubt" in s.inner_text("#es-meldung"))
    s.fill("#es-wartezeit", "90"); s.check("#es-autostart"); s.click("#es-speichern"); s.wait_for_timeout(600)
    pruefe("Einstellungen gespeichert, Autostart an", api("einstellungen")["wartezeit"] == 90 and api("zustand")["autostart"])
    ek = s.evaluate("""() => [...document.querySelectorAll('#s-einstellungen .raster > .karte')].map(e => { const r = e.getBoundingClientRect(); return [Math.round(r.left), Math.round(r.top)]; })""")
    pruefe("UI 0.12: Einstellungen – Karten untereinander", len(ek) == 3 and len({x for x, _ in ek}) == 1 and ek[0][1] < ek[1][1] < ek[2][1], ek)
    mi = s.evaluate("""() => { const r = document.querySelector('#s-einstellungen .raster').getBoundingClientRect(), h = document.querySelector('main.haupt').getBoundingClientRect();
      return [r.left - h.left, h.right - r.right]; }""")
    pruefe("UI 0.13: Einstellungen mittig", abs(mi[0] - mi[1]) <= 24, mi)
    pruefe("UI 0.13: Navigation – Standard oben, Auswahl in den Einstellungen", s.input_value("#es-navigation") == "oben" and s.is_hidden("#seitenleiste")
           and s.locator("header.kopf .nav").count() == 1)
    s.select_option("#es-navigation", "seite"); s.click("#es-speichern"); s.wait_for_timeout(600)
    sl = s.evaluate("""() => { const kn = [...document.querySelectorAll('#seitenleiste .nav-knopf')].map(k => k.getBoundingClientRect());
      return {n: kn.length, untereinander: kn.every((r, i) => i === 0 || r.top > kn[i - 1].top), symbole: document.querySelectorAll('#seitenleiste .nav-knopf svg.symbol').length,
        breite: document.querySelector('#seitenleiste').getBoundingClientRect().width, imKopf: document.querySelectorAll('header.kopf .nav').length}; }""")
    pruefe("UI 0.13: Seitenleiste – fünf Seiten untereinander mit Symbol, nicht mehr im Kopf", sl["n"] == 5 and sl["untereinander"] and sl["symbole"] == 5 and sl["imKopf"] == 0 and sl["breite"] > 140, sl)
    pruefe("UI 0.13: gespeichert", api("einstellungen")["fenster"]["navigation"] == "seite")
    # 0.16.0: Seitennavigation ohne Kopfband – Logo oben, Live-Zustand und Version unten in der Seitenleiste
    sk = s.evaluate("""() => { const sl = document.querySelector('#seitenleiste'), r = q => document.querySelector(q).getBoundingClientRect(),
        nav = [...sl.querySelectorAll('.nav-knopf')].map(k => k.getBoundingClientRect());
      return {kopf: document.querySelector('header.kopf').offsetParent !== null, kopfHoch: document.querySelector('header.kopf').offsetHeight,
        logo: !!sl.querySelector('.marke .logo-dunkel') && sl.querySelector('.marke .logo-dunkel').offsetParent !== null,
        live: sl.contains(document.querySelector('#live-marke')) && document.querySelector('#live-marke').offsetParent !== null,
        version: sl.contains(document.querySelector('#kopf-version')) && document.querySelector('#kopf-version').offsetParent !== null,
        versionText: document.querySelector('#kopf-version-text').textContent, logoOben: r('#seitenleiste .marke').bottom <= nav[0].top,
        untenLive: r('#live-marke').top >= nav[nav.length - 1].bottom, hauptOben: r('main.haupt').top}; }""")
    pruefe("UI 0.16: Seitennavigation ohne Kopfband", not sk["kopf"] and sk["kopfHoch"] == 0 and sk["hauptOben"] <= 1, sk)
    pruefe("UI 0.16: Logo oben in der Seitenleiste", sk["logo"] and sk["logoOben"], sk)
    pruefe("UI 0.16: Live-Zustand und Version unten in der Seitenleiste", sk["live"] and sk["version"] and sk["untenLive"] and sk["versionText"].startswith("v0."), sk)
    s.click("#kopf-version"); s.wait_for_timeout(400)
    pruefe("UI 0.16: Version in der Seitenleiste öffnet „Versionen“", s.is_visible("#versionen")); s.click("#vs-x"); s.wait_for_timeout(300)
    s.click('#seitenleiste [data-seite="vorlagen"]'); s.wait_for_timeout(300)
    pruefe("UI 0.13: Seitenleiste wechselt die Seite", s.is_visible("#s-vorlagen") and "aktiv" in s.get_attribute('#seitenleiste [data-seite="vorlagen"]', "class"))
    s.click("#seite-klappen"); s.wait_for_timeout(400)
    zu = s.evaluate("""() => ({breite: document.querySelector('#seitenleiste').getBoundingClientRect().width,
      namen: [...document.querySelectorAll('#seitenleiste .nav-name')].filter(e => e.offsetParent).length,
      titel: document.querySelector('#seitenleiste [data-seite="vorlagen"]').title})""")
    pruefe("UI 0.13: eingeklappt nur Symbole (Name als Tooltip), gemerkt", zu["breite"] < 80 and zu["namen"] == 0 and zu["titel"] == "Vorlagen"
           and api("einstellungen")["fenster"]["seite_zu"] is True, zu)
    s.reload(); s.wait_for_timeout(1500); popup_zu(s)
    pruefe("UI 0.13: nach Neuladen weiter seitlich und eingeklappt", s.is_visible("#seitenleiste") and "zu" in (s.get_attribute("#seitenleiste", "class") or ""))
    zk = s.evaluate("""() => { const sl = document.querySelector('#seitenleiste'), lm = document.querySelector('#live-marke').getBoundingClientRect();
      return {zeichen: [...sl.querySelectorAll('.logo-zeichen')].filter(e => e.offsetParent).length, logo: [...sl.querySelectorAll('.logo')].filter(e => e.offsetParent).length,
        live: [lm.width, lm.height], liveTitel: document.querySelector('#live-marke').title, version: document.querySelector('#kopf-version').offsetParent !== null,
        kopf: document.querySelector('header.kopf').offsetParent !== null}; }""")
    pruefe("UI 0.16: eingeklappt – Logo-Zeichen, Live-Zustand als Punkt (Text im Tooltip), Version sichtbar, kein Kopfband",
           zk["zeichen"] == 1 and zk["logo"] == 0 and max(zk["live"]) <= 24 and zk["liveTitel"].startswith("Live-Erkennung:") and zk["version"] and not zk["kopf"], zk)
    s.click("#seite-klappen"); s.wait_for_timeout(300)
    pruefe("UI 0.13: wieder aufgeklappt", api("einstellungen")["fenster"]["seite_zu"] is False)
    s.click('#seitenleiste [data-seite="einstellungen"]'); s.wait_for_timeout(400)
    s.select_option("#es-navigation", "oben"); s.click("#es-speichern"); s.wait_for_timeout(600)
    pruefe("UI 0.13: zurück nach oben", s.is_hidden("#seitenleiste") and s.locator("header.kopf .nav .nav-knopf").count() == 5)
    pruefe("UI 0.16: oben wieder mit Kopfband – Logo, Version und Live-Zustand im Kopf", s.is_visible("header.kopf") and s.locator("header.kopf .marke").count() == 1
           and s.locator("header.kopf #kopf-version").count() == 1 and s.locator("header.kopf #live-marke").count() == 1
           and s.evaluate("() => [...document.querySelector('header.kopf').children].map(e => e.className.split(' ')[0])") == ["marke", "nav", "version-knopf", "live-marke"])
    # 0.14.0: Erscheinungsbild hell/dunkel; „wie Windows“ folgt dem System (Playwright: emulate_media)
    def modus(seite): return seite.evaluate("""() => ({m: document.documentElement.dataset.modus, bg: getComputedStyle(document.body).backgroundColor,
      dunkel: document.querySelector('.logo-dunkel').offsetParent !== null, hell: document.querySelector('.logo-hell').offsetParent !== null})""")
    s.emulate_media(color_scheme="dark"); s.wait_for_timeout(200)
    pruefe("UI 0.14: Erscheinungsbild – Standard „wie Windows“", s.input_value("#es-thema") == "system" and api("einstellungen")["fenster"]["thema"] == "system")
    m = modus(s); pruefe("UI 0.14: Windows dunkel → dunkel (Graphit #101417), Logo für dunkel", m == {"m": "dunkel", "bg": "rgb(16, 20, 23)", "dunkel": True, "hell": False}, m)
    s.emulate_media(color_scheme="light"); s.wait_for_timeout(300)
    m = modus(s); pruefe("UI 0.14: Windows stellt auf hell um → App folgt sofort (Grauweiß #F2F6F5), Logo für hell", m == {"m": "hell", "bg": "rgb(242, 246, 245)", "dunkel": False, "hell": True}, m)
    s.select_option("#es-thema", "dunkel"); s.click("#es-speichern"); s.wait_for_timeout(600)
    m = modus(s); pruefe("UI 0.14: „dunkel“ gewählt → dunkel, obwohl Windows hell ist; gespeichert", m["m"] == "dunkel" and api("einstellungen")["fenster"]["thema"] == "dunkel", m)
    s.reload(); s.wait_for_timeout(1500); popup_zu(s)
    pruefe("UI 0.14: nach Neuladen weiter dunkel", modus(s)["m"] == "dunkel")
    s.click('[data-seite="einstellungen"]'); s.wait_for_timeout(400)
    s.select_option("#es-thema", "hell"); s.click("#es-speichern"); s.wait_for_timeout(600); s.emulate_media(color_scheme="dark"); s.wait_for_timeout(300)
    pruefe("UI 0.14: „hell“ gewählt → bleibt hell, auch wenn Windows dunkel wird", modus(s)["m"] == "hell")
    pruefe("UI 0.14: aktive Navigation in der Auswahlfarbe (hell: Mint #DAF3EF, Text Petrol)", s.evaluate("""() => { const k = getComputedStyle(document.querySelector('header .nav-knopf.aktiv'));
      return [k.backgroundColor, k.color]; }""") == ["rgb(218, 243, 239)", "rgb(7, 102, 93)"])
    pruefe("UI 0.14: ungültiges Erscheinungsbild abgelehnt", "Erscheinungsbild" in (api_fehler("einstellungen_speichern", {"fenster": {"thema": "lila"}}) or ""))
    s.select_option("#es-thema", "system"); s.click("#es-speichern"); s.wait_for_timeout(600)
    pruefe("UI 0.14: zurück auf „wie Windows“ → dunkel", modus(s)["m"] == "dunkel" and api("einstellungen")["fenster"]["thema"] == "system")
    pruefe("UI 0.14: Kopf zeigt das Logo „FX OnAir Relay“, Fenstertitel neu", s.get_attribute(".logo-dunkel", "alt") == "FX OnAir Relay" and s.title().startswith("FX OnAir Relay"))
    pruefe("UI 0.12: Benachrichtigung – Standard: bei Fehlern an, bei Erfolg aus", s.is_checked("#es-bn-fehler") and not s.is_checked("#es-bn-erfolg"))
    s.check("#es-bn-erfolg"); s.click("#es-speichern"); s.wait_for_timeout(600)
    pruefe("UI 0.12: Benachrichtigung „auch bei Erfolg“ gespeichert", api("einstellungen")["benachrichtigung"] == {"fehler": True, "erfolg": True})
    api("einstellungen_speichern", {"benachrichtigung": {"erfolg": False}})
    s.click('[data-seite="uebersicht"]'); s.wait_for_timeout(300)
    pf = s.evaluate("""() => { Z = {...Z, anzeigen: {quellen: ['obs', 'twitch'], plattformen: ['discord']}}; uebersicht();
      return {pillen: [...document.querySelectorAll('#ue-statusbereich .status-pille')].filter(e => e.offsetParent).map(e => e.querySelector('b').textContent),
              zeilen: [...document.querySelectorAll('#ue-plattformen [data-plattform]')].map(e => e.dataset.plattform)}; }""")
    pruefe("UI 0.12: nur gewählte Verbindungen – Pillen und Plattformzeilen folgen „anzeigen“", pf == {"pillen": ["OBS", "Twitch", "Discord"], "zeilen": ["discord"]}, pf)
    s.click('[data-seite="einstellungen"]'); s.wait_for_timeout(500)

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
    s2 = b.new_page(viewport={"width": 1280, "height": 900}); f2 = []
    s2.on("pageerror", lambda e: f2.append(str(e))); s2.route("**/fonts/**", lambda r: r.abort())
    s2.goto(URL); s2.wait_for_timeout(1200)
    pruefe("Ohne Schriftdatei: Seite bleibt bedienbar, kein Skriptfehler", s2.is_visible(".kopf") and not f2, f2)
    s2.close()
    s4 = b.new_page(viewport={"width": 1280, "height": 900}); f4 = []
    s4.on("pageerror", lambda e: f4.append(str(e))); s4.route("**/emoji-de.json", lambda r: r.abort())
    s4.goto(URL); s4.wait_for_timeout(1200); popup_zu(s4); s4.click('[data-seite="vorlagen"]'); s4.wait_for_timeout(800)
    s4.click("#vo-emoji-knopf"); s4.wait_for_selector("#emoji-fehler:not([hidden])", timeout=5000)
    s4.keyboard.press("Escape"); s4.fill("#vo-text", "weiter tippen geht")
    pruefe("Emoji-Datei lädt nicht: Meldung, kein Skriptfehler, Tippen geht weiter", not f4 and s4.input_value("#vo-text") == "weiter tippen geht", f4)
    s4.close()
    s3 = b.new_page(viewport={"width": 900, "height": 600}); s3.goto(URL); s3.wait_for_timeout(1200); popup_zu(s3)
    kz = s3.evaluate("""() => { const m = document.querySelector('.marke').getBoundingClientRect(), kn = [...document.querySelectorAll('header .nav-knopf')].map(k => k.getBoundingClientRect());
      return {unter: kn.every(r => r.top >= m.bottom - 1), eineZeile: new Set(kn.map(r => Math.round(r.top))).size === 1}; }""")
    pruefe("UI 0.13: schmales Fenster – Navigation in eigener Zeile unter dem Titel, in einer Reihe", kz["unter"] and kz["eineZeile"], kz)
    k3 = s3.evaluate("""() => { document.querySelector('#live-marke').textContent = 'OBS nicht verbunden';
      return {hoch: document.querySelector('.kopf').offsetHeight, quer: document.documentElement.scrollWidth}; }""")
    pruefe("Fenster 900×600: Kopf zweizeilig (Titel, darunter Navigation) und flach, kein waagerechtes Scrollen", k3["hoch"] <= 100 and k3["quer"] <= 900, k3)
    s3.click('[data-seite="uebersicht"]'); s3.wait_for_timeout(500)
    u3 = s3.evaluate("""() => { const r = q => document.querySelector(q).getBoundingClientRect(), h = document.querySelector('.haupt');
      const k = [...document.querySelectorAll('.ue-karten > .karte')].map(e => e.getBoundingClientRect());
      return {sw: h.scrollWidth, cw: h.clientWidth, quer: document.documentElement.scrollWidth, karten: k.map(x => [Math.round(x.left), Math.round(x.right), Math.round(x.top)]),
        ueberlapp: k.some((a, i) => k.some((b, j) => i < j && a.left < b.right - 1 && b.left < a.right - 1 && a.top < b.bottom - 1 && b.top < a.bottom - 1)),
        x: r('#ue-plattformen [data-plattform="x"]'), xa: r('#ue-plattformen [data-an="x"]'), karte: r('#ue-posten')}; }""")
    pruefe("Fenster 900×600: Übersicht ohne waagerechtes Scrollen, drei Karten ohne Überlappung", u3["sw"] <= u3["cw"] and u3["quer"] <= 900 and not u3["ueberlapp"]
           and len(u3["karten"]) == 3, u3)
    pruefe("Fenster 900×600: Schalter der Plattformen bleiben in der Posten-Karte", u3["xa"]["right"] <= u3["karte"]["right"] and u3["xa"]["left"] >= u3["karte"]["left"], u3)
    s3.click('[data-seite="vorlagen"]'); s3.wait_for_timeout(600)
    v3 = s3.evaluate("(() => { const h = document.querySelector('.haupt'); return {sw: h.scrollWidth, cw: h.clientWidth, quer: document.documentElement.scrollWidth}; })()")
    pruefe("Fenster 900×600: Vorlagen ohne waagerechtes Scrollen", v3["sw"] <= v3["cw"] and v3["quer"] <= 900, v3)
    s3.click('[data-seite="einrichtung"]'); s3.wait_for_timeout(500); popup_zu(s3)
    e3 = s3.evaluate("(() => { const b = document.querySelector('#ei-bereich'); return {sw: b.scrollWidth, cw: b.clientWidth, quer: document.documentElement.scrollWidth}; })()")
    pruefe("Fenster 900×600: Kartenfläche ohne waagerechtes Scrollen", e3["sw"] <= e3["cw"] and e3["quer"] <= 900, e3)
    karte(s3, "x")
    x3 = s3.evaluate("""() => { const i = document.querySelector('.ei-lightbox-innen'), r = i.getBoundingClientRect();
      const f = ['api_key', 'api_secret', 'access_token', 'access_secret'].map(k => document.querySelector('#ei-x-' + k).getBoundingClientRect());
      return {xs: f.map(q => Math.round(q.left)), drin: f.every(q => q.left >= r.left && q.right <= r.right), sw: i.scrollWidth, cw: i.clientWidth}; }""")
    pruefe("Fenster 900×600: X-Karte offen – vier Felder einspaltig, im Rahmen, kein waagerechtes Scrollen", len(set(x3["xs"])) == 1 and x3["drin"] and x3["sw"] <= x3["cw"], x3)
    s3.fill("#ei-x-access_secret", "nur-test"); pruefe("… letztes Feld erreichbar und bedienbar", s3.input_value("#ei-x-access_secret") == "nur-test"); s3.fill("#ei-x-access_secret", "")
    s3.close()
    b.close()
pruefe("keine Fehler in der Browser-Konsole", not fehler, fehler)
pruefe("„GEHEIM“ in keiner Datei der App-Daten", not geheim_suchen(), geheim_suchen())
fertig()
