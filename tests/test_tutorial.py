"""Einrichtungs-Tutorial (0.9.0, Auftrag doku/tutorial-einbau-auftrag-2026-12-02.md):
Logik gegen die Referenz app/tutorial/pruefen.py, API (Antworten, Karten, Plan, erledigt, Pflicht, Formulare, Seitenprüfung,
Speichern über Neustart), Oberfläche mit den Prüffällen 1–9 (Pop-up, Karten, Lightbox, Tutorial rechts)."""
import json, os, pathlib, random, sys, tempfile
from hilfe import *
from playwright.sync_api import sync_playwright

# ================= Logik ohne laufende App =================
os.environ["LP_DATEN"] = tempfile.mkdtemp(prefix="lp-tut-")
sys.path.insert(0, str(APP)); sys.path.insert(0, str(APP / "tutorial"))
from livepost import tutorial as T
import pruefen as P
O = str(APP / "tutorial")
I = T.inhalt()

pruefe("Tutorial-Dateien selbst fehlerfrei (pruefen.py)", P.pruefen(O, vollstaendig=True) == [], P.pruefen(O, vollstaendig=True))
pruefe("12 Fragen, 8 Bausteine in der Reihenfolge obs … kanal", len(I["fragen"]) == 12 and [b["id"] for b in I["bausteine"]] == P.REIHENFOLGE)
pruefe("jede Frage hat Text, Art, Antworten und wann", all(f["text"] and f["art"] in ("einfach", "mehrfach") and f["antworten"] and f["wann"] for f in I["fragen"]))
alle_schritte = [s for b in I["bausteine"] for s in b["schritte"]]
pruefe("jeder Schritt hat Titel und alle fünf Texte", all(s["titel"] and s["was"] and s["warum"] and s["so"] and s["woran"] and s["fehler"] for s in alle_schritte))
pruefe("Kontrollpunkte nur aus der Schnittstelle", {k for s in alle_schritte for k in s["kontrollpunkte"]} <= P.KONTROLLPUNKTE | P.GEPLANTE_KONTROLLPUNKTE)
pruefe("Pflicht-Schritte: meta-datenschutz-text, meta-datenschutz-pruefen, yt-datenschutz-text",
       sorted(s["id"] for s in alle_schritte if s["pflicht"]) == ["meta-datenschutz-pruefen", "meta-datenschutz-text", "yt-datenschutz-text"])
pruefe("Mehrere Kontrollpunkte je Schritt (Wunsch 2): meta-in-app", T.schritt_baustein("meta-in-app")[1]["kontrollpunkte"] == ["meta:seiten_suchen", "meta:seite_waehlen", "testen:facebook"])
pruefe("Wunsch 35: jeder Begriff mit Titel, die Zeile „titel:“ steht nicht im Text", all(b["titel"] and b["text"] and not b["text"].startswith("titel:") for b in I["begriffe"].values())
       and I["begriffe"]["business-portfolio"]["titel"] == "Business-Portfolio")
pruefe("Begriffe und Bilder gelesen (Erklär-Kästchen, Screenshots)", "api" in I["begriffe"] and I["bilder"]["yt-client-typ"]["da"]
       and all(v["da"] == (T.ORDNER / "bilder" / f"{k}.png").is_file() for k, v in I["bilder"].items()))
R = P.einstieg_lesen(O)
pruefe("Wunsch 36: Leser wie pruefen.einstieg_lesen (Willkommen, Plan-Satz, Hinweis, Fragen mit Erklärung, Karten, Hinweisen, Hilfe)",
       {k: I[k] for k in ("willkommen", "plan", "hinweis_eingerichtet")} == {k: R[k] for k in ("willkommen", "plan", "hinweis_eingerichtet")}
       and [{k: (sorted(f[k]) if k == "wann" else f[k]) for k in R["fragen"][0]} for f in I["fragen"]] == R["fragen"])
pruefe("Auftrag Leser (0.17.0): „setup“ und „ueberspringen_hinweis“ oben, wie pruefen.einstieg_lesen", I.get("setup") == R["setup"]
       and I.get("ueberspringen_hinweis") == R["ueberspringen_hinweis"] and "ueberspringen_hinweis" not in I["willkommen"] and R["setup"].get("programm"),
       (I.get("setup"), I.get("ueberspringen_hinweis")))
pruefe("Wunsch 36: Willkommen mit vier Kacheln, Startfragen mit Karte je Antwort", len(I["willkommen"]["kacheln"]) == 4
       and all(set(f["karten"]) == {a for a, _ in f["antworten"]} for f in I["fragen"] if "start" in f["wann"]))
pruefe("Datenschutz-Vorlagen: Felder Meta und YouTube", [f["id"] for f in I["vorlagen"]["datenschutz:ausfuellen"]["felder"]] == ["name", "anschrift", "email", "kanal", "app_name", "anbieter"]
       and "youtube_kanal" in [f["id"] for f in I["vorlagen"]["datenschutz:ausfuellen-youtube"]["felder"]])

def antw(**a): return {k: (v.split(",") if k in ("streamen", "posten") else v) for k, v in a.items()}
WEGE = [antw(programm="anderes", streamen="twitch", posten="instagram", ig_konto="keins", fb_profil="nein", fb_seite="keine", meta_business="keins", meta_entwickler="nein"),
        antw(programm="obs", streamen="twitch,youtube,kick", posten="discord,x,facebook,instagram", ig_konto="professionell", fb_profil="ja", fb_seite="eigene",
             ig_verbunden="ja", meta_business="ja-seite-drin", meta_entwickler="ja", datenschutz_seite="eigene", x_konsole="app-da", discord_server="eigener"),
        antw(programm="anderes", streamen="youtube", posten="discord", discord_server="fremd-adresse"),
        antw(programm="obs", streamen="twitch", posten="discord", discord_server="fremd"),
        antw(programm="obs", streamen="twitch", posten="instagram", ig_konto="professionell", fb_profil="ja", fb_seite="fremd", meta_business="ja-seite-drin", meta_entwickler="ja"),
        antw(programm="anderes", streamen="twitch", posten="facebook", fb_profil="nein", fb_seite="keine", meta_business="keins", meta_entwickler="nein"),
        antw(programm="weiss-nicht", streamen="twitch", posten="discord", discord_server="weiss-nicht"),
        antw(programm="obs", streamen="twitch", posten="instagram", ig_konto="keins", fb_seite="eigene", ig_verbunden="ja"), {}]
pruefe("feste Nutzerwege aus test_pruefen.py: gleiche Fragen und Schritte wie die Referenz",
       all(T.sichtbare_fragen(a) == P.sichtbare_fragen(O, a) and T.sichtbare_schritte(a) == P.sichtbare_schritte(O, a) for a in WEGE))
