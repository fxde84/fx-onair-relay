"""Einrichtungs-Tutorial: liest die Texte aus app/tutorial/ (gehören dem Tutorial-Chat, die App ändert sie nie) und
entscheidet, welche Fragen, Bausteine und Schritte ein Nutzer sieht.

Die Logik entspricht der Referenz app/tutorial/pruefen.py (sichtbare_fragen, fragen_fuer, sichtbare_schritte,
vorlage_fuellen, seite_pruefen). pruefen.py selbst wird nicht ausgeliefert; tests/test_tutorial.py vergleicht beide.
Format der Dateien: app/tutorial/LIES-MICH.md.

Gespeichert wird in den Einstellungen unter „tutorial“ (keine Geheimnisse, nie ins Protokoll): Antworten, erledigte
Schritte, Stelle je Baustein, aktiver Baustein, Tutorial ein-/ausgeblendet, Werte der Datenschutz-Formulare,
geprüfte Datenschutz-Adresse.
"""
import base64, datetime, html.parser, ipaddress, re, threading, time, urllib.parse
from . import netz, pfade

ORDNER = pfade.RESSOURCEN / "tutorial"
REIHENFOLGE = ["obs", "twitch", "youtube", "kick", "discord", "x", "meta", "kanal"]
KEINE_BAUSTEINE = {"lies-mich.md", "einstieg.md", "willkommen.md", "begriffe.md", "links.md", "bilder.md",
                   "datenschutz-vorlage.md", "datenschutz-vorlage-youtube.md"}
UEBERSCHRIFTEN = {"Was machst du gerade?": "was", "Warum brauchst du das?": "warum", "So geht's": "so",
                  "Woran erkenne ich, dass ich das schon habe?": "woran", "Typische Fehler": "fehler"}
LEER = {"–", "-", ""}
PLATZHALTER = re.compile(r"\{\{\s*([a-z0-9_]+)\s*\}\}")
EMAIL = re.compile(r"^[^@\s]+@[^@\s]+\.[A-Za-z]{2,}$")
KENNUNG = re.compile(r"^[a-z0-9][a-z0-9_-]{0,60}$")

# Karten der Einrichtung ↔ Bausteine ↔ Kontrollpunkte (doku/tutorial-einbau-auftrag-2026-12-02.md, 5.2/5.5/5.6)
KARTEN = ("obs", "discord", "x", "meta", "twitch", "youtube", "kick", "stream", "an")
KARTE_BAUSTEIN = {"obs": "obs", "discord": "discord", "x": "x", "meta": "meta", "twitch": "twitch", "youtube": "youtube",
                  "kick": "kick", "stream": "kanal", "an": "kanal"}
KARTE_KP = {"obs": ["testen:obs", "programm:gewaehlt"], "discord": ["testen:discord"], "x": ["testen:x"],
            "meta": ["meta:seiten_suchen", "meta:seite_waehlen", "testen:facebook", "testen:instagram"],
            "twitch": ["anmelden:twitch", "testen:twitch"], "youtube": ["anmelden:youtube", "testen:youtube"],
            "kick": ["speichern:kick", "testen:kick"]}
KARTE_SCHRITT = {"stream": "kanal-links", "an": "kanal-einschalten"}   # Karten ohne Kontrollpunkt: zugehöriger Schritt
KP_KARTE = {kp: k for k, l in KARTE_KP.items() for kp in l}
FORMULARE = {"datenschutz:ausfuellen": "datenschutz-vorlage.md", "datenschutz:ausfuellen-youtube": "datenschutz-vorlage-youtube.md"}
SEITE_KP = "datenschutz:pruefen"

def letzter_test(baustein, antworten):
    """Kontrollpunkte, nach denen ein Baustein automatisch als erledigt gilt (nur Schritte ohne eigenen Kontrollpunkt, Wunsch 39)."""
    if baustein == "meta":
        return ["testen:facebook"] + (["testen:instagram"] if "instagram" in (antworten.get("posten") or []) else [])
    return {"obs": ["testen:obs"], "discord": ["testen:discord"], "x": ["testen:x"], "twitch": ["testen:twitch"],
            "youtube": ["testen:youtube"], "kick": ["testen:kick"]}.get(baustein, [])


# ---------- Einlesen (wie pruefen.py) ----------
def _lesen(p):
    return p.read_text(encoding="utf-8")

