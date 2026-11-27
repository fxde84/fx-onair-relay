"""Prüft die Tutorial-Dateien in diesem Ordner (Format siehe LIES-MICH.md).

Aufruf:  python pruefen.py                 (prüft diesen Ordner, inkl. Vollständigkeit)
         python pruefen.py --auslieferung  (zusätzlich: liegt jedes Bild aus bilder.md als bilder/<kennung>.png vor?)
         python pruefen.py <ordner>
Rückgabe: 0 = alles in Ordnung, 1 = Fehler gefunden (werden aufgelistet).
Nur Standardbibliothek. Ändert keine Dateien.

sichtbare_schritte(ordner, antworten) zeigt, welche Schritte ein Nutzer mit diesen Einstiegsantworten sieht
(Referenz für den Einbau in die App).
"""
import datetime, os, re, sys

# Aus doku/tutorial-schnittstelle.md – bei Änderungen dort hier nachziehen.
KONTROLLPUNKTE = {"testen:obs", "testen:discord", "testen:x", "meta:seiten_suchen", "meta:seite_waehlen",
                  "testen:facebook", "testen:instagram", "anmelden:twitch", "testen:twitch",
                  "anmelden:youtube", "testen:youtube", "speichern:kick", "testen:kick"}
APP_LINKS = {"x-konsole", "x-doku-preise", "discord-webhooks", "obs-download", "twitch-konsole",
             "google-konsole", "youtube-api", "kick-entwickler"}
UEBERSCHRIFTEN = ["Was machst du gerade?", "Warum brauchst du das?", "So geht's",
                  "Woran erkenne ich, dass ich das schon habe?", "Typische Fehler"]
FELDER = {"titel", "abschnitt", "ueberspringen_wenn", "zeigen_wenn", "kontrollpunkt", "bild", "link", "hinweis", "begriffe"}
KOPF = {"baustein", "titel", "geprueft", "quellen", "zeigen_wenn"}
REIHENFOLGE = ["obs", "twitch", "youtube", "kick", "discord", "x", "meta", "kanal"]   # erwartete Bausteine
KEINE_BAUSTEINE = {"lies-mich.md", "einstieg.md", "begriffe.md", "links.md", "bilder.md"}
LEER = {"–", "-", ""}
GEHEIM = [("Meta-Token", re.compile(r"EAA[A-Za-z0-9]{20,}")),
          ("Discord-Webhook", re.compile(r"discord(?:app)?\.com/api/webhooks/\d+/[\w-]{20,}")),
          ("lange Zeichenkette", re.compile(r"(?<![\w/.-])[A-Za-z0-9_\-]{40,}(?![\w/.-])"))]
KENNUNG = re.compile(r"^[a-z0-9][a-z0-9_-]*$")


def _lesen(pfad):
    with open(pfad, encoding="utf-8") as f:
        return f.read()


def _kopf_und_rest(text):
    """Kopf zwischen den ersten beiden '---'-Zeilen → (dict, rest). Listen: 'schluessel:' + '  - wert'."""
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
            kopf[letzter] = b.strip() if b.strip() else []
        i += 1
    return kopf, "\n".join(zeilen[i + 1:])


def _bloecke(text, marke):
    """Teilt an '## <marke>: <id>' → Liste (id, felder, abschnitte{überschrift: text}, inhalt)."""
    aus = []
    for teil in re.split(r"^## " + re.escape(marke) + r":\s*", text, flags=re.M)[1:]:
        zeilen = teil.split("\n")
        bid, felder, j = zeilen[0].strip(), {}, 1
        while j < len(zeilen) and zeilen[j].strip() and not zeilen[j].startswith("#"):
            if ":" in zeilen[j]:
                a, b = zeilen[j].split(":", 1)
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


def _einstieg(pfad, fehler):
    """→ {frage: (art, {antworten}, zeigen_wenn)}"""
    fragen = {}
    if not os.path.exists(pfad):
        fehler.append("einstieg.md fehlt")
        return fragen
    for fid, felder, abschnitte, inhalt in _bloecke(_lesen(pfad), "Frage"):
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
        zw = felder.get("zeigen_wenn", "")
        if zw and any(f == fid for und in (_teile(zw) or []) for f, _ in und):
            fehler.append(f"einstieg.md, Frage {fid}: zeigen_wenn hängt von der Frage selbst ab")
        if fid in fragen:
            fehler.append(f"einstieg.md: Frage {fid} doppelt")
        fragen[fid] = (art, set(liste), zw)
    return fragen


