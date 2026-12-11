"""Prüft die Tutorial-Dateien in diesem Ordner (Format siehe LIES-MICH.md).

Aufruf:  python pruefen.py                 (prüft diesen Ordner, inkl. Vollständigkeit)
         python pruefen.py --auslieferung  (zusätzlich: liegt jedes Bild aus bilder.md als bilder/<kennung>.png vor
                                            und steht es mindestens einmal als Marke [[bild: …]] im Text?
                                            Steht noch irgendwo „OFFEN (…)“?)
         python pruefen.py <ordner>
Rückgabe: 0 = alles in Ordnung, 1 = Fehler gefunden (werden aufgelistet).
Nur Standardbibliothek. Ändert keine Dateien.

sichtbare_fragen(ordner, antworten) und sichtbare_schritte(ordner, antworten) zeigen, welche Fragen und Schritte
ein Nutzer mit diesen Einstiegsantworten sieht (Referenz für den Einbau in die App).
vorlage_fuellen(ordner, werte, datei=...) und seite_pruefen(text, werte) sind die Referenz für die Kontrollpunkte
datenschutz:ausfuellen (Meta, datenschutz-vorlage.md), datenschutz:ausfuellen-youtube (datenschutz-vorlage-youtube.md)
und datenschutz:pruefen.
"""
import datetime, os, re, sys, urllib.parse

# Aus doku/tutorial-schnittstelle.md – bei Änderungen dort hier nachziehen.
KONTROLLPUNKTE = {"testen:obs", "testen:discord", "testen:x", "meta:seiten_suchen", "meta:seite_waehlen",
                  "testen:facebook", "testen:instagram", "anmelden:twitch", "testen:twitch",
                  "anmelden:youtube", "testen:youtube", "speichern:kick", "testen:kick",
                  "datenschutz:ausfuellen", "datenschutz:ausfuellen-youtube", "datenschutz:pruefen",   # datenschutz:* seit App 0.9.0
                  "kanal:ausgefuellt", "einschalten:eine",   # seit App 0.18.1 (Wunsch 39)
                  "programm:gewaehlt"}   # seit App 0.21.2 (Programm-Wahl)
# Geplant (Wünsche an den App-Chat): im Text erlaubt, aber --auslieferung meldet sie, bis die App sie kann. Zurzeit keine.
GEPLANTE_KONTROLLPUNKTE = set()
APP_LINKS = {"x-konsole", "x-doku-preise", "discord-webhooks", "obs-download", "twitch-konsole",
             "google-konsole", "youtube-api", "kick-entwickler"}
UEBERSCHRIFTEN = ["Was machst du gerade?", "Warum brauchst du das?", "So geht's",
                  "Woran erkenne ich, dass ich das schon habe?", "Typische Fehler"]
FELDER = {"titel", "abschnitt", "ueberspringen_wenn", "zeigen_wenn", "kontrollpunkt", "bild", "link", "hinweis", "begriffe", "pflicht"}
FRAGE_FELDER = {"text", "erklaerung", "art", "zeigen_wenn", "wann"}   # erklaerung: Satz unter der Frage im Assistenten   # wann: start (Pop-up) oder Baustein-Namen (Komma-Liste)
REGISTER = ["bilder.md", "begriffe.md", "links.md"]   # Pflicht bei der Vollständigkeitsprüfung
DATUM = re.compile(r"^\d{4}-\d{2}-\d{2}$")
KOPF = {"baustein", "titel", "geprueft", "quellen", "zeigen_wenn"}
REIHENFOLGE = ["obs", "twitch", "youtube", "kick", "discord", "x", "meta", "kanal"]   # erwartete Bausteine
KEINE_BAUSTEINE = {"lies-mich.md", "einstieg.md", "willkommen.md", "begriffe.md", "links.md", "bilder.md",
                   "datenschutz-vorlage.md", "datenschutz-vorlage-youtube.md"}
VORLAGE = "datenschutz-vorlage.md"   # Meta (Standard)
# Kontrollpunkt → Vorlagen-Datei. Jede Datei hier wird geprüft, wenn sie existiert.
VORLAGEN = {"datenschutz:ausfuellen": VORLAGE,
            "datenschutz:ausfuellen-youtube": "datenschutz-vorlage-youtube.md"}
# Was Google für YouTube-API-Apps in der Datenschutzerklärung verlangt (Entwicklerrichtlinien III) – muss im Text stehen.
VORLAGE_PFLICHTTEXTE = {"datenschutz-vorlage-youtube.md": [
    ("YouTube-API-Dienste", "Hinweis auf die Nutzung der YouTube-API-Dienste"),
    ("youtube.com/t/terms", "Link zu den YouTube-Nutzungsbedingungen"),
    ("policies.google.com/privacy", "Link zur Datenschutzerklärung von Google"),
    ("myaccount.google.com/permissions", "Link zum Widerruf in den Google-Sicherheitseinstellungen")]}
VORLAGE_FELDER = {"text", "art", "pflicht", "vorschlag"}
VORLAGE_EINGEBAUT = {"datum"}   # setzt die App selbst ein
PLATZHALTER = re.compile(r"\{\{\s*([a-z0-9_]+)\s*\}\}")
EMAIL = re.compile(r"^[^@\s]+@[^@\s]+\.[A-Za-z]{2,}$")
LEER = {"–", "-", ""}
GEHEIM = [("Meta-Token", re.compile(r"EAA[A-Za-z0-9]{20,}")),
          ("Discord-Webhook", re.compile(r"discord(?:app)?\.com/api/webhooks/\d+/[\w-]{20,}")),
          ("lange Zeichenkette", re.compile(r"(?<![\w/.-])[A-Za-z0-9_\-]{40,}(?![\w/.-])"))]
