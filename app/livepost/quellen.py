"""Titel/Kategorie aus allen angemeldeten Stream-Plattformen zusammenführen – für Vorschau, Trockenlauf und Posts.

Reihenfolge: zuerst die Plattform, deren Link {link} ist (Einrichtung → Dein Kanal), dann Twitch, YouTube, Kick.
Jeder Wert kommt von der ersten Plattform, die ihn liefert; was keine liefert, kommt aus „Nächster Stream“.
"""
from . import einstellungen, kick, twitch, youtube

MODULE = {"twitch": twitch, "youtube": youtube, "kick": kick}

def daten(frisch=False):
    haupt = einstellungen.lesen()["stream"].get("hauptlink") or "twitch"
    aus = {}
    for p in [haupt] + [q for q in MODULE if q != haupt]:
        if p not in MODULE: continue
        for k, v in MODULE[p].daten(frisch).items():
            if v and not aus.get(k): aus[k] = v
    return aus
