"""0.19.0 (UI-Chat, Wunsch 08.12.): Einrichtung – Karten höher und schmaler, immer drei pro Reihe und mittig (auch ohne Tutorial),
Zustände an/pausiert/aus in den Karten (Einschalten, Discord/X, Facebook & Instagram) samt Stand-Punkt, Knöpfe „Einrichtung“ und „Tutorial“
im festen Kopf, geöffnete Karte als kleineres, durchscheinendes Fenster über abgedunkelter Kartenfläche (Tutorial, Kopf und Navigation bleiben
bedienbar); Übersicht: Symbol „Bereit“ in App-Farbe.
0.21.0 (Wünsche 42, 43): Einschalten/Dein Kanal/Video-Block nur mit gewählten Plattformen; Video, Short, Premiere (Discord-Zuordnung,
Einschalten, Vorlagen-Reiter) nur, wenn bei YouTube „Neue Videos … melden“ an ist."""
import re
from hilfe import *
from playwright.sync_api import sync_playwright

fehler = []
def oeffnen(b, breite=1600, hoehe=950, modus="dark"):
    basis, schl = adresse()
    s = b.new_page(viewport={"width": breite, "height": hoehe}, color_scheme=modus)
    s.on("console", lambda m: fehler.append(m.text) if m.type == "error" else None); s.on("pageerror", lambda e: fehler.append(str(e)))
    s.goto(f"{basis}/index.html#schluessel={schl}"); s.wait_for_timeout(1500); popup_zu(s)
    if not s.is_visible("#s-einrichtung"): s.click('[data-seite="einrichtung"]'); s.wait_for_timeout(400)
    s.wait_for_selector("#tf-tabs [role=tab]"); return s
def r(s, sel): return s.evaluate("sel => { const e = document.querySelector(sel); if (!e) return null; const q = e.getBoundingClientRect(); return {l: q.left, r: q.right, o: q.top, u: q.bottom, b: q.width, h: q.height}; }", sel)
KARTEN = """() => [...document.querySelectorAll('#ei-schritte > .schritt')].filter(e => e.offsetParent).map(e => { const q = e.getBoundingClientRect();
  return {k: e.dataset.schritt, x: Math.round(q.left), y: Math.round(q.top), b: Math.round(q.width), h: Math.round(q.height), r: Math.round(q.right)}; })"""
def farbe(s, var): return s.evaluate("v => { const d = document.createElement('i'); d.style.color = getComputedStyle(document.documentElement).getPropertyValue(v); document.body.append(d); const c = getComputedStyle(d).color; d.remove(); return c; }", var)
def raster_pruefen(s, name):
    ks = s.evaluate(KARTEN); rem = s.evaluate("parseFloat(getComputedStyle(document.documentElement).fontSize)")
    reihe1 = [k for k in ks if k["y"] == ks[0]["y"]]; be = r(s, "#ei-bereich")
    mitte_karten = (reihe1[0]["x"] + reihe1[-1]["r"]) / 2; mitte_bereich = (be["l"] + be["r"]) / 2
    pruefe(f"{name}: genau drei Karten pro Reihe", len(reihe1) == 3 and len(ks) > 3 and ks[3]["y"] > ks[0]["y"], [(k["k"], k["x"], k["y"]) for k in ks])
    pruefe(f"{name}: alle Karten gleich groß, schmaler (≤ 13 rem) und höher (≥ 11,5 rem)", len({(k["b"], k["h"]) for k in ks}) == 1
           and ks[0]["b"] <= 13 * rem + 1 and ks[0]["h"] >= 11.5 * rem - 1, ks[:2])
    pruefe(f"{name}: Kartenblock mittig in der Kartenfläche", abs(mitte_karten - mitte_bereich) <= 10, (mitte_karten, mitte_bereich))
    ko = r(s, ".ei-kopf")
    pruefe(f"{name}: Kopf (Titel und Knöpfe) bündig mit dem Kartenblock", abs(ko["l"] - reihe1[0]["x"]) <= 2 and abs(ko["r"] - reihe1[-1]["r"]) <= 2, (ko, reihe1[0]["x"], reihe1[-1]["r"]))
    return ks

frisch()
api("tutorial_antworten", {"programm": "obs", "streamen": ["twitch"], "posten": ["discord", "x", "instagram"]}, "start")
api("tutorial_merken", {"willkommen_gesehen": True})

