"""Discord über einen Webhook (Kanal → Bearbeiten → Integrationen → Webhooks). Kein Bot, kein Server nötig.

Nachricht = Text der Vorlage, optional mit Rollen-Ping und Bild als Anhang – oder (ab 0.12.0) als Karte (Embed):
Titel mit Link, Vorlagen-Text, Kategorie, großes Bild, violette Leiste. Der Ping steht dann über der Karte (in einer Karte benachrichtigt er nicht).
allowed_mentions erlaubt nur genau die eingestellte Rolle – nie @everyone, @here oder Nutzer.
Nach dem Stream-Ende kann die App die Nachricht ändern (aendern, PATCH …/messages/<id>) – ohne Ping.
"""
import datetime, json, time
from . import netz

HOOK_ANFANG = ("https://discord.com/api/webhooks/", "https://discordapp.com/api/webhooks/",
               "https://ptb.discord.com/api/webhooks/", "https://canary.discord.com/api/webhooks/")
MAX_BILD = 10 * 1024 * 1024
FARBE = 0x8B7CFF          # Violett wie die App (--akzent)
FARBE_ENDE = 0x80848E     # Grau: Stream vorbei
ARTNAME = {"live": "Live-Start", "video": "Neues Video", "short": "Neuer Short", "premiere": "Premiere"}

def karte_bauen(w, text, art="live", bild_name=None, bild_url=None, ende=False):
    """Karte (Embed) aus den Platzhalter-Werten w und dem fertigen Text. bild_name = Datei im Anhang, bild_url = Bild-Adresse.
    Grenzen von Discord: Titel 256, Text 4096 Zeichen."""
    live = art == "live"
    titel = (w.get("titel") or "").strip() or (f"{w.get('kanal') or 'Stream'} ist live" if live else ARTNAME.get(art, "Neu"))
    k = {"title": titel[:256], "description": str(text or "")[:4096], "color": FARBE_ENDE if ende else FARBE}
    link = (w.get("link") or "").strip()
    if link.startswith(("https://", "http://")): k["url"] = link
    if live and (w.get("spiel") or "").strip(): k["fields"] = [{"name": "Kategorie", "value": w["spiel"].strip()[:1024], "inline": True}]
    if bild_name: k["image"] = {"url": "attachment://" + bild_name}
    elif bild_url: k["image"] = {"url": bild_url}
    fuss = ("Stream beendet" if ende else f"Live auf {w['plattform']}" if live and w.get("plattform") else ARTNAME.get(art, ""))
    if fuss: k["footer"] = {"text": fuss[:2048]}
    k["timestamp"] = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    return k

def dauer_text(sek):
    m = int(max(0, sek) // 60)
    if m < 1: return "unter einer Minute"
    if m < 60: return f"{m} Min."
    return f"{m // 60} Std." + (f" {m % 60} Min." if m % 60 else "")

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

def senden(hook, text, rolle="", bild=None, karte=None, info=None):
    """bild = (dateiname, bytes, typ) oder None. karte = Embed aus karte_bauen (Text steht dann darin, nicht im Nachrichtentext).
    info (dict) bekommt „bild_url“ (Adresse des Bildes in der Karte, fürs spätere Ändern). Rückgabe Nachrichten-ID. Wirft netz.Unklar oder RuntimeError."""
    hook = adresse_pruefen(hook); rolle = rolle_pruefen(rolle)
    if karte: inhalt = f"<@&{rolle}>" if rolle else ""
    else: inhalt = (f"<@&{rolle}>\n" if rolle else "") + text
    if len(inhalt) > 2000: raise RuntimeError(f"Text zu lang für Discord ({len(inhalt)} von 2000 Zeichen).")
    nutz = {"content": inhalt, "allowed_mentions": {"parse": [], "roles": [rolle] if rolle else []}}
    if karte: nutz["embeds"] = [karte]
    if bild:
        name, roh, typ = bild
        if len(roh) > MAX_BILD: raise RuntimeError("Bild für Discord ist größer als 10 MB.")
        nutz["attachments"] = [{"id": 0, "filename": name}]
        daten, ct = netz.mehrteilig({"payload_json": json.dumps(nutz)}, [("files[0]", name, roh, typ)])
    else:
        daten, ct = json.dumps(nutz).encode(), "application/json"
    for _ in range(4):
        s, a, kopf = netz.anfrage(hook + "?wait=true", "POST", daten, {"Content-Type": ct}, timeout=30)
        if s in (200, 201) and a.get("id"):
            if info is not None:
                try: info["bild_url"] = (a.get("embeds") or [{}])[0].get("image", {}).get("url", "")
                except (AttributeError, IndexError, TypeError): pass
            return str(a["id"])
        if s == 429:
            try: warte = float(a.get("retry_after") or kopf.get("Retry-After") or 2)
            except (TypeError, ValueError): warte = 2
            time.sleep(min(warte, 30) + 0.5); continue
        if s >= 500: raise netz.Unklar(f"Discord-Serverfehler {s} – bitte im Kanal nachsehen, ob die Nachricht da ist.")
        tipp = {401: " (Webhook ungültig)", 404: " (Webhook gelöscht?)", 413: " (Bild zu groß)"}.get(s, "")
        raise RuntimeError(f"Discord lehnt ab: Fehler {s}{tipp} – {a.get('message') or a}")
    raise RuntimeError("Discord: zu viele Anfragen hintereinander, später nochmal versuchen.")

def aendern(hook, nachricht_id, text, karte=None):
    """Eine gesendete Nachricht ändern (Stream-Ende). Ohne Ping (allowed_mentions leer). Mit karte: Text außerhalb leer, Karte neu.
    Bilder im Anhang bleiben (attachments wird nicht mitgeschickt)."""
    mid = str(nachricht_id or "").strip()
    if not mid.isdigit(): raise RuntimeError("Keine Discord-Nachricht zum Ändern bekannt.")
    url = adresse_pruefen(hook) + "/messages/" + mid
    nutz = {"content": "" if karte else str(text or "")[:2000], "allowed_mentions": {"parse": []}}
    if karte: nutz["embeds"] = [karte]
    for _ in range(3):
        s, a, kopf = netz.anfrage(url, "PATCH", json.dumps(nutz).encode(), {"Content-Type": "application/json"}, timeout=30)
        if s == 200: return mid
        if s == 429:
            try: warte = float(a.get("retry_after") or kopf.get("Retry-After") or 2)
            except (TypeError, ValueError): warte = 2
            time.sleep(min(warte, 30) + 0.5); continue
        if s == 404: raise RuntimeError("Die Discord-Nachricht gibt es nicht mehr (gelöscht?) oder der Webhook wurde gelöscht.")
        raise RuntimeError(f"Discord lehnt das Ändern ab: Fehler {s} – {a.get('message') or a}")
    raise RuntimeError("Discord: zu viele Anfragen hintereinander, Ändern nicht möglich.")
