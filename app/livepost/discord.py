"""Discord über einen Webhook (Kanal → Bearbeiten → Integrationen → Webhooks). Kein Bot, kein Server nötig.

Nachricht = Text der Vorlage, optional mit Rollen-Ping und Bild als Anhang.
allowed_mentions erlaubt nur genau die eingestellte Rolle – nie @everyone, @here oder Nutzer.
"""
import json, time
from . import netz

HOOK_ANFANG = ("https://discord.com/api/webhooks/", "https://discordapp.com/api/webhooks/",
               "https://ptb.discord.com/api/webhooks/", "https://canary.discord.com/api/webhooks/")
MAX_BILD = 10 * 1024 * 1024

def adresse_pruefen(url):
    url = (url or "").strip()
    if not url.startswith(HOOK_ANFANG) or len(url.split("/api/webhooks/", 1)[1].split("/")) < 2:
        raise ValueError("Das sieht nicht nach einer Discord-Webhook-Adresse aus (https://discord.com/api/webhooks/…).")
    return url.split("?")[0]

def rolle_pruefen(r):
    r = str(r or "").strip().replace("<@&", "").replace(">", "")
    if r and not r.isdigit(): raise ValueError("Die Rollen-ID besteht nur aus Ziffern (Rolle → Rechtsklick → „Rollen-ID kopieren“).")
    return r

def testen(hook):
    """Liest nur die Webhook-Daten (postet nichts). Rückgabe Text für die Anzeige."""
    s, a, _ = netz.anfrage(adresse_pruefen(hook))
    if s == 200 and a.get("id"): return f"Webhook „{a.get('name') or 'ohne Namen'}“ (Kanal-ID {a.get('channel_id', '?')})"
    if s in (401, 404): raise RuntimeError("Discord kennt diesen Webhook nicht (gelöscht oder Adresse falsch).")
    raise RuntimeError(f"Discord antwortet mit Fehler {s}: {a.get('message') or a}")

def senden(hook, text, rolle="", bild=None):
    """bild = (dateiname, bytes, typ) oder None. Rückgabe Nachrichten-ID. Wirft netz.Unklar oder RuntimeError."""
    hook = adresse_pruefen(hook); rolle = rolle_pruefen(rolle)
    inhalt = (f"<@&{rolle}>\n" if rolle else "") + text
    if len(inhalt) > 2000: raise RuntimeError(f"Text zu lang für Discord ({len(inhalt)} von 2000 Zeichen).")
    nutz = {"content": inhalt, "allowed_mentions": {"parse": [], "roles": [rolle] if rolle else []}}
    if bild:
        name, roh, typ = bild
        if len(roh) > MAX_BILD: raise RuntimeError("Bild für Discord ist größer als 10 MB.")
        nutz["attachments"] = [{"id": 0, "filename": name}]
        daten, ct = netz.mehrteilig({"payload_json": json.dumps(nutz)}, [("files[0]", name, roh, typ)])
    else:
        daten, ct = json.dumps(nutz).encode(), "application/json"
    for _ in range(4):
        s, a, kopf = netz.anfrage(hook + "?wait=true", "POST", daten, {"Content-Type": ct}, timeout=30)
        if s in (200, 201) and a.get("id"): return str(a["id"])
        if s == 429:
            try: warte = float(a.get("retry_after") or kopf.get("Retry-After") or 2)
            except (TypeError, ValueError): warte = 2
            time.sleep(min(warte, 30) + 0.5); continue
        if s >= 500: raise netz.Unklar(f"Discord-Serverfehler {s} – bitte im Kanal nachsehen, ob die Nachricht da ist.")
        tipp = {401: " (Webhook ungültig)", 404: " (Webhook gelöscht?)", 413: " (Bild zu groß)"}.get(s, "")
        raise RuntimeError(f"Discord lehnt ab: Fehler {s}{tipp} – {a.get('message') or a}")
    raise RuntimeError("Discord: zu viele Anfragen hintereinander, später nochmal versuchen.")
