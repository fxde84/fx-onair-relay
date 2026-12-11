"""Willkommen und Einstiegs-Assistent (0.15.0, Wunsch 36, Auftrag doku/tutorial-an-app-chat-2026-12-07.md):
Startlogik, Umstellung alter Stände, „Dein Setup“ (Schrittzahlen), Oberfläche mit den Prüffällen 1–13 des Auftrags."""
import json, os, sys
from hilfe import *
from playwright.sync_api import sync_playwright

sys.path.insert(0, str(APP / "tutorial"))
import pruefen as P
O = str(APP / "tutorial")
EINST = DATEN / "einstellungen.json"

def einst_setzen(d):
    """App aus, Einstellungsdatei ersetzen (wie ein älterer Stand), App an."""
    app_stoppen(); EINST.write_text(json.dumps(d), encoding="utf-8"); app_starten()

def zaehlen(antworten):
    """Schritte je Baustein laut Referenz (pruefen.sichtbare_schritte)."""
    ids, z = P.sichtbare_schritte(O, antworten), {}
    for b in api("tutorial_inhalt")["bausteine"]:
        n = sum(1 for s in b["schritte"] if s["id"] in ids)
        if n: z[b["id"]] = n
    return z

# ================= Startlogik (API) =================
frisch()
pruefe("frisch: Start mit dem Willkommen", api("start_ziel")["ziel"] == "willkommen")
s = api("tutorial_stand")
pruefe("frisch: Willkommen nicht gesehen, nicht übersprungen, kein popup_weg mehr", not s["willkommen_gesehen"] and not s["uebersprungen"] and "popup_weg" not in s, s)
api("tutorial_merken", {"willkommen_gesehen": True, "uebersprungen": True})
pruefe("Regel 6: übersprungen → Assistent (ab der Programmfrage)", api("start_ziel")["ziel"] == "assistent")
api("tutorial_merken", {"aus": True})
pruefe("Regel 2: Tutorial aus → Übersicht", api("start_ziel")["ziel"] == "uebersicht")
api("tutorial_merken", {"aus": False, "uebersprungen": False})
pruefe("Regel 7: gesehen, nicht übersprungen, keine Antworten → Übersicht", api("start_ziel")["ziel"] == "uebersicht")
A = {"programm": "obs", "streamen": ["twitch"], "posten": ["discord"]}
s = api("tutorial_antworten", A, "start")
z = api("start_ziel")
pruefe("Regel 4: Antworten da, Plan nicht fertig → Einrichtung beim aktiven Baustein", z["ziel"] == "einrichtung" and z["baustein"] == s["aktiv"] == "obs", z)
api("tutorial_merken", {"aktiv": "twitch"})
pruefe("… beim gemerkten Baustein", api("start_ziel")["baustein"] == "twitch")
alle = {x["id"]: True for p in s["plan"] for x in p["schritte"]}
s = api("tutorial_merken", {"erledigt": alle})
# Kanal: „fertig“, solange kanal.md keinen Kontrollpunkt hat; mit kanal:ausgefuellt/einschalten:eine (Tutorial-Chat) ist dort nichts erledigt → nicht „fast“
kanal_kp = any(x["kontrollpunkte"] for b in api("tutorial_inhalt")["bausteine"] if b["id"] == "kanal" for x in b["schritte"])
pruefe("Wunsch 39: alles nur angeklickt → Bausteine mit Kontrollpunkt „fast“, Einrichtung bleibt Ziel",
       [p["status"] for p in s["plan"]][:3] == ["fast", "fast", "fast"] and s["plan"][3]["status"] in (("offen", "angefangen") if kanal_kp else ("fertig",)) and api("start_ziel")["ziel"] == "einrichtung", [p["status"] for p in s["plan"]])
alles_einrichten()   # OBS, Discord (und X) getestet – über die Attrappen
api("twitch_anmelden_start", TWITCH_CID); warten_bis(lambda: api("twitch_anmelde_status")["status"] == "ok", 15)
api("twitch_testen"); warten_aufgabe(); s = api("tutorial_stand")
pruefe("Regel 5 / Prüffall 7: alle Bausteine erledigt (Tests geklappt) → Übersicht", all(p["status"] == "fertig" for p in s["plan"]) and api("start_ziel")["ziel"] == "uebersicht",
       [p["status"] for p in s["plan"]])
