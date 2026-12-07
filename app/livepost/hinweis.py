"""Windows-Benachrichtigung nach einer Post-Runde (0.12.0): eine Meldung je Runde, nicht je Plattform.

Wann: mindestens eine Plattform hat „Fehler“, „unklar“ oder ist eingeschaltet, kann aber nicht posten (z. B. kein Zugang)
– Einstellung „benachrichtigung.fehler“ (Standard an). Optional auch, wenn alles gepostet wurde („benachrichtigung.erfolg“).
Pause und „ausgeschaltet“ sind gewollt und lösen nichts aus.
Angezeigt wird über das Symbol neben der Uhr (tray.Tray.melden). Ohne Symbol: nur ein Hinweis im Protokoll.
"""
from . import einstellungen, pfade
from .einstellungen import NAMEN, PLATTFORMEN
from .protokoll import LOG

PROBLEM = {"fehler": "Fehler", "unklar": "unklar – bitte nachsehen", "ungeprueft": "Zugang nicht getestet", "ohne_zugang": "kein Zugang",
           "ohne_bild": "kein Bild", "ohne_facebook": "Facebook-Zugang fehlt", "ohne_ziel": "Discord-Kanal fehlt"}

zeigen = None   # start.py setzt Tray.melden(titel, text) -> bool; None = kein Symbol neben der Uhr

def bauen(was, posts, e=None):
    """(titel, text) oder None. was = z. B. „Live-Start“, posts = {plattform: ergebnis} nur dieser Runde."""
    e = e or einstellungen.lesen(); b = e.get("benachrichtigung") or {}
    reihe = [p for p in PLATTFORMEN if p in posts]
    probleme = [f"{NAMEN[p]}: {PROBLEM[posts[p].get('s')]}" for p in reihe if (posts[p] or {}).get("s") in PROBLEM]
    gut = [NAMEN[p] for p in reihe if (posts[p] or {}).get("s") == "ok"]
    zusatz = " (Testprofil)" if pfade.TESTPROFIL else ""
    if probleme and b.get("fehler", True):
        return f"{was}: bitte nachsehen{zusatz}", " · ".join(probleme) + (f" · gepostet: {', '.join(gut)}" if gut else "")
    if gut and not probleme and b.get("erfolg"):
        return f"{was}: gepostet{zusatz}", ", ".join(gut)
    return None

def runde(was, posts, e=None):
    """Nach einer Post-Runde aufrufen. Fehler hier dürfen das Posten nie stören."""
    try:
        m = bauen(was, posts, e)
        if not m: return False
        titel, text = m
        if zeigen and zeigen(titel, text): return True
        LOG.schreiben(f"Windows-Benachrichtigung nicht möglich (kein Symbol neben der Uhr): {titel} – {text}", "warn")
    except Exception as f:
        LOG.schreiben(f"Windows-Benachrichtigung ging nicht: {f}", "warn")
    return False
