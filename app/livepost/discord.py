"""Discord über einen Webhook (Kanal → Bearbeiten → Integrationen → Webhooks). Kein Bot, kein Server nötig.

Nachricht = Text der Vorlage, optional mit Rollen-Ping und Bild als Anhang – oder (ab 0.12.0) als Embed-Nachricht,
ab 0.13.0 frei gestaltbar (Absender, Text, bis zu 10 Embeds, Link-Buttons; siehe nachricht_bauen). Der Ping steht immer ganz vorn im Text.
allowed_mentions erlaubt nur genau die eingestellte Rolle – nie @everyone, @here oder Nutzer.
Nach dem Stream-Ende kann die App die Nachricht ändern (aendern, PATCH …/messages/<id>) – ohne Ping.
"""
import datetime, json, re, time
from . import netz

HOOK_ANFANG = ("https://discord.com/api/webhooks/", "https://discordapp.com/api/webhooks/",
               "https://ptb.discord.com/api/webhooks/", "https://canary.discord.com/api/webhooks/")
MAX_BILD = 10 * 1024 * 1024
FARBE = 0x65E1CD          # Mint wie die App (--akzent dunkel, 0.14.0; bis 0.13.0 Violett)
FARBE_ENDE = 0x80848E     # Grau: Stream vorbei
ARTNAME = {"live": "Live-Start", "video": "Neues Video", "short": "Neuer Short", "premiere": "Premiere"}

# ---------- Embed-Nachrichten (0.13.0): frei gestaltbar, alles was ein Webhook kann ----------
# Gespeichert wird eine Vorlage („Design“) mit Platzhaltern; nachricht_bauen füllt sie beim Senden.
QUELLEN = ("keins", "eigenes", "vorschaubild", "url")   # Bildplätze: kein Bild, eigenes hochgeladenes Bild, Vorschaubild des Videos, Adresse
MAX_EMBEDS, MAX_FELDER, MAX_KNOEPFE, MAX_GESAMT = 10, 25, 5, 6000
GRENZE = {"title": 256, "description": 4096, "author": 256, "footer": 2048, "field_name": 256, "field_value": 1024, "label": 80, "username": 80, "content": 2000}
_FARBE_RE = re.compile(r"^#[0-9a-fA-F]{6}$")

def _bild(q="keins", url=""): return {"quelle": q, "url": url}
def _embed_leer():
    return {"farbe": "#65e1cd", "autor": {"name": "", "url": "", "bild": _bild()}, "titel": "", "url": "", "beschreibung": "", "felder": [],
            "vorschaubild": _bild(), "bild": _bild(), "fuss": {"text": "", "bild": _bild()}, "zeitstempel": False}

def standard(art="live"):
    """Startwert je Meldung = die Karte aus 0.12.0."""
    e = _embed_leer(); e.update(titel="{titel}", url="{link}", beschreibung="{text}", zeitstempel=True)
    if art == "live":
        e.update(felder=[{"name": "Kategorie", "wert": "{spiel}", "inline": True}], bild=_bild("eigenes"), fuss={"text": "Live auf {plattform}", "bild": _bild()})
    else:
        e.update(bild=_bild("vorschaubild"), fuss={"text": ARTNAME.get(art, ""), "bild": _bild()})
    return {"inhalt": "", "name": "", "avatar": "", "embeds": [e], "knoepfe": []}

def standard_ende(live):
    """Startwert „Nach dem Stream“: Kopie des Live-Designs, grau, Fußzeile „Stream beendet“, ohne Buttons."""
    n = json.loads(json.dumps(nachricht_pruefen(live or standard("live"))))
    for e in n["embeds"]: e["farbe"] = "#80848e"; e["fuss"]["text"] = "Stream beendet"
    n["knoepfe"] = []
    return n

def _text(x, laenge=6000):
    x = "" if x is None else str(x)
    if len(x) > laenge: raise ValueError(f"Ein Text im Embed-Design ist zu lang (höchstens {laenge} Zeichen).")
    return x

def _bild_pruefen(b):
    b = b if isinstance(b, dict) else {}
    q = b.get("quelle") or "keins"
    if q not in QUELLEN: raise ValueError(f"Unbekannte Bildquelle „{q}“.")
    return {"quelle": q, "url": _text(b.get("url"), 2000)}