api("tutorial_merken", {"aus": True})
pruefe("„aus“ geht vor allem anderen", api("start_ziel")["ziel"] == "uebersicht")

# „Dein Setup“: Bausteine mit Schrittzahl aus sichtbare_schritte()
frisch()
for a in ({"programm": "obs", "streamen": ["twitch"], "posten": ["discord", "instagram"]},
          {"programm": "streamlabs", "streamen": ["youtube", "kick"], "posten": ["x", "facebook"]},
          {"programm": "weiss-nicht", "streamen": ["twitch"], "posten": ["discord"]}):
    plan = api("tutorial_plan", a)
    pruefe(f"Dein Setup ({a['programm']}): Bausteine und Schrittzahlen wie die Referenz", {p["id"]: p["schritte"] for p in plan} == zaehlen(a)
           and all(p["titel"] for p in plan), (plan, zaehlen(a)))
pruefe("Dein Setup speichert nichts", not api("tutorial_stand")["start_fertig"])
pruefe("Dein Setup: unbekannte Antwort abgelehnt", "Unbekannte" in (api_fehler("tutorial_plan", {"programm": "vlc", "streamen": ["twitch"], "posten": ["x"]}) or ""))
pruefe("Prüffall 12: streamlabs → eigene Schritte (0.17.0 direkt), weder OBS-Schritte noch obs-anderes; weiß nicht → programm-finden und obs-anderes, keine OBS-Schritte (0.21.2)",
       {"streamlabs-fernsteuerung", "streamlabs-in-app"} <= set(P.sichtbare_schritte(O, {"programm": "streamlabs", "streamen": ["twitch"], "posten": ["discord"]}))
       and not {"obs-anderes", "obs-websocket"} & set(P.sichtbare_schritte(O, {"programm": "streamlabs", "streamen": ["twitch"], "posten": ["discord"]}))
       and "obs-anderes" in P.sichtbare_schritte(O, {"programm": "xsplit", "streamen": ["twitch"], "posten": ["discord"]})
       and {"programm-finden", "obs-anderes"} <= set(P.sichtbare_schritte(O, {"programm": "weiss-nicht", "streamen": ["twitch"], "posten": ["discord"]}))
       and "obs-websocket" not in P.sichtbare_schritte(O, {"programm": "weiss-nicht", "streamen": ["twitch"], "posten": ["discord"]}))

# Umstellung älterer Stände
einst_setzen({"tutorial": {"popup_weg": True}, "version_gesehen": "0.15.0"})
s = api("tutorial_stand")
pruefe("Umstellung: Einstellungsdatei ohne den neuen Wert → Willkommen gilt als gesehen, popup_weg wird nicht „übersprungen“",
       s["willkommen_gesehen"] and not s["uebersprungen"] and api("start_ziel")["ziel"] == "uebersicht", s)
einst_setzen({"tutorial": {"willkommen_gesehen": False}, "version_gesehen": "0.15.0"})
pruefe("ausdrücklich „nicht gesehen“ bleibt so", not api("tutorial_stand")["willkommen_gesehen"] and api("start_ziel")["ziel"] == "willkommen")
pruefe("tutorial_merken: falsche Werte abgelehnt", api_fehler("tutorial_merken", {"aktiv": "tiktok"}) is not None)

# ================= Oberfläche =================
def oeffnen(b, farbe="dark"):
    s = b.new_page(viewport={"width": 1280, "height": 900}, color_scheme=farbe)
    s.on("console", lambda m: fehler.append(m.text) if m.type == "error" else None); s.on("pageerror", lambda e: fehler.append(str(e)))
    basis, schl = adresse(); s.goto(f"{basis}/index.html#schluessel={schl}"); s.wait_for_timeout(1500); return s
def seite(s): return s.get_attribute("#assistent", "data-seite") if s.is_visible("#assistent") else None
def karte_waehlen(s, frage, wert): s.click(f'#assistent [data-frage="{frage}"] label[data-antwort="{wert}"]')