def _kopf_und_rest(text):
    zeilen = text.split("\n")
    if not zeilen or zeilen[0].strip() != "---": return None, text
    kopf, i, letzter = {}, 1, None
    while i < len(zeilen) and zeilen[i].strip() != "---":
        z = zeilen[i]
        if z.lstrip().startswith("- ") and letzter:
            if isinstance(kopf.get(letzter), list): kopf[letzter].append(z.lstrip()[2:].strip())
        elif ":" in z:
            a, b = z.split(":", 1); letzter = a.strip(); kopf[letzter] = b.strip() if b.strip() else []
        i += 1
    return kopf, "\n".join(zeilen[i + 1:])

def _bloecke(text, marke):
    """'## <marke>: <id>' → [(id, felder, abschnitte{überschrift: text})]"""
    aus = []
    for teil in re.split(r"^## " + re.escape(marke) + r":\s*", text, flags=re.M)[1:]:
        zeilen = teil.split("\n")
        bid, felder, j = zeilen[0].strip(), {}, 1
        while j < len(zeilen) and zeilen[j].strip() and not zeilen[j].startswith("#"):
            if ":" in zeilen[j]:
                a, b = zeilen[j].split(":", 1); felder[a.strip()] = b.strip()
            j += 1
        abschnitte, aktuell = {}, None
        for z in zeilen[j:]:
            if z.startswith("## "): break               # nächster Block anderer Art (z. B. „## Text“)
            if z.startswith("### "): aktuell = z[4:].strip(); abschnitte[aktuell] = []
            elif aktuell is not None: abschnitte[aktuell].append(z)
        aus.append((bid, felder, {k: "\n".join(v).strip() for k, v in abschnitte.items()}))
    return aus

def _register(name, marke):
    """begriffe.md / bilder.md: '## <marke>: <id>' + Text bis zur nächsten '##'-Zeile.
    Begriffe (seit Wunsch 35): erste Zeile 'titel: …' = Überschrift im Erklär-Kästchen, gehört nicht zum Text."""
    p = ORDNER / name
    if not p.is_file(): return {}
    aus = {}
    for teil in re.split(r"^## " + re.escape(marke) + r":\s*", _lesen(p), flags=re.M)[1:]:
        zeilen = teil.split("\n"); text = []
        for z in zeilen[1:]:
            if z.startswith("## "): break
            text.append(z)
        aus[zeilen[0].strip()] = "\n".join(text).strip()
    return aus

def _liste(wert):
    return [x.strip() for x in str(wert or "").split(",") if x.strip() and x.strip() not in LEER]

def _teile(wert):
    oder = []
    for teil in str(wert).split("|"):
        und = []
        for t in teil.split("&"):
            t = t.strip()
            if not t or "=" not in t: return None
            f, a = [x.strip() for x in t.split("=", 1)]
            if not f or not a: return None
            und.append((f, a))
        oder.append(und)
    return oder

def erfuellt(wert, antworten):
    if not wert: return False
    for und in _teile(wert) or []:
        if all((a in antworten.get(f)) if isinstance(antworten.get(f), list) else antworten.get(f) == a for f, a in und):
            return True
    return False

def _vorlage(datei):
    p = ORDNER / datei
    if not p.is_file(): return None
    inhalt = _lesen(p)
    felder = [{"id": fid, "text": f.get("text", fid), "art": f.get("art", "text"), "pflicht": f.get("pflicht") == "ja",
               "vorschlag": f.get("vorschlag", "")} for fid, f, _ in _bloecke(inhalt.split("\n## Text", 1)[0], "Feld")]
    m = re.search(r"^## Text\s*\n```text\n(.*?)\n```", inhalt, flags=re.M | re.S)
    return {"felder": felder, "text": m.group(1) if m else None}

_CACHE = {"stempel": None, "inhalt": None}
_cache_lock = threading.Lock()
def _stempel():
    try: return tuple(sorted((p.name, p.stat().st_mtime_ns) for p in ORDNER.glob("*.md")))
    except OSError: return ()

def _karten(text, ids):
    """'### Karten': '- kennung | symbol | Unterzeile' → {kennung: [symbol, unterzeile]} (unbekannte Kennungen und Formfehler fallen weg)."""
    karten = {}
    for z in (z.strip() for z in text.split("\n")):
        teile = [x.strip() for x in z[2:].split("|")] if z.startswith("- ") else []
        if len(teile) == 3 and all(teile) and KENNUNG.match(teile[1]) and teile[0] in ids and teile[0] not in karten:
            karten[teile[0]] = [teile[1], teile[2]]
    return karten

