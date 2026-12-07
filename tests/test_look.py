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

wurzel = re.search(r":root\s*\{(.*?)\}", css, re.S).group(1)
w = dict(re.findall(r"--([a-z0-9-]+)\s*:\s*([^;]+);", wurzel))
w = {k: v.strip() for k, v in w.items()}

SOLL = {"bg": "#0f1020", "leiste": "#0b0c18", "flaeche": "#181a30", "linie": "#2a2d4d", "text": "#f1f1fb", "gedimmt": "#9a9dc4",
        "akzent": "#8b7cff", "auf-akzent": "#0f1020", "gruen": "#3ddc97", "gelb": "#f0c23a", "live": "#ff4d6a", "fehler": "#ff6b6b",
        "r-karte": "16px", "r-flaeche": "14px", "r-pille": "20px", "r-knopf": "12px", "r-feld": "10px"}
for name, wert in SOLL.items():
    pruefe(f"Design-Wert --{name} = {wert}", w.get(name, "").lower() == wert, w.get(name))
pruefe("--auf-live (Text auf der Live-Fläche) ist festgelegt", re.fullmatch(r"#[0-9a-f]{6}", w.get("auf-live", "").lower()) is not None, w.get("auf-live"))

PAARE = [("text", "bg"), ("text", "flaeche"), ("gedimmt", "bg"), ("gedimmt", "flaeche"), ("auf-akzent", "akzent"),
         ("akzent", "flaeche"), ("auf-live", "live"), ("gelb", "flaeche"), ("fehler", "flaeche"), ("gruen", "flaeche")]
for a, b in PAARE:
    if a in w and b in w and w[a].startswith("#") and w[b].startswith("#"):
        k = kontrast(w[a], w[b]); pruefe(f"Kontrast {a} auf {b} mindestens 4,5:1 ({k:.1f})", k >= 4.5, f"{k:.2f}")
    else:
        pruefe(f"Kontrast {a} auf {b} prüfbar", False, "Wert fehlt")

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
# Feste Farbwerte nur in :root und in den Plattform-Vorschauen (.vorschau*, .twitch-code), sonst über Variablen
ohne_root = css.replace(re.search(r":root\s*\{.*?\}", css, re.S).group(0), "")
feste = []
for sel, koerper in re.findall(r"([^{}]+)\{([^{}]*)\}", ohne_root):
    sel = sel.strip()
    if sel.startswith("@") or all(t.strip().startswith((".vorschau", ".twitch-code")) for t in sel.split(",")): continue
    for f in re.findall(r"#[0-9a-fA-F]{3,8}\b|rgba?\(", koerper): feste.append(f"{sel.splitlines()[-1].strip()}: {f}")
pruefe("keine festen Farbwerte außerhalb von :root und den Vorschauen", not feste, feste)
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