fehler = []
with sync_playwright() as pw:
    b = pw.chromium.launch(args=["--no-proxy-server"])
    # Prüffall 1: frisch → Willkommen mit Logo passend zum Modus
    frisch(); s = oeffnen(b, "dark")
    pruefe("Prüffall 1: Willkommen beim ersten Start", seite(s) == "willkommen")
    I = api("tutorial_inhalt")
    pruefe("… Titel, Unterzeile, Text, vier Kacheln mit Symbol, Hinweis klein", s.inner_text("#as-titel") == I["willkommen"]["titel"]
           and I["willkommen"]["unterzeile"] in s.inner_text("#assistent") and s.locator("#assistent .as-kachel").count() == 4
           and s.locator("#assistent .as-kachel svg").count() == 4 and s.is_visible("#as-start") and s.is_visible("#as-ueberspringen"))
    pruefe("… Logo dunkel im dunklen Modus", s.get_attribute("#as-logo", "src").endswith("logo-dunkel.png") and s.evaluate("document.getElementById('as-logo').naturalWidth") > 0)
    pruefe("… kein „Nicht mehr anzeigen“ im ersten Willkommen, Hinweis auf „Einrichtung“", s.is_hidden("#as-nie") and "später unter" in s.inner_text("#assistent"))
    s.keyboard.press("Escape"); s.wait_for_timeout(200)
    pruefe("Esc schließt den Assistenten nicht", seite(s) == "willkommen")
    s.close(); s = oeffnen(b, "light")
    pruefe("… Logo hell im hellen Modus", s.get_attribute("#as-logo", "src").endswith("logo-hell.png"))

    # Prüffall 2: Überspringen → Übersicht; Neustart → Assistent ab der Programmfrage mit „Nicht mehr anzeigen“
    s.click("#as-ueberspringen"); s.wait_for_timeout(400)
    pruefe("Prüffall 2: „Überspringen“ → Übersicht", s.is_hidden("#assistent") and s.is_visible("#s-uebersicht"))
    s.reload(); s.wait_for_timeout(1500)
    pruefe("… Neustart: Assistent ab „Womit gehst du live?“ mit „Nicht mehr anzeigen“", seite(s) == "frage-programm" and s.is_visible("#as-nie")
           and s.inner_text("#as-titel") == "Womit gehst du live?")
    # Prüffall 3: „Nicht mehr anzeigen“ → Schalter aus, Neustart → Übersicht
    s.click("#as-nie"); s.wait_for_timeout(400)
    pruefe("Prüffall 3: „Nicht mehr anzeigen“ → Übersicht, Tutorial aus", s.is_hidden("#assistent") and api("tutorial_stand")["aus"])
    s.click('[data-seite="einstellungen"]'); s.wait_for_timeout(400)
    pruefe("… Schalter „Einrichtungs-Tutorial“ in den Einstellungen ist aus", not s.is_checked("#es-tutorial") and "Einrichtungs-Tutorial" in s.inner_text("#s-einstellungen"))
    s.reload(); s.wait_for_timeout(1500)
    pruefe("… Neustart → Übersicht ohne Assistent", s.is_hidden("#assistent") and s.is_visible("#s-uebersicht"))
    s.click('[data-seite="einstellungen"]'); s.wait_for_timeout(300); s.check("#es-tutorial"); s.wait_for_timeout(400)
    pruefe("Schalter wieder an → Tutorial an (derselbe Wert wie „Tutorial ausblenden“)", not api("tutorial_stand")["aus"])
    s.close()

    # Prüffälle 4, 5, 11: Einrichtung starten, Karten, Hinweise, ?-Hilfe, Dein Setup, Los geht's
    frisch(); s = oeffnen(b)
    s.click("#as-start"); s.wait_for_timeout(300)
    pruefe("Prüffall 4: „Einrichtung starten“ → Programmfrage mit Erklärung, Fortschritt 2 von 5", seite(s) == "frage-programm"
           and I["fragen"][0]["erklaerung"] in s.inner_text("#assistent") and s.locator("#as-punkte .aktiv").count() == 1
           and s.locator("#as-punkte > *").count() == 5)
    pruefe("… je Antwort eine Karte mit Name und Unterzeile, Weiter gesperrt mit Hinweis", s.locator('#assistent [data-frage="programm"] label[data-antwort]').count() == len(I["fragen"][0]["antworten"])
           and "Start wird direkt erkannt" in s.inner_text('#assistent label[data-antwort="obs"]') and s.is_disabled("#as-weiter") and s.inner_text("#as-fehlt") != "")
    pruefe("… echte Radio-Felder (Einzelauswahl)", s.locator('#assistent [data-frage="programm"] input[type="radio"]').count() == len(I["fragen"][0]["antworten"]))
    # Prüffall 11: ?-Knopf mit der Tastatur, Karten mit Tab/Leertaste
    k = s.locator("#as-hilfe-knopf")
    pruefe("Prüffall 11: ?-Knopf zu, Hilfe verborgen", k.get_attribute("aria-expanded") == "false" and s.is_hidden("#as-hilfe"))
    k.focus(); s.keyboard.press("Enter"); s.wait_for_timeout(150)
    pruefe("… Enter öffnet die Hilfe", k.get_attribute("aria-expanded") == "true" and s.is_visible("#as-hilfe") and "Wofür" in s.inner_text("#as-hilfe"))
    s.keyboard.press("Space"); s.wait_for_timeout(150)
    pruefe("… Leertaste schließt sie wieder", k.get_attribute("aria-expanded") == "false" and s.is_hidden("#as-hilfe"))
    s.focus('#assistent label[data-antwort="obs"] input'); s.keyboard.press("Space"); s.wait_for_timeout(150)
    pruefe("… Leertaste wählt die Karte, Weiter frei", s.is_checked('#assistent label[data-antwort="obs"] input') and s.is_enabled("#as-weiter")
           and "gewaehlt" in s.get_attribute('#assistent label[data-antwort="obs"]', "class"))
    karte_waehlen(s, "programm", "streamlabs"); s.wait_for_timeout(100)
    pruefe("… Einzelauswahl: Markierung springt", s.is_checked('#assistent label[data-antwort="streamlabs"] input') and not s.is_checked('#assistent label[data-antwort="obs"] input'))
    karte_waehlen(s, "programm", "obs"); s.click("#as-weiter"); s.wait_for_timeout(200)
    pruefe("Seite „Wo streamst du?“ mit Checkboxen", seite(s) == "frage-streamen" and s.locator('#assistent [data-frage="streamen"] input[type="checkbox"]').count() == 3)
    karte_waehlen(s, "streamen", "twitch"); s.click("#as-weiter"); s.wait_for_timeout(200)
    karte_waehlen(s, "posten", "discord"); karte_waehlen(s, "posten", "instagram"); s.wait_for_timeout(150)
    hi = [f for f in I["fragen"] if f["id"] == "posten"][0]["hinweise"]
    pruefe("Prüffall 4: Instagram gewählt → Hinweis sichtbar", s.is_visible('#assistent [data-hinweis="instagram"]') and hi["instagram"][:30] in s.inner_text("#assistent"))
    karte_waehlen(s, "posten", "x"); s.wait_for_timeout(150)
    pruefe("Prüffall 5: X gewählt → Kostenhinweis", s.is_visible('#assistent [data-hinweis="x"]'))
    karte_waehlen(s, "posten", "x"); s.wait_for_timeout(150)
    pruefe("… abgewählt → Hinweis weg", s.locator('#assistent [data-hinweis="x"]').count() == 0)
    s.click("#as-zurueck"); s.wait_for_timeout(150)
    pruefe("Zurück behält die Auswahl", seite(s) == "frage-streamen" and s.is_checked('#assistent label[data-antwort="twitch"] input'))
    s.click("#as-weiter"); s.wait_for_timeout(150); s.click("#as-weiter"); s.wait_for_timeout(400)
    A4 = {"programm": "obs", "streamen": ["twitch"], "posten": ["discord", "instagram"]}
    soll = zaehlen(A4)
    ist = {li.get_attribute("data-baustein"): int(li.get_attribute("data-schritte")) for li in s.query_selector_all("#as-bausteine > li")}
    pruefe("„Dein Setup“: Bausteine mit Schrittzahl aus sichtbare_schritte()", seite(s) == "setup" and ist == soll, (ist, soll))
    pruefe("… Zeilen Live-Erkennung und Ankündigen, Instagram (mit Facebook), Plan-Satz, keine Minuten", "OBS Studio · Twitch" in s.inner_text("#as-setup-live")
           and "Discord" in s.inner_text("#as-setup-posten") and "Instagram (mit Facebook)" in s.inner_text("#as-setup-posten")
           and I["plan"][:30] in s.inner_text("#assistent") and "Minute" not in s.inner_text("#as-bausteine"))
    s.click("#as-los"); s.wait_for_timeout(800)
    st = api("tutorial_stand")
    pruefe("„Los geht's“: gespeichert, Einrichtung beim ersten Baustein", s.is_hidden("#assistent") and s.is_visible("#s-einrichtung") and st["start_fertig"]
           and st["antworten"]["posten"] == ["discord", "instagram"] and st["aktiv"] == st["plan"][0]["id"] and st["willkommen_gesehen"] and not st["uebersprungen"])
    pruefe("… Tutorial-Spalte zeigt den Plan", s.eval_on_selector_all("#tf-tabs [role=tab]", "l => l.map(x => x.dataset.baustein)") == [p["id"] for p in st["plan"]])

    # Prüffall 6: mitten im Baustein schließen und neu starten
    s.click("#tf-habich"); s.wait_for_timeout(400)
    st = api("tutorial_stand"); p = next(x for x in st["plan"] if x["id"] == st["aktiv"])
    s.reload(); s.wait_for_timeout(1500)
    pruefe("Prüffall 6: Neustart → Einrichtung bei genau diesem Baustein und Schritt", s.is_hidden("#assistent") and s.is_visible("#s-einrichtung")
           and s.locator(f'.tf-schritt[data-schritt="{p["stelle"]}"]').count() == 1, p["stelle"])

    # Prüffall 13: hinweis_eingerichtet oben im Tutorial, sobald etwas eingerichtet ist
    pruefe("Prüffall 13: ohne Eingerichtetes kein Hinweis", s.locator("#tf-eingerichtet").count() == 0)
    api("zugang_speichern", "discord", {"webhook": HOOK}); api("zugang_testen", "discord"); warten_aufgabe()
    s.reload(); s.wait_for_timeout(1500)
    pruefe("… Discord eingerichtet → Hinweis oben in der Tutorial-Spalte", s.is_visible("#tf-eingerichtet") and "Postet die App bei dir schon" in s.inner_text("#tf-eingerichtet")
           and s.evaluate("document.querySelector('#tf-panel').children[0].id") == "tf-eingerichtet")

    # Prüffall 8: Plattform hinzufügen → Assistent ab Seite 2, vorbelegt
    s.click('#ei-schritte > [data-schritt="neu"] .schritt-kopf'); s.wait_for_timeout(300)
    pruefe("Prüffall 8: „Plattform hinzufügen“ → Assistent ab der Programmfrage, vorbelegt", seite(s) == "frage-programm" and s.is_checked('#assistent label[data-antwort="obs"] input'))
    s.click("#as-weiter"); s.wait_for_timeout(150)
    pruefe("… Twitch vorbelegt", s.is_checked('#assistent label[data-antwort="twitch"] input'))
    karte_waehlen(s, "streamen", "youtube"); s.click("#as-weiter"); s.wait_for_timeout(150)
    pruefe("… Discord und Instagram vorbelegt", s.is_checked('#assistent label[data-antwort="discord"] input') and s.is_checked('#assistent label[data-antwort="instagram"] input'))
    s.click("#as-weiter"); s.wait_for_timeout(300); s.click("#as-los"); s.wait_for_timeout(800)
    pruefe("… übernommen: YouTube im Plan, Antworten zu Discord bleiben", "youtube" in [x["id"] for x in api("tutorial_stand")["plan"]] and s.locator('#tf-tabs [data-baustein="youtube"]').count() == 1)
    s.click('#ei-schritte > [data-schritt="neu"] .schritt-kopf'); s.wait_for_timeout(300); s.click("#as-ueberspringen"); s.wait_for_timeout(300)
    pruefe("… abbrechen ändert nichts", s.is_hidden("#assistent") and not api("tutorial_stand")["uebersprungen"] and api("tutorial_stand")["start_fertig"])
    api("tutorial_merken", {"aus": True}); s.reload(); s.wait_for_timeout(1500)
    if not s.is_visible("#s-einrichtung"): s.click('[data-seite="einrichtung"]'); s.wait_for_timeout(300)
    s.click('#ei-schritte > [data-schritt="neu"] .schritt-kopf'); s.wait_for_timeout(300)
    pruefe("„Plattform hinzufügen“ geht auch bei ausgeschaltetem Tutorial", seite(s) == "frage-programm"); s.click("#as-ueberspringen")
    s.click("#ei-tutorial-knopf"); s.wait_for_timeout(300); s.click('[data-seite="uebersicht"]'); s.click('[data-seite="einrichtung"]'); s.wait_for_timeout(300)
    pruefe("Klick auf „Einrichtung“ öffnet den Assistenten nicht von selbst", s.is_hidden("#assistent"))

    # spätere Fragen im Tutorial: ?-Knopf statt „So siehst du es nach“
    s.click('#tf-tabs [data-baustein="meta"]'); s.wait_for_selector("#tf-bfragen")
    pruefe("spätere Fragen: ?-Knopf statt „So siehst du es nach“", s.locator("#tf-bfragen .as-hilfe-knopf").count() >= 1
           and "So siehst du es nach" not in s.inner_text("#tf"))
    hk = s.locator("#tf-bfragen .as-hilfe-knopf").first; hk.click(); s.wait_for_timeout(150)
    pruefe("… klappt die Hilfe auf", hk.get_attribute("aria-expanded") == "true")
    s.close()

    # Prüffall 9: alter Stand mit eingerichteter Plattform, popup_weg, ohne Antworten
    app_stoppen(); e = json.loads(EINST.read_text(encoding="utf-8")); e["tutorial"] = {"popup_weg": True}
    EINST.write_text(json.dumps(e), encoding="utf-8"); app_starten(); s = oeffnen(b)
    pruefe("Prüffall 9: alter Stand → kein Willkommen, kein Assistent, Übersicht", s.is_hidden("#assistent") and s.is_visible("#s-uebersicht"))
    s.close()

    # Prüffall 10: Update-Start → nur „Versionen“
    app_stoppen(); e = json.loads(EINST.read_text(encoding="utf-8")); e["tutorial"] = {"willkommen_gesehen": False}; e["version_gesehen"] = "0.1.0"
    EINST.write_text(json.dumps(e), encoding="utf-8"); app_starten(); s = oeffnen(b)
    pruefe("Prüffall 10: Update-Start → nur „Versionen“, kein Willkommen", s.is_visible("#versionen") and s.is_hidden("#assistent"))
    s.close()

    # schmales Fenster
    frisch(); s = oeffnen(b); s.set_viewport_size({"width": 700, "height": 600}); s.wait_for_timeout(300)
    s.click("#as-start"); s.wait_for_timeout(200)
    breit = s.evaluate("() => { const r = document.querySelector('#assistent .as-fenster').getBoundingClientRect(); return [r.left, r.right, document.documentElement.scrollWidth]; }")
    pruefe("schmales Fenster: Assistent passt hinein, keine waagerechte Leiste", breit[0] >= 0 and breit[1] <= 700 and breit[2] <= 700, breit)
    s.close(); b.close()

pruefe("keine Fehler in der Konsole", not fehler, fehler)
pruefe("„GEHEIM“ nicht in Tutorial-Stand und Einstellungen", "GEHEIM" not in json.dumps(api("tutorial_stand")) and "GEHEIM" not in EINST.read_text(encoding="utf-8"))
app_stoppen(); fertig()