def _setup(text, ids):
    """'### Setup': '- kennung: Text' → {kennung: text} (nur bekannte Antworten)."""
    aus = {}
    for z in (z.strip() for z in text.split("\n")):
        m = re.match(r"^- ([a-z0-9_-]+):\s*(\S.*)$", z)
        if m and m.group(1) in ids and m.group(1) not in aus: aus[m.group(1)] = m.group(2).strip()
    return aus

def _hinweise(text, ids):
    """'### Hinweise': '- wenn kennung: Satz' → {kennung: satz}."""
    aus = {}
    for z in (z.strip() for z in text.split("\n")):
        m = re.match(r"^- wenn ([a-z0-9_-]+):\s*(\S.*)$", z)
        if m and m.group(1) in ids: aus[m.group(1)] = m.group(2).strip()
    return aus

WILLKOMMEN_FELDER = ("titel", "unterzeile", "text", "hinweis", "ueberspringen_hinweis", "plan", "hinweis_eingerichtet")
def _willkommen():
    """willkommen.md (ohne Kopf): Felder 'name: wert' und '### Kacheln' mit '- symbol | Titel | Satz'."""
    felder, kacheln, abschnitt = {}, [], None
    p = ORDNER / "willkommen.md"
    for z in (_lesen(p).split("\n") if p.is_file() else []):
        s = z.strip()
        if not s or s.startswith("# "): continue
        if s.startswith("### "): abschnitt = s[4:].strip()
        elif abschnitt == "Kacheln":
            teile = [x.strip() for x in s[2:].split("|")] if s.startswith("- ") else []
            if len(teile) == 3 and all(teile) and KENNUNG.match(teile[0]): kacheln.append(teile)
        elif abschnitt is None and ":" in s:
            k, v = [x.strip() for x in s.split(":", 1)]
            if k in WILLKOMMEN_FELDER and k not in felder: felder[k] = v
    return {**{k: felder.get(k, "") for k in WILLKOMMEN_FELDER}, "kacheln": kacheln}