KENNUNG = re.compile(r"^[a-z0-9][a-z0-9_-]*$")
FRAGE_ABSCHNITTE = {"Antworten", "Karten", "Hinweise", "Hilfe", "Setup"}   # Setup: Text für „Live-Erkennung: …“ auf „Dein Setup“
BILDMARKE = re.compile(r"\[\[\s*bild:\s*([^\]\s]*)\s*\]\]")   # [[bild: kennung]] allein auf einer Zeile (Wunsch 37)
WILLKOMMEN = "willkommen.md"
WILLKOMMEN_FELDER = ["titel", "unterzeile", "text", "hinweis", "ueberspringen_hinweis", "plan", "hinweis_eingerichtet"]   # alle Pflicht


def _lesen(pfad):
    with open(pfad, encoding="utf-8") as f:
        return f.read()


def _kopf_und_rest(text, doppelt=None):
    """Kopf zwischen den ersten beiden '---'-Zeilen → (dict, rest). Listen: 'schluessel:' + '  - wert'.
    doppelt: Liste, in die mehrfach gesetzte Kopf-Felder eingetragen werden."""
    zeilen = text.split("\n")
    if not zeilen or zeilen[0].strip() != "---":
        return None, text
    kopf, i, letzter = {}, 1, None
    while i < len(zeilen) and zeilen[i].strip() != "---":
        z = zeilen[i]
        if z.lstrip().startswith("- ") and letzter:
            if isinstance(kopf.get(letzter), list):
                kopf[letzter].append(z.lstrip()[2:].strip())
        elif ":" in z:
            a, b = z.split(":", 1)
            letzter = a.strip()
            if letzter in kopf and doppelt is not None:
                doppelt.append(letzter)
            kopf[letzter] = b.strip() if b.strip() else []
        i += 1
    return kopf, "\n".join(zeilen[i + 1:])


def _bloecke(text, marke, doppelt=None):
    """Teilt an '## <marke>: <id>' → Liste (id, felder, abschnitte{überschrift: text}, inhalt).
    doppelt: Liste, in die (id, feld) für mehrfach gesetzte Felder eingetragen werden."""
    aus = []
    for teil in re.split(r"^## " + re.escape(marke) + r":\s*", text, flags=re.M)[1:]:
        zeilen = teil.split("\n")
        bid, felder, j = zeilen[0].strip(), {}, 1
        while j < len(zeilen) and zeilen[j].strip() and not zeilen[j].startswith("#"):
            if ":" in zeilen[j]:
                a, b = zeilen[j].split(":", 1)
                if a.strip() in felder and doppelt is not None:
                    doppelt.append((bid, a.strip()))
                felder[a.strip()] = b.strip()
            j += 1
        abschnitte, aktuell = {}, None
        for z in zeilen[j:]:
            if z.startswith("### "):
                aktuell = z[4:].strip(); abschnitte[aktuell] = []
            elif aktuell is not None:
                abschnitte[aktuell].append(z)
        aus.append((bid, felder, {k: "\n".join(v).strip() for k, v in abschnitte.items()}, "\n".join(zeilen[j:])))
    return aus


def _teile(wert):
    """'a=b & c=d | e=f' → [[('a','b'),('c','d')], [('e','f')]]; None für einen leeren oder kaputten Teil."""
    oder = []
    for teil in wert.split("|"):
        und = []
        for t in teil.split("&"):
            t = t.strip()
            if not t or "=" not in t:
                return None
            f, a = [x.strip() for x in t.split("=", 1)]
            if not f or not a:
                return None
            und.append((f, a))
        oder.append(und)
    return oder


def _bedingung(wert, fragen, wo, fehler):
    teile = _teile(wert)
    if teile is None:
        fehler.append(f"{wo}: Bedingung '{wert}' hat einen leeren oder kaputten Teil (Form: frage=antwort, mit ' | ' oder ' & ')")
        return
    for und in teile:
        for f, a in und:
            if f not in fragen:
                fehler.append(f"{wo}: Bedingung '{f}={a}' – Frage {f} gibt es in einstieg.md nicht")
            elif a not in fragen[f][1]:
                fehler.append(f"{wo}: Bedingung '{f}={a}' – diese Antwort gibt es bei Frage {f} nicht")


def erfuellt(wert, antworten):
    """True, wenn die Bedingung zu den Antworten passt. Mehrfachfragen: Antwort ist eine Liste."""
    if not wert:
        return False
    for und in _teile(wert) or []:
        if all((a in antworten.get(f)) if isinstance(antworten.get(f), list) else antworten.get(f) == a for f, a in und):
            return True
    return False