random.seed(84); gleich = True
for _ in range(1500):
    a = {}
    for f in I["fragen"]:
        if random.random() < 0.25: continue
        ids = [x for x, _ in f["antworten"]]
        a[f["id"]] = random.sample(ids, random.randint(0, len(ids))) if f["art"] == "mehrfach" else random.choice(ids)
    if T.sichtbare_fragen(a) != P.sichtbare_fragen(O, a) or T.sichtbare_schritte(a) != P.sichtbare_schritte(O, a) \
       or any(T.fragen_fuer(a, w) != P.fragen_fuer(O, a, w) for w in ("start", "meta", "youtube", "x", "discord", "obs", "kanal")):
        gleich = False; break
pruefe("1500 zufällige Antworten: sichtbare_fragen, sichtbare_schritte, fragen_fuer wie die Referenz (Wünsche 3, 4, 8, 16)", gleich, a)
pruefe("Pop-up-Fragen: programm, streamen, posten", T.fragen_fuer({}, "start") == ["programm", "streamen", "posten"])
pruefe("Antworten auf nicht mehr gestellte Fragen zählen nicht (Wunsch 16)", "ig_konto" not in T.bereinigt({"posten": ["discord"], "ig_konto": "privat"}))

# Wunsch 39 (0.18.1, Auftrag doku/tutorial-an-technik-2026-12-07-erledigt-nur-mit-test.md): „erledigt“ nur mit echtem Test
A39 = antw(programm="streamlabs", streamen="twitch", posten="discord,facebook,instagram", discord_server="eigener", ig_konto="professionell", fb_profil="ja",
           fb_seite="eigene", ig_verbunden="ja", meta_business="ja-seite-drin", meta_entwickler="ja", datenschutz_seite="eigene")
def b39(bid, kp=None, erledigt=None):
    return next(p for p in T.stand({"antworten": A39, "erledigt": erledigt or {}}, kp or {}, set())["plan"] if p["id"] == bid)
def s39(p, sid): return next(x for x in p["schritte"] if x["id"] == sid)
ALLE39 = {s: True for s in T.sichtbare_schritte(A39)}   # alter Stand: jeder Schritt per „Weiter“ abgehakt (auch dc-in-app)
d = b39("discord", erledigt=ALLE39)
pruefe("Wunsch 39 Prüffall 1/5: Discord alles per „Weiter“, kein Test → dc-in-app offen, Baustein „fast“ (Test fehlt)",
       not s39(d, "dc-in-app")["erledigt"] and s39(d, "dc-in-app")["wie"] == "" and d["status"] == "fast" and d["fast_grund"] == "test"
       and all(x["erledigt"] for x in d["schritte"] if x["id"] != "dc-in-app"), d)
pruefe("… Schritte ohne Kontrollpunkt (dc-webhook) bleiben manuell abgehakt", s39(d, "dc-webhook")["wie"] == "manuell")
d = b39("discord", {"testen:discord": True}, ALLE39)
pruefe("Wunsch 39 Prüffall 2: Test geklappt → dc-in-app ✔ (Kontrollpunkt), Baustein „fertig“", d["status"] == "fertig" and s39(d, "dc-in-app")["wie"] == "kontrollpunkt"
       and d["fast_grund"] == "", d)
d = b39("discord", {"testen:discord": True})
pruefe("Wunsch 39 Prüffall 6: eingerichtet, nichts angeklickt → alles ✔, „fertig“", d["status"] == "fertig" and d["auto"] and s39(d, "dc-in-app")["wie"] == "kontrollpunkt")
pruefe("nichts angeklickt, kein Test → nicht „fast“", b39("discord")["status"] in ("offen", "angefangen"))
d = b39("obs", erledigt=ALLE39)
pruefe("Wunsch 39 Prüffall 7: Streamlabs-Karte – streamlabs-in-app erst mit testen:obs", not s39(d, "streamlabs-in-app")["erledigt"] and d["status"] == "fast"
       and b39("obs", {"testen:obs": True}, ALLE39)["status"] == "fertig")
KP_META = {"meta:seiten_suchen": True, "meta:seite_waehlen": True, "testen:facebook": True, "datenschutz:ausfuellen": True, "datenschutz:pruefen": True}
d = b39("meta", KP_META, ALLE39)
pruefe("… Meta mit Instagram: meta-in-app-instagram erst nach „Instagram testen“", not s39(d, "meta-in-app-instagram")["erledigt"] and s39(d, "meta-in-app")["erledigt"]
       and d["status"] == "fast" and d["fast_grund"] == "test" and b39("meta", {**KP_META, "testen:instagram": True}, ALLE39)["status"] == "fertig", d)
d = b39("meta", {"meta:seiten_suchen": True, "meta:seite_waehlen": True, "testen:facebook": True, "testen:instagram": True})
pruefe("Wunsch 39 Prüffall 8: Datenschutz offen, Tests geklappt → „fast“ mit eigenem Grund", d["status"] == "fast" and d["fast_grund"] == "datenschutz", d)
d = b39("meta", {"datenschutz:ausfuellen": True}, ALLE39)
pruefe("… Datenschutz und Test offen → „fast“, Grund „beides“", d["status"] == "fast" and d["fast_grund"] == "beides", d)
# 0.18.2: „fast“ bei Schritten ohne Test (Kanal, sobald kanal.md die Kontrollpunkte trägt) – Texte hier nur im Speicher ergänzt
kb = next(x for x in I["bausteine"] if x["id"] == "kanal"); kp_alt = {x["id"]: x["kontrollpunkte"] for x in kb["schritte"]}
KP_KANAL = {"kanal-links": ["kanal:ausgefuellt"], "kanal-einschalten": ["einschalten:eine"]}
for x in kb["schritte"]: x["kontrollpunkte"] = KP_KANAL.get(x["id"], x["kontrollpunkte"])
try:
    d = b39("kanal", {"kanal:ausgefuellt": True}, ALLE39)
    pruefe("0.18.2: Kanal gespeichert, keine Plattform an → „fast“, Grund „app“ (kein Test)", d["status"] == "fast" and d["fast_grund"] == "app"
           and not s39(d, "kanal-einschalten")["erledigt"] and s39(d, "kanal-links")["wie"] == "kontrollpunkt", d)
    pruefe("… beides erfüllt → „fertig“", b39("kanal", {"kanal:ausgefuellt": True, "einschalten:eine": True})["status"] == "fertig")
finally:
    for x in kb["schritte"]: x["kontrollpunkte"] = kp_alt[x["id"]]
kp_ids = {s["id"] for b in I["bausteine"] for s in b["schritte"] if s["kontrollpunkte"]}
st = T.stand({"antworten": WEGE[1], "erledigt": {s: True for s in T.sichtbare_schritte(WEGE[1])}}, {}, set())
pruefe("Wunsch 39: Regel allgemein – kein Schritt mit Kontrollpunkt zählt ohne Kontrollpunkt (alle Bausteine), keiner „fertig“ außer ohne Kontrollpunkt",
       all(not x["erledigt"] for p in st["plan"] for x in p["schritte"] if x["id"] in kp_ids)
       and all(p["status"] == ("fertig" if not any(x["id"] in kp_ids for x in p["schritte"]) else "fast" if any(x["id"] not in kp_ids for x in p["schritte"])
                               else "offen") for p in st["plan"]), [(p["id"], p["status"]) for p in st["plan"]])   # nur Kontrollpunkt-Schritte, nichts erfüllt → nicht „fast“