with sync_playwright() as pw:
    b = pw.chromium.launch(args=["--no-proxy-server"]); s = oeffnen(b)

    # ---------- Kopf: Knöpfe „Einrichtung“ und „Tutorial“ ----------
    pruefe("Kopf: alte Text-Links weg („Fragen neu beantworten“, „Tutorial ein-/ausblenden“)", s.locator("#tf-fragen-neu, #tf-einblenden, #tf-ausblenden").count() == 0
           and "Fragen neu beantworten" not in s.inner_text("#s-einrichtung"))
    pruefe("Kopf: Knopf „Einrichtung“ ist ein richtiger Knopf", s.inner_text("#ei-assistent-knopf").strip() == "Einrichtung"
           and "knopf" in s.get_attribute("#ei-assistent-knopf", "class").split() and s.locator("#ei-assistent-knopf svg.symbol").count() == 1)
    s.click("#ei-assistent-knopf"); s.wait_for_selector("#assistent:not([hidden])")
    pruefe("… öffnet den Einstiegs-Assistenten mit deinen Antworten", s.get_attribute("#assistent", "data-seite") == "frage-programm"); popup_zu(s)
    pruefe("Kopf: Knopf „Tutorial“ zeigt „an“ (aria-pressed)", "Tutorial" in s.inner_text("#ei-tutorial-knopf") and s.get_attribute("#ei-tutorial-knopf", "aria-pressed") == "true"
           and "knopf" in s.get_attribute("#ei-tutorial-knopf", "class").split())
    s.click("#ei-tutorial-knopf"); s.wait_for_selector("#tf-panel", state="detached")
    pruefe("… Klick klappt den Inhalt ein (0.20.0) und merkt es", s.get_attribute("#ei-tutorial-knopf", "aria-pressed") == "false" and api("tutorial_stand")["zu"] is True and s.is_visible("#tf-leiste"))
    ks_aus = raster_pruefen(s, "Tutorial eingeklappt")
    s.click("#ei-tutorial-knopf"); s.wait_for_selector("#tf-panel"); s.wait_for_timeout(200)
    pruefe("… zweiter Klick klappt es wieder auf", s.get_attribute("#ei-tutorial-knopf", "aria-pressed") == "true" and api("tutorial_stand")["zu"] is False)
    pruefe("Tab-Leiste: unten kein „Tutorial ausblenden“ mehr, „+ Plattform hinzufügen“ bleibt", s.locator("#tf-leiste #tf-ausblenden").count() == 0 and s.is_visible("#tf-plattform"))

    # ---------- Raster ----------
    ks = raster_pruefen(s, "Mit Tutorial")
    pruefe("Karten mit und mit eingeklapptem Tutorial gleich groß", (ks[0]["b"], ks[0]["h"]) == (ks_aus[0]["b"], ks_aus[0]["h"]), (ks[0], ks_aus[0]))
    s.set_viewport_size({"width": 1600, "height": 620}); s.wait_for_timeout(300)
    vor = r(s, ".ei-kopf"); s.eval_on_selector("#ei-bereich", "e => e.scrollTop = e.scrollHeight"); s.wait_for_timeout(150)
    pruefe("Kopf bleibt beim Scrollen der Karten stehen", abs(r(s, ".ei-kopf")["o"] - vor["o"]) < 1 and s.eval_on_selector("#ei-bereich", "e => e.scrollTop") > 0)
    s.eval_on_selector("#ei-bereich", "e => e.scrollTop = 0")
    s.set_viewport_size({"width": 1280, "height": 800}); s.wait_for_timeout(300); raster_pruefen(s, "1280×800")
    s.set_viewport_size({"width": 1920, "height": 1080}); s.wait_for_timeout(300); raster_pruefen(s, "1920×1080")
    s.set_viewport_size({"width": 1600, "height": 950}); s.wait_for_timeout(300)

    # ---------- Zustände in den Karten ----------
    Z_JS = """(([pl, anz]) => { const basis = {name: '', an: false, pause: false, geprueft: null, zugang: false, bereit: false, grund: ''};
      const Zt = {...Z, plattformen: {}, anzeigen: {...(Z.anzeigen || {}), plattformen: anz}};
      for (const [p, x] of Object.entries(pl)) Zt.plattformen[p] = {...basis, name: NAMEN[p], ...x};
      return Zt; })"""
    T = {"zugang": True, "geprueft": {"zeit": "2026-12-08 12:00", "info": "Webhook „Ankündigungen“"}}
    faelle = {
        "an":    ({"discord": {**T, "an": True, "bereit": True}}, ["discord"]),
        "pause": ({"discord": {**T, "an": True, "pause": True, "grund": "pausiert"}}, ["discord"]),
        "aus":   ({"discord": {**T, "an": False, "grund": "ausgeschaltet"}}, ["discord"]),
        "grund": ({"discord": {**T, "an": True, "grund": "Zugang nicht getestet"}}, ["discord"]),
    }
    ki = {k: s.evaluate(f"(a) => kartenInfo('discord', ({Z_JS})(a))", list(v)) for k, v in faelle.items()}
    pruefe("Discord eingeschaltet: grün, Zeile „Eingeschaltet“", ki["an"]["punkt"] == "ok" and ki["an"]["zeilen"] == ["Webhook „Ankündigungen“", "Eingeschaltet"], ki["an"])
    pruefe("Discord pausiert: gelb, Zeile „Pausiert“, Erklärung am Punkt", ki["pause"]["punkt"] == "warn" and ki["pause"]["zeilen"][-1] == "Pausiert"
           and ki["pause"]["titel"] == "eingerichtet, pausiert", ki["pause"])
    pruefe("Discord aus: gelb, Zeile „Nicht eingeschaltet“", ki["aus"]["punkt"] == "warn" and ki["aus"]["zeilen"][-1] == "Nicht eingeschaltet" and ki["aus"]["titel"] == "eingerichtet, nicht eingeschaltet", ki["aus"])
    pruefe("Discord an, aber postet nicht: gelb mit dem Grund", ki["grund"]["punkt"] == "warn" and ki["grund"]["zeilen"][-1] == "Zugang nicht getestet", ki["grund"])
    ohne = s.evaluate(f"(a) => [kartenInfo('x', ({Z_JS})(a)), kartenInfo('x', ({Z_JS})([{{x: {{zugang: true}}}}, ['x']]))]", [{"x": {}}, ["x"]])
    pruefe("X ohne Zugang grau „Noch kein Zugang“, gespeichert gelb „bitte testen“ (wie bisher)", ohne[0] == {"punkt": "offen", "zeilen": ["Noch kein Zugang"]}
           and ohne[1]["punkt"] == "warn" and ohne[1]["zeilen"] == ["Gespeichert – bitte testen"], ohne)
    meta = s.evaluate(f"(a) => kartenInfo('meta', ({Z_JS})(a))", [{"facebook": {**T, "geprueft": {"info": "Seite FX"}, "an": True, "bereit": True},
                                                                     "instagram": {**T, "an": True, "pause": True, "grund": "pausiert"}}, ["facebook", "instagram"]])
    pruefe("Facebook & Instagram: je Plattform der Zustand, gelb wegen Pause", meta["punkt"] == "warn" and meta["zeilen"] == ["Facebook: eingeschaltet", "Instagram: pausiert"], meta)
    pl_an = {"discord": {**T, "an": True, "pause": True, "grund": "pausiert"}, "x": {**T, "an": False, "grund": "ausgeschaltet"},
             "instagram": {**T, "an": True, "bereit": True}, "facebook": {**T, "an": True, "bereit": True}}
    an = s.evaluate(f"(a) => kartenInfo('an', ({Z_JS})(a))", [pl_an, ["discord", "x", "facebook", "instagram"]])
    pruefe("Einschalten-Karte: je Plattform an / pausiert / aus, gelb", an["punkt"] == "warn"
           and an["zeilen"] == ["Discord: pausiert", "X: aus", "Facebook: an", "Instagram: an"], an)
    alle = s.evaluate(f"(a) => kartenInfo('an', ({Z_JS})(a))", [{"discord": {**T, "an": True, "bereit": True}, "x": {}}, ["discord", "x"]])
    pruefe("Einschalten-Karte: alles Getestete an → grün, Ungetestetes „kein Zugang“", alle["punkt"] == "ok" and alle["zeilen"] == ["Discord: an", "X: kein Zugang"], alle)
    nichts = s.evaluate(f"(a) => kartenInfo('an', ({Z_JS})(a))", [{"discord": {**T, "an": False}, "x": {"zugang": True}}, ["discord", "x"]])
    pruefe("Einschalten-Karte: nichts an → grau, „X: nicht getestet“", nichts["punkt"] == "offen" and nichts["zeilen"] == ["Discord: aus", "X: nicht getestet"], nichts)

    # Anzeige in der Karte (Zeilen nicht abgeschnitten, Punkt gelb)
    s.evaluate(f"(a) => {{ Z = ({Z_JS})(a); kartenZeigen(); }}", [pl_an, ["discord", "x", "facebook", "instagram"]]); s.wait_for_timeout(100)
    zl = s.evaluate("""() => { const k = document.querySelector('#ei-schritte > [data-schritt="an"]'), kr = k.getBoundingClientRect();
      return [...k.querySelectorAll('.karten-info span')].map(e => { const q = e.getBoundingClientRect(); return {t: e.textContent, sichtbar: q.height > 0 && q.bottom <= kr.bottom - 4}; }); }""")
    pruefe("Einschalten-Karte zeigt alle vier Zeilen sichtbar im Rahmen", [z["t"] for z in zl] == an["zeilen"] and all(z["sichtbar"] for z in zl), zl)
    pruefe("… Stand-Punkt gelb mit Erklärung", s.evaluate("""() => { const p = document.querySelector('#ei-schritte > [data-schritt="an"] .stand-punkt'); return [getComputedStyle(p).backgroundColor, p.title]; }""")
           == [farbe(s, "--gelb"), "Stand: eingerichtet, nicht alles eingeschaltet"])
    dz = s.evaluate("""() => { const k = document.querySelector('#ei-schritte > [data-schritt="discord"]'), p = k.querySelector('.stand-punkt');
      return {zeilen: [...k.querySelectorAll('.karten-info span')].map(e => e.textContent), farbe: getComputedStyle(p).backgroundColor, titel: p.title}; }""")
    pruefe("Discord-Karte zeigt „Pausiert“, Punkt gelb", dz["zeilen"][-1] == "Pausiert" and dz["farbe"] == farbe(s, "--gelb") and dz["titel"] == "Stand: eingerichtet, pausiert", dz)
    s.reload(); s.wait_for_timeout(1500); popup_zu(s)
    if not s.is_visible("#s-einrichtung"): s.click('[data-seite="einrichtung"]'); s.wait_for_timeout(400)

    # ---------- Geöffnete Karte: kleineres Fenster, durchscheinend, Kartenfläche abgedunkelt ----------
    vorher = {k["k"]: k for k in s.evaluate(KARTEN)}
    s.click('#ei-schritte > [data-schritt="discord"] .schritt-kopf'); s.wait_for_selector('#ei-lb-inhalt > [data-schritt="discord"]'); s.wait_for_timeout(250)
    # 0.19.1: Die geöffnete Karte lässt ihren Platz im Raster frei – die anderen rutschen nicht nach
    offen = {k["k"]: k for k in s.evaluate(KARTEN)}
    platz = s.evaluate("""() => { const e = document.querySelectorAll('#ei-schritte > .karte-platz'); if (e.length !== 1) return e.length;
      const q = e[0].getBoundingClientRect(); return {x: Math.round(q.left), y: Math.round(q.top), b: Math.round(q.width), h: Math.round(q.height), aria: e[0].getAttribute('aria-hidden')}; }""")
    pruefe("Karte offen: andere Karten bleiben an ihrem Platz", all(offen[k]["x"] == v["x"] and offen[k]["y"] == v["y"] for k, v in vorher.items() if k != "discord")
           and "discord" not in offen, [(k, vorher[k]["x"], vorher[k]["y"], offen.get(k, {}).get("x"), offen.get(k, {}).get("y")) for k in vorher])
    d = vorher["discord"]
    pruefe("… an ihrer Stelle steht ein leerer Platzhalter in Kartengröße (für Bildschirmleser verborgen)", isinstance(platz, dict) and (platz["x"], platz["y"], platz["b"], platz["h"]) == (d["x"], d["y"], d["b"], d["h"])
           and platz["aria"] == "true", (platz, d))
    lb, inn, be, tf, ko = r(s, "#ei-lightbox"), r(s, ".ei-lightbox-innen"), r(s, "#ei-bereich"), r(s, "#tf"), r(s, ".ei-kopf")
    rem = s.evaluate("parseFloat(getComputedStyle(document.documentElement).fontSize)")
    pruefe("Karte offen: Fenster kleiner als die Kartenfläche, höchstens 36 rem breit, mittig", inn["b"] <= 36 * rem + 1 and inn["b"] < be["b"] - 2 * rem
           and abs((inn["l"] + inn["r"]) / 2 - (lb["l"] + lb["r"]) / 2) <= 2, (inn, be))
    st = s.evaluate("""() => { const i = getComputedStyle(document.querySelector('.ei-lightbox-innen')), o = getComputedStyle(document.querySelector('#ei-lightbox'));
      const a = c => { const m = c.match(/rgba?\\(([^)]+)\\)/); if (!m) return null; const t = m[1].split(/[ ,/]+/).filter(Boolean); return t.length > 3 ? parseFloat(t[3]) : 1; };
      return {innen: a(i.backgroundColor), blur: i.backdropFilter, schleier: a(o.backgroundColor), rund: i.borderTopLeftRadius}; }""")
    pruefe("… leicht durchscheinend (Deckkraft 0,8–0,97) mit Weichzeichner", st["innen"] is not None and 0.8 <= st["innen"] < 0.98 and "blur" in (st["blur"] or ""), st)
    pruefe("… Hintergrund (Kartenfläche) abgedunkelt, runde Ecken wie eine Karte", st["schleier"] is not None and 0.2 <= st["schleier"] < 0.9 and st["rund"] == "16px", st)
    pruefe("… Abdunkelung lässt Tutorial und Kopf frei", lb["r"] <= tf["l"] + 1 and lb["o"] >= ko["u"] - 1, (lb, tf, ko))
    tab_vor = s.get_attribute('#tf-tabs [aria-selected="true"]', "data-baustein")
    s.click('#tf-tabs [data-baustein="twitch"]'); s.wait_for_selector('#tf-tabs [data-baustein="twitch"][aria-selected="true"]')
    pruefe("… Tutorial bleibt bedienbar (Tab-Wechsel), Karte bleibt offen", tab_vor != "twitch" and s.is_visible("#ei-lightbox"))
    s.click("#ei-tutorial-knopf"); s.wait_for_selector("#tf-panel", state="detached"); s.wait_for_timeout(150)
    pruefe("… Knopf „Tutorial“ bleibt bedienbar, Kurzfassung bleibt zu (0.21.1: immer zu)", s.is_visible("#ei-lightbox") and s.get_attribute('#ei-lb-inhalt [data-schritt="discord"] details.kurzfassung', "open") is None)
    s.click("#ei-tutorial-knopf"); s.wait_for_selector("#tf-panel")
    s.mouse.click(lb["l"] + 8, lb["u"] - 8); s.wait_for_selector("#ei-lightbox", state="hidden")
    zu = {k["k"]: k for k in s.evaluate(KARTEN)}
    pruefe("… Klick auf die abgedunkelte Fläche schließt, Karte steht wieder an ihrem Platz, Platzhalter weg", s.locator('#ei-schritte > [data-schritt="discord"]').count() == 1
           and s.locator("#ei-schritte > .karte-platz").count() == 0 and all((zu[k]["x"], zu[k]["y"]) == (v["x"], v["y"]) for k, v in vorher.items()), zu.get("discord"))
    s.click('#ei-schritte > [data-schritt="discord"] .schritt-kopf'); s.wait_for_selector("#ei-lightbox:not([hidden])")
    s.click('#ei-lb-inhalt [data-schritt="discord"] .schritt-kopf h2'); s.wait_for_timeout(150)
    pruefe("… Klick ins Fenster schließt nicht", s.is_visible("#ei-lightbox"))
    s.evaluate("() => karteOeffnen('x')"); s.wait_for_selector('#ei-lb-inhalt > [data-schritt="x"]')
    pl2 = s.evaluate("() => [...document.querySelectorAll('#ei-schritte > .karte-platz')].map(e => { const q = e.getBoundingClientRect(); return [Math.round(q.left), Math.round(q.top)]; })")
    pruefe("… Wechsel zu einer anderen Karte: Discord zurück an seinem Platz, ein Platzhalter an der Stelle von X", pl2 == [[vorher["x"]["x"], vorher["x"]["y"]]]
           and s.locator('#ei-schritte > [data-schritt="discord"]').count() == 1, (pl2, vorher["x"]))
    s.keyboard.press("Escape"); s.wait_for_selector("#ei-lightbox", state="hidden"); pruefe("… Esc schließt, Platzhalter weg", s.locator("#ei-schritte > .karte-platz").count() == 0)
    s.click('#ei-schritte > [data-schritt="discord"] .schritt-kopf'); s.wait_for_selector("#ei-lightbox:not([hidden])")
    s.click('[data-seite="uebersicht"]'); s.wait_for_timeout(300)
    pruefe("… Navigation bleibt bedienbar", s.is_visible("#s-uebersicht"))

    # ---------- Übersicht: Symbol „Bereit“ in App-Farbe ----------
    for modus in ("dark", "light"):
        s2 = s if modus == "dark" else oeffnen(b, modus="light")
        if not s2.is_visible("#s-uebersicht"): s2.click('[data-seite="uebersicht"]'); s2.wait_for_timeout(300)
        s2.evaluate("() => { Z = {...Z, obs: {...(Z.obs || {}), verbunden: true}, sitzung: null}; uebersicht(); }"); s2.wait_for_timeout(100)
        sz = s2.evaluate("() => { const e = getComputedStyle(document.querySelector('#ue-statusbereich .sb-zeichen')); return [document.querySelector('#ue-statusbereich').dataset.art, e.color, e.backgroundColor]; }")
        pruefe(f"Übersicht ({'dunkel' if modus == 'dark' else 'hell'}): „Bereit“-Symbol in App-Farbe statt Grün", sz == ["bereit", farbe(s2, "--akzent"), farbe(s2, "--info-flaeche")], sz)
        s2.evaluate("() => { Z = {...Z, sitzung: {status: 'wartet', wartet_noch: 5, ende: null, start: Date.now() / 1000}}; uebersicht(); }")
        pruefe(f"… „Live erkannt“ bleibt gelb", s2.evaluate("() => getComputedStyle(document.querySelector('#ue-statusbereich .sb-zeichen')).color") == farbe(s2, "--gelb"))
        s2.close()

    # ---------- schmal ----------
    s = oeffnen(b, 900, 600)
    e9 = s.evaluate("() => { const b = document.querySelector('#ei-bereich'); return {sw: b.scrollWidth, cw: b.clientWidth, quer: document.documentElement.scrollWidth}; }")
    pruefe("900×600: Kartenfläche ohne waagerechtes Scrollen", e9["sw"] <= e9["cw"] and e9["quer"] <= 900, e9)
    ks9 = s.evaluate(KARTEN)
    pruefe("900×600: Karten gleich groß, Titel nicht abgeschnitten", len({(k["b"], k["h"]) for k in ks9}) == 1
           and s.evaluate("() => [...document.querySelectorAll('#ei-schritte > .schritt h2')].filter(h => h.offsetParent).every(h => h.scrollWidth <= h.clientWidth + 1)"), ks9[:2])
    s.click('#ei-schritte > [data-schritt="x"] .schritt-kopf'); s.wait_for_selector("#ei-lightbox:not([hidden])"); s.wait_for_timeout(200)
    x9 = s.evaluate("""() => { const i = document.querySelector('.ei-lightbox-innen'), q = i.getBoundingClientRect(), o = document.querySelector('#ei-lightbox').getBoundingClientRect();
      return {sw: i.scrollWidth, cw: i.clientWidth, drin: q.left >= o.left - 1 && q.right <= o.right + 1 && q.bottom <= o.bottom + 1, letztes: !!document.querySelector('#ei-x-access_secret')}; }""")
    pruefe("900×600: offene Karte passt in die Fläche, kein waagerechtes Scrollen", x9["sw"] <= x9["cw"] and x9["drin"] and x9["letztes"], x9)
    s.fill("#ei-x-access_secret", "nur-test"); pruefe("… letztes Feld erreichbar", s.input_value("#ei-x-access_secret") == "nur-test"); s.fill("#ei-x-access_secret", "")
    pruefe("„GEHEIM“ nie im Fenster", "GEHEIM" not in s.content())
    s.close(); b.close()