def _einstieg(pfad, fehler, extra=None):
    """→ {frage: (art, {antworten}, zeigen_wenn, wann)} in der Reihenfolge der Datei. zeigen_wenn: None = Feld fehlt, "" = leer.
    wann: Menge aus "start" (Pop-up beim Öffnen der Einrichtung) bzw. Baustein-Namen (zu Beginn dieses Bausteins); fehlt = {"start"}."""
    fragen = {}
    if not os.path.exists(pfad):
        fehler.append("einstieg.md fehlt")
        return fragen
    doppelt = []
    bloecke = _bloecke(_lesen(pfad), "Frage", doppelt)
    for fid, feld in doppelt:
        fehler.append(f"einstieg.md, Frage {fid}: Feld '{feld}' ist mehrfach gesetzt")
    for fid, felder, abschnitte, inhalt in bloecke:
        for k in sorted(set(felder) - FRAGE_FELDER):
            fehler.append(f"einstieg.md, Frage {fid}: unbekanntes Feld '{k}'")
        art = felder.get("art", "")
        if art not in ("einfach", "mehrfach"):
            fehler.append(f"einstieg.md, Frage {fid}: art muss 'einfach' oder 'mehrfach' sein")
        if not felder.get("text"):
            fehler.append(f"einstieg.md, Frage {fid}: text fehlt")
        liste = re.findall(r"^- ([a-z0-9_-]+):", abschnitte.get("Antworten", ""), flags=re.M)
        if not liste:
            fehler.append(f"einstieg.md, Frage {fid}: keine Antworten")
        for a in sorted({a for a in liste if liste.count(a) > 1}):
            fehler.append(f"einstieg.md, Frage {fid}: Antwort '{a}' doppelt")
        if art == "einfach" and "weiss-nicht" not in liste:
            fehler.append(f"einstieg.md, Frage {fid}: Antwort 'weiss-nicht' fehlt")
        zw = felder.get("zeigen_wenn")
        if zw and any(f == fid for und in (_teile(zw) or []) for f, _ in und):
            fehler.append(f"einstieg.md, Frage {fid}: zeigen_wenn hängt von der Frage selbst ab")
        if fid in fragen:
            fehler.append(f"einstieg.md: Frage {fid} doppelt")
        wann = {w.strip() for w in felder.get("wann", "start").split(",") if w.strip()} or {"start"}
        fragen[fid] = (art, set(liste), zw, wann)
        wo = f"einstieg.md, Frage {fid}"
        if "So siehst du es nach" in abschnitte:
            fehler.append(f"{wo}: '### So siehst du es nach' heißt jetzt '### Hilfe'")
        for u in sorted(set(abschnitte) - FRAGE_ABSCHNITTE - {"So siehst du es nach"}):
            fehler.append(f"{wo}: unbekannter Abschnitt '### {u}' (erlaubt: {', '.join(sorted(FRAGE_ABSCHNITTE))})")
        karten = _karten(abschnitte.get("Karten", ""), set(liste), wo, fehler)
        hinweise = _hinweise(abschnitte.get("Hinweise", ""), set(liste), wo, fehler)
        setup = _setup(abschnitte.get("Setup"), liste, wo, fehler)
        if extra is not None:
            extra[fid] = {"erklaerung": felder.get("erklaerung", ""), "karten": karten, "hinweise": hinweise, "setup": setup,
                          "hilfe": abschnitte.get("Hilfe", ""), "liste": liste}
    return fragen


def _karten(text, antworten, wo, fehler):
    """'### Karten': '- kennung | symbol | Unterzeile' → {kennung: [symbol, unterzeile]}."""
    karten = {}
    for z in [z.strip() for z in text.split("\n") if z.strip()]:
        teile = [x.strip() for x in z[2:].split("|")] if z.startswith("- ") else []
        if len(teile) != 3 or not all(teile) or not KENNUNG.match(teile[1]):
            fehler.append(f"{wo}: Zeile in '### Karten' hat nicht die Form '- kennung | symbol | Unterzeile': {z}")
            continue
        k, symbol, info = teile
        if k not in antworten:
            fehler.append(f"{wo}: '### Karten' nennt '{k}' – diese Antwort gibt es nicht")
        elif k in karten:
            fehler.append(f"{wo}: '### Karten' nennt '{k}' doppelt")
        else:
            karten[k] = [symbol, info]
    return karten


def _setup(text, liste, wo, fehler):
    """'### Setup' (freiwillig): '- kennung: Text' → {kennung: text}. Ist der Abschnitt da, braucht jede Antwort einen Eintrag."""
    if text is None:
        return {}
    setup = {}
    for z in [z.strip() for z in text.split("\n") if z.strip()]:
        m = re.match(r"^- ([a-z0-9_-]+):\s*(\S.*)$", z)
        if not m:
            fehler.append(f"{wo}: Zeile in '### Setup' hat nicht die Form '- kennung: Text': {z}")
        elif m.group(1) not in liste:
            fehler.append(f"{wo}: '### Setup' nennt '{m.group(1)}' – diese Antwort gibt es nicht")
        else:
            setup[m.group(1)] = m.group(2).strip()
    for a in liste:
        if a not in setup:
            fehler.append(f"{wo}: '### Setup' hat keinen Eintrag für '{a}'")
    return setup


def _hinweise(text, antworten, wo, fehler):
    """'### Hinweise': '- wenn kennung: Satz' → {kennung: satz}. Die App zeigt den Satz, solange die Antwort gewählt ist."""
    hinweise = {}
    for z in [z.strip() for z in text.split("\n") if z.strip()]:
        m = re.match(r"^- wenn ([a-z0-9_-]+):\s*(\S.*)$", z)
        if not m:
            fehler.append(f"{wo}: Zeile in '### Hinweise' hat nicht die Form '- wenn kennung: Satz': {z}")
        elif m.group(1) not in antworten:
            fehler.append(f"{wo}: '### Hinweise' nennt '{m.group(1)}' – diese Antwort gibt es nicht")
        else:
            hinweise[m.group(1)] = m.group(2).strip()
    return hinweise


def _willkommen(ordner, fehler, vollstaendig=False):
    """willkommen.md (kein Baustein, ohne Kopf): Felder 'name: wert' und '### Kacheln' mit '- symbol | Titel | Satz'."""
    pfad = os.path.join(ordner, WILLKOMMEN)
    if not os.path.exists(pfad):
        if vollstaendig:
            fehler.append(f"{WILLKOMMEN} fehlt")
        return None
    felder, kacheln, abschnitt = {}, [], None
    for z in _lesen(pfad).split("\n"):
        s = z.strip()
        if not s or s.startswith("# "):
            continue
        if s.startswith("### "):
            abschnitt = s[4:].strip()
            if abschnitt != "Kacheln":
                fehler.append(f"{WILLKOMMEN}: unbekannter Abschnitt '### {abschnitt}'")
        elif abschnitt == "Kacheln":
            teile = [x.strip() for x in s[2:].split("|")] if s.startswith("- ") else []
            if len(teile) != 3 or not all(teile) or not KENNUNG.match(teile[0]):
                fehler.append(f"{WILLKOMMEN}: Kachel hat nicht die Form '- symbol | Titel | Satz': {s}")
            else:
                kacheln.append(teile)
        elif abschnitt is None and ":" in s:
            k, v = [x.strip() for x in s.split(":", 1)]
            if k not in WILLKOMMEN_FELDER:
                fehler.append(f"{WILLKOMMEN}: unbekanntes Feld '{k}'")
            elif k in felder:
                fehler.append(f"{WILLKOMMEN}: Feld '{k}' ist mehrfach gesetzt")
            else:
                felder[k] = v
        else:
            fehler.append(f"{WILLKOMMEN}: Zeile nicht verstanden: {s}")
    for k in WILLKOMMEN_FELDER:
        if not felder.get(k):
            fehler.append(f"{WILLKOMMEN}: Feld '{k}' fehlt oder ist leer")
    if not kacheln:
        fehler.append(f"{WILLKOMMEN}: keine Kachel unter '### Kacheln'")
    return {**{k: felder.get(k, "") for k in WILLKOMMEN_FELDER}, "kacheln": kacheln}


