"""Zugangsdaten in der Windows-Anmeldeinformationsverwaltung (über das Paket keyring).

Nie in Dateien, nie im Protokoll, nie an die Oberfläche: Die Oberfläche bekommt nur „vorhanden/fehlt“.
Jeder gelesene Wert wird dem Protokoll als „geheim“ gemeldet und dort verborgen, falls er in einem Fehlertext auftaucht.
"""
from . import pfade, protokoll

DIENST = pfade.NAME + (" (Test)" if pfade.TESTPROFIL else "")   # Testprofil: eigene Einträge, die echten bleiben unsichtbar
ALT_DIENST = pfade.ALT_NAME + (" (Test)" if pfade.TESTPROFIL else "")   # bis 0.13.0 (Umzug: umzug.py)
FELDER = {
    "obs": ("passwort",),
    "prism": ("passwort",),     # 0.17.0: PRISM Live Studio (obs-websocket)
    "streamlabs": ("token",),   # 0.17.0: Streamlabs Desktop, API-Token aus „Verbindungen zu Dritten“ (früher „Remote Control“)
    "discord": ("webhook",),
    "x": ("api_key", "api_secret", "access_token", "access_secret"),
    "facebook": ("page_id", "page_token"),
    "instagram": ("user_id", "token"),
    "twitch": ("access_token", "refresh_token"),
    "youtube": ("client_secret", "access_token", "refresh_token"),
    "kick": ("client_secret",),
}
PFLICHT = {"obs": (), "prism": (), "streamlabs": ("token",), "discord": ("webhook",), "x": FELDER["x"], "facebook": FELDER["facebook"], "instagram": FELDER["instagram"], "twitch": FELDER["twitch"],
          "youtube": ("client_secret", "refresh_token"), "kick": ("client_secret",)}   # OBS geht auch ohne Passwort (wenn in OBS ausgeschaltet)

class TresorFehler(RuntimeError): pass

def _kr():
    try:
        import keyring
        return keyring
    except ImportError:
        raise TresorFehler("Das Paket „keyring“ fehlt. Einmalig in der Eingabeaufforderung: pip install keyring")

def lesen(p):
    """dict mit allen Feldern von p (fehlende = ""). Nur für die Anfragen selbst, nie an die Oberfläche geben."""
    kr = _kr(); aus = {}
    for f in FELDER[p]:
        try: w = kr.get_password(DIENST, f"{p}.{f}") or ""
        except Exception as e: raise TresorFehler(f"Anmeldeinformationsverwaltung nicht lesbar: {e}")
        aus[f] = w
    protokoll.geheim_merken(*aus.values())
    return aus

def speichern(p, werte):
    """Nur übergebene, nicht leere Felder werden geschrieben (leeres Feld = alten Wert behalten)."""
    kr = _kr()
    for f in FELDER[p]:
        w = str(werte.get(f) or "").strip()
        if not w: continue
        try: kr.set_password(DIENST, f"{p}.{f}", w)
        except Exception as e: raise TresorFehler(f"Speichern in der Anmeldeinformationsverwaltung ging nicht: {e}")
        protokoll.geheim_merken(w)

def loeschen(p, nur=None):
    kr = _kr()
    for f in (nur or FELDER[p]):
        try: kr.delete_password(DIENST, f"{p}.{f}")
        except Exception: pass

# ---------- Discord-Kanäle (Ziele): je Ziel ein Webhook. Ziel „1“ = bisheriger Eintrag discord.webhook ----------
def _ziel_name(zid):
    zid = str(zid)
    if not zid.isdigit(): raise ValueError("Unbekannter Discord-Kanal.")
    return "discord.webhook" if zid == "1" else f"discord.webhook-{zid}"

def webhook_lesen(zid):
    try: w = _kr().get_password(DIENST, _ziel_name(zid)) or ""
    except TresorFehler: raise
    except ValueError: raise
    except Exception as e: raise TresorFehler(f"Anmeldeinformationsverwaltung nicht lesbar: {e}")
    protokoll.geheim_merken(w); return w

def webhook_speichern(zid, url):
    try: _kr().set_password(DIENST, _ziel_name(zid), url)
    except TresorFehler: raise
    except Exception as e: raise TresorFehler(f"Speichern in der Anmeldeinformationsverwaltung ging nicht: {e}")
    protokoll.geheim_merken(url)

def webhook_loeschen(zid):
    try: _kr().delete_password(DIENST, _ziel_name(zid))
    except Exception: pass

def webhook_da(zid):
    try: return bool(webhook_lesen(zid))
    except (TresorFehler, ValueError): return False

def stand(p):
    """{"da": alle Pflichtfelder vorhanden, "felder": {feld: True/False}} – ohne Werte."""
    try: w = lesen(p)
    except TresorFehler as e: return {"da": False, "felder": {f: False for f in FELDER[p]}, "fehler": str(e)}
    felder = {f: bool(w.get(f)) for f in FELDER[p]}
    return {"da": all(felder[f] for f in PFLICHT[p]), "felder": felder}

def vorhanden(p):
    return stand(p)["da"]