# ---------- 0.21.0 (Wunsch 43): Karten „Einschalten“ und „Dein Kanal“ nur mit gewählten (oder eingerichteten) Plattformen ----------
frisch()
pruefe("0.21.0 {plattform}: ab Werk Twitch", api("einstellungen")["stream"]["plattformen"] == ["twitch"])
api("tutorial_antworten", {"programm": "obs", "streamen": ["kick"], "posten": ["discord"]}, "start")
st = api("einstellungen")["stream"]
pruefe("0.21.0 {plattform}: Antwort „nur Kick“ → Plattformen nur Kick, {link} = Kick (Twitch ohne Link fällt heraus)", st["plattformen"] == ["kick"] and st["hauptlink"] == "kick", st)
api("tutorial_merken", {"willkommen_gesehen": True})
FEST = """() => { if (window.__fest) return; window.__fest = true; const alt = api; api = (n, ...a) => n === 'zustand' && window.__Z ? Promise.resolve(window.__Z) : alt(n, ...a); }"""
with sync_playwright() as pw:
    b = pw.chromium.launch(args=["--no-proxy-server"]); s = oeffnen(b)
    zeilen = lambda sel, attr: s.evaluate("([sel, a]) => [...document.querySelectorAll(sel)].map(e => e.getAttribute(a))", [sel, attr])
    pruefe("0.21.0 Einschalten: nur Discord (gewählt), nicht X/Facebook/Instagram", zeilen("#ei-schalter .pf-zeile", "data-plattform") == ["discord"], zeilen("#ei-schalter .pf-zeile", "data-plattform"))
    pruefe("0.21.0 Dein Kanal: nur Kick (gewählt), nicht Twitch/YouTube", zeilen("#ei-links input[data-sp]", "data-sp") == ["kick"], zeilen("#ei-links input[data-sp]", "data-sp"))
    pruefe("0.21.0 Dein Kanal: Kick ist angehakt", s.is_checked('#ei-links input[data-sp="kick"]'))
    pruefe("0.21.0 Dein Kanal: einzige Zeile ist für {link} vorgewählt", s.evaluate("() => (document.querySelector('#ei-links input[name=hauptlink]:checked') || {}).value") == "kick")
    api("einstellungen_speichern", {"stream": {"links": {"twitch": "https://twitch.tv/fxde84"}}})
    s.evaluate("() => einrichtungFuellen(true)"); s.wait_for_timeout(300)
    pruefe("0.21.0 Dein Kanal: Twitch-Link schon gespeichert → Twitch-Zeile bleibt sichtbar (Reihenfolge wie bisher)", zeilen("#ei-links input[data-sp]", "data-sp") == ["twitch", "kick"], zeilen("#ei-links input[data-sp]", "data-sp"))
    karte(s, "stream"); s.fill("#ei-kanal", "FXDE84"); s.fill('#ei-links input[data-link="kick"]', "https://kick.com/fxde84")
    s.check('#ei-links input[data-sp="kick"]'); s.uncheck('#ei-links input[data-sp="twitch"]'); s.check('#ei-links input[name=hauptlink][value="kick"]')
    s.click("#ei-stream-speichern"); s.wait_for_timeout(500); st = api("einstellungen")["stream"]
    pruefe("0.21.0 Dein Kanal speichern: Kick-Link, Plattformen nur Kick, {link} = Kick, Twitch-Link bleibt erhalten", st["links"].get("kick") == "https://kick.com/fxde84"
           and st["plattformen"] == ["kick"] and st["hauptlink"] == "kick" and st["links"].get("twitch") == "https://twitch.tv/fxde84", st)
    karte_zu(s)
    s.evaluate(FEST)
    a = s.evaluate("""async () => { Z = {...Z, anzeigen: {quellen: ['obs', 'kick'], plattformen: ['discord', 'x']}}; window.__Z = Z; await einrichtungFuellen(false);
      return [...document.querySelectorAll('#ei-schalter .pf-zeile')].map(e => e.dataset.plattform); }""")
    pruefe("0.21.0 Einschalten: „+ Plattform hinzufügen“ (X dazu) → X erscheint", a == ["discord", "x"], a)

    # ---------- 0.21.0 (Wunsch 42): Video, Short, Premiere nur, wenn bei YouTube „Neue Videos … melden“ an ist ----------
    vid = """async (an) => { Z = {...Z, videos: {...(Z.videos || {}), an}, youtube: {...(Z.youtube || {}), angemeldet: an}, anzeigen: {quellen: ['obs', 'kick', 'youtube'], plattformen: ['discord', 'x']}};
      window.__Z = Z; await einrichtungFuellen(false); await vorlagenArten();
      const sicht = e => !!e && !e.hidden && !!e.offsetParent || (!!e && !e.hidden && !e.closest('[hidden]'));
      const dz = ['live', 'video', 'short', 'premiere'].map(a => sicht(document.querySelector(`[data-dz-art="${a}"]`).closest('label')));
      const vo = [...document.querySelectorAll('#vo-arten .art-knopf')].map(k => !k.hidden);
      return {dz, hinweis: sicht(document.querySelector('#ei-dz-videos-aus')), matrix: !document.querySelector('#ei-video-block').hidden,
              zeilen: [...document.querySelectorAll('#ei-video-matrix tr[data-plattform]')].map(t => t.dataset.plattform), vo}; }"""
    a = s.evaluate(vid, False)
    pruefe("0.21.0 Videos aus: Discord-Zuordnung zeigt nur Live-Start", a["dz"] == [True, False, False, False], a)
    pruefe("0.21.0 Videos aus: kurzer Hinweis, wo man es einschaltet", a["hinweis"], a)
    pruefe("0.21.0 Videos aus: Block „Neue Videos, Shorts und Premieren posten“ auf „Einschalten“ weg", not a["matrix"], a)
    pruefe("0.21.0 Videos aus: Vorlagen nur Reiter „Live-Start“", a["vo"] == [True, False, False, False], a)
    a = s.evaluate(vid, True)
    pruefe("0.21.0 Videos an: Discord-Zuordnung alle vier, kein Hinweis", a["dz"] == [True, True, True, True] and not a["hinweis"], a)
    pruefe("0.21.0 Videos an: Block da, Zeilen nur gewählte Plattformen (Discord, X)", a["matrix"] and a["zeilen"] == ["discord", "x"], a)
    pruefe("0.21.0 Videos an: Vorlagen alle vier Reiter", a["vo"] == [True, True, True, True], a)
    s.click('[data-seite="vorlagen"]'); s.wait_for_timeout(600); s.click('#vo-arten [data-art="short"]'); s.wait_for_timeout(400)
    s.evaluate(vid, False); s.wait_for_timeout(300)
    pruefe("0.21.0 Videos aus, während „Neuer Short“ offen ist → zurück auf „Live-Start“", s.evaluate("() => voArt") == "live"
           and "aktiv" in s.get_attribute('#vo-arten [data-art="live"]', "class"))
    s.click('[data-seite="einrichtung"]'); s.wait_for_timeout(400)
    # ---------- 0.21.1: „YouTube öffnen“ schließt Discord und öffnet YouTube ----------
    s.evaluate(vid, False); s.evaluate("() => { TS = {...TS, karten: [...new Set([...TS.karten, 'youtube'])]}; kartenZeigen(); discordZiele(); }")
    karte(s, "discord"); s.click("#ei-dz-youtube"); s.wait_for_timeout(400)
    pruefe("0.21.1 „YouTube öffnen“ → YouTube-Karte offen, Discord zu", s.locator('#ei-lb-inhalt > [data-schritt="youtube"]').count() == 1
           and s.locator('#ei-lb-inhalt > [data-schritt="discord"]').count() == 0)
    karte_zu(s)
    # ---------- 0.21.1: Vorschau „So würde gepostet“ nur gewählte Plattformen und Ereignisse ----------
    s.click('[data-seite="uebersicht"]'); s.wait_for_timeout(400)
    s.evaluate(vid, False)
    opt = lambda: s.evaluate("() => [...document.querySelectorAll('#trocken-art option')].filter(o => !o.hidden && !o.disabled).map(o => o.value)")
    pruefe("0.21.1 Vorschau: Videos aus → Ereignis nur „Live-Start“", opt() == ["live"], opt())
    s.click("#trocken-knopf"); s.wait_for_selector("#trocken-ergebnis [data-trocken]")
    tr = s.evaluate("() => [...document.querySelectorAll('#trocken-ergebnis [data-trocken]')].map(e => e.dataset.trocken)")
    pruefe("0.21.1 Vorschau: nur gewählte Plattformen (Discord, X)", tr == ["discord", "x"], tr)
    s.evaluate(vid, True)
    pruefe("0.21.1 Vorschau: Videos an → alle vier Ereignisse", opt() == ["live", "video", "short", "premiere"], opt())
    s.select_option("#trocken-art", "short"); s.evaluate(vid, False)
    pruefe("0.21.1 Vorschau: Videos wieder aus → Auswahl springt auf „Live-Start“", s.input_value("#trocken-art") == "live")
    s.click('[data-seite="einrichtung"]'); s.wait_for_timeout(400)
    ziel_vorher = api("einstellungen")["meldungen"]["video"]["discord_ziel"]
    s.evaluate(vid, True); s.evaluate(vid, False)
    pruefe("0.21.0 Aus- und wieder Einschalten löscht keine gespeicherte Zuordnung", api("einstellungen")["meldungen"]["video"]["discord_ziel"] == ziel_vorher)

    # ---------- 0.21.0 (Nachtrag): Vorlagen nur mit gewählten Plattformen ----------
    reiter = "() => [...document.querySelectorAll('#s-vorlagen .reiter-knopf')].filter(k => !k.hidden).map(k => k.dataset.vorlage)"
    s.evaluate("async () => { Z = {...Z, anzeigen: {quellen: ['obs', 'kick'], plattformen: ['discord']}}; window.__Z = Z; }")
    s.click('[data-seite="vorlagen"]'); s.wait_for_timeout(700)
    pruefe("0.21.0 Vorlagen: nur Reiter Discord (gewählt)", s.evaluate(reiter) == ["discord"], s.evaluate(reiter))
    pruefe("0.21.0 Vorlagen: „In andere Plattform kopieren“ weg, wenn es keine andere gibt", s.is_hidden("#vo-kopieren-knopf"))
    s.evaluate("async () => { Z = {...Z, anzeigen: {quellen: ['obs', 'kick'], plattformen: ['discord', 'instagram']}}; window.__Z = Z; vorlagenArten(); }")
    pruefe("0.21.0 Vorlagen: Instagram dazu → Reiter Discord und Instagram", s.evaluate(reiter) == ["discord", "instagram"], s.evaluate(reiter))
    s.click("#vo-kopieren-knopf"); s.wait_for_timeout(200)
    km = s.evaluate("() => [...document.querySelectorAll('#vo-kopieren-menue [data-kopieren]')].map(k => k.dataset.kopieren)")
    pruefe("0.21.0 Vorlagen: Kopieren bietet nur Instagram an", km == ["instagram"], km); s.click("#s-vorlagen .vo-kopf h1")
    s.click('#s-vorlagen .reiter-knopf[data-vorlage="instagram"]'); s.wait_for_timeout(400)
    s.evaluate("async () => { Z = {...Z, anzeigen: {quellen: ['obs', 'kick'], plattformen: ['discord']}}; window.__Z = Z; vorlagenArten(); }"); s.wait_for_timeout(300)
    pruefe("0.21.0 Vorlagen: offene Plattform nicht mehr gewählt → zurück auf Discord", s.evaluate("() => voP") == "discord" and "aktiv" in s.get_attribute('#s-vorlagen .reiter-knopf[data-vorlage="discord"]', "class"))
    s.evaluate("async () => { Z = {...Z, anzeigen: {quellen: ['obs'], plattformen: []}}; window.__Z = Z; vorlagenArten(); }")
    pruefe("0.21.0 Vorlagen: gar nichts gewählt → alle vier Reiter", len(s.evaluate(reiter)) == 4)
    s.close(); b.close()