def nachricht_pruefen(n):
    """Design prüfen und vollständig machen (fehlende Teile mit Standardwerten). Wirft ValueError."""
    if not isinstance(n, dict): raise ValueError("Embed-Design fehlt oder ist kaputt.")
    embeds = n.get("embeds") or []
    if not isinstance(embeds, list) or len(embeds) > MAX_EMBEDS: raise ValueError(f"Höchstens {MAX_EMBEDS} Embeds je Nachricht.")
    knoepfe = n.get("knoepfe") or []
    if not isinstance(knoepfe, list) or len(knoepfe) > MAX_KNOEPFE: raise ValueError(f"Höchstens {MAX_KNOEPFE} Link-Buttons je Nachricht.")
    aus = {"inhalt": _text(n.get("inhalt"), 2000), "name": _text(n.get("name"), 200), "avatar": _text(n.get("avatar"), 2000), "embeds": [], "knoepfe": []}
    for e in embeds:
        e = e if isinstance(e, dict) else {}
        felder = e.get("felder") or []
        if not isinstance(felder, list) or len(felder) > MAX_FELDER: raise ValueError(f"Höchstens {MAX_FELDER} Felder je Embed.")
        farbe = str(e.get("farbe") or "")
        if farbe and not _FARBE_RE.match(farbe): raise ValueError(f"Farbe „{farbe}“ ist keine Farbe wie #65e1cd.")
        a = e.get("autor") if isinstance(e.get("autor"), dict) else {}
        f = e.get("fuss") if isinstance(e.get("fuss"), dict) else {}
        aus["embeds"].append({"farbe": farbe, "autor": {"name": _text(a.get("name"), 1000), "url": _text(a.get("url"), 2000), "bild": _bild_pruefen(a.get("bild"))},
            "titel": _text(e.get("titel"), 1000), "url": _text(e.get("url"), 2000), "beschreibung": _text(e.get("beschreibung")),
            "felder": [{"name": _text((x or {}).get("name"), 1000), "wert": _text((x or {}).get("wert"), 2000), "inline": bool((x or {}).get("inline"))} for x in felder],
            "vorschaubild": _bild_pruefen(e.get("vorschaubild")), "bild": _bild_pruefen(e.get("bild")),
            "fuss": {"text": _text(f.get("text"), 3000), "bild": _bild_pruefen(f.get("bild"))}, "zeitstempel": bool(e.get("zeitstempel"))})
    for k in knoepfe:
        k = k if isinstance(k, dict) else {}
        aus["knoepfe"].append({"text": _text(k.get("text"), 200), "url": _text(k.get("url"), 2000)})
    return aus

def nutzt_eigenes(n):
    """Kommt das eigene (hochgeladene) Bild irgendwo im Design vor? Nur dann wird es mitgeschickt."""
    try: n = nachricht_pruefen(n)
    except ValueError: return False
    return any(b["quelle"] == "eigenes" for e in n["embeds"] for b in (e["autor"]["bild"], e["vorschaubild"], e["bild"], e["fuss"]["bild"]))

def _fuellen(vorlage, w):
    """Platzhalter füllen. Stehen Platzhalter drin und sind alle leer, bleibt das Feld leer (z. B. „Live auf {plattform}“ ohne Plattform)."""
    from . import vorlagen
    t = str(vorlage or "")
    namen = [x for x in re.findall(r"\{(\w+)\}", t) if x in w]
    if namen and not any(w.get(x) for x in namen): return ""
    return vorlagen.fuellen(t, w)[0]

def _adresse(x):
    x = (x or "").strip()
    return x if re.match(r"^https?://[^\s]+$", x) else None

