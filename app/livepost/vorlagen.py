"""Texte aus Vorlagen mit Platzhaltern bauen – für Vorschau, Trockenlauf und echtes Posten (immer dieselbe Funktion).

Platzhalter: {titel} {spiel} {kanal} {link} {plattform} {datum} {uhrzeit} {twitch} {youtube} {kick}
Leere Platzhalter: Eine Zeile, die nur aus leeren Platzhaltern (plus Satzzeichen/Emoji) besteht, fällt weg;
ein übrig gebliebener Trenner am Zeilenende („ – “, „|“, „:“) wird entfernt.
"""
import datetime, random, re
from .einstellungen import STREAM_PLATTFORMEN

PLATZHALTER = ("titel", "spiel", "kanal", "link", "plattform", "datum", "uhrzeit", "twitch", "youtube", "kick", "beschreibung")
NUR_VIDEO = ("beschreibung",)   # gibt es nur bei „Neues Video“/„Neuer Short“/„Premiere“
BESCHREIBUNG = {
    "titel": "Titel des Streams", "spiel": "Spiel oder Kategorie", "kanal": "dein Kanalname", "link": "Link zum Stream (Hauptplattform)",
    "plattform": "wo du live bist, z. B. „Twitch und YouTube“", "datum": "heutiges Datum, z. B. 24.11.2026", "uhrzeit": "Uhrzeit des Starts, z. B. 20:15",
    "twitch": "Twitch-Link", "youtube": "YouTube-Link", "kick": "Kick-Link",
    "beschreibung": "Anfang der Videobeschreibung (erste Zeile, höchstens 200 Zeichen)",
}
BESCHREIBUNG_VIDEO = {"titel": "Titel des Videos", "link": "Link zum Video, Short bzw. zur Premiere", "plattform": "„YouTube“", "datum": "heutiges Datum",
                      "uhrzeit": "Uhrzeit, zu der die App das Video meldet", "spiel": "(bei Videos leer)"}
_RE = re.compile(r"\{(\w+)\}")
NAMEN_KURZ = {"discord": "Discord", "x": "X", "facebook": "Facebook", "instagram": "Instagram"}
MAX = {"discord": 2000, "x": 280, "facebook": 5000, "instagram": 2200}
MAX_VARIANTEN = 5   # Textvarianten je Vorlage: „text“ ist Variante 1, „varianten“ die weiteren

def varianten(haupt, weitere):
    """Alle Varianten einer Vorlage: der Haupttext zuerst, dann die nicht-leeren weiteren – höchstens MAX_VARIANTEN."""
    return ([haupt or ""] + [t for t in (weitere or []) if isinstance(t, str) and t.strip()])[:MAX_VARIANTEN]

def variante_waehlen(anzahl, zuletzt, zufall=random):
    """Nummer (ab 1) der Variante für den nächsten Post: zufällig, aber nicht die zuletzt benutzte (bei nur einer immer 1)."""
    if anzahl <= 1: return 1
    moeglich = [n for n in range(1, anzahl + 1) if n != zuletzt]
    return zufall.choice(moeglich)

def aufzaehlen(namen):
    namen = [n for n in namen if n]
    if len(namen) <= 1: return "".join(namen)
    return ", ".join(namen[:-1]) + " und " + namen[-1]

def werte(stream, jetzt=None, extra=None):
    """Platzhalter-Werte aus den Einstellungen (stream) und ggf. Daten von Twitch/YouTube (extra, ab MVP 3)."""
    jetzt = jetzt or datetime.datetime.now()
    links = stream.get("links") or {}
    plattformen = [p for p in (stream.get("plattformen") or []) if p in STREAM_PLATTFORMEN]
    haupt = stream.get("hauptlink") or (plattformen[0] if plattformen else "twitch")
    w = {"titel": stream.get("titel", ""), "spiel": stream.get("spiel", ""), "kanal": stream.get("kanal", ""),
         "link": links.get(haupt, "") or next((links.get(p) for p in plattformen if links.get(p)), ""),
         "plattform": aufzaehlen([STREAM_PLATTFORMEN[p] for p in plattformen]),
         "datum": jetzt.strftime("%d.%m.%Y"), "uhrzeit": jetzt.strftime("%H:%M"),
         "twitch": links.get("twitch", ""), "youtube": links.get("youtube", ""), "kick": links.get("kick", ""), "beschreibung": ""}
    for k, v in (extra or {}).items():
        if v: w[k] = str(v)
    return {k: str(v or "").strip() for k, v in w.items()}