def einstieg_lesen(ordner):
    """Referenz für den Einbau (Wunsch 36): alle Inhalte für Willkommen und Assistent als Daten.
    {"willkommen": {titel, unterzeile, text, hinweis, kacheln: [[symbol, titel, satz]]}, "plan": str,
     "hinweis_eingerichtet": str, "fragen": [{id, text, erklaerung, art, wann, zeigen_wenn, antworten: [[id, name]],
     karten: {id: [symbol, unterzeile]}, hinweise: {id: satz}, hilfe}]} – Fragen in der Reihenfolge der Datei."""
    extra, fehler = {}, []
    pfad = os.path.join(ordner, "einstieg.md")
    fragen = _einstieg(pfad, fehler, extra)
    namen = {}
    if os.path.exists(pfad):
        for fid, _, abschnitte, _ in _bloecke(_lesen(pfad), "Frage"):
            namen[fid] = [[a, b.strip()] for a, b in re.findall(r"^- ([a-z0-9_-]+):\s*(.*)$", abschnitte.get("Antworten", ""), flags=re.M)]
    texte = {fid: f for fid, f, _, _ in _bloecke(_lesen(pfad), "Frage")} if os.path.exists(pfad) else {}
    w = _willkommen(ordner, []) or {k: "" for k in WILLKOMMEN_FELDER} | {"kacheln": []}
    return {"willkommen": {k: w[k] for k in ("titel", "unterzeile", "text", "hinweis", "kacheln")},
            "plan": w["plan"], "hinweis_eingerichtet": w["hinweis_eingerichtet"],
            "ueberspringen_hinweis": w["ueberspringen_hinweis"],   # Wunsch 37 – bewusst oben, nicht in "willkommen"
            "setup": {fid: e["setup"] for fid, e in extra.items() if e["setup"]},
            "fragen": [{"id": fid, "text": texte[fid].get("text", ""), "erklaerung": extra[fid]["erklaerung"], "art": art,
                        "wann": sorted(wann), "zeigen_wenn": zw or "", "antworten": namen.get(fid, []),
                        "karten": extra[fid]["karten"], "hinweise": extra[fid]["hinweise"], "hilfe": extra[fid]["hilfe"]}
                       for fid, (art, _, zw, wann) in fragen.items()]}


def _geheim(text, wo, fehler):
    """Meldet je Zeile mit Fund: Datei, Zeile, ggf. Schritt/Frage und Fundtyp – nie den Wert selbst."""
    block = ""
    for nr, zeile in enumerate(text.split("\n"), 1):
        m = re.match(r"^## (Schritt|Frage|Begriff|Bild):\s*(\S+)", zeile)
        if m:
            block = f", {m.group(1)} {m.group(2)}"
        for art, muster in GEHEIM:
            if muster.search(zeile):
                fehler.append(f"{wo}, Zeile {nr}{block}: sieht aus wie ein echter Schlüssel/Token ({art}) – nur Beispiele wie 'EAA…' verwenden")
                break


def _verbergen(meldung):
    """Entfernt alles, was wie ein Geheimnis aussieht, aus einer Meldung (auch aus Feldwerten wie bild: …)."""
    for _, muster in GEHEIM:
        meldung = muster.sub("[verborgen]", meldung)
    return meldung


def _bausteine(ordner, doppelt=None):
    """→ {name.md: (kopf, schritte)}. doppelt: dict, bekommt je Datei die Liste mehrfach gesetzter Felder
    ('feld' im Kopf bzw. (schritt, feld))."""
    aus = {}
    for name in sorted(os.listdir(ordner)):
        pfad = os.path.join(ordner, name)
        if name.endswith(".md") and os.path.isfile(pfad) and name.lower() not in KEINE_BAUSTEINE:
            dl = []
            kopf, rest = _kopf_und_rest(_lesen(pfad), dl)
            aus[name] = (kopf, _bloecke(rest, "Schritt", dl) if kopf is not None else [])
            if doppelt is not None:
                doppelt[name] = dl
    return aus


def _register(ordner, name, marke, fehler):
    """Kennungen aus bilder.md/begriffe.md (marke Bild/Begriff) – doppelte werden gemeldet."""
    p = os.path.join(ordner, name)
    if not os.path.exists(p):
        return set()
    liste = [b[0] for b in _bloecke(_lesen(p), marke)]
    for k in sorted({k for k in liste if liste.count(k) > 1}):
        fehler.append(f"{name}: {marke}-Kennung '{k}' doppelt")
    return set(liste)


def _begriffe_pruefen(ordner, fehler):
    """Jeder Begriff: Feld titel (Überschrift im Erklär-Kästchen, App 0.9.0), sonst keine Felder, und ein Text."""
    p = os.path.join(ordner, "begriffe.md")
    if not os.path.exists(p):
        return
    for bid, felder, _, inhalt in _bloecke(_lesen(p), "Begriff"):
        if not felder.get("titel"):
            fehler.append(f"begriffe.md, Begriff {bid}: titel fehlt (Zeile 'titel: …' direkt unter der Überschrift)")
        for k in sorted(set(felder) - {"titel"}):
            fehler.append(f"begriffe.md, Begriff {bid}: unbekanntes Feld '{k}' (nach titel eine Leerzeile, dann der Text)")
        if not inhalt.strip():
            fehler.append(f"begriffe.md, Begriff {bid}: Text fehlt")


