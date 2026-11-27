"""Prüft die Tutorial-Dateien in diesem Ordner (Format siehe LIES-MICH.md).

Aufruf:  python3 pruefen.py            (prüft den Ordner, in dem dieses Skript liegt)
         python3 pruefen.py <ordner>
Rückgabe: 0 = alles in Ordnung, 1 = Fehler gefunden (werden aufgelistet).
Nur Standardbibliothek. Ändert keine Dateien.
"""
import os, re, sys

# Aus doku/tutorial-schnittstelle.md – bei Änderungen dort hier nachziehen.
KONTROLLPUNKTE = {"testen:obs", "testen:discord", "testen:x", "meta:seiten_suchen", "meta:seite_waehlen",
                  "testen:facebook", "testen:instagram", "anmelden:twitch", "testen:twitch",
                  "anmelden:youtube", "testen:youtube", "speichern:kick", "testen:kick"}
APP_LINKS = {"x-konsole", "x-doku-preise", "discord-webhooks", "obs-download", "twitch-konsole",
             "google-konsole", "youtube-api", "kick-entwickler"}
UEBERSCHRIFTEN = ["Was machst du gerade?", "Warum brauchst du das?", "So geht's",
                  "Woran erkenne ich, dass ich das schon habe?", "Typische Fehler"]
KEINE_BAUSTEINE = {"lies-mich.md", "einstieg.md", "begriffe.md", "links.md", "bilder.md"}
LEER = {"–", "-", ""}
GEHEIM = [re.compile(r"EAA[A-Za-z0-9]{20,}"), re.compile(r"(?<![\w/.-])[A-Za-z0-9_\-]{40,}(?![\w/.-])")]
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
            kopf.setdefault(letzter, [])
            if isinstance(kopf[letzter], list):
                kopf[letzter].append(z.lstrip()[2:].strip())
        elif ":" in z:
            a, b = z.split(":", 1)
            letzter = a.strip()
            kopf[letzter] = b.strip() if b.strip() else []
        i += 1
    return kopf, "\n".join(zeilen[i + 1:])


def _bloecke(text, marke):
    """Teilt an Zeilen '## <marke>: <id>' → Liste (id, felder, ueberschriften, inhalt)."""
    aus = []
    for teil in re.split(r"^## " + re.escape(marke) + r":\s*", text, flags=re.M)[1:]:
        zeilen = teil.split("\n")
        bid, felder, j = zeilen[0].strip(), {}, 1
        while j < len(zeilen) and zeilen[j].strip() and not zeilen[j].startswith("#"):
            if ":" in zeilen[j]:
                a, b = zeilen[j].split(":", 1)
                felder[a.strip()] = b.strip()
            j += 1
        ueber = [z[4:].strip() for z in zeilen if z.startswith("### ")]
        aus.append((bid, felder, ueber, "\n".join(zeilen[j:])))
    return aus


def _einstieg(pfad, fehler):
    """→ {frage: (art, {antworten})}"""
    fragen = {}
    if not os.path.exists(pfad):
        fehler.append("einstieg.md fehlt")
        return fragen
    for fid, felder, _, inhalt in _bloecke(_lesen(pfad), "Frage"):
        art = felder.get("art", "")
        if art not in ("einfach", "mehrfach"):
            fehler.append(f"einstieg.md, Frage {fid}: art muss 'einfach' oder 'mehrfach' sein")
        if not felder.get("text"):
            fehler.append(f"einstieg.md, Frage {fid}: text fehlt")
        antworten = set(re.findall(r"^- ([a-z0-9_-]+):", inhalt.split("### So siehst du es nach")[0], flags=re.M))
        if not antworten:
            fehler.append(f"einstieg.md, Frage {fid}: keine Antworten")
        if art == "einfach" and "weiss-nicht" not in antworten:
            fehler.append(f"einstieg.md, Frage {fid}: Antwort 'weiss-nicht' fehlt")
        if fid in fragen:
            fehler.append(f"einstieg.md: Frage {fid} doppelt")
        fragen[fid] = (art, antworten, felder.get("zeigen_wenn", ""))
    return fragen


def _bedingung(wert, fragen, wo, fehler):
    for teil in [t.strip() for t in wert.split("|") if t.strip()]:
        if "=" not in teil:
            fehler.append(f"{wo}: Bedingung '{teil}' hat nicht die Form frage=antwort")
            continue
        f, a = [x.strip() for x in teil.split("=", 1)]
        if f not in fragen:
            fehler.append(f"{wo}: Bedingung '{teil}' – Frage {f} gibt es in einstieg.md nicht")
        elif a not in fragen[f][1]:
            fehler.append(f"{wo}: Bedingung '{f}={a}' – diese Antwort gibt es bei Frage {f} nicht")


