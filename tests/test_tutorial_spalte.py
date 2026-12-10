"""Tutorial-Spalte neu (0.18.0, Auftrag doku/tutorial-an-ui-2026-12-07-tutorial-spalte.md, Plan doku/tutorial-spalte-0-18-plan.md):
Tabs rechts (Stand, Tastatur, Stelle bleibt), „Alle Schritte“ zu, Bildmarke [[bild: …]] im Text, Übergang „bild:“,
kein grüner Rahmen, Breiten (breit/schmal), „Dein Setup“ mit „bis zu“, Live-Erkennung aus „### Setup“, Unterzeile aus willkommen.md."""
import atexit, json, re, time
from hilfe import *
from playwright.sync_api import sync_playwright

# ---------- Testtexte: Bildmarken in einer Kopie von youtube.md (nur /tmp/lp-test/app, nicht der Projektordner) ----------
YT = APP / "tutorial" / "youtube.md"; BI = APP / "tutorial" / "bilder.md"; WI = APP / "tutorial" / "willkommen.md"
YT_ALT, BI_ALT, WI_ALT = YT.read_text(encoding="utf-8"), BI.read_text(encoding="utf-8"), WI.read_text(encoding="utf-8")
def zurueck(): YT.write_text(YT_ALT, encoding="utf-8"); BI.write_text(BI_ALT, encoding="utf-8"); WI.write_text(WI_ALT, encoding="utf-8")
atexit.register(zurueck)   # auch wenn eine Prüfung abbricht: die nächsten Testdateien sehen die echten Texte
def schritt_ersetzen(text, sid, f):
    """Block „## Schritt: sid“ bis zum nächsten „## Schritt:“ mit f umschreiben."""
    m = re.search(rf"^## Schritt: {sid}\n.*?(?=^## Schritt: |\Z)", text, flags=re.S | re.M); assert m, sid
    return text[:m.start()] + f(m.group(0)) + text[m.end():]
def yt_projekt(b):
    b = b.replace("bild: yt-projekt-neu\n", "")                                    # neu: nur Marken, kein Feld
    b = re.sub(r"^\s*\[\[bild: [^\]]*\]\]\n", "", b, flags=re.M)                    # echte Marken (seit 07.12.) weg – der Test setzt eigene
    b = b.replace("### Was machst du gerade?\n", "### Was machst du gerade?\n[[bild: test-ohne-png]]\n[[bild: gibt-es-nicht]]\n", 1)   # PNG fehlt / unbekannt → nichts
    b = re.sub(r"(^3\. \*\*Projektname:\*\*.*\n)", r"\1[[bild: yt-projekt-neu]]\n", b, flags=re.M)                # nach Punkt 3, eingerückt
    b = b.replace("### Typische Fehler\n", "### Typische Fehler\n- Erst ein Bild:\n  [[bild: yt-client-typ]]\n", 1)   # zweite Marke, anderer Abschnitt
    return b
def yt_client_alt(b):   # Übergang prüfen: alte Form mit Feld „bild:“ und ohne Marke (die echten Texte haben seit 07.12. nur Marken)
    b = re.sub(r"^\s*\[\[bild: [^\]]*\]\]\n", "", b, flags=re.M)
    return re.sub(r"^(kontrollpunkt:.*\n)", r"\1bild: yt-client-typ\n", b, count=1, flags=re.M)
YT.write_text(schritt_ersetzen(schritt_ersetzen(YT_ALT, "yt-projekt", yt_projekt), "yt-client", yt_client_alt), encoding="utf-8")
WI.write_text(re.sub(r"^ueberspringen_hinweis:.*$", "ueberspringen_hinweis: Testhinweis aus willkommen.md – alles später unter „Einrichtung“.", WI_ALT, flags=re.M), encoding="utf-8")
BI.write_text(BI_ALT + "\n## Bild: test-ohne-png\nNur für den Test – zu dieser Kennung gibt es keine PNG.\n", encoding="utf-8")

A = {"programm": "obs", "streamen": ["twitch", "youtube"], "posten": ["instagram"]}
META = {"ig_konto": "privat", "fb_profil": "ja", "fb_seite": "keine", "meta_business": "keins", "meta_entwickler": "nein", "datenschutz_seite": "nein"}
fehler = []

def oeffnen(b, breite=1600, hoehe=950, modus="dark"):
    basis, schl = adresse()
    s = b.new_page(viewport={"width": breite, "height": hoehe}, color_scheme=modus)
    s.on("console", lambda m: fehler.append(m.text) if m.type == "error" else None); s.on("pageerror", lambda e: fehler.append(str(e)))
    s.goto(f"{basis}/index.html#schluessel={schl}"); s.wait_for_timeout(1500); popup_zu(s)
    if not s.is_visible("#s-einrichtung"): s.click('[data-seite="einrichtung"]'); s.wait_for_timeout(400)
    s.wait_for_selector("#tf-tabs [role=tab]"); return s
def tabs(s): return s.eval_on_selector_all("#tf-tabs [role=tab]", "l => l.map(x => x.dataset.baustein)")
def gewaehlt(s): return s.eval_on_selector_all('#tf-tabs [role=tab][aria-selected="true"]', "l => l.map(x => x.dataset.baustein)")
def fokus(s): return s.evaluate("() => (document.activeElement && document.activeElement.dataset.baustein) || ''")
def stand_text(s, b): return s.inner_text(f'#tf-tabs [data-baustein="{b}"] .tf-tab-stand').strip()
def rechteck(s, sel): return s.evaluate("sel => { const e = document.querySelector(sel); if (!e) return null; const r = e.getBoundingClientRect(); return {l: r.left, r: r.right, o: r.top, u: r.bottom, b: r.width, h: r.height}; }", sel)
def r40(s, sel): return s.evaluate("sel => document.querySelector(sel).getBoundingClientRect().width", sel)
def tab(s, b): s.click(f'#tf-tabs [data-baustein="{b}"]'); s.wait_for_selector(f'#tf-tabs [data-baustein="{b}"][aria-selected="true"]'); s.wait_for_timeout(150)