def _links(ordner, fehler):
    p = os.path.join(ordner, "links.md")
    links = set(APP_LINKS)
    if not os.path.exists(p):
        return links
    paare = re.findall(r"^- ([a-z0-9_-]+):\s*(\S*)", _lesen(p), flags=re.M)
    namen = [k for k, _ in paare]
    for k in sorted({k for k in namen if namen.count(k) > 1}):
        fehler.append(f"links.md: Link-Kennung '{k}' doppelt")
    for k, url in paare:
        teile = urllib.parse.urlsplit(url)
        host = teile.hostname or ""
        if teile.scheme != "https" or "." not in host:
            fehler.append(f"links.md: Link '{k}' braucht eine vollständige Adresse mit https:// und Host (z. B. https://example.com/…)")
        else:
            links.add(k)
    for k in sorted(set(namen) & APP_LINKS):
        fehler.append(f"links.md: Link '{k}' gibt es schon in der App – nicht doppelt eintragen")
    return links


def _vorlage_lesen(ordner, datei=VORLAGE):
    """→ (felder {kennung: {text, art, pflicht, vorschlag}}, reihenfolge, text, doppelt) oder None, wenn die Datei fehlt."""
    p = os.path.join(ordner, datei)
    if not os.path.exists(p):
        return None
    inhalt, doppelt = _lesen(p), []
    felder = {}
    reihe = []
    for fid, f, _, _ in _bloecke(inhalt.split("\n## Text", 1)[0], "Feld", doppelt):
        if fid in felder:
            doppelt.append((fid, "(ganzes Feld)"))
        felder[fid] = f
        reihe.append(fid)
    m = re.search(r"^## Text\s*\n```text\n(.*?)\n```", inhalt, flags=re.M | re.S)
    return felder, reihe, (m.group(1) if m else None), doppelt


def _vorlage_pruefen(ordner, fehler, datei=VORLAGE):
    v = _vorlage_lesen(ordner, datei)
    if v is None:
        return
    felder, reihe, text, doppelt = v
    for fid, feld in doppelt:
        fehler.append(f"{datei}, Feld {fid}: '{feld}' ist mehrfach gesetzt")
    if text is None:
        fehler.append(f"{datei}: Abschnitt '## Text' mit einem ```text-Block fehlt")
        text = ""
    for fid, f in felder.items():
        wo = f"{datei}, Feld {fid}"
        if not KENNUNG.match(fid):
            fehler.append(f"{wo}: Kennung nur aus a-z, 0-9, - und _")
        for k in sorted(set(f) - VORLAGE_FELDER):
            fehler.append(f"{wo}: unbekanntes Feld '{k}'")
        if not f.get("text"):
            fehler.append(f"{wo}: 'text' fehlt")
        if f.get("art") not in ("text", "email"):
            fehler.append(f"{wo}: art muss 'text' oder 'email' sein")
        if f.get("pflicht") not in ("ja", "nein"):
            fehler.append(f"{wo}: pflicht muss 'ja' oder 'nein' sein")
        if fid in VORLAGE_EINGEBAUT:
            fehler.append(f"{wo}: '{fid}' setzt die App selbst ein – kein eigenes Feld anlegen")
    benutzt = PLATZHALTER.findall(text)
    for p in sorted(set(benutzt) - set(felder) - VORLAGE_EINGEBAUT):
        fehler.append(f"{datei}: Platzhalter '{{{{{p}}}}}' im Text hat kein Feld")
    for fid in reihe:
        if fid not in benutzt:
            fehler.append(f"{datei}, Feld {fid}: wird im Text nicht benutzt")
    for zeile in text.split("\n"):
        drin = PLATZHALTER.findall(zeile)
        frei = [p for p in drin if felder.get(p, {}).get("pflicht") == "nein"]
        if frei and len(drin) > 1:
            fehler.append(f"{datei}: freiwilliges Feld '{frei[0]}' muss allein in seiner Zeile stehen (die Zeile entfällt, wenn es leer ist)")
    if not any(f.get("art") == "email" and f.get("pflicht") == "ja" for f in felder.values()):
        fehler.append(f"{datei}: es fehlt ein Pflichtfeld mit art: email (Meta und Google verlangen einen Kontakt für Löschanfragen)")
    for muss, was in VORLAGE_PFLICHTTEXTE.get(datei, []):
        if muss not in text:
            fehler.append(f"{datei}: im Text fehlt: {was} ('{muss}')")


def _vorlagen_abgleich(ordner, fehler):
    """Felder mit gleicher Kennung in mehreren Vorlagen teilen ihren Wert (die App übernimmt ihn) – art und pflicht müssen gleich sein."""
    gelesen = {d: _vorlage_lesen(ordner, d) for d in VORLAGEN.values()}
    gesehen = {}
    for d, v in gelesen.items():
        if v is None:
            continue
        for fid, f in v[0].items():
            if fid in gesehen:
                d0, f0 = gesehen[fid]
                for k in ("art", "pflicht"):
                    if f.get(k) != f0.get(k):
                        fehler.append(f"{d}, Feld {fid}: {k} weicht von {d0} ab (gleiche Kennung = gleicher Wert, bitte angleichen oder andere Kennung wählen)")
            else:
                gesehen[fid] = (d, f)


def _beispiel(feldtext):
    """'… (z. B. Max Mustermann)' → 'max mustermann' – Beispielwerte gelten nicht als ausgefüllt."""
    m = re.search(r"\(z\. ?B\. ([^)]*)\)", feldtext or "")
    return m.group(1).strip().lower() if m else None