def nachricht_bauen(n, w, art="live", bild_name=None, vorschaubild_url=None, anhang_url=None, vorschau=False):
    """Design n mit Werten w (inkl. „text“ = gewählte Textvariante) füllen → Teile für Discord.
    Bildquellen: eigenes → attachment://bild_name (beim Ändern: anhang_url), vorschaubild → vorschaubild_url.
    vorschau=True: Bildplätze als Marken „lp:eigenes“/„lp:vorschaubild“ (die Oberfläche zeigt eigenes Bild bzw. Beispielbild).
    Rückgabe {"inhalt", "username", "avatar_url", "embeds", "components", "hinweise"}."""
    n = nachricht_pruefen(n); hinweise = []
    def kurz(wert, grenze, was):
        if len(wert) > grenze: hinweise.append(f"{was} zu lang ({len(wert)} von {grenze} Zeichen) – wird gekürzt."); return wert[:grenze]
        return wert
    def adr(vorlage, was):
        roh = _fuellen(vorlage, w)
        if not roh: return None
        a = _adresse(roh)
        if not a: hinweise.append(f"{was}: „{roh[:60]}“ ist keine gültige Adresse (http/https) – fällt weg.")
        return a
    def bild(b, was):
        q = b["quelle"]
        if q == "eigenes": return "lp:eigenes" if vorschau else ("attachment://" + bild_name if bild_name else anhang_url or None)
        if q == "vorschaubild": return "lp:vorschaubild" if vorschau else vorschaubild_url
        if q == "url": return adr(b["url"], was)
        return None
    embeds = []
    for i, e in enumerate(n["embeds"], 1):
        z = f"Embed {i}: " if len(n["embeds"]) > 1 else ""
        k = {}
        an = kurz(_fuellen(e["autor"]["name"], w), GRENZE["author"], z + "Autor")
        if an:
            k["author"] = {"name": an}
            u = adr(e["autor"]["url"], z + "Autor-Link"); b = bild(e["autor"]["bild"], z + "Autor-Bild")
            if u: k["author"]["url"] = u
            if b: k["author"]["icon_url"] = b
        t = kurz(_fuellen(e["titel"], w), GRENZE["title"], z + "Titel")
        if t: k["title"] = t
        u = adr(e["url"], z + "Titel-Link")
        if u and t: k["url"] = u
        d = kurz(_fuellen(e["beschreibung"], w), GRENZE["description"], z + "Beschreibung")
        if d: k["description"] = d
        felder = []
        for f in e["felder"]:
            wert = _fuellen(f["wert"], w)
            if not wert.strip(): continue
            name = _fuellen(f["name"], w).strip() or "\u200b"
            felder.append({"name": kurz(name, GRENZE["field_name"], z + "Feldname"), "value": kurz(wert, GRENZE["field_value"], z + "Feldwert"), "inline": f["inline"]})
        if felder: k["fields"] = felder
        b = bild(e["vorschaubild"], z + "Vorschaubild")
        if b: k["thumbnail"] = {"url": b}
        b = bild(e["bild"], z + "Bild")
        if b: k["image"] = {"url": b}
        ft = kurz(_fuellen(e["fuss"]["text"], w), GRENZE["footer"], z + "Fußzeile")
        if ft:
            k["footer"] = {"text": ft}
            b = bild(e["fuss"]["bild"], z + "Fußzeilen-Bild")
            if b: k["footer"]["icon_url"] = b
        if not k: continue                                   # leeres Embed fällt weg
        if e["farbe"]: k["color"] = int(e["farbe"][1:], 16)
        if e["zeitstempel"]: k["timestamp"] = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        embeds.append(k)
    # Zusammen höchstens 6000 Zeichen (Titel, Beschreibung, Felder, Fußzeile, Autor aller Embeds)
    def summe(): return sum(len(k.get("title", "")) + len(k.get("description", "")) + len((k.get("footer") or {}).get("text", "")) + len((k.get("author") or {}).get("name", ""))
                            + sum(len(f["name"]) + len(f["value"]) for f in k.get("fields", [])) for k in embeds)
    if summe() > MAX_GESAMT:
        hinweise.append(f"Alle Embeds zusammen über {MAX_GESAMT} Zeichen – Beschreibungen werden von hinten gekürzt.")
        for k in reversed(embeds):
            zu = summe() - MAX_GESAMT
            if zu <= 0: break
            if k.get("description"): k["description"] = k["description"][:max(0, len(k["description"]) - zu)] or "\u200b"
    knoepfe = []
    for i, kn in enumerate(n["knoepfe"], 1):
        text = kurz(_fuellen(kn["text"], w).strip(), GRENZE["label"], f"Button {i}"); u = adr(kn["url"], f"Button {i}")
        if text and u: knoepfe.append({"type": 2, "style": 5, "label": text, "url": u})
        elif text or kn["url"]: hinweise.append(f"Button {i}: braucht Beschriftung und gültige Adresse – fällt weg.")
    return {"inhalt": kurz(_fuellen(n["inhalt"], w), GRENZE["content"] - 30, "Text über den Embeds"),
            "username": _fuellen(n["name"], w)[:GRENZE["username"]], "avatar_url": adr(n["avatar"], "Absender-Bild") or "",
            "embeds": embeds, "components": [{"type": 1, "components": knoepfe}] if knoepfe else [], "hinweise": hinweise}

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

