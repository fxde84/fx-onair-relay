"""0.20.0 (Wunsch 40, Auftrag doku/tutorial-an-ui-2026-12-10-einklappen-band.md): Hinweisband in der Übersicht – nur Live-Erkennung,
erst nach 30 s ohne Verbindung, verschwindet von selbst, kein Schließen-Knopf, „Karte öffnen“ bei dauerhaftem Fehler – und Zähler an
„Einrichtung“: ein getestetes, gerade nicht verbundenes Programm zählt nicht als offen.
0.21.0 (Wunsch 41, doku/tutorial-an-ui-2026-12-11-band-ueberall.md): Band auch in Einrichtung und Vorlagen, dauerhafter Fehler sofort,
Kartenpunkte Twitch/YouTube/Kick gelb bei „gerade nicht verbunden“."""
import json
from hilfe import *
from playwright.sync_api import sync_playwright

fehler = []
J = 1_000_000_000_000   # „jetzt“ in ms für die reine Funktion
def band(s, Z, E, seit):
    return s.evaluate("([Z, E, seit, j]) => bandEintraege(Z, E, seit, j)", [Z, E, seit, J])
OBS = {"verbunden": False, "text": "nicht verbunden", "dauerhaft": False}
Z0 = {"obs": OBS, "programm": {"kurz": "OBS"}, "twitch": {}, "youtube": {}, "kick": {}}
E0 = {"obs": {"an": True}}