def vorlage_fuellen(ordner, werte, datum=None, datei=VORLAGE):
    """Referenz für datenschutz:ausfuellen. werte: {feld: text}. Rückgabe: fertiger Text.
    Wirft ValueError mit allen Problemen (je Feld eine Zeile), wenn etwas fehlt oder ungültig ist."""
    v = _vorlage_lesen(ordner, datei)
    if v is None or v[2] is None:
        raise ValueError("Datenschutz-Vorlage fehlt oder ist kaputt")
    felder, reihe, text, _ = v
    probleme, w = [], {}
    for fid in reihe:
        f = felder[fid]
        wert = " ".join(str(werte.get(fid) or "").split())
        if f.get("pflicht") == "ja" and not wert:
            probleme.append(f"{fid}: bitte ausfüllen")
        elif wert and re.search(r"[\[\]{}]", wert):
            probleme.append(f"{fid}: bitte ohne eckige oder geschweifte Klammern")
        elif wert and wert.lower() == _beispiel(f.get("text")):
            probleme.append(f"{fid}: das ist noch das Beispiel – bitte deine eigene Angabe eintragen")
        elif wert and f.get("art") == "email" and not EMAIL.match(wert):
            probleme.append(f"{fid}: sieht nicht wie eine E-Mail-Adresse aus")
        w[fid] = wert
    if probleme:
        raise ValueError("\n".join(probleme))
    w["datum"] = datum or datetime.date.today().strftime("%d.%m.%Y")
    zeilen = []
    for zeile in text.split("\n"):
        drin = PLATZHALTER.findall(zeile)
        if any(not w.get(p) for p in drin):
            continue   # freiwilliges Feld leer → Zeile entfällt
        zeilen.append(PLATZHALTER.sub(lambda m: w[m.group(1)], zeile))
    return "\n".join(zeilen)


def seite_pruefen(seitentext, werte=None):
    """Referenz für datenschutz:pruefen. seitentext = sichtbarer Text der abgerufenen Seite (ohne HTML).
    werte = Formularwerte aus datenschutz:ausfuellen oder None (eigene Website). Rückgabe: Liste der Probleme (leer = ok)."""
    t = " ".join(str(seitentext or "").split())
    klein = t.lower()
    probleme = []
    if "datenschutz" not in klein and "privacy" not in klein:
        probleme.append("Auf der Seite steht nicht „Datenschutz“ – ist es die richtige Adresse?")
    if PLATZHALTER.search(t) or "{{" in t:
        probleme.append("Es sind noch Lücken aus dem Muster im Text (z. B. {{name}})")
    for fid in ("name", "email"):
        wert = " ".join(str((werte or {}).get(fid) or "").split())
        if werte is not None and wert and wert.lower() not in klein:
            probleme.append(f"Die Angabe aus dem Formular ({fid}) steht nicht auf der Seite")
    return probleme