W = {"name": "Erika Beispiel", "email": "erika@example.org", "kanal": "ErikaLive", "app_name": "FX OnAir Relay", "anbieter": "Google Sites"}
WY = {"name": "Erika Beispiel", "email": "erika@example.org", "youtube_kanal": "ErikaLive", "google_app_name": "FX OnAir Relay", "anbieter": "Google Sites", "anschrift": "Weg 1, 12345 Ort"}
pruefe("Formular Meta: gleicher Text wie die Referenz", T.vorlage_fuellen("datenschutz:ausfuellen", W, "02.12.2026") == P.vorlage_fuellen(O, W, "02.12.2026"))
pruefe("Formular YouTube: gleicher Text wie die Referenz", T.vorlage_fuellen("datenschutz:ausfuellen-youtube", WY, "02.12.2026")
       == P.vorlage_fuellen(O, WY, "02.12.2026", datei="datenschutz-vorlage-youtube.md"))
def fehlerliste(w, kp="datenschutz:ausfuellen"):
    try: T.vorlage_fuellen(kp, w); return []
    except ValueError as f: return str(f).split("\n")
pruefe("Formular: leeres Pflichtfeld, Beispielwert, Klammern, falsche E-Mail werden gemeldet",
       len(fehlerliste({**W, "name": ""})) == 1 and "Beispiel" in fehlerliste({**W, "name": "Max Mustermann"})[0]
       and "Klammern" in fehlerliste({**W, "kanal": "[Kanal]"})[0] and "E-Mail" in fehlerliste({**W, "email": "kein-at"})[0])
pruefe("Formular: leeres freiwilliges Feld → Zeile entfällt", "{{" not in T.vorlage_fuellen("datenschutz:ausfuellen", W) and "Musterstraße" not in T.vorlage_fuellen("datenschutz:ausfuellen", W))
for text, werte in [("Datenschutzerklärung Erika Beispiel erika@example.org", {"name": "Erika Beispiel", "email": "erika@example.org"}),
                    ("Impressum", None), ("Datenschutz {{name}}", None), ("Datenschutz", {"name": "Erika", "email": "e@x.de"})]:
    if len(T.seite_pruefen(text, werte)) != len(P.seite_pruefen(text, werte)): break
else: text = None
pruefe("Seitenprüfung: gleich viele Probleme wie die Referenz", text is None, text)
pruefe("HTML → sichtbarer Text ohne Skripte und Stile", T.html_text("<html><head><title>X</title><style>a{}</style></head><body><p>Daten&shy;schutz</p><script>alert(1)</script>Hallo</body></html>")
       .replace("\xad", "") == "Datenschutz Hallo")
def abgelehnt(u):
    try: T.adresse_pruefen(u); return False
    except ValueError: return True
pruefe("Adresse: nur https mit Host, keine Bearbeitungs-Links, nichts im eigenen Netz",
       all(abgelehnt(u) for u in ("http://datenschutz.example.org/", "ftp://x.de/", "https://localhost/", "https://127.0.0.1/x", "https://192.168.1.10/",
                                  "https://sites.google.com/d/abc/edit", "https://x.de/seite?edit=1", "https://nutzer:pw@x.de/", "https://intern.local/", "datenschutz.example.org"))
       and not abgelehnt("https://sites.google.com/view/erika-live/datenschutz") and not abgelehnt("https://docs.google.com/document/d/e/abc/pub"))
pruefe("Screenshot als data:-Adresse, nur bekannte Kennungen", (T.bild_daten("yt-client-typ") or "").startswith("data:image/png;base64,")
       and T.bild_daten("../einstieg") is None and T.bild_daten("gibt-es-nicht") is None)

# ================= API (laufende App) =================
frisch()
s = api("tutorial_stand")
pruefe("0.13 frisch: keine Antworten → keine Karten (nur „Plattform hinzufügen“), kein Plan", not s["start_fertig"] and s["karten"] == []
       and s["plan"] == [] and not s["willkommen_gesehen"] and not s["uebersprungen"] and not s["aus"], s)
pruefe("frisch: Vorbelegung leer (nichts eingerichtet)", s["vorbelegung"] == {"programm": "", "streamen": [], "posten": []}, s["vorbelegung"])
pruefe("Wunsch 15: „posten“ ohne Antwort abgelehnt", "mindestens eine" in (api_fehler("tutorial_antworten", {"programm": "obs", "streamen": ["twitch"], "posten": []}, "start") or ""))
pruefe("unbekannte Antwort abgelehnt", "Unbekannte" in (api_fehler("tutorial_antworten", {"programm": "vlc", "streamen": ["twitch"], "posten": ["x"]}, "start") or ""))
pruefe("unbekannter Baustein abgelehnt", "Unbekannter" in (api_fehler("tutorial_antworten", {}, "tiktok") or ""))
s = api("tutorial_merken", {"willkommen_gesehen": True, "uebersprungen": True})
pruefe("Wunsch 36: „Überspringen“ merkt sich Willkommen gesehen und übersprungen", s["willkommen_gesehen"] and s["uebersprungen"] and "popup_weg" not in s, s)

# Prüffall 1: neu, alles von vorn
s = api("tutorial_antworten", {"programm": "obs", "streamen": ["twitch"], "posten": ["instagram"]}, "start")
pruefe("Prüffall 1: Karten OBS, Facebook & Instagram, Twitch, Dein Kanal, Einschalten", s["start_fertig"] and s["karten"] == ["obs", "meta", "twitch", "stream", "an"], s["karten"])
pruefe("Prüffall 1: Plan OBS, Twitch, Meta, Kanal", [p["id"] for p in s["plan"]] == ["obs", "twitch", "meta", "kanal"])
meta = next(p for p in s["plan"] if p["id"] == "meta")
pruefe("Prüffall 1: bei Meta zuerst die Meta-Fragen", meta["fragen"] == ["ig_konto", "fb_profil", "fb_seite", "meta_business", "meta_entwickler", "datenschutz_seite"], meta["fragen"])
pruefe("Baustein-Frage fehlt → abgelehnt", "Bitte beantworten" in (api_fehler("tutorial_antworten", {"ig_konto": "privat"}, "meta") or ""))
s = api("tutorial_antworten", {"ig_konto": "privat", "fb_profil": "ja", "fb_seite": "keine", "meta_business": "keins", "meta_entwickler": "nein", "datenschutz_seite": "nein"}, "meta")
meta = next(p for p in s["plan"] if p["id"] == "meta")
A1 = s["antworten"]
pruefe("Meta-Fragen beantwortet: Schritte wie die Referenz", not meta["fragen"] and [x["id"] for x in meta["schritte"]] == [x for x in P.sichtbare_schritte(O, A1) if x.startswith("meta-")])
pruefe("Meta: Stelle = erster Schritt, nichts erledigt, „angefangen“", meta["stelle"] == "meta-ueberblick" and meta["erledigt"] == 0 and meta["status"] == "angefangen")
s = api("tutorial_merken", {"erledigt": {"meta-ueberblick": True, "meta-2fa": True}, "stelle": {"meta": "meta-ig-professionell"}, "aktiv": "meta"})
meta = next(p for p in s["plan"] if p["id"] == "meta")
pruefe("„Hab ich schon“/Weiter: erledigt (manuell) und Stelle gemerkt", meta["erledigt"] == 2 and meta["stelle"] == "meta-ig-professionell" and s["aktiv"] == "meta"
       and next(x for x in meta["schritte"] if x["id"] == "meta-2fa")["wie"] == "manuell")