def inhalt():
    """Alle Tutorial-Texte als Daten (für die Oberfläche und die Logik). Wird neu gelesen, wenn sich eine Datei ändert."""
    st = _stempel()
    with _cache_lock:
        if _CACHE["stempel"] == st and _CACHE["inhalt"] is not None: return _CACHE["inhalt"]
    fragen, setup = [], {}
    p = ORDNER / "einstieg.md"
    if p.is_file():
        for fid, f, ab in _bloecke(_lesen(p), "Frage"):
            antworten = re.findall(r"^- ([a-z0-9_-]+):\s*(.*)$", ab.get("Antworten", ""), flags=re.M)
            ids = {a for a, _ in antworten}
            fragen.append({"id": fid, "text": f.get("text", ""), "erklaerung": f.get("erklaerung", ""), "art": f.get("art", "einfach"),
                           "zeigen_wenn": f.get("zeigen_wenn") or "",
                           "wann": [w.strip() for w in f.get("wann", "start").split(",") if w.strip()] or ["start"],
                           "antworten": [[a, b.strip()] for a, b in antworten], "karten": _karten(ab.get("Karten", ""), ids),
                           "hinweise": _hinweise(ab.get("Hinweise", ""), ids),
                           "hilfe": ab.get("Hilfe", "") or ab.get("So siehst du es nach", "")})   # alter Name übergangsweise
            if "Setup" in ab: setup[fid] = _setup(ab["Setup"], ids)   # 0.17.0: Text für „Live-Erkennung: …“ auf „Dein Setup“
    namen = sorted(n.name for n in ORDNER.glob("*.md") if n.name.lower() not in KEINE_BAUSTEINE) if ORDNER.is_dir() else []
    namen = [f"{b}.md" for b in REIHENFOLGE if f"{b}.md" in namen] + [n for n in namen if n[:-3] not in REIHENFOLGE]
    bausteine = []
    for name in namen:
        kopf, rest = _kopf_und_rest(_lesen(ORDNER / name))
        if kopf is None: continue
        schritte = []
        for sid, f, ab in _bloecke(rest, "Schritt"):
            schritte.append({"id": sid, "titel": f.get("titel", sid), "abschnitt": f.get("abschnitt", ""),
                             "kontrollpunkte": _liste(f.get("kontrollpunkt")), "pflicht": f.get("pflicht") == "ja",
                             "zeigen_wenn": f.get("zeigen_wenn", ""), "ueberspringen_wenn": f.get("ueberspringen_wenn", ""),
                             "bild": f.get("bild", "") if f.get("bild", "") not in LEER else "", "links": _liste(f.get("link")),
                             "hinweis": f.get("hinweis", "") if f.get("hinweis", "") not in LEER else "", "begriffe": _liste(f.get("begriffe")),
                             **{k: ab.get(u, "") for u, k in UEBERSCHRIFTEN.items()}})
        zw = kopf.get("zeigen_wenn")
        bausteine.append({"id": kopf.get("baustein") or name[:-3], "titel": kopf.get("titel") or name[:-3],
                          "zeigen_wenn": zw if isinstance(zw, str) else "", "schritte": schritte})
    begriffe = {}
    for k, v in _register("begriffe.md", "Begriff").items():
        zeilen = v.split("\n")
        titel = zeilen[0].split(":", 1)[1].strip() if zeilen and zeilen[0].startswith("titel:") else ""
        begriffe[k] = {"titel": titel or k.replace("-", " "), "text": "\n".join(zeilen[1:]).strip() if titel else v}
    bilder = {k: {"text": v, "da": (ORDNER / "bilder" / f"{k}.png").is_file()} for k, v in _register("bilder.md", "Bild").items() if KENNUNG.match(k)}
    w = _willkommen()
    neu = {"willkommen": {k: w[k] for k in ("titel", "unterzeile", "text", "hinweis", "kacheln")}, "plan": w["plan"],
           "hinweis_eingerichtet": w["hinweis_eingerichtet"], "ueberspringen_hinweis": w["ueberspringen_hinweis"], "setup": setup, "fragen": fragen, "bausteine": bausteine, "begriffe": begriffe,
           "bilder": bilder, "vorlagen": {kp: _vorlage(d) for kp, d in FORMULARE.items()}}
    with _cache_lock: _CACHE.update(stempel=st, inhalt=neu)
    return neu


# ---------- Logik (Referenz: pruefen.py) ----------
def _frage(fid):
    return next((f for f in inhalt()["fragen"] if f["id"] == fid), None)

def sichtbare_fragen(antworten):
    gezeigt, bekannt = [], {}
    for f in inhalt()["fragen"]:
        if f["zeigen_wenn"] and not erfuellt(f["zeigen_wenn"], bekannt): continue
        gezeigt.append(f["id"])
        if f["id"] in antworten: bekannt[f["id"]] = antworten[f["id"]]
    return gezeigt

def fragen_fuer(antworten, wann="start"):
    w = {f["id"]: f["wann"] for f in inhalt()["fragen"]}
    return [f for f in sichtbare_fragen(antworten) if wann in w[f]]

def bereinigt(antworten):
    """Nur Antworten auf Fragen, die gestellt werden (Wunsch 16)."""
    g = set(sichtbare_fragen(antworten))
    return {f: a for f, a in (antworten or {}).items() if f in g}

def sichtbare_bausteine(antworten):
    """[(baustein, [schritte])] – nur sichtbare Bausteine mit ihren sichtbaren Schritten, in der Reihenfolge."""
    a = bereinigt(antworten); aus = []
    for b in inhalt()["bausteine"]:
        if b["zeigen_wenn"] and not erfuellt(b["zeigen_wenn"], a): continue
        s = [x for x in b["schritte"] if not (x["zeigen_wenn"] and not erfuellt(x["zeigen_wenn"], a)) and not erfuellt(x["ueberspringen_wenn"], a)]
        aus.append((b, s))
    return aus

def sichtbare_schritte(antworten):
    return [s["id"] for _, l in sichtbare_bausteine(antworten) for s in l]

def _beispiel(feldtext):
    m = re.search(r"\(z\. ?B\. ([^)]*)\)", feldtext or "")
    return m.group(1).strip().lower() if m else None