def pruefen(ordner, vollstaendig=False, bilder_pruefen=False):
    fehler = []
    extra = {}
    fragen = _einstieg(os.path.join(ordner, "einstieg.md"), fehler, extra)
    _willkommen(ordner, fehler, vollstaendig)
    if vollstaendig:   # Start-Fragen erscheinen im Assistenten: Erklärsatz und eine Karte je Antwort
        for fid, (_, _, _, wann) in fragen.items():
            if "start" not in wann:
                continue
            if not extra[fid]["erklaerung"]:
                fehler.append(f"einstieg.md, Frage {fid}: 'erklaerung' fehlt (Pflicht bei wann: start)")
            for a in extra[fid]["liste"]:
                if a not in extra[fid]["karten"]:
                    fehler.append(f"einstieg.md, Frage {fid}: Antwort '{a}' hat keine Karte unter '### Karten'")
    reihe = list(fragen)
    for fid, (_, _, zw, _) in fragen.items():
        if zw is None:
            continue
        _bedingung(zw, fragen, f"einstieg.md, Frage {fid}", fehler)
        for f in sorted({f for und in (_teile(zw) or []) for f, _ in und}):
            if f in fragen and f != fid and reihe.index(f) > reihe.index(fid):
                fehler.append(f"einstieg.md, Frage {fid}: zeigen_wenn hängt von Frage {f} ab, die erst später kommt "
                              f"(Fragen dürfen nur von früheren Fragen abhängen)")
    bilder = _register(ordner, "bilder.md", "Bild", fehler)
    begriffe = _register(ordner, "begriffe.md", "Begriff", fehler)
    _begriffe_pruefen(ordner, fehler)
    links = _links(ordner, fehler)
    for name in sorted(os.listdir(ordner)):
        if name.endswith(".md") and os.path.isfile(os.path.join(ordner, name)):
            _geheim(_lesen(os.path.join(ordner, name)), name, fehler)
    doppelt = {}
    bausteine = _bausteine(ordner, doppelt)
    for name, dl in doppelt.items():
        for x in dl:
            fehler.append(f"{name}, Schritt {x[0]}: Feld '{x[1]}' ist mehrfach gesetzt" if isinstance(x, tuple)
                          else f"{name}: Kopf-Feld '{x}' ist mehrfach gesetzt")
    if vollstaendig:
        for b in REIHENFOLGE:
            if f"{b}.md" not in bausteine:
                fehler.append(f"{b}.md fehlt")
        for r in REGISTER:
            if not os.path.exists(os.path.join(ordner, r)):
                fehler.append(f"{r} fehlt")
        for kp, datei in VORLAGEN.items():
            if any(kp in [k.strip() for k in f.get("kontrollpunkt", "").split(",")]
                   for _, (_, st) in bausteine.items() for _, f, _, _ in st) \
                    and not os.path.exists(os.path.join(ordner, datei)):
                fehler.append(f"{datei} fehlt (Kontrollpunkt {kp} braucht sie)")
    _wann_pruefen(fragen, bausteine, fehler)
    for datei in VORLAGEN.values():
        _vorlage_pruefen(ordner, fehler, datei)
    _vorlagen_abgleich(ordner, fehler)
    if bilder_pruefen:   # = Auslieferung
        for b in sorted(bilder):
            if not os.path.exists(os.path.join(ordner, "bilder", f"{b}.png")):
                fehler.append(f"bilder/{b}.png fehlt")
        benutzt = set()
        for name in sorted(os.listdir(ordner)):
            if name.endswith(".md") and name.lower() != "lies-mich.md" and os.path.isfile(os.path.join(ordner, name)):
                benutzt |= {m.group(1) for m in BILDMARKE.finditer(_lesen(os.path.join(ordner, name)))}
        for b in sorted(set(bilder) - benutzt):
            fehler.append(f"bilder.md: Bild '{b}' steht nirgends als Marke [[bild: {b}]] im Text")
        for name in sorted(os.listdir(ordner)):
            if name.endswith(".md") and name.lower() != "lies-mich.md" and os.path.isfile(os.path.join(ordner, name)):
                for nr, z in enumerate(_lesen(os.path.join(ordner, name)).split("\n"), 1):
                    if "OFFEN (" in z:
                        fehler.append(f"{name}, Zeile {nr}: offener Punkt ‚OFFEN (…)‘ – vor der Auslieferung klären")
    ids = {}
    for name, (kopf, schritte) in bausteine.items():
        if kopf is None:
            fehler.append(f"{name}: Kopf (zwischen ---) fehlt")
            continue
        for k in sorted(set(kopf) - KOPF):
            fehler.append(f"{name}: unbekanntes Kopf-Feld '{k}'")
        for k in ("baustein", "titel"):
            if not kopf.get(k):
                fehler.append(f"{name}: im Kopf fehlt '{k}'")
        try:
            g = str(kopf.get("geprueft", ""))
            if not DATUM.match(g):
                raise ValueError(g)
            datetime.date.fromisoformat(g)
        except ValueError:
            fehler.append(f"{name}: 'geprueft' fehlt oder ist kein gültiges Datum (JJJJ-MM-TT)")
        if not isinstance(kopf.get("quellen"), list) or not kopf.get("quellen"):
            fehler.append(f"{name}: im Kopf fehlen 'quellen'")
        zw = kopf.get("zeigen_wenn")
        if "zeigen_wenn" in kopf:
            if isinstance(zw, str) and zw:
                _bedingung(zw, fragen, f"{name} (Kopf)", fehler)
            else:
                fehler.append(f"{name} (Kopf): zeigen_wenn ist leer – Bedingung eintragen oder die Zeile löschen")
        if name == "meta.md":
            teile = {t.strip() for t in (zw if isinstance(zw, str) else "").split("|")}
            for noetig in ("posten=facebook", "posten=instagram"):
                if noetig not in teile:
                    fehler.append(f"meta.md: zeigen_wenn muss '{noetig}' enthalten (Instagram braucht Facebook)")
        if not schritte:
            fehler.append(f"{name}: keine Schritte")
        for sid, felder, abschnitte, _ in schritte:
            wo = f"{name}, Schritt {sid}"
            if not KENNUNG.match(sid):
                fehler.append(f"{wo}: Kennung nur aus a-z, 0-9, - und _")
            if sid in ids:
                fehler.append(f"{wo}: Schritt-Kennung doppelt (auch in {ids[sid]})")
            ids.setdefault(sid, name)
            for k in sorted(set(felder) - FELDER):
                fehler.append(f"{wo}: unbekanntes Feld '{k}'")
            if not felder.get("titel"):
                fehler.append(f"{wo}: 'titel' fehlt")
            if "kontrollpunkt" not in felder:
                fehler.append(f"{wo}: 'kontrollpunkt' fehlt (– wenn keiner)")
            elif felder["kontrollpunkt"] not in LEER:
                for kp in [k.strip() for k in felder["kontrollpunkt"].split(",")]:
                    if kp not in KONTROLLPUNKTE | GEPLANTE_KONTROLLPUNKTE:
                        fehler.append(f"{wo}: Kontrollpunkt '{kp}' gibt es nicht (siehe doku/tutorial-schnittstelle.md)")
                    elif kp in GEPLANTE_KONTROLLPUNKTE and bilder_pruefen:
                        fehler.append(f"{wo}: Kontrollpunkt '{kp}' ist erst geplant – vor der Auslieferung muss die App ihn können")
            if "pflicht" in felder:
                if felder["pflicht"] not in ("ja", "nein"):
                    fehler.append(f"{wo}: pflicht muss 'ja' oder 'nein' sein")
                elif felder["pflicht"] == "ja" and felder.get("kontrollpunkt", "–") in LEER:
                    fehler.append(f"{wo}: pflicht: ja braucht einen Kontrollpunkt (sonst kann die App nicht prüfen, wann es weitergeht)")
            for k in ("ueberspringen_wenn", "zeigen_wenn"):
                if k in felder:
                    _bedingung(felder[k], fragen, wo, fehler)
            if "=weiss-nicht" in felder.get("ueberspringen_wenn", "").replace(" ", ""):
                fehler.append(f"{wo}: 'weiss-nicht' darf keinen Schritt überspringen lassen")
            if "bild" in felder:   # seit App 0.18.0: Bilder nur noch als Marke im Text (Wunsch 37)
                fehler.append(f"{wo}: Feld 'bild:' gibt es nicht mehr – das Bild als Marke [[bild: …]] auf eigener Zeile in den Text setzen (siehe LIES-MICH.md)")
            for u, text in abschnitte.items():   # Bildmarken im Text (Wunsch 37)
                for z in text.split("\n"):
                    for m in BILDMARKE.finditer(z):
                        if z.strip() != m.group(0):
                            fehler.append(f"{wo}, '### {u}': Bildmarke {m.group(0)} muss auf einer eigenen Zeile stehen")
                        if m.group(1) not in bilder:
                            fehler.append(f"{wo}, '### {u}': Bild '{m.group(1)}' (Bildmarke) fehlt in bilder.md")
            for l in [x.strip() for x in felder.get("link", "").split(",") if x.strip()]:
                if l not in links:
                    fehler.append(f"{wo}: Link '{l}' fehlt in links.md")
            for b in [x.strip() for x in felder.get("begriffe", "").split(",") if x.strip()]:
                if b not in begriffe:
                    fehler.append(f"{wo}: Begriff '{b}' fehlt in begriffe.md")
            if felder.get("hinweis") and felder["hinweis"] not in ("sicherheit", "kosten"):
                fehler.append(f"{wo}: hinweis muss 'sicherheit' oder 'kosten' sein")
            for u in UEBERSCHRIFTEN:
                if u not in abschnitte:
                    fehler.append(f"{wo}: Überschrift '### {u}' fehlt")
                elif not abschnitte[u]:
                    fehler.append(f"{wo}: Abschnitt '### {u}' ist leer")
    return [_verbergen(f) for f in fehler]