# ---------- 0.21.3 (Programm-Wahl, UI-Teil; doku/technik-an-ui-2026-12-11-programm-wahl.md) ----------
frisch()
api("tutorial_antworten", {"programm": "weiss-nicht", "streamen": ["kick"], "posten": ["discord"]}, "start")
api("tutorial_merken", {"willkommen_gesehen": True})
pruefe("0.21.3 Ausgang: „Weiß ich nicht“ → Wahl offen", api("zustand")["programm"]["wahl"] == "offen")
with sync_playwright() as pw:
    b = pw.chromium.launch(args=["--no-proxy-server"]); s = oeffnen(b)
    ki = s.evaluate("() => { const i = kartenInfo('obs', Z, E); return [i.punkt, i.zeilen]; }")
    pruefe("0.21.3 Karte zu: „Programm noch nicht gewählt“, grau, kein OBS", ki == ["offen", ["Programm noch nicht gewählt"]], ki)
    pruefe("0.21.3 Kontrollpunkt heißt „Programm gewählt“", s.evaluate("() => kpName('programm:gewaehlt')") == "Programm gewählt")
    karte(s, "obs")
    sicht = lambda sel: s.evaluate("sel => { const e = document.querySelector(sel); return !!e && !e.closest('[hidden]'); }", sel)
    pruefe("0.21.3 Karte offen: zuerst die Auswahl, Felder (Adresse, Port, Passwort, Test) noch nicht", sicht("#ei-programm-wahl") and not sicht("#ei-programm-felder"))
    wahl = s.evaluate("() => [...document.querySelectorAll('#ei-programm-wahl [data-wahl]')].map(k => k.dataset.wahl)")
    pruefe("0.21.3 Auswahl: die fünf Programme aus Z.programm.liste und „Nur über Kanal“", wahl == [x[0] for x in api("zustand")["programm"]["liste"]] + ["kanal"] and len(wahl) == 6, wahl)
    pruefe("0.21.3 Marke in der Karte: „noch nicht gewählt“", "noch nicht gewählt" in s.text_content("#ei-obs-stand"))
    s.click('#ei-programm-wahl [data-wahl="streamlabs"]'); s.wait_for_timeout(800)
    z = api("zustand")["programm"]; ts = api("tutorial_stand")
    pruefe("0.21.3 Streamlabs gewählt → gespeichert (Wahl, Antwort)", z["wahl"] == "streamlabs" and ts["antworten"]["programm"] == "streamlabs", [z["wahl"], ts["antworten"].get("programm")])
    pruefe("0.21.3 … Auswahl weg, Felder da, Programmliste steht auf Streamlabs, Karte bleibt offen", not sicht("#ei-programm-wahl") and sicht("#ei-programm-felder")
           and s.input_value("#ei-programm") == "streamlabs" and s.locator('#ei-lb-inhalt > [data-schritt="obs"]').count() == 1)
    karte_zu(s)
    # zurück auf „offen“ und „Nur über Kanal“ wählen
    api("einstellungen_speichern", {"programm": {"art": ""}}); api("tutorial_antworten", {"programm": "weiss-nicht", "streamen": ["kick"], "posten": ["discord"]}, "start")
    s.evaluate("async () => { await zustandLaden(); await tfLaden(); await einrichtungFuellen(true); }"); s.wait_for_timeout(300)
    karte(s, "obs"); s.click('#ei-programm-wahl [data-wahl="kanal"]'); s.wait_for_timeout(800)
    pruefe("0.21.3 „Nur über Kanal“ → Wahl kanal, Karte zu und ausgeblendet", api("zustand")["programm"]["wahl"] == "kanal" and s.is_hidden("#ei-lightbox")
           and s.evaluate("() => document.querySelector('#ei-schritte > [data-schritt=\"obs\"]').hidden"))
    s.close(); b.close()

pruefe("keine Fehler in der Browser-Konsole", not fehler, fehler)
pruefe("„GEHEIM“ in keiner Datei der App-Daten", not geheim_suchen(), geheim_suchen())
app_stoppen()
fertig()