def vorlage_fuellen(kp, werte, datum=None):
    """Formular prüfen und Text erzeugen (Referenz: pruefen.vorlage_fuellen). ValueError mit je Feld einer Zeile."""
    v = inhalt()["vorlagen"].get(kp)
    if not v or v["text"] is None: raise ValueError("Die Datenschutz-Vorlage fehlt.")
    probleme, w = [], {}
    for f in v["felder"]:
        wert = " ".join(str(werte.get(f["id"]) or "").split())
        name = f["text"].split(" (z. B.")[0].split(" – ")[0]
        if f["pflicht"] and not wert: probleme.append(f"{name}: bitte ausfüllen")
        elif wert and re.search(r"[\[\]{}]", wert): probleme.append(f"{name}: bitte ohne eckige oder geschweifte Klammern")
        elif wert and wert.lower() == _beispiel(f["text"]): probleme.append(f"{name}: das ist noch das Beispiel – bitte deine eigene Angabe eintragen")
        elif wert and f["art"] == "email" and not EMAIL.match(wert): probleme.append(f"{name}: sieht nicht wie eine E-Mail-Adresse aus")
        w[f["id"]] = wert
    if probleme: raise ValueError("\n".join(probleme))
    w["datum"] = datum or datetime.date.today().strftime("%d.%m.%Y")
    zeilen = []
    for zeile in v["text"].split("\n"):
        if any(not w.get(p) for p in PLATZHALTER.findall(zeile)): continue
        zeilen.append(PLATZHALTER.sub(lambda m: w[m.group(1)], zeile))
    return "\n".join(zeilen)

def seite_pruefen(seitentext, werte=None):
    t = " ".join(str(seitentext or "").split()); klein = t.lower(); probleme = []
    if "datenschutz" not in klein and "privacy" not in klein:
        probleme.append("Auf der Seite steht nicht „Datenschutz“ – ist es die richtige Adresse?")
    if PLATZHALTER.search(t) or "{{" in t:
        probleme.append("Es sind noch Lücken aus dem Muster im Text (z. B. {{name}})")
    for fid, name in (("name", "Name"), ("email", "E-Mail-Adresse")):
        wert = " ".join(str((werte or {}).get(fid) or "").split())
        if werte is not None and wert and wert.lower() not in klein:
            probleme.append(f"Die Angabe aus dem Formular ({name}) steht nicht auf der Seite")
    return probleme


# ---------- Veröffentlichte Datenschutz-Seite abrufen (Wunsch 24) ----------
class _Text(html.parser.HTMLParser):
    WEG = {"script", "style", "noscript", "template", "svg", "head"}
    def __init__(self): super().__init__(convert_charrefs=True); self.teile = []; self.tief = 0
    def handle_starttag(self, tag, a):
        if tag in self.WEG: self.tief += 1
    def handle_endtag(self, tag):
        if tag in self.WEG and self.tief: self.tief -= 1
    def handle_data(self, d):
        if not self.tief: self.teile.append(d)

def html_text(roh):
    p = _Text(); p.feed(roh); p.close()
    return " ".join(" ".join(p.teile).split())

def adresse_pruefen(url):
    """Nur https, mit Host, kein Bearbeitungs-Link, keine Adresse im eigenen Netz. Rückgabe: bereinigte Adresse."""
    url = str(url or "").strip()
    if len(url) > 500: raise ValueError("Die Adresse ist zu lang.")
    t = urllib.parse.urlsplit(url)
    if t.scheme != "https" or not t.hostname or "." not in t.hostname:
        raise ValueError("Bitte die vollständige Adresse mit https:// eintragen (z. B. https://sites.google.com/view/…).")
    if t.username or t.password: raise ValueError("Bitte eine Adresse ohne Benutzername/Passwort eintragen.")
    if re.search(r"(^|/)edit(/|$)", t.path) or "edit" in urllib.parse.parse_qs(t.query):
        raise ValueError("Das ist ein Bearbeitungs-Link. Bitte die veröffentlichte Adresse eintragen (die Seite, die alle sehen).")
    try:
        ip = ipaddress.ip_address(t.hostname)
        if not ip.is_global: raise ValueError("Bitte eine öffentliche Adresse im Internet eintragen.")
    except ValueError as f:
        if "öffentliche" in str(f): raise
    if t.hostname.endswith((".local", ".lan", ".home", ".internal", ".localhost")):
        raise ValueError("Bitte eine öffentliche Adresse im Internet eintragen.")
    return urllib.parse.urlunsplit((t.scheme, t.netloc, t.path or "/", t.query, ""))