pruefe("Pflicht-Schritt lässt sich nicht als erledigt markieren", "Pflicht" in (api_fehler("tutorial_merken", {"erledigt": {"meta-datenschutz-text": True}}) or ""))
pruefe("unbekannter Schritt / falsche Stelle abgelehnt", api_fehler("tutorial_merken", {"erledigt": {"gibts-nicht": True}}) and api_fehler("tutorial_merken", {"stelle": {"obs": "meta-2fa"}}))
api("tutorial_merken", {"erledigt": {"meta-ig-professionell": True}})

# Prüffall 9: Instagram abwählen und wieder anhaken
s = api("tutorial_antworten", {"posten": ["facebook"]}, "start")
meta = next(p for p in s["plan"] if p["id"] == "meta")
pruefe("Prüffall 9: Instagram abgewählt → Instagram-Schritte weg, Frage ig_konto verworfen", not any("ig" in x["id"] or x["id"].endswith("instagram") for x in meta["schritte"])
       and "ig_konto" not in s["antworten"] and s["karten"] == ["obs", "meta", "twitch", "stream", "an"])
s = api("tutorial_antworten", {"posten": ["facebook", "instagram"]}, "start")
meta = next(p for p in s["plan"] if p["id"] == "meta")
pruefe("… wieder angehakt: Frage ig_konto kommt wieder", meta["fragen"] == ["ig_konto"], meta["fragen"])
s = api("tutorial_antworten", {"ig_konto": "privat"}, "meta"); meta = next(p for p in s["plan"] if p["id"] == "meta")
pruefe("… Fortschritt der Instagram-Schritte ist noch da (Wunsch 31d)", next(x for x in meta["schritte"] if x["id"] == "meta-ig-professionell")["erledigt"])

# Prüffall 4: Plattform hinzufügen (YouTube)
s = api("tutorial_antworten", {"streamen": ["twitch", "youtube"]}, "start")
yt = next(p for p in s["plan"] if p["id"] == "youtube")
pruefe("Prüffall 4: YouTube-Karte und -Baustein dazu, andere Antworten bleiben", "youtube" in s["karten"] and s["antworten"]["programm"] == "obs" and s["antworten"]["ig_konto"] == "privat")
pruefe("… datenschutz_seite wird bei YouTube nicht noch einmal gefragt", yt["fragen"] == [] and yt["status"] == "offen" and yt["erledigt"] == 0)

# Prüffall 2 / Wunsch 31b: Experte richtet Discord ein, ohne Discord angekreuzt zu haben
api("zugang_speichern", "discord", {"webhook": HOOK}); api("zugang_testen", "discord"); warten_aufgabe()
s = api("tutorial_stand")
pruefe("Wunsch 31b: eingerichtete Plattform (Discord) bekommt ihre Karte, auch nicht angekreuzt", "discord" in s["karten"] and "discord" not in [p["id"] for p in s["plan"]])
s = api("tutorial_antworten", {"posten": ["discord", "facebook", "instagram"]}, "start")
s = api("tutorial_antworten", {"discord_server": "eigener"}, "discord"); dc = next(p for p in s["plan"] if p["id"] == "discord")
pruefe("Prüffall 2: Discord-Test geklappt → ganzer Baustein erledigt (automatisch), ohne Tutorial zu benutzen", dc["status"] == "fertig" and dc["auto"]
       and all(x["erledigt"] for x in dc["schritte"]) and next(x for x in dc["schritte"] if x["id"] == "dc-in-app")["wie"] == "kontrollpunkt", dc)

# Prüffall 6: Pflicht – Facebook-Test klappt, Datenschutz offen
META_TOKEN = "EAA-systemnutzer-GEHEIM-0123456789"
api("meta_seiten_suchen", META_TOKEN); api("meta_seite_waehlen", "5550", True)
api("zugang_testen", "facebook"); warten_aufgabe(); api("zugang_testen", "instagram"); warten_aufgabe()
s = api("tutorial_stand"); meta = next(p for p in s["plan"] if p["id"] == "meta")
pflicht = [x for x in meta["schritte"] if x["pflicht"]]
pruefe("Prüffall 6: Facebook + Instagram getestet → „fast fertig“, Pflicht-Schritte offen", meta["status"] == "fast" and len(pflicht) == 2 and not any(x["erledigt"] for x in pflicht)
       and all(x["erledigt"] for x in meta["schritte"] if not x["pflicht"]), meta)
pruefe("… Posten trotzdem möglich (Facebook einschaltbar)", api("plattform_schalten", "facebook", True)["plattformen"]["facebook"]["an"])
api("plattform_schalten", "facebook", False)

# Formulare (Wünsche 23, 30)
r = api("tutorial_formular", "datenschutz:ausfuellen", {**W, "email": "falsch"})
pruefe("Formular mit Fehler: Probleme, Kontrollpunkt offen, Werte gemerkt", not r["ok"] and "E-Mail" in r["probleme"][0] and not r["stand"]["kontrollpunkte"]["datenschutz:ausfuellen"]
       and r["stand"]["formular"]["name"] == "Erika Beispiel")
r = api("tutorial_formular", "datenschutz:ausfuellen", {**W, "unbekannt": "x"})
pruefe("Formular gültig: Text erzeugt, Kontrollpunkt erledigt", r["ok"] and "Erika Beispiel" in r["text"] and "{{" not in r["text"] and r["stand"]["kontrollpunkte"]["datenschutz:ausfuellen"]
       and "unbekannt" not in r["stand"]["formular"])
pruefe("gleiche Kennungen teilen den Wert (YouTube-Formular vorbelegt mit Name/E-Mail)", r["stand"]["formular"]["email"] == "erika@example.org")
pruefe("kontrollpunkte_stand kennt datenschutz:ausfuellen", api("kontrollpunkte_stand")["datenschutz:ausfuellen"]["erledigt"])
pruefe("Formularwerte (Name, E-Mail) nicht im Protokoll", not any("Erika" in z or "erika@" in z for z in log()))