def _geheim(text, wo, fehler):
    for art, muster in GEHEIM:
        if muster.search(text):
            fehler.append(f"{wo}: sieht aus wie ein echter Schlüssel/Token ({art}) – nur Beispiele wie 'EAA…' verwenden")
            return


def _bausteine(ordner):
    """→ {name.md: (kopf, schritte)}"""
    aus = {}
    for name in sorted(os.listdir(ordner)):
        pfad = os.path.join(ordner, name)
        if name.endswith(".md") and os.path.isfile(pfad) and name.lower() not in KEINE_BAUSTEINE:
            kopf, rest = _kopf_und_rest(_lesen(pfad))
            aus[name] = (kopf, _bloecke(rest, "Schritt") if kopf is not None else [])
    return aus


def pruefen(ordner, vollstaendig=False, bilder_pruefen=False):
    fehler = []
    fragen = _einstieg(os.path.join(ordner, "einstieg.md"), fehler)
    for fid, (_, _, zw) in fragen.items():
        if zw:
            _bedingung(zw, fragen, f"einstieg.md, Frage {fid}", fehler)
    p = os.path.join(ordner, "bilder.md")
    bilder = {b[0] for b in _bloecke(_lesen(p), "Bild")} if os.path.exists(p) else set()
    p = os.path.join(ordner, "begriffe.md")
    begriffe = {b[0] for b in _bloecke(_lesen(p), "Begriff")} if os.path.exists(p) else set()
    p = os.path.join(ordner, "links.md")
    links = set(APP_LINKS)
    if os.path.exists(p):
        links |= set(re.findall(r"^- ([a-z0-9_-]+):\s*https://", _lesen(p), flags=re.M))
    for name in sorted(os.listdir(ordner)):
        if name.endswith(".md") and os.path.isfile(os.path.join(ordner, name)):
            _geheim(_lesen(os.path.join(ordner, name)), name, fehler)
    bausteine = _bausteine(ordner)
    if vollstaendig:
        for b in REIHENFOLGE:
            if f"{b}.md" not in bausteine:
                fehler.append(f"{b}.md fehlt")
    if bilder_pruefen:
        for b in sorted(bilder):
            if not os.path.exists(os.path.join(ordner, "bilder", f"{b}.png")):
                fehler.append(f"bilder/{b}.png fehlt")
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
            datetime.date.fromisoformat(str(kopf.get("geprueft", "")))
        except ValueError:
            fehler.append(f"{name}: 'geprueft' fehlt oder ist kein gültiges Datum (JJJJ-MM-TT)")
        if not isinstance(kopf.get("quellen"), list) or not kopf.get("quellen"):
            fehler.append(f"{name}: im Kopf fehlen 'quellen'")
        zw = kopf.get("zeigen_wenn")
        if isinstance(zw, str) and zw:
            _bedingung(zw, fragen, f"{name} (Kopf)", fehler)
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
                    if kp not in KONTROLLPUNKTE:
                        fehler.append(f"{wo}: Kontrollpunkt '{kp}' gibt es nicht (siehe doku/tutorial-schnittstelle.md)")
            for k in ("ueberspringen_wenn", "zeigen_wenn"):
                if k in felder:
                    _bedingung(felder[k], fragen, wo, fehler)
            if "=weiss-nicht" in felder.get("ueberspringen_wenn", "").replace(" ", ""):
                fehler.append(f"{wo}: 'weiss-nicht' darf keinen Schritt überspringen lassen")
            if felder.get("bild") and felder["bild"] not in bilder:
                fehler.append(f"{wo}: Bild '{felder['bild']}' fehlt in bilder.md")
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
    return fehler


def sichtbare_schritte(ordner, antworten):
    """Schritt-Kennungen, die ein Nutzer mit diesen Einstiegsantworten sieht (in REIHENFOLGE der Bausteine).
    antworten: {frage: antwort} bzw. {frage: [antworten]} bei Mehrfachfragen."""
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