def seite_holen(url):
    """Einmal lesend abrufen: ohne Cookies/Anmeldung, 15 s, höchstens 2 MB, höchstens 5 Weiterleitungen nur auf https.
    Rückgabe: sichtbarer Text. Fehler -> ValueError mit verständlicher Meldung."""
    try: status, roh, _ = netz.seite_holen(url, max_bytes=2 * 1024 * 1024, timeout=15, weiterleitungen=5, pruefen=adresse_pruefen)
    except netz.Unklar: raise ValueError("Die Seite ließ sich nicht abrufen (keine Verbindung). Stimmt die Adresse?")
    except RuntimeError as f: raise ValueError(str(f))
    if status != 200: raise ValueError(f"Die Seite antwortet mit Status {status} statt 200. Ist sie veröffentlicht und öffentlich?")
    return html_text(roh.decode("utf-8", "replace"))


# ---------- Stand für die Oberfläche ----------
def stand(tut, kp, eingerichtet):
    """tut = einstellungen["tutorial"], kp = {kennung: bool}, eingerichtet = Karten mit vorhandenem Zugang.
    Liefert alles, was die Oberfläche braucht (ohne Texte – die kommen aus inhalt())."""
    antworten = bereinigt(tut.get("antworten") or {})
    start = fragen_fuer(antworten, "start")
    start_fertig = bool(start) and all(antworten.get(f) for f in start)
    erledigt_m = tut.get("erledigt") or {}
    stellen = tut.get("stelle") or {}
    plan = []
    for b, schritte in sichtbare_bausteine(antworten):
        auto = bool(letzter_test(b["id"], antworten)) and all(kp.get(k) for k in letzter_test(b["id"], antworten))
        liste = []
        for s in schritte:
            kp_ok = bool(s["kontrollpunkte"]) and all(kp.get(k) for k in s["kontrollpunkte"])
            # Wunsch 39 (0.18.1): Schritt mit Kontrollpunkt (Pflicht oder nicht) nur erledigt, wenn alle Kontrollpunkte erfüllt sind –
            # ein gemerktes „erledigt“ (alter Stand, „Weiter“) und „auto“ zählen hier nicht.
            if s["kontrollpunkte"]: ok, wie = kp_ok, ("kontrollpunkt" if kp_ok else "")
            elif erledigt_m.get(s["id"]): ok, wie = True, "manuell"
            elif auto: ok, wie = True, "auto"
            else: ok, wie = False, ""
            liste.append({"id": s["id"], "erledigt": ok, "wie": wie, "pflicht": s["pflicht"], "kp_ok": kp_ok})
        ids = [s["id"] for s in liste]
        offen_fragen = [f for f in fragen_fuer(antworten, b["id"]) if not antworten.get(f)]
        eigene = [f["id"] for f in inhalt()["fragen"] if f["wann"][0] == b["id"]]   # Fragen, die zu Beginn dieses Bausteins kommen
        stelle = stellen.get(b["id"]) if stellen.get(b["id"]) in ids else next((s["id"] for s in liste if not s["erledigt"]), ids[-1] if ids else "")
        alle = all(s["erledigt"] for s in liste)
        if alle and liste: offen_fragen = []          # schon fertig (z. B. Test geklappt): nicht mehr nachfragen
        # „fast“: nur noch Schritte mit Kontrollpunkt offen – Grund „datenschutz“ (nur Pflicht offen, wie bisher), „test“ (Wunsch 39: nur der Test
        # in der App fehlt), „app“ (0.18.2: offen sind nur Schritte ohne Test, z. B. Kanal speichern, einschalten) oder „beides“ (Test und Pflicht).
        # Ohne irgendeinen erledigten Schritt nur bei offenen Pflicht-Schritten (wie bisher).
        kps = {s["id"]: s["kontrollpunkte"] for s in schritte}
        offen = [s for s in liste if not s["erledigt"]]
        pflicht_offen = any(s["pflicht"] for s in offen)
        rest = [s for s in offen if not s["pflicht"]]
        mit_test = any(k.startswith("testen:") for s in rest for k in kps[s["id"]])
        fast = bool(offen) and all(kps[s["id"]] for s in offen) and (pflicht_offen or any(s["erledigt"] for s in liste))
        fast_grund = ("" if not fast else "beides" if pflicht_offen and rest else "datenschutz" if pflicht_offen
                      else "test" if mit_test else "app")
        status = "fertig" if alle else "fast" if fast else \
                 "angefangen" if any(s["erledigt"] for s in liste) or b["id"] in stellen or any(antworten.get(f) for f in eigene) else "offen"
        plan.append({"id": b["id"], "titel": b["titel"], "schritte": liste, "stelle": stelle, "fragen": offen_fragen, "status": status, "fast_grund": fast_grund,
                     "erledigt": sum(s["erledigt"] for s in liste), "gesamt": len(liste), "auto": auto})
    if start_fertig:
        karten = {"stream", "an"} | {("meta" if x in ("facebook", "instagram") else x) for x in eingerichtet}
        if antworten.get("programm") in ("obs", "weiss-nicht"): karten.add("obs")
        karten |= set(antworten.get("streamen") or [])
        for p in antworten.get("posten") or []: karten.add("meta" if p in ("facebook", "instagram") else p)
        karten = [k for k in KARTEN if k in karten]
    else:
        karten = list(KARTEN)
    vorbelegung = dict(antworten) if start_fertig else {
        "programm": "obs" if "obs" in eingerichtet else antworten.get("programm", ""),
        "streamen": [q for q in ("twitch", "youtube", "kick") if q in eingerichtet] or antworten.get("streamen") or [],
        "posten": [p for p in ("discord", "x") if p in eingerichtet] + [p for p in ("facebook", "instagram") if p in eingerichtet] or antworten.get("posten") or []}
    ids = [p["id"] for p in plan]
    aktiv = tut.get("aktiv") if tut.get("aktiv") in ids else next((p["id"] for p in plan if p["status"] != "fertig"), ids[0] if ids else "")
    return {"antworten": antworten, "start_fertig": start_fertig, "popup_weg": bool(tut.get("popup_weg")), "aus": bool(tut.get("aus")), "zu": bool(tut.get("zu")),
            "vorbelegung": vorbelegung, "karten": karten, "plan": plan, "aktiv": aktiv, "kontrollpunkte": kp,
            "formular": {k: v for k, v in (tut.get("formular") or {}).items()}, "formular_ok": dict(tut.get("formular_ok") or {}),
            "seite": dict(tut.get("seite") or {})}