# Seitenprüfung (Wunsch 24)
SEITE = "<html><body><h1>Datenschutzerklärung</h1><p>Verantwortlich: Erika Beispiel, erika@example.org</p></body></html>"
(AUS / "ds-seiten.json").write_text(json.dumps({"/ok": {"html": SEITE}, "/weiter": {"status": 302, "location": "/ok"},
    "/unsicher": {"status": 301, "location": "http://datenschutz.example.org/ok"}, "/luecke": {"html": "<p>Datenschutz {{name}} Erika Beispiel erika@example.org</p>"},
    "/fremd": {"html": "<p>Datenschutzerklärung von jemand anderem – " + "x " * 120 + "</p>"}, "/js": {"html": "<div id=app></div><script>datenschutz()</script>"},
    "/kreis": {"status": 302, "location": "/kreis"}, "/weg": {"status": 404}}), encoding="utf-8")
def seite(pfad): return api("tutorial_seite_pruefen", "https://datenschutz.example.org" + pfad)
netz_leeren(); r = seite("/ok")
pruefe("Seite ok: geprüft, Kontrollpunkt erledigt, Adresse gemerkt", r["ok"] and r["stand"]["kontrollpunkte"]["datenschutz:pruefen"] and r["stand"]["seite"]["url"].endswith("/ok"), r)
pruefe("… genau ein lesender Abruf, ohne Cookies und Anmeldung", [z for z in netz() if z.startswith("DSSEITE")] == ["DSSEITE GET /ok cookie=nein auth=nein"], netz())
pruefe("Weiterleitung auf https wird verfolgt", seite("/weiter")["ok"])
r = seite("/unsicher"); pruefe("Weiterleitung auf http abgelehnt, Kontrollpunkt wieder offen", not r["ok"] and "https" in r["probleme"][0] and not r["stand"]["kontrollpunkte"]["datenschutz:pruefen"], r)
pruefe("zu viele Weiterleitungen abgelehnt", "zu oft" in seite("/kreis")["probleme"][0])
pruefe("404 → Meldung mit Status", "404" in seite("/weg")["probleme"][0])
pruefe("Lücke {{name}} im Text gemeldet", any("Lücken" in x for x in seite("/luecke")["probleme"]))
pruefe("Name/E-Mail aus dem Formular fehlen auf der Seite → gemeldet", sum("Formular" in x for x in seite("/fremd")["probleme"]) == 2)
pruefe("Seite ohne Text (nur JavaScript) → Hinweis", any("JavaScript" in x for x in seite("/js")["probleme"]))
pruefe("Bearbeitungs-Link abgelehnt, ohne Abruf", (netz_leeren() or True) and "Bearbeitungs-Link" in api("tutorial_seite_pruefen", "https://datenschutz.example.org/x/edit")["probleme"][0]
       and not any(z.startswith("DSSEITE") for z in netz()))
r = seite("/ok"); meta = next(p for p in r["stand"]["plan"] if p["id"] == "meta")
pruefe("beide Pflicht-Kontrollpunkte erledigt → Meta „fertig“", meta["status"] == "fertig", meta)

# Prüffall 5: Neustart
api("tutorial_merken", {"aus": True, "stelle": {"meta": "meta-token"}})
vorher = api("tutorial_stand"); app_stoppen(); app_starten(); nachher = api("tutorial_stand")
pruefe("Prüffall 5: nach Neustart gleiche Antworten, Stellen, erledigte Schritte, ausgeblendet", vorher == nachher and nachher["aus"], (vorher, nachher))
api("tutorial_merken", {"aus": False})
# Wunsch 40 (0.19.2): tutorial.zu (Inhalt eingeklappt, Leiste bleibt) – unabhängig von aus
pruefe("Wunsch 40: zu ist anfangs aus", api("tutorial_stand")["zu"] is False)
s = api("tutorial_merken", {"zu": True})
pruefe("Wunsch 40: zu wird gespeichert, aus bleibt", s["zu"] is True and s["aus"] is False and api("tutorial_stand")["zu"] is True, s)
vorher = api("tutorial_stand"); app_stoppen(); app_starten()
pruefe("Wunsch 40: zu bleibt nach Neustart", api("tutorial_stand")["zu"] is True and api("tutorial_stand") == vorher)
s = api("tutorial_merken", {"zu": 1, "aus": True})
pruefe("Wunsch 40: zu und aus zusammen, als bool gespeichert", s["zu"] is True and s["aus"] is True, s)
s = api("tutorial_merken", {"zu": "ja", "aus": False})
pruefe("Wunsch 40: „ja“ zählt als wahr, aus wieder aus", s["zu"] is True and s["aus"] is False, s)
s = api("tutorial_merken", {"zu": False, "aus": False})
pruefe("Wunsch 40: zu wieder aus", s["zu"] is False and s["aus"] is False)

# Prüffall 8: bestehender Nutzer nach dem Update (keine Antworten, aber eingerichtet)
e = json.loads((DATEN / "einstellungen.json").read_text(encoding="utf-8")); e["tutorial"] = {}
(DATEN / "einstellungen.json").write_text(json.dumps(e), encoding="utf-8"); app_stoppen(); app_starten()
s = api("tutorial_stand")
pruefe("Prüffall 8 / Wunsch 36 Prüffall 9: bestehender Nutzer – Willkommen gilt als gesehen, nicht übersprungen, Start auf der Übersicht, Vorbelegung aus den Zugängen",
       not s["start_fertig"] and s["willkommen_gesehen"] and not s["uebersprungen"] and api("start_ziel")["ziel"] == "uebersicht" and s["zu"] is False
       and s["vorbelegung"]["posten"] == ["discord", "facebook", "instagram"], s["vorbelegung"])
s = api("tutorial_antworten", {"programm": "obs", "streamen": ["twitch"], "posten": ["discord", "facebook", "instagram"]}, "start")
dc = next(p for p in s["plan"] if p["id"] == "discord")
pruefe("… nach dem Beantworten: Discord sofort erledigt (Kontrollpunkt), keine Frage mehr", dc["status"] == "fertig" and dc["fragen"] == [], dc)
pruefe("… Zugänge unverändert", api("zustand")["plattformen"]["discord"]["geprueft"] and api("zustand")["plattformen"]["facebook"]["geprueft"])
# Wunsch 39 über die API: alter Stand, Prüffall 3 (Zugang löschen), neue Kontrollpunkte kanal:ausgefuellt und einschalten:eine
s = api("tutorial_merken", {"erledigt": {x["id"]: True for x in dc["schritte"]}}); dc = next(p for p in s["plan"] if p["id"] == "discord")
pruefe("Wunsch 39: dc-in-app per API „erledigt“ gemerkt, zählt aber über den Test (Kontrollpunkt)", dc["status"] == "fertig"
       and next(x for x in dc["schritte"] if x["id"] == "dc-in-app")["wie"] == "kontrollpunkt", dc)
api("zugang_loeschen", "discord"); s = api("tutorial_stand"); dc = next(p for p in s["plan"] if p["id"] == "discord")
x = next(x for x in dc["schritte"] if x["id"] == "dc-in-app")
pruefe("Wunsch 39 Prüffall 3: Discord-Zugang gelöscht → dc-in-app wieder offen, Baustein „fast“ (Test fehlt)", not x["erledigt"] and dc["status"] == "fast"
       and dc["fast_grund"] == "test", dc)
