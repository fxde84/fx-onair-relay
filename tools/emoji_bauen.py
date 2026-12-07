"""Baut app/ui/emoji-de.json aus emojibase-data (deutsch) – einmalig, nicht Teil der App.

Aufruf:  python3 tools/emoji_bauen.py <emojibase-data/de/data.json> <emojibase-data/de/messages.json> app/ui/emoji-de.json
Paket holen: in einem leeren Ordner `npm pack emojibase-data@18` und entpacken. Lizenz: MIT (app/ui/LIZENZ-emojibase.txt).
Behält nur Emojis bis Version 15 (Windows stellt neuere teils nicht dar), ohne die Gruppe „Komponenten“ (Hautfarben-Bausteine),
und je Emoji nur die Hautfarben mit einem einzelnen Ton (5 Stück) – Paare mit gemischten Tönen entfallen.
"""
import json, sys

MAX_VERSION = 15.0
KOMPONENTEN = 2   # Gruppe „Komponenten“ in Emojibase

def bauen(daten, nachrichten):
    gruppen_alt = [g for g in sorted(nachrichten["groups"], key=lambda g: g["order"]) if g["order"] != KOMPONENTEN]
    neu = {g["order"]: i for i, g in enumerate(gruppen_alt)}
    emojis = []
    for e in sorted(daten, key=lambda e: e.get("order", 10**9)):
        if "group" not in e or e["group"] == KOMPONENTEN or e.get("version", 99) > MAX_VERSION: continue
        x = {"z": e["emoji"], "n": e["label"], "t": e.get("tags") or [], "g": neu[e["group"]]}
        toene = sorted((s for s in e.get("skins") or [] if isinstance(s.get("tone"), int) and s.get("version", 99) <= MAX_VERSION), key=lambda s: s["tone"])
        if len(toene) == 5: x["h"] = [s["emoji"] for s in toene]
        emojis.append(x)
    return {"quelle": "emojibase-data 18.0.0 (MIT, Miles Johnson)", "gruppen": [g["message"] for g in gruppen_alt], "emojis": emojis}

if __name__ == "__main__":
    daten, nachrichten, ziel = sys.argv[1:4]
    erg = bauen(json.load(open(daten, encoding="utf-8")), json.load(open(nachrichten, encoding="utf-8")))
    with open(ziel, "w", encoding="utf-8") as f: json.dump(erg, f, ensure_ascii=False, separators=(",", ":"))
    print(len(erg["emojis"]), "Emojis,", len(erg["gruppen"]), "Gruppen")
