"""0.20.0 (Wunsch 40, Auftrag doku/tutorial-an-ui-2026-12-10-einklappen-band.md): Hinweisband in der Übersicht – nur Live-Erkennung,
erst nach 30 s ohne Verbindung, verschwindet von selbst, kein Schließen-Knopf, „Karte öffnen“ bei dauerhaftem Fehler – und Zähler an
„Einrichtung“: ein getestetes, gerade nicht verbundenes Programm zählt nicht als offen."""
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

    # ---------- Ort und Anzeige ----------
    pruefe("Band: Ort – #ue-band liegt zwischen #ue-einleitung-text und .ue-karten", s.evaluate("""() => { const b = document.querySelector('#ue-band'), e = document.querySelector('#ue-einleitung-text'), k = document.querySelector('.ue-karten');
      return !!b && !!(e.compareDocumentPosition(b) & Node.DOCUMENT_POSITION_FOLLOWING) && !!(b.compareDocumentPosition(k) & Node.DOCUMENT_POSITION_FOLLOWING) && b.getAttribute('role') === 'status'; }"""))
    if not s.is_visible("#s-uebersicht"): s.click('[data-seite="uebersicht"]'); s.wait_for_timeout(300)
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
    pruefe("„GEHEIM“ nie im Fenster", "GEHEIM" not in s.content())
    s.close(); b.close()

pruefe("keine Fehler in der Browser-Konsole", not fehler, fehler)
pruefe("„GEHEIM“ in keiner Datei der App-Daten", not geheim_suchen(), geheim_suchen())
app_stoppen()
fertig()