def _fragen_in(bedingung):
    return {f for und in (_teile(bedingung) or []) for f, _ in und} if bedingung else set()


def _wann_pruefen(fragen, bausteine, fehler):
    """Wann wird eine Frage gestellt? start = Pop-up beim Öffnen der Einrichtung, sonst zu Beginn der genannten Bausteine.
    Regeln: Start-Fragen hängen nur von Start-Fragen ab; eine Baustein-Frage nur von Start-Fragen oder Fragen desselben
    Bausteins; der Kopf eines Bausteins nur von Start-Fragen; Schritte nur von Start-Fragen und Fragen ihres Bausteins."""
    namen = {k.get("baustein") for k, _ in bausteine.values() if k and k.get("baustein")}
    for fid, (_, _, zw, wann) in fragen.items():
        for w in sorted(wann - {"start"} - namen):
            fehler.append(f"einstieg.md, Frage {fid}: wann '{w}' ist weder 'start' noch ein Baustein")
        if "start" in wann and len(wann) > 1:
            fehler.append(f"einstieg.md, Frage {fid}: wann 'start' nicht mit Bausteinen mischen")
        for f in sorted(_fragen_in(zw) & set(fragen)):
            w2 = fragen[f][3]
            if "start" in w2 or wann <= w2:
                continue
            fehler.append(f"einstieg.md, Frage {fid}: zeigen_wenn hängt von Frage {f} ab, die erst später gestellt wird (wann)")
    for name, (kopf, schritte) in sorted(bausteine.items()):
        b = (kopf or {}).get("baustein", name[:-3])
        for f in sorted(_fragen_in((kopf or {}).get("zeigen_wenn")) & set(fragen)):
            if "start" not in fragen[f][3]:
                fehler.append(f"{name}: Kopf-zeigen_wenn braucht Frage {f}, die nicht im Pop-up (wann: start) gestellt wird")
        for sid, felder, _, _ in schritte:
            for feld in ("zeigen_wenn", "ueberspringen_wenn"):
                for f in sorted(_fragen_in(felder.get(feld)) & set(fragen)):
                    if not ({"start", b} & fragen[f][3]):
                        fehler.append(f"{name}, Schritt {sid}: {feld} braucht Frage {f}, die weder im Pop-up noch zu Beginn von {b} gestellt wird")


def fragen_fuer(ordner, antworten, wann="start"):
    """Referenz für den Einbau: Fragen, die beim Öffnen der Einrichtung (wann="start") bzw. zu Beginn eines Bausteins
    (wann="meta", "youtube", …) gestellt werden – nur sichtbare, in der Reihenfolge der Datei. Schon beantwortete
    Fragen eines anderen Bausteins (z. B. datenschutz_seite bei meta und youtube) gibt die App nicht noch einmal aus;
    das entscheidet sie selbst anhand der gespeicherten Antworten."""
    fragen = _einstieg(os.path.join(ordner, "einstieg.md"), [])
    return [f for f in sichtbare_fragen(ordner, antworten) if wann in fragen[f][3]]


def sichtbare_fragen(ordner, antworten):
    """Fragen aus einstieg.md, die ein Nutzer mit diesen Antworten sieht – in der Reihenfolge der Datei.
    Eine Frage wird gezeigt, wenn ihr zeigen_wenn fehlt oder zu den Antworten der *vorher gezeigten* Fragen passt.
    Antworten auf nicht gezeigte Fragen zählen nicht (z. B. eine alte Antwort, bevor der Nutzer etwas geändert hat)."""
    fragen = _einstieg(os.path.join(ordner, "einstieg.md"), [])
    gezeigt, bekannt = [], {}
    for fid, (_, _, zw, _) in fragen.items():
        if zw and not erfuellt(zw, bekannt):
            continue
        gezeigt.append(fid)
        if fid in antworten:
            bekannt[fid] = antworten[fid]
    return gezeigt


def sichtbare_schritte(ordner, antworten):
    """Schritt-Kennungen, die ein Nutzer mit diesen Einstiegsantworten sieht (in REIHENFOLGE der Bausteine).
    antworten: {frage: antwort} bzw. {frage: [antworten]} bei Mehrfachfragen.
    Antworten auf Fragen, die nicht gezeigt werden (sichtbare_fragen), werden vorher verworfen."""
    gezeigt = set(sichtbare_fragen(ordner, antworten))
    antworten = {f: a for f, a in antworten.items() if f in gezeigt}
    bausteine = _bausteine(ordner)
    namen = [f"{b}.md" for b in REIHENFOLGE if f"{b}.md" in bausteine] + sorted(set(bausteine) - {f"{b}.md" for b in REIHENFOLGE})
    aus = []
    for name in namen:
        kopf, schritte = bausteine[name]
        zw = kopf.get("zeigen_wenn") if kopf else None
        if isinstance(zw, str) and zw and not erfuellt(zw, antworten):
            continue
        for sid, felder, _, _ in schritte:
            if felder.get("zeigen_wenn") and not erfuellt(felder["zeigen_wenn"], antworten):
                continue
            if erfuellt(felder.get("ueberspringen_wenn", ""), antworten):
                continue
            aus.append(sid)
    return aus


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    ordner = args[0] if args else os.path.dirname(os.path.abspath(__file__))
    f = pruefen(ordner, vollstaendig=True, bilder_pruefen="--auslieferung" in sys.argv)
    for z in f:
        print("✖", z)
    print("alles in Ordnung" if not f else f"{len(f)} Fehler")
    sys.exit(1 if f else 0)