frisch()
api("tutorial_antworten", A, "start"); api("tutorial_merken", {"willkommen_gesehen": True, "aktiv": "obs"})
st = api("tutorial_stand"); plan = [p["id"] for p in st["plan"]]
pruefe("Ausgang: Plan OBS, Twitch, YouTube, Meta, Kanal", plan == ["obs", "twitch", "youtube", "meta", "kanal"], plan)
I = api("tutorial_inhalt")
pruefe("Ausgang: Testbild ohne PNG ist bekannt, aber nicht da; yt-projekt-neu ist da", I["bilder"]["test-ohne-png"]["da"] is False and I["bilder"]["yt-projekt-neu"]["da"] is True)

with sync_playwright() as pw:
    b = pw.chromium.launch(args=["--no-proxy-server"]); s = oeffnen(b)

    # ---------- Tabs ----------
    pruefe("Prüffall 1: ein Tab je Baustein in Planreihenfolge", tabs(s) == plan, tabs(s))
    pruefe("… Tab-Leiste ist role=tablist, Panel role=tabpanel", s.locator("#tf [role=tablist]").count() == 1 and s.locator("#tf [role=tabpanel]").count() == 1)
    pruefe("… jeder Tab mit Symbol und Titel", all(s.locator(f'#tf-tabs [data-baustein="{p["id"]}"] svg.symbol').count() == 1
           and p["titel"] in s.inner_text(f'#tf-tabs [data-baustein="{p["id"]}"] .tf-tab-name') for p in st["plan"]))
    pruefe("… genau ein Tab gewählt (OBS), Panel gehört zu ihm", gewaehlt(s) == ["obs"]
           and s.get_attribute("#tf [role=tabpanel]", "aria-labelledby") == s.get_attribute('#tf-tabs [data-baustein="obs"]', "id"))
    pruefe("… Roving-Tabindex: nur der gewählte Tab ist per Tab-Taste erreichbar", s.eval_on_selector_all("#tf-tabs [role=tab]", "l => l.map(x => x.tabIndex)") == [0, -1, -1, -1, -1])
    pruefe("… Stand offen: „0/n“", stand_text(s, "twitch") == "0/" + str(next(p["gesamt"] for p in st["plan"] if p["id"] == "twitch")), stand_text(s, "twitch"))
    pruefe("… keine Liste zum Aufklappen, kein Kopf, kein Nebeneinander mehr", s.locator(".tf-b, .tf-kopf, .tf-zwei, #tf-plan").count() == 0)
    pruefe("„Alle Schritte“ ist zugeklappt", s.locator("details.tf-auf:has(#tf-liste)").count() == 1 and not s.eval_on_selector("details.tf-auf:has(#tf-liste)", "d => d.open"))
    s.click("details.tf-auf:has(#tf-liste) > summary"); s.wait_for_timeout(100)
    pruefe("… lässt sich aufklappen", s.is_visible("#tf-liste"))

    # Stand im Tab: angefangen, fertig, fast
    obs_ids = [x["id"] for x in st["plan"][0]["schritte"]]
    tw_ids = [x["id"] for x in next(p for p in st["plan"] if p["id"] == "twitch")["schritte"]]
    api("tutorial_merken", {"erledigt": {tw_ids[0]: True}}); s.click('[data-seite="uebersicht"]'); s.click('[data-seite="einrichtung"]'); s.wait_for_timeout(300)
    s.reload(); s.wait_for_timeout(1500); popup_zu(s)
    if not s.is_visible("#s-einrichtung"): s.click('[data-seite="einrichtung"]'); s.wait_for_timeout(400)
    pruefe("Stand angefangen: „1/3“ (Twitch)", stand_text(s, "twitch") == f"1/{len(tw_ids)}", stand_text(s, "twitch"))
    # 0.18.1 (Wunsch 39): OBS-Schritte nur angeklickt → „fast“ (Test fehlt); erst der echte OBS-Test macht „fertig“
    api("tutorial_merken", {"erledigt": {i: True for i in obs_ids}})
    s.reload(); s.wait_for_timeout(1500); popup_zu(s)
    if not s.is_visible("#s-einrichtung"): s.click('[data-seite="einrichtung"]'); s.wait_for_timeout(400)
    pruefe("Wunsch 39: OBS nur angeklickt → Tab „fast“, Erklärung „Test in der App fehlt“, kein ✔", stand_text(s, "obs") == "●"
           and "Test in der App fehlt" in (s.get_attribute('#tf-tabs [data-baustein="obs"]', "title") or ""), stand_text(s, "obs"))
    api("einstellungen_speichern", {"obs": {"host": "127.0.0.1", "port": OBS_PORT}})
    api("zugang_speichern", "obs", {"passwort": OBS_PW}); api("zugang_testen", "obs"); warten_aufgabe()
    api("tutorial_antworten", META, "meta")
    mp = next(p for p in api("tutorial_stand")["plan"] if p["id"] == "meta")
    api("tutorial_merken", {"erledigt": {x["id"]: True for x in mp["schritte"] if not x["pflicht"]}})
    s.reload(); s.wait_for_timeout(1500); popup_zu(s)
    if not s.is_visible("#s-einrichtung"): s.click('[data-seite="einrichtung"]'); s.wait_for_timeout(400)
    st = api("tutorial_stand"); stat = {p["id"]: p["status"] for p in st["plan"]}
    pruefe("Ausgang: OBS fertig (Test geklappt), Meta fast", stat["obs"] == "fertig" and stat["meta"] == "fast", stat)
    pruefe("Stand fertig: ✔ (grün)", stand_text(s, "obs") == "✔" and "ok" in s.get_attribute('#tf-tabs [data-baustein="obs"] .tf-tab-stand', "class"))
    pruefe("Stand fast: gelber Punkt mit Erklärung", "fast" in s.get_attribute('#tf-tabs [data-baustein="meta"] .tf-tab-stand', "class")
           and "fast fertig" in (s.get_attribute('#tf-tabs [data-baustein="meta"]', "title") or ""))
    farbe = s.evaluate("() => [getComputedStyle(document.querySelector('#tf-tabs [data-baustein=meta] .tf-tab-stand')).color, getComputedStyle(document.documentElement).getPropertyValue('--gelb').trim()]")
    pruefe("… Punkt in --gelb", farbe[0] == s.evaluate(f"() => {{ const d = document.createElement('i'); d.style.color = '{farbe[1]}'; document.body.append(d); const c = getComputedStyle(d).color; d.remove(); return c; }}"), farbe)

    # Klick wechselt, Stelle je Baustein bleibt
    tab(s, "youtube")
    pruefe("Prüffall 1: Klick wechselt den Tab, Panel zeigt YouTube", gewaehlt(s) == ["youtube"] and api("tutorial_stand")["aktiv"] == "youtube"
           and s.get_attribute("#tf [role=tabpanel]", "aria-labelledby") == s.get_attribute('#tf-tabs [data-baustein="youtube"]', "id"))
    if s.locator("#tf-bfragen").count():   # YouTube fragt vorab nach der Datenschutz-Seite – hier schon beantwortet
        pass
    for _ in range(2): s.click("#tf-weiter"); s.wait_for_timeout(250)
    yt_stelle = s.get_attribute(".tf-schritt", "data-schritt")
    tab(s, "twitch"); tab(s, "youtube")
    pruefe("… Stelle je Baustein bleibt beim Tab-Wechsel", s.get_attribute(".tf-schritt", "data-schritt") == yt_stelle, yt_stelle)

    # Tastatur
    s.focus('#tf-tabs [data-baustein="youtube"]')
    s.keyboard.press("ArrowDown"); f1 = fokus(s); s.keyboard.press("ArrowUp"); s.keyboard.press("ArrowUp"); f2 = fokus(s)
    pruefe("Prüffall 2: Pfeil runter/hoch bewegt den Fokus, wählt aber noch nicht", f1 == "meta" and f2 == "twitch" and gewaehlt(s) == ["youtube"], (f1, f2))
    s.keyboard.press("Enter"); s.wait_for_selector('#tf-tabs [data-baustein="twitch"][aria-selected="true"]'); s.wait_for_timeout(200)
    pruefe("… Enter wählt, Fokus bleibt auf dem Tab", gewaehlt(s) == ["twitch"] and fokus(s) == "twitch")
    s.keyboard.press("End"); f3 = fokus(s); s.keyboard.press("ArrowDown"); f4 = fokus(s); s.keyboard.press("Home"); f5 = fokus(s)
    pruefe("… Ende/Pos1 und Umlauf", f3 == "kanal" and f4 == "obs" and f5 == "obs", (f3, f4, f5))
    s.keyboard.press("ArrowDown"); s.keyboard.press(" "); s.wait_for_selector('#tf-tabs [data-baustein="twitch"][aria-selected="true"]')
    s.keyboard.press("ArrowDown"); s.keyboard.press(" "); s.wait_for_selector('#tf-tabs [data-baustein="youtube"][aria-selected="true"]'); s.wait_for_timeout(200)
    pruefe("… Leertaste wählt", gewaehlt(s) == ["youtube"] and fokus(s) == "youtube")
    pruefe("… Roving-Tabindex folgt der Auswahl", s.get_attribute('#tf-tabs [data-baustein="youtube"]', "tabindex") == "0"
           and s.get_attribute('#tf-tabs [data-baustein="obs"]', "tabindex") == "-1")

    # Tab-Leiste bleibt beim Scrollen stehen
    vor = rechteck(s, "#tf-tabs"); s.eval_on_selector("#tf-panel", "e => e.scrollTop = e.scrollHeight"); s.wait_for_timeout(150)
    nach = rechteck(s, "#tf-tabs"); gescrollt = s.eval_on_selector("#tf-panel", "e => e.scrollTop")
    pruefe("Tab-Leiste bleibt beim Scrollen stehen", gescrollt > 50 and abs(vor["o"] - nach["o"]) < 1, (gescrollt, vor, nach))

    # Unter den Tabs: „+ Plattform hinzufügen“ (0.19.0: „Tutorial ausblenden“ ist jetzt der Knopf „Tutorial“ im Kopf der Einrichtung)
    lt, pl = rechteck(s, "#tf-tabs [role=tab]:last-child"), rechteck(s, "#tf-plattform")
    pruefe("„+ Plattform hinzufügen“ unter den Tabs, kein „Tutorial ausblenden“ mehr in der Leiste", pl["o"] >= lt["u"] - 1 and s.locator("#tf-ausblenden").count() == 0
           and "Plattform hinzufügen" in s.inner_text("#tf-plattform"), (lt, pl))
    s.click("#tf-plattform"); s.wait_for_selector("#assistent:not([hidden])")
    pruefe("… „+ Plattform hinzufügen“ öffnet den Assistenten", s.get_attribute("#assistent", "data-seite") == "frage-programm"); popup_zu(s)

    # ---------- Bildmarke ----------
    s.click("details.tf-auf:has(#tf-liste) > summary"); s.click('#tf-liste [data-zu="yt-projekt"]'); s.wait_for_selector('.tf-schritt[data-schritt="yt-projekt"]')
    s.wait_for_selector('.tf-schritt .tf-bild[data-bild="yt-projekt-neu"] img[src^="data:image/png"]', timeout=5000)
    lage = s.evaluate("""() => {
      const b = document.querySelector('.tf-schritt .tf-bild[data-bild="yt-projekt-neu"]'), li = b.closest('li'), k = b.closest('.tf-kasten');
      const ol = li && li.parentElement, lis = ol ? [...ol.children] : [], i = lis.indexOf(li);
      const rb = b.getBoundingClientRect(), rk = k.getBoundingClientRect(), rl = li.getBoundingClientRect();
      return {imKasten: !!k, liText: li ? li.textContent : '', i, nach: lis[i + 1] ? lis[i + 1].textContent : '', listen: k.querySelectorAll('ol').length,
              bl: rb.left, kl: rk.left, bb: rb.width, lb: rl.width, br: rb.right, lr: rl.right};
    }""")
    pruefe("Prüffall 3: Bild nach der Zeile davor, im Listenpunkt (eingerückt)", lage["imKasten"] and "Projektname" in lage["liText"] and lage["i"] == 2
           and lage["bl"] > lage["kl"] + 10 and "Erstellen" in lage["nach"], lage)
    pruefe("… die Liste läuft danach weiter (eine Liste, nicht zwei)", lage["listen"] == 1, lage)
    pruefe("… volle Breite der Lesespalte (Breite des Listentexts)", abs(lage["bb"] - lage["lb"]) <= 2, lage)
    pruefe("… PNG fehlt oder unbekannt → nichts (kein Bild, keine Marke als Text)", s.locator('[data-bild="test-ohne-png"], [data-bild="gibt-es-nicht"]').count() == 0
           and "[[" not in s.inner_text("#tf") and "bild:" not in s.inner_text("#tf"))
    s.click('.tf-schritt details.tf-auf:has-text("Typische Fehler") > summary'); s.wait_for_timeout(100)
    pruefe("… mehrere Marken je Schritt, auch in anderen Abschnitten", s.locator('.tf-schritt .tf-bild[data-bild="yt-client-typ"]').count() == 1
           and s.locator(".tf-schritt .tf-bild").count() == 2)
    s.click('.tf-schritt .tf-bild[data-bild="yt-projekt-neu"]'); s.wait_for_selector("#tf-zoom:not([hidden])")
    pruefe("… Klick vergrößert (tf-zoom)", s.get_attribute("#tf-zoom-bild", "src").startswith("data:image/png") and s.get_attribute("#tf-zoom-bild", "alt") == I["bilder"]["yt-projekt-neu"]["text"])
    s.keyboard.press("Escape"); s.wait_for_timeout(150); pruefe("… Esc schließt", s.is_hidden("#tf-zoom"))

    # Übergang: nur „bild:“ → Bild am Ende von „So geht's“
    s.click("details.tf-auf:has(#tf-liste) > summary"); s.click('#tf-liste [data-zu="yt-client"]'); s.wait_for_selector('.tf-schritt[data-schritt="yt-client"]')
    s.wait_for_selector('.tf-schritt .tf-bild[data-bild="yt-client-typ"] img[src^="data:image/png"]', timeout=5000)
    ue = s.evaluate("""() => { const b = document.querySelector('.tf-schritt .tf-bild'), k = b.parentElement, rk = k.getBoundingClientRect(), rb = b.getBoundingClientRect();
      return {kasten: k.classList.contains('tf-kasten'), letzter: k.lastElementChild === b, so: k.textContent.includes("So geht's"), bb: rb.width, kb: rk.width}; }""")
    pruefe("Prüffall 4: nur „bild:“ → Bild am Ende von „So geht's“, volle Breite", ue["kasten"] and ue["letzter"] and ue["so"] and ue["bb"] > ue["kb"] - 30, ue)

    # ---------- Kein grüner Rahmen ----------
    rahmen_js = """sel => { const e = document.querySelector(sel), c = getComputedStyle(e); return [c.borderTopColor, c.boxShadow, c.borderTopWidth]; }"""
    pruefe("Prüffall 5: keine Karte trägt die Klasse „naechster“", s.locator(".schritt.naechster").count() == 0)
    r_obs, r_kanal = s.evaluate(rahmen_js, '#ei-schritte > [data-schritt="obs"]'), s.evaluate(rahmen_js, '#ei-schritte > [data-schritt="stream"]')
    pruefe("… vorgeschlagene Karte sieht in der Liste aus wie die anderen", r_obs == r_kanal and r_obs[1] == "none", (r_obs, r_kanal))
    s.click('#ei-schritte > [data-schritt="meta"] .schritt-kopf'); s.wait_for_selector('#ei-lb-inhalt > [data-schritt="meta"]')
    r_lb = s.evaluate(rahmen_js, '#ei-lb-inhalt > [data-schritt="meta"]')
    pruefe("… auch in der geöffneten Karte kein Akzent-Rahmen", r_lb[1] == "none" and (r_lb[2] == "0px" or r_lb[0] == r_kanal[0]), (r_lb, r_kanal))
    pruefe("… das Schild „Tutorial …“ bleibt", "Tutorial:" in s.inner_text('#ei-lb-inhalt [data-schritt="meta"] .marke-tut'))
    s.click("#ei-lb-x")

    # ---------- Breite ----------
    s.set_viewport_size({"width": 1920, "height": 1080}); s.wait_for_timeout(300)
    m = s.evaluate("""() => { const rem = parseFloat(getComputedStyle(document.documentElement).fontSize), w = sel => document.querySelector(sel).getBoundingClientRect().width;
      const t = document.querySelector('#tf-panel .tf-schritt') || document.querySelector('#tf-panel');
      return {rem, lese: t.getBoundingClientRect().width, leiste: w('#tf-leiste'), tf: w('#tf'), karten: w('.ei-rahmen'), orient: document.querySelector('#tf-tabs').getAttribute('aria-orientation')}; }""")
    pruefe("Breit (1920): Lesespalte ≤ 40 rem, Tab-Leiste ≈ 8 rem, Karten bekommen den Rest", m["lese"] <= 40 * m["rem"] + 1 and 7 * m["rem"] <= m["leiste"] <= 9.5 * m["rem"]
           and m["karten"] > m["tf"] and m["orient"] == "vertical", m)
    s.set_viewport_size({"width": 1280, "height": 800}); s.wait_for_timeout(300)
    m = s.evaluate("() => ({tf: document.querySelector('#tf').getBoundingClientRect().width, sp: document.querySelector('#ei-spalten').getBoundingClientRect().width})")
    pruefe("1280: Tutorial höchstens 60 % der Breite", m["tf"] <= 0.6 * m["sp"] + 2, m)

    # Schmales Fenster: Tabs oben, waagerecht, scrollbar, nichts abgeschnitten
    for breite, hoehe in ((900, 600), (760, 600)):
        s.set_viewport_size({"width": breite, "height": hoehe}); s.wait_for_timeout(400)
        n = s.evaluate("""() => { const l = document.querySelector('#tf-tabs'), p = document.querySelector('#tf-panel'), tf = document.querySelector('#tf');
          const rl = l.getBoundingClientRect(), rp = p.getBoundingClientRect(), tabs = [...l.querySelectorAll('[role=tab]')];
          return {oben: rl.bottom <= rp.top + 1, orient: l.getAttribute('aria-orientation'), quer: getComputedStyle(l).overflowX,
                  tfUeber: tf.scrollWidth - tf.clientWidth, seite: document.documentElement.scrollWidth - innerWidth,
                  geschnitten: tabs.filter(t => t.scrollWidth > t.clientWidth + 1 || t.scrollHeight > t.clientHeight + 1).map(t => t.dataset.baustein),
                  hoch: Math.max(...tabs.map(t => t.getBoundingClientRect().height)), panelHoch: rp.height,
                  aktivSichtbar: (() => { const r = l.querySelector('[aria-selected="true"]').getBoundingClientRect(); return r.left >= rl.left - 1 && r.right <= rl.right + 1; })()}; }""")
        pruefe(f"Schmal ({breite}×{hoehe}): Tabs waagerecht oben, scrollbar, nichts abgeschnitten", n["oben"] and n["orient"] == "horizontal" and n["quer"] in ("auto", "scroll")
               and n["tfUeber"] <= 1 and n["seite"] <= 1 and not n["geschnitten"] and n["panelHoch"] > 150 and n["aktivSichtbar"], n)
    s.focus('#tf-tabs [aria-selected="true"]'); vorher = fokus(s); s.keyboard.press("ArrowRight"); nachher = fokus(s)
    pruefe("… waagerecht: Pfeil rechts bewegt den Fokus", nachher != vorher and nachher, (vorher, nachher))
    s.set_viewport_size({"width": 1600, "height": 950}); s.wait_for_timeout(300)

    # Ausblenden
    vor_aus = (gewaehlt(s), s.get_attribute(".tf-schritt", "data-schritt"))
    s.click("#ei-tutorial-knopf"); s.wait_for_selector("#tf-panel", state="detached")
    pruefe("Knopf „Tutorial“ klappt den Inhalt ein (0.20.0)", s.get_attribute("#ei-tutorial-knopf", "aria-pressed") == "false" and api("tutorial_stand")["zu"])
    s.click("#ei-tutorial-knopf"); s.wait_for_selector("#tf-panel")
    pruefe("… und wieder ein, gleicher Tab an der gemerkten Stelle", (gewaehlt(s), s.get_attribute(".tf-schritt", "data-schritt")) == vor_aus, vor_aus)
    pruefe("„GEHEIM“ nie im Fenster", "GEHEIM" not in s.content())
    s.close()

    # ---------- „Dein Setup“: bis zu …, Live-Erkennung aus ### Setup ----------
    frisch(); api("tutorial_antworten", {"programm": "streamlabs", "streamen": ["twitch", "youtube"], "posten": ["discord", "instagram"]}, "start")
    api("tutorial_merken", {"willkommen_gesehen": True}); s = oeffnen(b)
    s.click("#tf-plattform"); s.wait_for_selector("#assistent:not([hidden])")
    for _ in range(3): s.click("#as-weiter"); s.wait_for_timeout(150)
    s.wait_for_selector("#as-bausteine li[data-baustein]")
    zahl = lambda bid: s.inner_text(f'#as-bausteine [data-baustein="{bid}"] .as-zahl')
    pruefe("Prüffall 6: vor den Meta-Fragen „bis zu … Schritte“ bei Meta, Discord und YouTube", zahl("meta").startswith("bis zu ") and zahl("discord").startswith("bis zu ")
           and zahl("youtube").startswith("bis zu "), (zahl("meta"), zahl("discord"), zahl("youtube")))
    pruefe("… ohne Baustein-Fragen die genaue Zahl", re.fullmatch(r"\d+ Schritte?", zahl("twitch")) is not None, zahl("twitch"))
    I = api("tutorial_inhalt")
    pruefe("… Live-Erkennung aus „### Setup“ mit Plattformen", s.inner_text("#as-setup-live") == "Live-Erkennung: " + I["setup"]["programm"]["streamlabs"] + " · Twitch, YouTube",
           s.inner_text("#as-setup-live"))
    popup_zu(s)
    tab(s, "meta"); s.wait_for_selector("#tf-bfragen")
    s.check('#tf-bfragen [data-frage="ig_konto"] input[value="privat"]'); s.evaluate("() => tfZeichnen()"); s.wait_for_timeout(150)
    pruefe("Angeklickte, noch nicht bestätigte Baustein-Antwort übersteht ein Neuzeichnen", s.is_checked('#tf-bfragen [data-frage="ig_konto"] input[value="privat"]'))
    api("tutorial_antworten", META, "meta")
    api("tutorial_antworten", {"discord_server": next(a for a, _ in next(f for f in I["fragen"] if f["id"] == "discord_server")["antworten"])}, "discord")
    s.reload(); s.wait_for_timeout(1500); popup_zu(s)
    if not s.is_visible("#s-einrichtung"): s.click('[data-seite="einrichtung"]'); s.wait_for_timeout(400)
    s.click("#tf-plattform"); s.wait_for_selector("#assistent:not([hidden])")
    for _ in range(3): s.click("#as-weiter"); s.wait_for_timeout(150)
    s.wait_for_selector("#as-bausteine li[data-baustein]")
    pruefe("… nach den Fragen die genaue Zahl (Meta, Discord, YouTube)", all(re.fullmatch(r"\d+ Schritte?", zahl(x)) for x in ("meta", "discord", "youtube")),
           (zahl("meta"), zahl("discord"), zahl("youtube")))
    pruefe("… genaue Zahl = Schrittzahl der API", all(int(zahl(p["id"]).split()[0]) == p["schritte"] for p in api("tutorial_plan", api("tutorial_stand")["antworten"])))
    popup_zu(s)
    # ohne Eintrag in ### Setup: wie bisher der Antwortname
    s.evaluate("() => { delete TI.setup.programm; }"); s.click("#tf-plattform"); s.wait_for_selector("#assistent:not([hidden])")
    for _ in range(3): s.click("#as-weiter"); s.wait_for_timeout(150)
    pruefe("… ohne „### Setup“-Eintrag der Antwortname", s.inner_text("#as-setup-live").startswith("Live-Erkennung: Streamlabs"), s.inner_text("#as-setup-live"))
    popup_zu(s); s.close()

    # ---------- Willkommen: Unterzeile unter „Überspringen“ aus willkommen.md ----------
    frisch(); basis, schl = adresse(); s = b.new_page(viewport={"width": 1400, "height": 900})
    s.on("pageerror", lambda e: fehler.append(str(e))); s.goto(f"{basis}/index.html#schluessel={schl}"); s.wait_for_selector("#assistent:not([hidden])", timeout=8000)
    pruefe("Prüffall 7: Unterzeile unter „Überspringen“ kommt aus willkommen.md", I["ueberspringen_hinweis"].startswith("Testhinweis") and s.inner_text("#as-spaeter-text") == I["ueberspringen_hinweis"],
           s.inner_text("#as-spaeter-text"))
    s.close()

    # ---------- 0.20.0 (Wunsch 40): Tutorial einklappen – die Leiste bleibt ----------
    zurueck()   # ab hier wieder die echten Texte
    A40 = {"programm": "obs", "streamen": ["twitch"], "posten": ["discord"]}
    def discord_frage(): ds = next(f for f in api("tutorial_inhalt")["fragen"] if f["id"] == "discord_server"); api("tutorial_antworten", {"discord_server": ds["antworten"][0][0]}, "discord")
    def neu_laden(s):
        s.reload(); s.wait_for_timeout(1500); popup_zu(s)
        if not s.is_visible("#s-einrichtung"): s.click('[data-seite="einrichtung"]'); s.wait_for_timeout(400)
        s.wait_for_selector("#tf-tabs [role=tab]")
    frisch(); api("tutorial_antworten", A40, "start"); api("tutorial_merken", {"willkommen_gesehen": True}); s = oeffnen(b)
    st = api("tutorial_stand"); plan = [p["id"] for p in st["plan"]]
    s.click("#ei-tutorial-knopf"); s.wait_for_selector("#tf-panel", state="detached"); s.wait_for_timeout(200)
    st = api("tutorial_stand"); rem = s.evaluate("parseFloat(getComputedStyle(document.documentElement).fontSize)")
    pruefe("Einklappen: Knopf → Leiste sichtbar, kein Panel, Breite ≤ 4,5 rem", s.is_visible("#tf-leiste") and s.locator("#tf-panel").count() == 0
           and r40(s, "#tf") <= 4.5 * rem and s.get_attribute("#ei-tutorial-knopf", "aria-pressed") == "false" and st["zu"] is True and st["aus"] is False, (r40(s, "#tf"), st["zu"]))
    pruefe("Einklappen: Leiste rechts an derselben Stelle, Karten bekommen den Platz", s.evaluate("() => document.querySelector('#ei-spalten').classList.contains('tutorial-zu') && !document.querySelector('#ei-spalten').classList.contains('ohne-tutorial')")
           and abs(s.evaluate("() => document.querySelector('#tf').getBoundingClientRect().right") - s.evaluate("() => document.querySelector('#ei-spalten').getBoundingClientRect().right")) <= 1)
    pruefe("Einklappen: alle Tabs da, mit Logo und Stand, Name nur im Tooltip", tabs(s) == plan and s.locator("#tf-tabs [role=tab] svg.symbol").count() == len(plan)
           and all(s.is_visible(f'#tf-tabs [data-baustein="{b_}"] .tf-tab-stand') for b_ in plan)
           and not any(s.is_visible(f'#tf-tabs [data-baustein="{b_}"] .tf-tab-name') for b_ in plan)
           and all((s.get_attribute(f'#tf-tabs [data-baustein="{b_}"]', "title") or "").startswith(next(p["titel"] for p in st["plan"] if p["id"] == b_)) for b_ in plan))
    pruefe("Einklappen: „+ Plattform hinzufügen“ nur als „+“ mit Tooltip", s.is_visible("#tf-plattform svg.symbol") and not s.is_visible("#tf-plattform span")
           and "Plattform hinzufügen" in (s.get_attribute("#tf-plattform", "title") or "") and r40(s, "#tf-plattform") <= 4.5 * rem)
    nichts_ueber = s.evaluate("() => [...document.querySelectorAll('#tf-tabs [role=tab]')].every(t => t.scrollWidth <= t.clientWidth + 1)")
    pruefe("Einklappen: Tabs schneiden nichts ab", nichts_ueber)
    s.focus('#tf-tabs [aria-selected="true"]'); f0 = fokus(s); s.keyboard.press("ArrowDown"); f1 = fokus(s)
    pruefe("Einklappen: Rollen und Pfeiltasten bleiben", s.locator("#tf [role=tablist]").count() == 1 and f1 and f1 != f0, (f0, f1))
    neu_laden(s)
    pruefe("Einklappen: bleibt nach Neuladen", s.locator("#tf-panel").count() == 0 and s.is_visible("#tf-leiste") and s.get_attribute("#ei-tutorial-knopf", "aria-pressed") == "false")
    s.set_viewport_size({"width": 900, "height": 600}); s.wait_for_timeout(400)
    pruefe("Einklappen schmal (900×600): Leiste bleibt senkrecht rechts", r40(s, "#tf") <= 4.5 * rem and s.get_attribute("#tf-tabs", "aria-orientation") == "vertical"
           and s.evaluate("() => document.documentElement.scrollWidth") <= 900)
    s.set_viewport_size({"width": 1600, "height": 950}); s.wait_for_timeout(300)
    aktiv = gewaehlt(s)[0]; s.click(f'#tf-tabs [data-baustein="{aktiv}"]'); s.wait_for_selector("#tf-panel")
    pruefe("Einklappen: Klick auf das aktive Logo öffnet", api("tutorial_stand")["zu"] is False and gewaehlt(s) == [aktiv] and s.get_attribute("#ei-tutorial-knopf", "aria-pressed") == "true")
    s.click("#ei-tutorial-knopf"); s.wait_for_selector("#tf-panel", state="detached")
    anderes = next(b_ for b_ in plan if b_ != aktiv); s.click(f'#tf-tabs [data-baustein="{anderes}"]'); s.wait_for_selector("#tf-panel")
    pruefe("Einklappen: Klick auf ein anderes Logo öffnet diese Plattform", api("tutorial_stand")["aktiv"] == anderes and gewaehlt(s) == [anderes])
    api("tutorial_merken", {"aus": True, "zu": True}); s.reload(); s.wait_for_timeout(1500); popup_zu(s)
    if not s.is_visible("#s-einrichtung"): s.click('[data-seite="einrichtung"]'); s.wait_for_timeout(400)
    pruefe("aus + zu: Tutorial ganz weg (keine Leiste)", s.is_hidden("#tf") and s.get_attribute("#ei-tutorial-knopf", "aria-pressed") == "false")
    s.click("#ei-tutorial-knopf"); s.wait_for_selector("#tf-panel")
    st = api("tutorial_stand")
    pruefe("aus + zu → Knopf öffnet beides", st["aus"] is False and st["zu"] is False and s.is_visible("#tf-leiste"), (st["aus"], st["zu"]))
    api("tutorial_merken", {"zu": True}); s.close()
    pruefe("Ausgang: Start-Ziel Einrichtung (etwas offen), Tutorial eingeklappt", api("start_ziel")["ziel"] == "einrichtung" and api("tutorial_stand")["zu"] is True, api("start_ziel"))
    basis, schl = adresse(); s = b.new_page(viewport={"width": 1600, "height": 950}, color_scheme="dark")
    s.on("pageerror", lambda e: fehler.append(str(e))); s.goto(f"{basis}/index.html#schluessel={schl}"); s.wait_for_selector("#tf-tabs [role=tab]", timeout=8000); s.wait_for_timeout(2500)
    pruefe("Start eingeklappt mit offenem Baustein: Einrichtung, Leiste sichtbar, Inhalt zu, kein Aufspringen", s.is_visible("#s-einrichtung") and s.is_visible("#tf-leiste")
           and s.locator("#tf-panel").count() == 0 and api("tutorial_stand")["zu"] is True)
    s.close()

    # ---------- 0.20.0: „Fertig“ im letzten Schritt ----------
    # (Twitch und X werden seit Wunsch 39 nur mit echtem Test fertig – darum: X ungetestet = offener Baustein vor „Kanal“)
    def fertig_aufbau(posten, mit_obs=True, mit_x=True):
        frisch(); api("tutorial_antworten", {"programm": "obs", "streamen": ["kick"], "posten": posten}, "start"); discord_frage(); api("tutorial_merken", {"willkommen_gesehen": True})
        api("kick_speichern", KICK_CID, KICK_SECRET, "fxde84"); api("kick_testen"); warten_aufgabe()
        api("einstellungen_speichern", {"obs": {"host": "127.0.0.1", "port": OBS_PORT}, "stream": {"kanal": "FXDE84", "links": {"twitch": "https://twitch.tv/fxde84"}, "plattformen": ["twitch"], "hauptlink": "twitch"}})
        if mit_obs: api("zugang_speichern", "obs", {"passwort": OBS_PW}); api("zugang_testen", "obs"); warten_aufgabe()
        api("zugang_speichern", "discord", {"webhook": HOOK}); api("zugang_testen", "discord"); warten_aufgabe(); api("plattform_schalten", "discord", True)
        if mit_x and "x" in posten: api("zugang_speichern", "x", X); api("zugang_testen", "x"); warten_aufgabe()
        return api("tutorial_stand")
    letzter = lambda st, b_: next(p for p in st["plan"] if p["id"] == b_)["schritte"][-1]["id"]
    st = fertig_aufbau(["discord", "x"], mit_x=False); stat = {p["id"]: p["status"] for p in st["plan"]}
    pruefe("Ausgang Fertig: OBS, Kick, Discord, Kanal fertig, X offen (steht vor Kanal)", stat.get("x") != "fertig" and all(stat[b_] == "fertig" for b_ in ("obs", "kick", "discord", "kanal"))
           and list(stat).index("x") < list(stat).index("kanal"), stat)
    api("tutorial_merken", {"aktiv": "kanal", "stelle": {"kanal": letzter(st, "kanal")}}); s = oeffnen(b)
    pruefe("… letzter Schritt zeigt „Fertig“", s.inner_text("#tf-weiter").strip() == "Fertig")
    s.click("#tf-weiter"); s.wait_for_selector('#tf-tabs [data-baustein="x"][aria-selected="true"]'); s.wait_for_timeout(300)
    pruefe("Fertig springt zu offenem Baustein davor (X)", api("tutorial_stand")["aktiv"] == "x" and api("tutorial_stand")["zu"] is False and s.is_hidden("#tf-kurzmeldung"))
    s.close()
    st = fertig_aufbau(["discord"])
    pruefe("Ausgang: alles fertig", all(p["status"] == "fertig" for p in st["plan"]), {p["id"]: p["status"] for p in st["plan"]})
    api("tutorial_merken", {"aktiv": "kanal", "stelle": {"kanal": letzter(st, "kanal")}}); s = oeffnen(b)
    s.click("#tf-weiter"); s.wait_for_selector("#tf-kurzmeldung:not([hidden])", timeout=5000); t0 = time.time()
    pruefe("Fertig, alles fertig → eingeklappt + Kurzmeldung „Alles eingerichtet ✔“", api("tutorial_stand")["zu"] is True and s.locator("#tf-panel").count() == 0 and s.is_visible("#tf-leiste")
           and s.inner_text("#tf-kurzmeldung").strip() == "Alles eingerichtet ✔" and s.get_attribute("#tf-kurzmeldung", "role") == "status")
    s.wait_for_selector("#tf-kurzmeldung", state="hidden", timeout=8000); dauer = time.time() - t0
    pruefe("… Kurzmeldung verschwindet nach ca. 4 s", 3 <= dauer <= 6, dauer)
    s.close()
    st = fertig_aufbau(["discord"], mit_obs=False)
    api("tutorial_merken", {"erledigt": {x["id"]: True for x in next(p for p in st["plan"] if p["id"] == "obs")["schritte"]}})
    st = api("tutorial_stand"); stat = {p["id"]: p["status"] for p in st["plan"]}
    pruefe("Ausgang: nur OBS fast (Test fehlt), alles andere fertig", stat == {"obs": "fast", "kick": "fertig", "discord": "fertig", "kanal": "fertig"}, stat)
    api("tutorial_merken", {"aktiv": "obs", "stelle": {"obs": letzter(st, "obs")}}); s = oeffnen(b)
    s.click("#tf-weiter"); s.wait_for_timeout(1500)
    pruefe("Fertig, nur aktueller fast → bleibt stehen, keine Kurzmeldung", api("tutorial_stand")["zu"] is False and api("tutorial_stand")["aktiv"] == "obs"
           and s.locator("#tf-panel").count() == 1 and s.is_hidden("#tf-kurzmeldung"))
    s.close(); b.close()

zurueck()
pruefe("keine Fehler in der Browser-Konsole", not fehler, fehler)
pruefe("„GEHEIM“ in keiner Datei der App-Daten", not geheim_suchen(), geheim_suchen())
app_stoppen()
fertig()