kp = api("kontrollpunkte_stand")
pruefe("neue Kontrollpunkte kanal:ausgefuellt und einschalten:eine da, beide offen", not kp["kanal:ausgefuellt"]["erledigt"] and not kp["einschalten:eine"]["erledigt"], kp)
api("einstellungen_speichern", {"stream": {"kanal": "ErikaLive"}})
pruefe("… nur Kanalname, kein Link → kanal:ausgefuellt offen", not api("kontrollpunkte_stand")["kanal:ausgefuellt"]["erledigt"])
api("einstellungen_speichern", {"stream": {"links": {"twitch": "https://twitch.tv/erikalive"}}})
kp = api("kontrollpunkte_stand")
pruefe("… Kanalname und ein Link → kanal:ausgefuellt erledigt, Text nennt den Kanal", kp["kanal:ausgefuellt"]["erledigt"] and "ErikaLive" in kp["kanal:ausgefuellt"]["text"], kp)
api("plattform_schalten", "facebook", True); kp = api("kontrollpunkte_stand")
pruefe("… Facebook „An“ → einschalten:eine erledigt", kp["einschalten:eine"]["erledigt"] and "Facebook" in kp["einschalten:eine"]["text"], kp)
api("plattform_schalten", "facebook", False)
pruefe("… wieder aus → einschalten:eine offen", not api("kontrollpunkte_stand")["einschalten:eine"]["erledigt"])
pruefe("tutorial_bild: Screenshot über die API", (api("tutorial_bild", "yt-projekt-neu") or "").startswith("data:image/png") and api("tutorial_bild", "../../x") is None)
i = api("tutorial_inhalt")
pruefe("tutorial_inhalt: jeder Link eines Schritts steht in LINKS (Wunsch 1)", all(l in i["links"] for b in i["bausteine"] for x in b["schritte"] for l in x["links"]))
pruefe("„GEHEIM“ nicht im Tutorial-Stand und nicht im Protokoll", "GEHEIM" not in json.dumps(api("tutorial_stand")) and "GEHEIM" not in json.dumps(api("protokoll", 0)))

# Wunsch 40 (0.19.2): start_ziel hängt nicht an zu und nicht an der aktuellen Verbindung des Programms
frisch()
api("tutorial_antworten", {"programm": "obs", "streamen": ["twitch"], "posten": ["discord"]}, "start")
api("tutorial_antworten", {"discord_server": "eigener"}, "discord"); api("tutorial_merken", {"willkommen_gesehen": True})
alles_einrichten()
api("twitch_anmelden_start", TWITCH_CID); warten_bis(lambda: api("twitch_anmelde_status")["status"] == "ok", 15)
api("twitch_testen"); warten_aufgabe()
obs("zu?an=1"); obs("trennen")
try:
    getrennt = warten_bis(lambda: not api("zustand")["obs"]["verbunden"], 10)
    s = api("tutorial_stand")
    pruefe("Wunsch 40 Punkt 4: OBS geprüft, Wächter nicht verbunden, alle Bausteine fertig → Übersicht (zu aus und an)",
           getrennt and api("zustand")["obs_geprueft"] and all(p["status"] == "fertig" for p in s["plan"]) and api("start_ziel")["ziel"] == "uebersicht"
           and api("tutorial_merken", {"zu": True})["zu"] and api("start_ziel")["ziel"] == "uebersicht", [(p["id"], p["status"]) for p in s["plan"]])
    api("zugang_loeschen", "discord")
    z1 = api("start_ziel")["ziel"]; api("tutorial_merken", {"zu": False}); z2 = api("start_ziel")["ziel"]
    pruefe("Wunsch 40 Punkt 5: ein Baustein offen → Einrichtung, egal ob zu an oder aus", z1 == z2 == "einrichtung", (z1, z2))
finally:
    obs("zu?an=0")

# ================= Oberfläche =================
frisch(); basis, schl = adresse(); URL = f"{basis}/index.html#schluessel={schl}"; fehler = []
def sichtbar(s, k): return s.is_visible(f'#ei-schritte > [data-schritt="{k}"]')
def zu_schritt(s, sid):   # 0.18.0: „Alle Schritte“ ist zugeklappt – erst aufklappen, dann den Schritt wählen
    s.eval_on_selector("details.tf-auf:has(#tf-liste)", "d => { d.open = true; }"); s.click(f'#tf-liste [data-zu="{sid}"]')
