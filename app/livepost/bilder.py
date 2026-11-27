"""Eigene Bilder je Plattform: liegen in den App-Daten unter bilder/, in den Einstellungen steht nur der Dateiname."""
import base64, binascii, hashlib, re
from . import pfade

TYPEN = {b"\x89PNG": ("png", "image/png"), b"\xff\xd8\xff": ("jpg", "image/jpeg"), b"GIF8": ("gif", "image/gif")}
MAX = {"x": 5 * 1024 * 1024, "discord": 10 * 1024 * 1024, "facebook": 10 * 1024 * 1024, "instagram": 8 * 1024 * 1024}

def masse(roh):
    """(breite, höhe) oder None – über Pillow, falls installiert."""
    try:
        import io
        from PIL import Image
        with Image.open(io.BytesIO(roh)) as b: return b.size
    except Exception: return None

def art(roh):
    for anfang, t in TYPEN.items():
        if roh.startswith(anfang): return t
    if roh[:4] == b"RIFF" and roh[8:12] == b"WEBP": return ("webp", "image/webp")
    return None

def speichern(p, daten_url):
    """data:-URL aus der Oberfläche -> Datei. Rückgabe Dateiname. Art richtet sich nach dem Inhalt, nicht nach dem Namen."""
    m = re.match(r"^data:[\w/+.-]*;base64,(.*)$", str(daten_url or ""), re.S)
    if not m: raise ValueError("Kein Bild übergeben.")
    try: roh = base64.b64decode(m.group(1), validate=True)
    except (binascii.Error, ValueError): raise ValueError("Bilddaten sind beschädigt.")
    a = art(roh)
    if not a: raise ValueError("Das ist kein Bild (erlaubt: PNG, JPEG, GIF, WEBP).")
    if len(roh) > MAX.get(p, 5 * 1024 * 1024): raise ValueError(f"Bild ist zu groß (höchstens {MAX[p] // 1024 // 1024} MB für {p}).")
    if p == "instagram":
        m = masse(roh)
        if m and not 0.8 <= m[0] / m[1] <= 1.91:
            raise ValueError(f"Instagram nimmt nur Seitenverhältnisse von 4:5 (hochkant) bis 1,91:1 (quer). Dieses Bild ist {m[0]} × {m[1]} – am sichersten quadratisch zuschneiden.")
        if a[0] in ("gif", "webp"): raise ValueError("Für Instagram bitte JPEG oder PNG nehmen.")
    pfade.BILDER.mkdir(parents=True, exist_ok=True)
    name = f"{p}-{hashlib.md5(roh).hexdigest()[:12]}.{a[0]}"
    ziel = pfade.BILDER / name
    if not ziel.exists(): ziel.write_bytes(roh)
    return name

def laden(name):
    """(dateiname, bytes, typ) oder None, wenn kein/fehlendes Bild."""
    if not name or "/" in name or "\\" in name or name.startswith("."): return None
    p = pfade.BILDER / name
    if not p.is_file(): return None
    roh = p.read_bytes(); a = art(roh)
    return (name, roh, a[1]) if a else None

def daten_url(name):
    b = laden(name)
    return f"data:{b[2]};base64," + base64.b64encode(b[1]).decode() if b else None