def senden(hook, text, rolle="", bild=None, nachricht=None, info=None):
    """bild = (dateiname, bytes, typ) oder None. nachricht = Ergebnis von nachricht_bauen (Embed-Nachricht; der Vorlagen-Text steckt dann über {text} darin).
    info (dict) bekommt „anhang_url“ (Adresse des hochgeladenen Bildes, fürs spätere Ändern). Rückgabe Nachrichten-ID. Wirft netz.Unklar oder RuntimeError."""
    hook = adresse_pruefen(hook); rolle = rolle_pruefen(rolle)
    if nachricht: inhalt = "\n".join(x for x in ((f"<@&{rolle}>" if rolle else ""), nachricht.get("inhalt") or "") if x)
    else: inhalt = (f"<@&{rolle}>\n" if rolle else "") + text
    if len(inhalt) > 2000: raise RuntimeError(f"Text zu lang für Discord ({len(inhalt)} von 2000 Zeichen).")
    nutz = {"content": inhalt, "allowed_mentions": {"parse": [], "roles": [rolle] if rolle else []}}
    zusatz = ""
    if nachricht:
        if not nachricht.get("embeds") and not inhalt: raise RuntimeError("Die Embed-Nachricht ist leer (alle Felder leer?).")
        nutz["embeds"] = nachricht.get("embeds") or []
        if nachricht.get("username"): nutz["username"] = nachricht["username"]
        if nachricht.get("avatar_url"): nutz["avatar_url"] = nachricht["avatar_url"]
        if nachricht.get("components"): nutz["components"] = nachricht["components"]; zusatz = "&with_components=true"   # Link-Buttons
    if bild:
        name, roh, typ = bild
        if len(roh) > MAX_BILD: raise RuntimeError("Bild für Discord ist größer als 10 MB.")
        nutz["attachments"] = [{"id": 0, "filename": name}]
        daten, ct = netz.mehrteilig({"payload_json": json.dumps(nutz)}, [("files[0]", name, roh, typ)])
    else:
        daten, ct = json.dumps(nutz).encode(), "application/json"
    for _ in range(4):
        s, a, kopf = netz.anfrage(hook + "?wait=true" + zusatz, "POST", daten, {"Content-Type": ct}, timeout=30)
        if s in (200, 201) and a.get("id"):
            if info is not None:
                try: info["anhang_url"] = ((a.get("attachments") or [{}])[0] or {}).get("url", "")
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

def aendern(hook, nachricht_id, text, nachricht=None):
    """Eine gesendete Nachricht ändern (Stream-Ende). Ohne Ping (allowed_mentions leer). Mit nachricht (nachricht_bauen):
    Text über den Embeds, Embeds und Link-Buttons neu. Bilder im Anhang bleiben (attachments wird nicht mitgeschickt)."""
    mid = str(nachricht_id or "").strip()
    if not mid.isdigit(): raise RuntimeError("Keine Discord-Nachricht zum Ändern bekannt.")
    url = adresse_pruefen(hook) + "/messages/" + mid
    if nachricht:
        nutz = {"content": (nachricht.get("inhalt") or "")[:2000], "allowed_mentions": {"parse": []}, "embeds": nachricht.get("embeds") or [],
                "components": nachricht.get("components") or []}
        url += "?with_components=true"
    else: nutz = {"content": str(text or "")[:2000], "allowed_mentions": {"parse": []}}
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