def fuellen(vorlage, w):
    """Vorlage mit Werten füllen. Rückgabe (text, unbekannte Platzhalter, leere Platzhalter)."""
    unbekannt, leer, zeilen = [], [], []
    for zeile in str(vorlage or "").replace("\r\n", "\n").split("\n"):
        namen = _RE.findall(zeile)
        bekannte = [n for n in namen if n in w]
        unbekannt += [n for n in namen if n not in w]
        leere = [n for n in bekannte if not w[n]]
        leer += leere
        neu = _RE.sub(lambda m: w.get(m.group(1), m.group(0)), zeile)
        if bekannte and len(leere) == len(bekannte):
            rest = _RE.sub("", zeile)
            if not re.search(r"[^\W_]", rest): continue          # nur Emoji/Satzzeichen übrig: Zeile weglassen
        if leere:
            neu = re.sub(r"[ \t]{2,}", " ", neu)
            neu = re.sub(r"\s*[–—\-|·:,/]\s*$", "", neu)          # Trenner am Zeilenende
            neu = re.sub(r"^\s*[–—\-|·:,/]\s+", "", neu)          # Trenner am Zeilenanfang
            neu = re.sub(r"\s+([–—|·])\s+([–—|·])\s+", r" \1 ", neu)
        zeilen.append(neu.rstrip())
    text = "\n".join(zeilen)
    text = re.sub(r"\n{3,}", "\n\n", text).strip()
    return text, sorted(set(unbekannt)), sorted(set(leer))

# ---------- X: Länge wie X sie zählt (Links immer 23, die meisten Zeichen außerhalb von Latein/Griechisch/Kyrillisch doppelt) ----------
URL = re.compile(r"https?://\S+")
_EINFACH = ((0, 4351), (8192, 8205), (8208, 8223), (8242, 8247))
_UNSICHTBAR = {0x200D, 0xFE0F, 0xFE0E}   # Verbinder und Variantenwähler zählen nicht extra (Emoji gilt als 2)
def _gewicht(ch):
    c = ord(ch)
    if c in _UNSICHTBAR or 0x1F3FB <= c <= 0x1F3FF: return 0
    return 1 if any(a <= c <= b for a, b in _EINFACH) else 2

def x_laenge(text):
    n, pos = 0, 0
    for m in URL.finditer(text):
        n += sum(_gewicht(c) for c in text[pos:m.start()]) + 23; pos = m.end()
    return n + sum(_gewicht(c) for c in text[pos:])

def x_kuerzen(text, grenze=280):
    """Kürzt die Text-Teile (nie die Links) von hinten, bis der Post passt. Rückgabe (text, gekürzt?)."""
    if x_laenge(text) <= grenze: return text, False
    teile = re.split(r"(https?://\S+)", text)
    for i in range(len(teile) - 1, -1, -1):
        if i % 2 == 1 or not teile[i].strip(): continue   # ungerade = Link
        while x_laenge("".join(teile)) > grenze and teile[i].strip():
            t = teile[i].rstrip().removesuffix("…")   # das „…“ vom letzten Schnitt nicht mitzählen, sonst endlos
            schnitt = t.rsplit(" ", 1)[0] if " " in t.strip() else t[:-1]
            ende = teile[i][len(teile[i].rstrip()):]
            teile[i] = schnitt.rstrip(" ,;:–-") + "…" + (ende if ende else (" " if i + 1 < len(teile) else ""))
            if teile[i].strip() == "…": teile[i] = ende; break
        if x_laenge("".join(teile)) <= grenze: break
    return "".join(teile).strip(), True

def x_kosten(text):
    """Preise laut docs.x.com (geprüft 24.11.2026): Post 0,015 $, Post mit Link 0,20 $."""
    return (0.20, "Post mit Link") if URL.search(text) else (0.015, "Post ohne Link")

def bauen(p, vorlage, w):
    """Fertiger Text für Plattform p mit Hinweisen für Vorschau und Protokoll."""
    text, unbekannt, leer = fuellen(vorlage, w)
    hinweise = []
    if unbekannt: hinweise.append("Unbekannte Platzhalter bleiben stehen: " + ", ".join("{" + u + "}" for u in unbekannt))
    if leer: hinweise.append("Leer: " + ", ".join("{" + l + "}" for l in leer) + " (in den Einstellungen bzw. unter „Nächster Stream“ eintragen)")
    gekuerzt = False
    if p == "x":
        text, gekuerzt = x_kuerzen(text)
        laenge = x_laenge(text)
        if gekuerzt: hinweise.append("Zu lang für X – der Text wurde automatisch gekürzt (Links bleiben).")
    else:
        laenge = len(text)
        if laenge > MAX.get(p, 10**9): hinweise.append(f"Zu lang: {laenge} von {MAX[p]} Zeichen – {NAMEN_KURZ.get(p, p)} lehnt das ab.")
        if p == "instagram" and URL.search(text): hinweise.append("Links sind in Instagram-Beiträgen nicht anklickbar – besser „Link in der Bio“.")
        if p == "instagram" and len(re.findall(r"#\w", text)) > 30: hinweise.append("Instagram erlaubt höchstens 30 Hashtags.")
    if not text: hinweise.append("Der Text ist leer – so wird nichts gepostet.")
    erg = {"text": text, "laenge": laenge, "max": MAX.get(p), "hinweise": hinweise, "gekuerzt": gekuerzt}
    if p == "x": erg["kosten"], erg["kosten_art"] = x_kosten(text)
    return erg