# ---------- Eingaben prüfen (vor dem Speichern) ----------
def antworten_pruefen(neu, alt, wann):
    """Neue Antworten (für wann="start" bzw. einen Baustein) prüfen und mit den alten zusammenführen.
    Pflicht: jede gestellte Frage dieses Zeitpunkts beantwortet, Mehrfachfragen mindestens eine Antwort (Wunsch 15)."""
    if not isinstance(neu, dict): raise ValueError("Antworten fehlen.")
    ganz = {**(alt or {})}
    for fid, a in neu.items():
        f = _frage(fid)
        if not f: raise ValueError("Unbekannte Frage.")
        erlaubt = {x for x, _ in f["antworten"]}
        if f["art"] == "mehrfach":
            a = [x for x in (a or []) if isinstance(x, str)] if isinstance(a, list) else []
            if any(x not in erlaubt for x in a): raise ValueError("Unbekannte Antwort.")
            ganz[fid] = [x for x, _ in f["antworten"] if x in a]
        else:
            if a in (None, ""): ganz.pop(fid, None); continue
            if a not in erlaubt: raise ValueError("Unbekannte Antwort.")
            ganz[fid] = a
    for fid in fragen_fuer(ganz, wann):
        f = _frage(fid)
        if not ganz.get(fid):
            raise ValueError(f"Bitte beantworten: {f['text']}" if f["art"] == "einfach" else f"Bitte mindestens eine Antwort ankreuzen: {f['text']}")
    return bereinigt(ganz)

def schritt_baustein(sid):
    for b in inhalt()["bausteine"]:
        for s in b["schritte"]:
            if s["id"] == sid: return b, s
    return None, None

def bild_daten(kennung):
    """Screenshot als data:-Adresse (nur Kennungen aus bilder.md, nur vorhandene PNG-Dateien, höchstens 3 MB)."""
    b = inhalt()["bilder"].get(str(kennung))
    p = ORDNER / "bilder" / f"{kennung}.png"
    if not b or not KENNUNG.match(str(kennung)) or not p.is_file() or p.stat().st_size > 3 * 1024 * 1024: return None
    return "data:image/png;base64," + base64.b64encode(p.read_bytes()).decode()

def jetzt():
    return time.strftime("%d.%m.%Y %H:%M")