with sync_playwright() as pw:
    b = pw.chromium.launch(args=["--no-proxy-server"]); s = b.new_page(viewport={"width": 1280, "height": 900})
    s.on("console", lambda m: fehler.append(m.text) if m.type == "error" else None); s.on("pageerror", lambda e: fehler.append(str(e)))
    s.goto(URL); s.wait_for_selector("#assistent:not([hidden])", timeout=8000)
    s.click("#as-start"); seiten = []
    for frage, antwort in (("programm", "obs"), ("streamen", "twitch")):
        seiten.append(s.get_attribute("#assistent", "data-seite")); s.click(f'#assistent label[data-antwort="{antwort}"]'); s.click("#as-weiter")
    seiten.append(s.get_attribute("#assistent", "data-seite"))
    pruefe("UI Prüffall 1 (0.15.0): Assistent mit den drei Start-Fragen nacheinander", seiten == ["frage-programm", "frage-streamen", "frage-posten"], seiten)
    pruefe("UI Wunsch 15: ohne „posten“ kein Weiter, Hinweis", s.is_disabled("#as-weiter") and "mindestens eine" in s.inner_text("#as-fehlt"))
    s.click('#assistent label[data-antwort="instagram"]'); s.click("#as-weiter"); s.wait_for_selector("#as-bausteine li[data-baustein]")
    s.click("#as-los"); s.wait_for_selector("#assistent", state="hidden"); s.wait_for_timeout(400)
    pruefe("UI: Karten OBS, Facebook & Instagram, Twitch, Dein Kanal, Einschalten, Plattform hinzufügen – sonst keine",
           all(sichtbar(s, k) for k in ("obs", "meta", "twitch", "stream", "an", "neu")) and not any(sichtbar(s, k) for k in ("discord", "x", "youtube", "kick")))
    pruefe("UI: Plan rechts als Tabs OBS, Twitch, Meta, Kanal", s.eval_on_selector_all("#tf-tabs [role=tab]", "l => l.map(x => x.dataset.baustein)") == ["obs", "twitch", "meta", "kanal"])
    pruefe("UI: OBS-Schritt 1 mit Texten, Sicherheits-Kasten, Begriff, Aufklappern", "Schritt 1 von 2" in s.inner_text(".tf-ort") and s.is_visible(".tf-kasten.sicherheit")
           and s.inner_text('.tf-begriff[data-begriff="obs-websocket"] summary') == I["begriffe"]["obs-websocket"]["titel"]
           and "titel:" not in s.text_content('.tf-begriff[data-begriff="obs-websocket"]') and s.locator("details.tf-auf summary", has_text="Typische Fehler").count() == 1)
    s.click("#tf-habich"); s.wait_for_timeout(400)
    pruefe("UI: „Hab ich schon“ → nächster Schritt, Karte-öffnen-Knopf beim Kontrollpunkt", "Schritt 2 von 2" in s.inner_text(".tf-ort") and s.is_visible("#tf-karte"))
    s.click("#tf-karte"); s.wait_for_selector('#ei-lb-inhalt > [data-schritt="obs"]')
    pruefe("UI: „Karte öffnen“ öffnet die OBS-Karte links, Tutorial bleibt sichtbar", s.is_visible("#ei-obs-passwort") and s.is_visible("#tf"))
    s.keyboard.press("Escape"); s.wait_for_timeout(200)
    pruefe("UI: Esc schließt die Karte, sie steht wieder im Raster", s.is_hidden("#ei-lightbox") and sichtbar(s, "obs") and s.locator("#ei-schritte > [data-schritt=obs]").count() == 1)
    # Wunsch 39 (0.18.1): Schritt mit Kontrollpunkt – nur der echte Test hakt ab
    pruefe("UI Wunsch 39 Prüffall 4: Test-Schritt ohne „Hab ich schon“, Weiter frei, „Karte öffnen“, Satz „Wird von selbst abgehakt …“",
           s.locator("#tf-habich").count() == 0 and s.is_enabled("#tf-weiter") and s.is_visible("#tf-karte")
           and s.inner_text("#tf-selbst") == "Wird von selbst abgehakt, sobald der Test geklappt hat.")
    s.click("#tf-weiter"); s.wait_for_timeout(400)
    o = next(p for p in api("tutorial_stand")["plan"] if p["id"] == "obs")
    pruefe("UI Wunsch 39 Prüffall 1: „Fertig“ beim Test-Schritt hakt nichts ab → OBS „fast“, Tab ohne ✔", not o["schritte"][1]["erledigt"] and o["status"] == "fast"
           and s.inner_text('#tf-tabs [data-baustein="obs"] .tf-tab-stand').strip() == "●", o)
    s.click('#tf-tabs [data-baustein="obs"]'); s.wait_for_selector("#tf-fast")
    pruefe("UI Wunsch 39: Satz „Fast fertig – der Test in der App fehlt noch.“, kein „Doch nicht erledigt“", s.inner_text("#tf-fast") == "Fast fertig – der Test in der App fehlt noch."
           and s.locator("#tf-offen").count() == 0)
    pruefe("UI 0.18.2: Kontrollpunkt heißt nach dem Programm („OBS-Test geklappt“)", "OBS-Test geklappt" in s.inner_text(".tf-kp"), s.inner_text(".tf-kp"))
    # 0.21.2: Die Antwort der Einstiegsfrage wechselt mit der Auswahl in der Karte – das Tutorial zeigt dann die Schritte dieses Programms
    api("einstellungen_speichern", {"programm": {"art": "streamlabs"}}); api("tutorial_merken", {"stelle": {"obs": "streamlabs-in-app"}}); s.reload(); s.wait_for_selector(".tf-kp")
    pruefe("… mit Streamlabs gewählt: Streamlabs-Schritt, „Streamlabs-Test geklappt“, Antwort „streamlabs“", "Streamlabs-Test geklappt" in s.inner_text(".tf-kp")
           and api("tutorial_stand")["antworten"]["programm"] == "streamlabs", (s.inner_text(".tf-kp"), api("tutorial_stand")["antworten"]))
    api("einstellungen_speichern", {"programm": {"art": "obs"}}); api("einstellungen_speichern", {"programm": {"art": ""}})   # zurück: Antwort OBS, keine eigene Wahl
    api("tutorial_merken", {"stelle": {"obs": "obs-in-app"}}); s.reload(); s.wait_for_selector(".tf-kp")
    pruefe("… zurück auf OBS: Antwort „obs“, wieder „OBS-Test geklappt“", api("tutorial_stand")["antworten"]["programm"] == "obs" and "OBS-Test geklappt" in s.inner_text(".tf-kp"), s.inner_text(".tf-kp"))

    # Meta: Fragen zu Beginn des Bausteins, dann „zu früh geklickt“ (Prüffall 3)
    s.click('#tf-tabs [data-baustein="meta"]'); s.wait_for_selector("#tf-bfragen")
    pruefe("UI: Meta beginnt mit den Meta-Fragen", s.eval_on_selector_all("#tf-bfragen [data-frage]", "l => l.map(x => x.dataset.frage)")
           == ["ig_konto", "fb_profil", "fb_seite", "meta_business", "meta_entwickler", "datenschutz_seite"])
    for q, a in [("ig_konto", "privat"), ("fb_profil", "ja"), ("fb_seite", "keine"), ("meta_business", "keins"), ("meta_entwickler", "nein"), ("datenschutz_seite", "nein")]:
        s.check(f'#tf-bfragen [data-frage="{q}"] input[value="{a}"]')
    s.click("#tf-bfragen-ok"); s.wait_for_selector('.tf-schritt[data-schritt="meta-ueberblick"]')
    gesamt = len(api("tutorial_stand")["plan"][2]["schritte"])
    for _ in range(6): s.click("#tf-weiter"); s.wait_for_timeout(250)
    pruefe("UI: Weiter bis Schritt 7", f"Schritt 7 von {gesamt}" in s.inner_text(".tf-ort"), s.inner_text(".tf-ort"))
    s.click('#ei-schritte > [data-schritt="meta"] .schritt-kopf'); s.wait_for_selector("#tf-frueh")
    pruefe("UI Prüffall 3: Karte zu früh geöffnet → Tutorial bleibt bei 7 mit Hinweis auf den Schritt mit dem Schlüssel",
           f"Schritt 7 von {gesamt}" in s.inner_text(".tf-ort") and "Du bist bei Schritt 7" in s.inner_text("#tf-frueh") and T.schritt_baustein("meta-in-app")[1]["titel"] in s.inner_text("#tf-frueh"))
    pruefe("UI: Karten-Kachel zeigt „Tutorial: … von …“", "Tutorial:" in s.inner_text('#ei-lb-inhalt [data-schritt="meta"] .marke-tut'))
    s.click("#tf-frueh-zu"); s.wait_for_selector('.tf-schritt[data-schritt="meta-in-app"]')
    pruefe("UI: freiwillig zum Kontrollpunkt-Schritt springen", s.is_hidden("#tf-frueh"))
    s.click("#ei-lb-x")

    # Pflicht-Schritt mit Formular (Wünsche 22, 23)
    zu_schritt(s, "meta-datenschutz-text"); s.wait_for_selector('.tf-schritt[data-schritt="meta-datenschutz-text"]')
    pruefe("UI Pflicht: kein „Hab ich schon“, Weiter gesperrt, Knopf „Formular öffnen“", s.locator("#tf-habich").count() == 0 and s.is_disabled("#tf-weiter") and s.is_visible("#tf-formular"))
    s.click("#tf-formular"); s.wait_for_selector("#df-felder")
    pruefe("UI: Formular in der Lightbox, Vorschlag „FX OnAir Relay“ vorbelegt", s.input_value('[data-feld="app_name"]') == "FX OnAir Relay" and s.is_visible("#tf"))
    s.click("#df-erzeugen"); s.wait_for_selector("#df-ergebnis .fehler")
    pruefe("UI: leeres Formular → Liste der Probleme", "bitte ausfüllen" in s.inner_text("#df-ergebnis"))
    for k, v in {"name": "Erika Beispiel", "email": "erika@example.org", "kanal": "ErikaLive"}.items(): s.fill(f'[data-feld="{k}"]', v)
    s.click("#df-erzeugen"); s.wait_for_selector("#df-text")
    pruefe("UI: Text erzeugt mit Kopieren-Knopf, Pflicht-Schritt erledigt, Weiter frei", "Erika Beispiel" in s.input_value("#df-text") and s.is_visible("#df-kopieren")
           and s.is_enabled("#tf-weiter") and "Datenschutz-Text erzeugt" in s.inner_text(".tf-kp"))
    s.click("#df-kopieren"); s.wait_for_timeout(200)
    s.click("#ei-lb-x")

    # Einklappen (0.20.0: Knopf „Tutorial“ klappt nur den Inhalt ein, die Leiste bleibt; bleibt gespeichert)
    s.click("#ei-tutorial-knopf"); s.wait_for_timeout(400)
    pruefe("UI: Tutorial eingeklappt, Leiste bleibt, Karten breit, Knopf „Tutorial“ zeigt aus", s.locator("#tf-panel").count() == 0 and s.is_visible("#tf-leiste")
           and s.get_attribute("#ei-tutorial-knopf", "aria-pressed") == "false" and "tutorial-zu" in s.get_attribute("#ei-spalten", "class"))
    s.reload(); s.wait_for_timeout(1500)
    if not s.is_visible("#s-einrichtung"): s.click('[data-seite="einrichtung"]'); s.wait_for_timeout(400)
    pruefe("UI: nach dem Neuladen weiter eingeklappt, kein Assistent", s.locator("#tf-panel").count() == 0 and s.is_visible("#tf-leiste") and s.is_hidden("#assistent"))
    s.click("#ei-tutorial-knopf"); s.wait_for_timeout(400)
    pruefe("UI: wieder aufgeklappt, Meta an der gemerkten Stelle", s.is_visible("#tf-panel") and s.locator('.tf-schritt[data-schritt="meta-datenschutz-text"]').count() == 1)

    # Prüffall 4: Plattform hinzufügen über die Kachel, Pop-up vorbelegt
    s.click('#ei-schritte > [data-schritt="neu"] .schritt-kopf'); s.wait_for_selector("#assistent:not([hidden])")
    v1 = s.is_checked('#assistent label[data-antwort="obs"] input'); s.click("#as-weiter")
    v2 = s.is_checked('#assistent label[data-antwort="twitch"] input'); s.click('#assistent label[data-antwort="youtube"]'); s.click("#as-weiter")
    v3 = s.is_checked('#assistent label[data-antwort="instagram"] input')
    pruefe("UI Prüffall 4: Assistent mit den bisherigen Antworten vorbelegt", v1 and v2 and v3, (v1, v2, v3))
    s.click("#as-weiter"); s.wait_for_selector("#as-bausteine li[data-baustein]"); s.click("#as-los"); s.wait_for_selector("#assistent", state="hidden"); s.wait_for_timeout(400)
    pruefe("UI: YouTube-Karte und YouTube im Plan, ohne erneute Datenschutz-Frage", sichtbar(s, "youtube") and s.locator('#tf-tabs [data-baustein="youtube"]').count() == 1)
    s.click('#tf-tabs [data-baustein="youtube"]'); s.wait_for_timeout(400)
    pruefe("UI: YouTube startet direkt mit dem ersten Schritt", s.locator("#tf-bfragen").count() == 0 and s.locator('.tf-schritt[data-schritt="yt-ueberblick"]').count() == 1)
    zu_schritt(s, "yt-projekt"); s.wait_for_selector('.tf-bild img[src^="data:image/png"]', timeout=5000)
    pruefe("UI: Screenshot klein im Tutorial", True)
    BILD_JS = """() => { const b = document.querySelector('.tf-schritt .tf-bild'), li = b && b.closest('li'); if (!b) return null;
      const rb = b.getBoundingClientRect(), rl = li ? li.getBoundingClientRect() : rb;
      return {kasten: !!b.closest('.tf-kasten'), punkt: li ? li.textContent : '', bb: rb.width, lb: rl.width}; }"""
    lage = s.evaluate(BILD_JS)
    pruefe("UI 0.18.0: Screenshot (Bildmarke) im Punkt „Projektname“ von „So geht's“, Breite des Punkts", lage is not None and lage["kasten"] and "Projektname" in lage["punkt"] and abs(lage["bb"] - lage["lb"]) <= 2, lage)
    s.set_viewport_size({"width": 900, "height": 600}); s.wait_for_timeout(300); lage9 = s.evaluate(BILD_JS)
    pruefe("UI 0.18.0: bei 900×600 ebenso, kein Text-Bild-Nebeneinander mehr", lage9 is not None and "Projektname" in lage9["punkt"] and s.locator(".tf-zwei").count() == 0, lage9)
    s.set_viewport_size({"width": 1280, "height": 900}); s.wait_for_timeout(300)
    s.click(".tf-bild"); s.wait_for_selector("#tf-zoom:not([hidden])")
    pruefe("UI: Klick vergrößert den Screenshot, Esc schließt", True); s.keyboard.press("Escape"); s.wait_for_timeout(200)
    pruefe("… geschlossen", s.is_hidden("#tf-zoom"))
    zu_schritt(s, "yt-datenschutz-text"); s.click("#tf-formular"); s.wait_for_selector("#df-felder")
    pruefe("UI Wunsch 30: YouTube-Formular mit Name und E-Mail aus dem Meta-Formular vorbelegt", s.input_value('[data-feld="name"]') == "Erika Beispiel"
           and s.input_value('[data-feld="email"]') == "erika@example.org" and s.input_value('[data-feld="youtube_kanal"]') == "")
    s.click("#ei-lb-x")
    pruefe("UI: „GEHEIM“ nie im Fenster", "GEHEIM" not in s.content())
    b.close()
pruefe("UI: keine Fehler in der Browser-Konsole", not fehler, fehler)
pruefe("„GEHEIM“ in keiner Datei der App-Daten", not geheim_suchen(), geheim_suchen())
pruefe("kein Zugriff auf unbekannte Adressen", not any("GESPERRT" in l for l in netz()))
app_stoppen()
fertig()