def _geheim(text, wo, fehler):
    for muster in GEHEIM:
        m = muster.search(text)
        if m:
            fehler.append(f"{wo}: sieht aus wie ein echter Schlüssel/Token ('{m.group(0)[:8]}…') – nur Beispiele wie 'EAA…' verwenden")
            return


def pruefen(ordner):
    fehler = []
    fragen = _einstieg(os.path.join(ordner, "einstieg.md"), fehler)
    for fid, (_, _, zw) in fragen.items():
        if zw:
            _bedingung(zw, fragen, f"einstieg.md, Frage {fid}", fehler)
    p = os.path.join(ordner, "bilder.md")
    bilder = {b[0] for b in _bloecke(_lesen(p), "Bild")} if os.path.exists(p) else set()
    p = os.path.join(ordner, "links.md")
    links = set(APP_LINKS)
    if os.path.exists(p):
        links |= set(re.findall(r"^- ([a-z0-9_-]+):\s*https://", _lesen(p), flags=re.M))
    ids = {}
    for name in sorted(os.listdir(ordner)):
        pfad = os.path.join(ordner, name)
        if not name.endswith(".md") or not os.path.isfile(pfad):
            continue
        text = _lesen(pfad)
        _geheim(text, name, fehler)
        if name.lower() in KEINE_BAUSTEINE:
            continue
        kopf, rest = _kopf_und_rest(text)
        if kopf is None:
            fehler.append(f"{name}: Kopf (zwischen ---) fehlt")
            continue
        for k in ("baustein", "titel"):
            if not kopf.get(k):
                fehler.append(f"{name}: im Kopf fehlt '{k}'")
        if not re.match(r"^\d{4}-\d{2}-\d{2}$", str(kopf.get("geprueft", ""))):
            fehler.append(f"{name}: im Kopf fehlt 'geprueft' (JJJJ-MM-TT)")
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
        schritte = _bloecke(rest, "Schritt")
        if not schritte:
            fehler.append(f"{name}: keine Schritte")
        for sid, felder, ueber, _ in schritte:
            wo = f"{name}, Schritt {sid}"
            if not KENNUNG.match(sid):
                fehler.append(f"{wo}: Kennung nur aus a-z, 0-9, - und _")
            if sid in ids:
                fehler.append(f"{wo}: Schritt-Kennung doppelt (auch in {ids[sid]})")
            ids.setdefault(sid, name)
            if not felder.get("titel"):
                fehler.append(f"{wo}: 'titel' fehlt")
            if "kontrollpunkt" not in felder:
                fehler.append(f"{wo}: 'kontrollpunkt' fehlt (– wenn keiner)")
            elif felder["kontrollpunkt"] not in LEER:
                for kp in [k.strip() for k in felder["kontrollpunkt"].split(",")]:
                    if kp not in KONTROLLPUNKTE:
                        fehler.append(f"{wo}: Kontrollpunkt '{kp}' gibt es nicht (siehe doku/tutorial-schnittstelle.md)")
            for k in ("ueberspringen_wenn", "zeigen_wenn"):
                if felder.get(k):
                    _bedingung(felder[k], fragen, wo, fehler)
            if "=weiss-nicht" in felder.get("ueberspringen_wenn", "").replace(" ", ""):
                fehler.append(f"{wo}: 'weiss-nicht' darf keinen Schritt überspringen lassen")
            if felder.get("bild") and felder["bild"] not in bilder:
                fehler.append(f"{wo}: Bild '{felder['bild']}' fehlt in bilder.md")
            for l in [x.strip() for x in felder.get("link", "").split(",") if x.strip()]:
                if l not in links:
                    fehler.append(f"{wo}: Link '{l}' fehlt in links.md")
            if felder.get("hinweis") and felder["hinweis"] not in ("sicherheit", "kosten"):
                fehler.append(f"{wo}: hinweis muss 'sicherheit' oder 'kosten' sein")
            for u in UEBERSCHRIFTEN:
                if u not in ueber:
                    fehler.append(f"{wo}: Überschrift '### {u}' fehlt")
    return fehler


if __name__ == "__main__":
    ordner = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.abspath(__file__))
    f = pruefen(ordner)
    for z in f:
        print("✖", z)
    print("alles in Ordnung" if not f else f"{len(f)} Fehler")
    sys.exit(1 if f else 0)
