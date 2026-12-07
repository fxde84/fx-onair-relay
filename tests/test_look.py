"""Look der Oberfläche (statisch, ohne Browser): Design-Werte, Kontrast, Schrift, keine Altlasten.
Liest app/ui/app.css, app.js und index.html direkt. Kontrast nach WCAG (Text mindestens 4,5:1)."""
import pathlib, re
from hilfe import *

UI = pathlib.Path(__file__).resolve().parent.parent / "app" / "ui"
css = (UI / "app.css").read_text(encoding="utf-8")
js = (UI / "app.js").read_text(encoding="utf-8")
html = (UI / "index.html").read_text(encoding="utf-8")

def kontrast(a, b):
    """Kontrastverhältnis zweier Farben '#rrggbb' nach WCAG 2.x."""
    def licht(h):
        r, g, bl = (int(h[i:i + 2], 16) / 255 for i in (1, 3, 5))
        f = lambda c: c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
        return 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(bl)
    la, lb = sorted((licht(a), licht(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)

def block(muster):
    m = re.search(muster + r"\s*\{(.*?)\}", css, re.S)
    return {k: v.strip() for k, v in re.findall(r"--([a-z0-9-]+)\s*:\s*([^;]+);", m.group(1))} if m else {}
w = block(r":root"); hell = block(r':root\[data-modus="hell"\]')

# Farbtabelle „FX OnAir Relay“ (07.12.2026, FX-OnAir-Relay-Farbpaletten.xlsx): App-Hintergrund, Flächen, Seitenleiste, Linien, Haupttext,
# Sekundärtext, Primäraktion (+Hover, Text darauf), aktive Auswahl (+Text), Live/Gepostet/Wartet (+Statusfläche)
TABELLE = {
    "dunkel": {"bg": "#101417", "flaeche": "#181f24", "leiste": "#141a1e", "linie": "#354249", "text": "#edf4f3", "gedimmt": "#a7b7bd",
               "akzent": "#65e1cd", "akzent-hover": "#8af0df", "auf-akzent": "#101417", "auswahl": "#203b38", "auf-auswahl": "#65e1cd",
               "live": "#ff8796", "live-flaeche": "#41242c", "gruen": "#7ddea9", "gruen-flaeche": "#1d372b", "gelb": "#f4cc7e", "gelb-flaeche": "#3d3220"},
    "hell":   {"bg": "#f2f6f5", "flaeche": "#ffffff", "leiste": "#e8f0ee", "linie": "#c9d7d4", "text": "#172328", "gedimmt": "#526563",
               "akzent": "#07665d", "akzent-hover": "#05564f", "auf-akzent": "#ffffff", "auswahl": "#daf3ef", "auf-auswahl": "#07665d",
               "live": "#af293d", "live-flaeche": "#fce8eb", "gruen": "#176742", "gruen-flaeche": "#e4f3ea", "gelb": "#795209", "gelb-flaeche": "#fff2d6"}}
for modus, werte in (("dunkel", w), ("hell", hell)):
    pruefe(f"{modus}: Farbsatz vorhanden", bool(werte))
    for name, soll in TABELLE[modus].items():
        pruefe(f"{modus}: --{name} = {soll} (Farbtabelle)", werte.get(name, "").lower() == soll, werte.get(name))
    pruefe(f"{modus}: Fehlerfarbe eigen (nicht das Live-Rot)", re.fullmatch(r"#[0-9a-f]{6}", werte.get("fehler", "").lower()) is not None and werte.get("fehler") != werte.get("live"), werte.get("fehler"))
    fehlt = [k for k in w if k not in werte and not k.startswith(("r-", "font"))]
    pruefe(f"{modus}: jede Farbvariable ist belegt", not fehlt, fehlt)
for n, wert in {"r-karte": "16px", "r-flaeche": "14px", "r-pille": "20px", "r-knopf": "12px", "r-feld": "10px"}.items():
    pruefe(f"Design-Wert --{n} = {wert}", w.get(n, "").lower() == wert, w.get(n))

PAARE = [("text", "bg"), ("text", "flaeche"), ("gedimmt", "bg"), ("gedimmt", "flaeche"), ("gedimmt", "leiste"), ("auf-akzent", "akzent"), ("auf-akzent", "akzent-hover"),
         ("akzent", "flaeche"), ("auf-auswahl", "auswahl"), ("auf-live", "live"), ("live", "live-flaeche"), ("gelb", "flaeche"), ("gelb", "gelb-flaeche"),
         ("fehler", "flaeche"), ("fehler", "fehler-flaeche"), ("gruen", "flaeche"), ("gruen", "gruen-flaeche"), ("auf-akzent", "gelb"), ("gedimmt", "flaeche-hoch")]
for modus, werte in (("dunkel", w), ("hell", hell)):
    for a, b in PAARE:
        if a in werte and b in werte and werte[a].startswith("#") and werte[b].startswith("#"):
            k = kontrast(werte[a], werte[b]); pruefe(f"{modus}: Kontrast {a} auf {b} mindestens 4,5:1 ({k:.1f})", k >= 4.5, f"{k:.2f}")
        else:
            pruefe(f"{modus}: Kontrast {a} auf {b} prüfbar", False, "Wert fehlt")

# Hell/Dunkel umschalten und Logos (0.14.0)
pruefe("Kopf: Logo für dunkel und hell statt Text", 'src="marke/logo-dunkel.png"' in html and 'src="marke/logo-hell.png"' in html and "Live-Posting" not in html)
pruefe("Logos liegen in app/ui/marke/", all((UI / "marke" / f).is_file() for f in ("logo-dunkel.png", "logo-hell.png", "app-symbol.png", "zeichen-mint.png", "zeichen-petrol.png")))
pruefe("je Modus nur ein Logo sichtbar", re.search(r':root\[data-modus="hell"\] \.logo-dunkel,:root:not\(\[data-modus="hell"\]\) \.logo-hell\{display:none !important\}', css) is not None)
pruefe("Modus wird vor dem ersten Zeichnen gesetzt (wie Windows)", any("prefers-color-scheme: light" in s and "dataset.modus" in s for s in re.findall(r"<script>([^<]*)</script>", html.split("</head>")[0])))
pruefe("Einstellung Erscheinungsbild: wie Windows / hell / dunkel", re.search(r'id="es-thema">\s*<option value="system">wie Windows</option><option value="hell">hell</option><option value="dunkel">dunkel</option>', html) is not None)
pruefe("aktive Navigation in der Auswahlfarbe", ".nav-knopf.aktiv{color:var(--auf-auswahl);background:var(--auswahl)}" in css)

pruefe("alte Variable --rot ist weg", "--rot" not in css)
pruefe("alte Überschriftenschrift Bebas ist weg", "Bebas" not in css)
pruefe("Satzschreibweise: kein text-transform:uppercase", not re.search(r"text-transform\s*:\s*uppercase", css))
pruefe("Schrift: Sora steht vor Segoe UI", re.search(r"Sora.*Segoe UI", w.get("font", ""), re.S) is not None, w.get("font"))
pruefe("@font-face lädt fonts/Sora-Variable.woff2", re.search(r"@font-face\s*\{[^}]*Sora[^}]*fonts/Sora-Variable\.woff2", css, re.S) is not None)
pruefe("Schriftdatei und Lizenztext liegen in app/ui/fonts/", (UI / "fonts" / "Sora-Variable.woff2").is_file() and (UI / "fonts" / "OFL.txt").is_file())

klein = []
for m in re.finditer(r"font-size\s*:\s*([\d.]+)(rem|px)|font\s*:\s*(?:\d{3}\s+)?([\d.]+)(rem|px)", css):
    zahl, einheit = (m.group(1), m.group(2)) if m.group(1) else (m.group(3), m.group(4))
    px = float(zahl) * (16 if einheit == "rem" else 1)
    if px < 11: klein.append(m.group(0))
pruefe("keine Schrift unter 11 px", not klein, klein)
# Feste Farbwerte nur in :root (dunkel und hell) und in den Plattform-Vorschauen (.vorschau*, .twitch-code), sonst über Variablen
ohne_root = re.sub(r':root(\[data-modus="hell"\])?\s*\{.*?\}', "", css, flags=re.S)
feste = []
for sel, koerper in re.findall(r"([^{}]+)\{([^{}]*)\}", ohne_root):
    sel = sel.strip()
    if sel.startswith("@") or all(t.strip().startswith((".vorschau", ".twitch-code")) for t in sel.split(",")): continue
    for f in re.findall(r"#[0-9a-fA-F]{3,8}\b|rgba?\(", koerper): feste.append(f"{sel.splitlines()[-1].strip()}: {f}")
pruefe("keine festen Farbwerte außerhalb der beiden :root-Blöcke und der Vorschauen", not feste, feste)
# Altlasten des alten Looks (Rot #ff0000/#e00000, Schwarz #0b0b0b, Bebas) in keiner der drei Oberflächendateien (Vorschauen sind ohnehin ausgenommen)
alt = [(n, w) for n, t in (("app.css", css), ("app.js", js), ("index.html", html)) for w in ("#ff0000", "#e00000", "#0b0b0b", "Bebas") if w.lower() in t.lower()]
pruefe("keine Altfarben und keine Bebas in app.css, app.js, index.html", not alt, alt)
# Emoji-Daten der Vorlagen (0.11.0)
import json as _json
ej = UI / "emoji-de.json"
pruefe("emoji-de.json vorhanden", ej.is_file())
if ej.is_file():
    d = _json.loads(ej.read_text(encoding="utf-8")); zeichen = {e["z"] for e in d["emojis"]}
    pruefe("Emoji: 9 Gruppen, ohne „Komponenten“", len(d["gruppen"]) == 9 and "Komponenten" not in d["gruppen"], d["gruppen"])
    pruefe("Emoji: 1870 ± 50 Emojis", 1820 <= len(d["emojis"]) <= 1920, len(d["emojis"]))
    pruefe("Emoji: Version 15 drin (🫨), Version 16 nicht (🫩)", "🫨" in zeichen and "🫩" not in zeichen)
    pruefe("Emoji: deutsche Namen (🔥 = „Feuer“)", any(e["z"] == "🔥" and e["n"] == "Feuer" for e in d["emojis"]))
    pruefe("Emoji: Hautfarben nur mit einem Ton (✋ hat 5)", any(e["z"] == "✋" and len(e.get("h", [])) == 5 for e in d["emojis"]) and all(len(e.get("h", [])) in (0, 5) for e in d["emojis"]))
    pruefe("Emoji: Datei höchstens 400 KB", ej.stat().st_size <= 400 * 1024, ej.stat().st_size)
pruefe("Emoji: Lizenztext (MIT) liegt bei", (UI / "LIZENZ-emojibase.txt").is_file() and "MIT" in (UI / "LIZENZ-emojibase.txt").read_text(encoding="utf-8"))
fertig()