frisch()
api("tutorial_antworten", {"programm": "obs", "streamen": ["twitch"], "posten": ["discord", "x"]}, "start")
api("tutorial_merken", {"willkommen_gesehen": True})
basis, schl = adresse()
with sync_playwright() as pw:
    b = pw.chromium.launch(args=["--no-proxy-server"])
    s = b.new_page(viewport={"width": 1600, "height": 950}, color_scheme="dark")
    s.on("console", lambda m: fehler.append(m.text) if m.type == "error" else None); s.on("pageerror", lambda e: fehler.append(str(e)))
    s.goto(f"{basis}/index.html#schluessel={schl}"); s.wait_for_timeout(1500); popup_zu(s)

    # ---------- reine Funktion bandEintraege ----------
    r = band(s, Z0, E0, {"programm": J - 31000})
    pruefe("Band: Programm eingerichtet, 31 s nicht verbunden → ein Eintrag mit „ist nicht verbunden. Starte“",
           r == [{"quelle": "programm", "text": "OBS ist nicht verbunden. Starte OBS – die App verbindet sich von selbst.", "karte": None}], r)
    pruefe("Band: erst 10 s → leer", band(s, Z0, E0, {"programm": J - 10000}) == [])
    pruefe("Band: ohne Zeitpunkt (gerade erst getrennt) → leer", band(s, Z0, E0, {}) == [])
    pruefe("Band: Live-Erkennung über Programm aus → leer", band(s, Z0, {"obs": {"an": False}}, {"programm": J - 99000}) == [])
    pruefe("Band: nicht eingerichtet → leer", band(s, {**Z0, "obs": {**OBS, "text": "nicht eingerichtet"}}, E0, {"programm": J - 99000}) == [])
    pruefe("Band: verbunden → leer", band(s, {**Z0, "obs": {**OBS, "verbunden": True}}, E0, {"programm": J - 99000}) == [])
    r = band(s, {**Z0, "programm": {"kurz": "Streamlabs"}, "obs": {**OBS, "dauerhaft": True, "text": "Streamlabs hat den Token abgelehnt"}}, E0, {"programm": J - 31000})
    pruefe("Band: dauerhaft (Token/Passwort falsch) → Fehlertext und karte 'obs'", r == [{"quelle": "programm", "text": "Streamlabs: Streamlabs hat den Token abgelehnt.", "karte": "obs"}], r)
    r = band(s, {**Z0, "programm": {"kurz": "PRISM"}}, E0, {"programm": J - 31000})
    pruefe("Band: Programmname aus progKurz", r and r[0]["text"].startswith("PRISM ist nicht verbunden. Starte PRISM"), r)
    tw = {"angemeldet": True, "an": True, "erkennung": True, "verbunden": False, "text": "keine Verbindung zu Twitch"}
    r = band(s, {**Z0, "obs": {**OBS, "text": "nicht eingerichtet"}, "twitch": tw}, E0, {"twitch": J - 31000})
    pruefe("Band: Twitch-Erkennung gestört → Eintrag Twitch", r == [{"quelle": "twitch", "text": "Twitch: Live-Erkennung gerade nicht möglich – keine Verbindung zu Twitch.", "karte": None}], r)
    pruefe("Band: Twitch-Erkennung aus → leer", band(s, {**Z0, "obs": {**OBS, "text": "nicht eingerichtet"}, "twitch": {**tw, "erkennung": False}}, E0, {"twitch": J - 99000}) == [])
    pruefe("Band: Twitch nicht angemeldet / aus → leer", band(s, {**Z0, "obs": {**OBS, "text": "nicht eingerichtet"}, "twitch": {**tw, "angemeldet": False}}, E0, {"twitch": J - 99000}) == []
           and band(s, {**Z0, "obs": {**OBS, "text": "nicht eingerichtet"}, "twitch": {**tw, "an": False}}, E0, {"twitch": J - 99000}) == [])
    r = band(s, {**Z0, "obs": {**OBS, "text": "nicht eingerichtet"}, "twitch": {**tw, "dauerhaft": True, "text": "Anmeldung abgelaufen – bitte neu anmelden."}}, E0, {"twitch": J - 31000})
    pruefe("Band: Twitch dauerhaft → „Karte öffnen“ (karte 'twitch'), kein doppelter Punkt", r == [{"quelle": "twitch", "text": "Twitch: Live-Erkennung gerade nicht möglich – Anmeldung abgelaufen – bitte neu anmelden.", "karte": "twitch"}], r)
    yt, kk = {"angemeldet": True, "an": True, "erkennung": True, "verbunden": False, "text": "Kontingent erschöpft"}, {"eingerichtet": True, "an": True, "erkennung": True, "verbunden": False, "text": "Kick antwortet nicht"}
    r = band(s, {**Z0, "youtube": yt, "kick": kk}, E0, {"programm": J - 40000, "youtube": J - 40000, "kick": J - 40000})
    pruefe("Band: mehrere Quellen = mehrere Zeilen (Programm, YouTube, Kick)", [x["quelle"] for x in r] == ["programm", "youtube", "kick"]
           and r[1]["text"] == "YouTube: Live-Erkennung gerade nicht möglich – Kontingent erschöpft." and r[2]["text"].startswith("Kick: Live-Erkennung gerade nicht möglich"), r)

    # ---------- 0.21.0 (Wunsch 41): dauerhafter Fehler sofort, sonst weiter 30 s ----------
    D = {**Z0, "obs": {**OBS, "dauerhaft": True, "text": "Das OBS-Passwort stimmt nicht"}}
    r = band(s, D, E0, {"programm": J - 1000})
    pruefe("0.21.0 Band: dauerhafter Fehler nach 1 s → sofort ein Eintrag mit „Karte öffnen“", r == [{"quelle": "programm", "text": "OBS: Das OBS-Passwort stimmt nicht.", "karte": "obs"}], r)
    pruefe("0.21.0 Band: dauerhafter Fehler ohne Zeitpunkt → trotzdem sofort", len(band(s, D, E0, {})) == 1)
    pruefe("0.21.0 Band: nur „nicht verbunden“ nach 10 s → weiter leer (30-s-Frist bleibt)", band(s, Z0, E0, {"programm": J - 10000}) == [])
    r = band(s, {**Z0, "obs": {**OBS, "text": "nicht eingerichtet"}, "twitch": {**tw, "dauerhaft": True, "text": "Anmeldung abgelaufen"}}, E0, {"twitch": J - 500})
    pruefe("0.21.0 Band: Twitch dauerhaft nach 0,5 s → sofort", [x["quelle"] for x in r] == ["twitch"] and r[0]["karte"] == "twitch", r)
    pruefe("0.21.0 Band: dauerhaft, aber Quelle aus → leer", band(s, {**D}, {"obs": {"an": False}}, {}) == [])

    # ---------- 0.21.3: Programm noch nicht gewählt → kein Band, kein „OBS“ ----------
    OF = {**Z0, "programm": {"kurz": "OBS", "wahl": "offen"}, "obs": {**OBS, "dauerhaft": True, "text": "Das OBS-Passwort stimmt nicht"}}
    pruefe("0.21.3 Band: Programm offen → kein Eintrag (nichts, womit man verbunden sein könnte)", band(s, OF, E0, {"programm": J - 99000}) == [])
    pruefe("0.21.3 Statuskopf: Programm offen → kein „OBS ist nicht verbunden“", "OBS" not in s.evaluate("z => statusKopf(z).unter", {**OF, "obs": {"verbunden": False, "text": "nicht verbunden"}}))
    pruefe("0.21.3 progAnzeige: offen → „Programm“, gewählt → Kurzname", s.evaluate("() => [progAnzeige({programm: {kurz: 'OBS', wahl: 'offen'}}), progAnzeige({programm: {kurz: 'Streamlabs', wahl: 'streamlabs'}})]") == ["Programm", "Streamlabs"])

    # ---------- Ort und Anzeige ----------
    if not s.is_visible("#s-uebersicht"): s.click('[data-seite="uebersicht"]'); s.wait_for_timeout(300)
    pruefe("Band: Ort (Übersicht) – #ue-band liegt zwischen #ue-einleitung-text und .ue-karten", s.evaluate("""() => { const b = document.querySelector('#ue-band'), e = document.querySelector('#ue-einleitung-text'), k = document.querySelector('.ue-karten');
      return !!b && !!(e.compareDocumentPosition(b) & Node.DOCUMENT_POSITION_FOLLOWING) && !!(b.compareDocumentPosition(k) & Node.DOCUMENT_POSITION_FOLLOWING) && b.getAttribute('role') === 'status'; }"""))
    # uebersicht() merkt sich, seit wann eine Quelle nicht verbunden ist – frisch getrennt: noch kein Band
    # Der Zustandsabruf alle 2 s liefert ab hier den erfundenen Zustand (window.__Z), damit nichts dazwischenfunkt
    FEST = """() => { if (window.__fest) return; window.__fest = true; const alt = api; api = (n, ...a) => n === 'zustand' && window.__Z ? Promise.resolve(window.__Z) : alt(n, ...a); }"""
    s.evaluate(FEST)
    zeige = """([o, vor]) => { Z = {...Z, obs: {...Z.obs, ...o}, programm: {...(Z.programm || {}), kurz: 'OBS'}}; window.__Z = Z; E = {...(E || {}), obs: {...((E || {}).obs || {}), an: true}};
      if (vor != null) bandSeit.programm = Date.now() - vor; uebersicht();
      return {hidden: document.querySelector('#ue-band').hidden, text: document.querySelector('#ue-band').textContent, seit: bandSeit.programm || null}; }"""
    a = s.evaluate(zeige, [{"verbunden": False, "text": "nicht verbunden", "dauerhaft": False}, None])
    pruefe("Anzeige: gerade getrennt → Zeitpunkt gemerkt, Band noch versteckt (kein Aufblitzen)", a["hidden"] and a["seit"] is not None, a)
    a = s.evaluate(zeige, [{"verbunden": False, "text": "nicht verbunden", "dauerhaft": False}, 31000])
    pruefe("Anzeige: nach 31 s → Band sichtbar mit Satz, Symbol, ohne Schließen-Knopf", not a["hidden"] and "OBS ist nicht verbunden. Starte OBS" in a["text"]
           and s.locator("#ue-band .ue-band-zeile svg.symbol").count() == 1 and s.locator("#ue-band button").count() == 0, a)
    bo = s.evaluate("() => { const b = document.querySelector('#ue-band').getBoundingClientRect(), e = document.querySelector('#ue-einleitung-text').getBoundingClientRect(), k = document.querySelector('.ue-karten').getBoundingClientRect(); return [e.bottom <= b.top, b.bottom <= k.top]; }")
    pruefe("Anzeige: Band steht sichtbar zwischen Einleitung und Karten", bo == [True, True], bo)
    farbe = s.evaluate("() => { const c = getComputedStyle(document.querySelector('#ue-band')); const d = document.createElement('i'); d.style.color = getComputedStyle(document.documentElement).getPropertyValue('--gelb'); document.body.append(d); const g = getComputedStyle(d).color; d.remove(); return [c.borderTopColor, g]; }")
    pruefe("Anzeige: Hinweis-Farbe gelb", farbe[0] == farbe[1], farbe)
    a = s.evaluate(zeige, [{"verbunden": True, "text": "verbunden"}, None])
    pruefe("Band: verbunden → #ue-band hidden, Zeitpunkt gelöscht", a["hidden"] and a["seit"] is None, a)
    a = s.evaluate(zeige, [{"verbunden": False, "text": "nicht verbunden"}, None])
    pruefe("Band: Verbindung verloren → wieder erst nach 30 s (neuer Zeitpunkt, versteckt)", a["hidden"] and a["seit"] is not None, a)
    a = s.evaluate(zeige, [{"verbunden": False, "text": "Das OBS-Passwort stimmt nicht", "dauerhaft": True}, 45000])
    pruefe("Anzeige: dauerhafter Fehler → Fehlertext und Knopf „Karte öffnen“", not a["hidden"] and "OBS: Das OBS-Passwort stimmt nicht." in a["text"]
           and s.inner_text("#ue-band button").strip() == "Karte öffnen", a)
    s.click("#ue-band button"); s.wait_for_selector('#ei-lb-inhalt > [data-schritt="obs"]', timeout=5000)
    pruefe("… „Karte öffnen“ zeigt die Einrichtung mit offener Karte „Programm verbinden“", s.is_visible("#s-einrichtung") and s.is_visible("#ei-lightbox"))
    s.keyboard.press("Escape"); s.wait_for_timeout(200)

    # ---------- 0.21.0 (Wunsch 41): Band auch in Einrichtung und Vorlagen, nicht auf Protokoll und Einstellungen ----------
    s.evaluate(zeige, [{"verbunden": False, "text": "Das OBS-Passwort stimmt nicht", "dauerhaft": True}, 0])
    def ort(seite):
        s.click(f'[data-seite="{seite}"]'); s.wait_for_timeout(400); s.evaluate("() => bandZeigen()")
        return s.evaluate("""() => { const b = [...document.querySelectorAll('.ue-band')]; const v = b.filter(x => !x.hidden && x.offsetParent);
          return {anzahl: b.length, status: document.querySelectorAll('[role=status].ue-band').length, sichtbar: v.length,
                  seite: v.length ? v[0].closest('.seite').id : null, text: v.length ? v[0].textContent : ''}; }""")
    for seite, sid in (("einrichtung", "s-einrichtung"), ("vorlagen", "s-vorlagen"), ("uebersicht", "s-uebersicht")):
        o = ort(seite)
        pruefe(f"0.21.0 {seite}: genau ein Band (eine Quelle, ein role=status), sichtbar auf dieser Seite", o["anzahl"] == 1 and o["status"] == 1 and o["sichtbar"] == 1
               and o["seite"] == sid and "OBS: Das OBS-Passwort stimmt nicht." in o["text"], o)
    for seite in ("protokoll", "einstellungen"):
        o = ort(seite); pruefe(f"0.21.0 {seite}: kein Band", o["sichtbar"] == 0, o)
    ort("einrichtung")
    lage = s.evaluate("""() => { const b = document.querySelector('#ue-band'), k = document.querySelector('.ei-kopf'), f = document.querySelector('#ei-bereich');
      return {imKopf: !!b.closest('.ei-kopfzeile'), unterKopf: k.getBoundingClientRect().bottom <= b.getBoundingClientRect().top + 1, vorFlaeche: b.getBoundingClientRect().bottom <= f.getBoundingClientRect().top + 1}; }""")
    pruefe("0.21.0 Einrichtung: Band im festen Kopf, unter Titel und Knöpfen, über der Kartenfläche (bleibt beim Scrollen sichtbar)", all(lage.values()), lage)
    s.click("#ue-band button"); s.wait_for_selector('#ei-lb-inhalt > [data-schritt="obs"]', timeout=5000)
    pruefe("0.21.0 Einrichtung: „Karte öffnen“ öffnet die Karte direkt", s.is_visible("#s-einrichtung") and s.is_visible("#ei-lightbox"))
    s.keyboard.press("Escape"); s.wait_for_timeout(200)
    ort("vorlagen")
    lage = s.evaluate("() => { const b = document.querySelector('#ue-band').getBoundingClientRect(), k = document.querySelector('.vo-kopf').getBoundingClientRect(), r = document.querySelector('#s-vorlagen .reiter').getBoundingClientRect(); return [k.bottom <= b.top + 1, b.bottom <= r.top + 1]; }")
    pruefe("0.21.0 Vorlagen: Band zwischen Kopf (Meldungsarten) und Plattform-Reitern", lage == [True, True], lage)
    s.set_viewport_size({"width": 900, "height": 600}); ort("einrichtung"); s.wait_for_timeout(200)
    lage = s.evaluate("""() => { const b = document.querySelector('#ue-band').getBoundingClientRect(), k = document.querySelector('.ei-kopf .knopfreihe').getBoundingClientRect(), f = document.querySelector('#ei-bereich').getBoundingClientRect();
      return {kopfFrei: k.bottom <= b.top + 1, flaeche: Math.round(f.height), quer: document.documentElement.scrollWidth}; }""")
    pruefe("0.21.0 900×600 Einrichtung: Band verdeckt die Knöpfe nicht, Kartenfläche bleibt nutzbar (≥ 250 px), kein waagerechtes Scrollen",
           lage["kopfFrei"] and lage["flaeche"] >= 250 and lage["quer"] <= 900, lage)
    s.set_viewport_size({"width": 1600, "height": 950}); ort("uebersicht")
    bo = s.evaluate("() => { const b = document.querySelector('#ue-band').getBoundingClientRect(), e = document.querySelector('#ue-einleitung-text').getBoundingClientRect(), k = document.querySelector('.ue-karten').getBoundingClientRect(); return [e.bottom <= b.top, b.bottom <= k.top]; }")
    pruefe("0.21.0 zurück in der Übersicht: Band wieder zwischen Einleitung und Karten", bo == [True, True], bo)
    s.close()

    # ---------- Zähler an „Einrichtung“ ----------
    alles_einrichten()
    s = b.new_page(viewport={"width": 1600, "height": 950}, color_scheme="dark"); s.on("pageerror", lambda e: fehler.append(str(e)))
    s.goto(f"{basis}/index.html#schluessel={schl}"); s.wait_for_timeout(1500); popup_zu(s)
    if not s.is_visible("#s-einrichtung"): s.click('[data-seite="einrichtung"]'); s.wait_for_timeout(500)
    s.evaluate(FEST)
    zz = """async (o) => { Z = {...Z, ...o.z, obs: {...Z.obs, ...o.obs}}; window.__Z = Z; await einrichtungFuellen(false);
      return {offen: document.querySelector('#ei-offen').hidden ? 0 : +document.querySelector('#ei-offen').textContent, karte: document.querySelector('#ei-obs-stand').textContent}; }"""
    a = s.evaluate(zz, {"z": {}, "obs": {}})
    pruefe("Ausgang: alles eingerichtet, Programm verbunden → nichts offen", a["offen"] == 0 and api("zustand")["obs"]["verbunden"], a)
    a = s.evaluate(zz, {"z": {"obs_geprueft": True}, "obs": {"verbunden": False, "text": "nicht verbunden"}})
    pruefe("Zähler: Programm getestet, gerade nicht verbunden → nicht offen, Karte weiter gelb „getestet, gerade nicht verbunden“", a["offen"] == 0
           and a["karte"] == "getestet, gerade nicht verbunden" and "warn" in s.get_attribute("#ei-obs-stand", "class"), a)
    a = s.evaluate(zz, {"z": {"obs_geprueft": None}, "obs": {"verbunden": False, "text": "nicht verbunden"}})
    pruefe("Zähler: Programm nie getestet und nicht verbunden → offen (1)", a["offen"] == 1, a)
    # ---------- 0.21.0 (Wunsch 41, Zusatz): Twitch/YouTube/Kick in der Einrichtung gelb „gerade nicht verbunden“ wie das Programm ----------
    ki = "([k, q]) => { const i = kartenInfo(k, {plattformen: {}, ...q}, null); return [i.punkt, i.zeilen]; }"
    tw0 = {"angemeldet": True, "login": "fxde84", "an": True, "erkennung": True, "verbunden": False}
    pruefe("0.21.0 Karte Twitch: angemeldet, Erkennung an, nicht verbunden → gelb „Gerade nicht verbunden“", s.evaluate(ki, ["twitch", {"twitch": tw0}]) == ["warn", ["fxde84", "Gerade nicht verbunden"]])
    pruefe("0.21.0 Karte Twitch: verbunden → grün „Verbunden“", s.evaluate(ki, ["twitch", {"twitch": {**tw0, "verbunden": True}}]) == ["ok", ["fxde84", "Verbunden"]])
    pruefe("0.21.0 Karte Twitch: Erkennung aus → grün „Angemeldet“ (keine Dauerverbindung nötig)", s.evaluate(ki, ["twitch", {"twitch": {**tw0, "erkennung": False}}]) == ["ok", ["fxde84", "Angemeldet"]])
    pruefe("0.21.0 Karte Twitch: aus → grün „Angemeldet, aus“", s.evaluate(ki, ["twitch", {"twitch": {**tw0, "an": False}}]) == ["ok", ["fxde84", "Angemeldet, aus"]])
    pruefe("0.21.0 Karte YouTube: nicht verbunden → gelb", s.evaluate(ki, ["youtube", {"youtube": {**tw0, "kanal": "FX"}}]) == ["warn", ["FX", "Gerade nicht verbunden"]])
    pruefe("0.21.0 Karte Kick: getestet, nicht verbunden → gelb", s.evaluate(ki, ["kick", {"kick": {"geprueft": True, "eingerichtet": True, "slug": "fx", "an": True, "erkennung": True, "verbunden": False}}]) == ["warn", ["fx", "Gerade nicht verbunden"]])
    pruefe("0.21.0 Karte Discord: unverändert (keine Dauerverbindung)", s.evaluate(ki, ["discord", {"plattformen": {"discord": {"geprueft": {"zeit": "2026-12-11 10:00"}, "an": True, "pause": False}}}])[0] == "ok")
    a = s.evaluate("""async () => { Z = {...Z, obs_geprueft: true, twitch: {...(Z.twitch || {}), angemeldet: true, an: true, erkennung: true, verbunden: false, login: 'fxde84'}}; window.__Z = Z; await einrichtungFuellen(false);
      const p = document.querySelector('#ei-schritte > [data-schritt="twitch"] .stand-punkt');
      return {offen: document.querySelector('#ei-offen').hidden ? 0 : +document.querySelector('#ei-offen').textContent, punkt: p ? p.className : ''}; }""")
    pruefe("0.21.0 Twitch gerade nicht verbunden: Kartenpunkt gelb, Zahl an „Einrichtung“ steigt nicht", "warn" in a["punkt"] and a["offen"] == 0, a)
    a = s.evaluate("""async () => { Z = {...Z, programm: {...Z.programm, wahl: 'offen'}, obs: {verbunden: false, text: 'nicht eingerichtet'}}; window.__Z = Z; uebersicht();
      return [document.querySelector('#ue-obs-zeile b').textContent, document.querySelector('#ue-obs-text').textContent, document.querySelector('#ue-obs-neu').hidden]; }""")
    pruefe("0.21.3 Übersicht: Pille „Programm – noch nicht gewählt“, kein „neu verbinden“", a == ["Programm", "noch nicht gewählt", True], a)
    pruefe("„GEHEIM“ nie im Fenster", "GEHEIM" not in s.content())
    s.close(); b.close()

pruefe("keine Fehler in der Browser-Konsole", not fehler, fehler)
pruefe("„GEHEIM“ in keiner Datei der App-Daten", not geheim_suchen(), geheim_suchen())
app_stoppen()
fertig()
