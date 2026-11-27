"""Facebook-Seite und Instagram (professionelles Konto) über die Graph API von Meta.

Facebook: Beitrag auf der Seite – mit Bild als Foto-Beitrag (/photos), sonst Text-Beitrag mit Linkkarte (/feed).
Instagram: braucht IMMER ein Bild, und zwar als öffentliche Adresse. Weil die App keinen Server hat (Weg a):
  1. Bild unveröffentlicht auf die Facebook-Seite laden (published=false) – nirgends sichtbar,
  2. dessen Facebook-Bildadresse an Instagram geben (Container), warten bis fertig, veröffentlichen (media_publish),
  3. das Hilfsbild danach wieder löschen.
Zugänge: Seiten-ID + Seiten-Token (Facebook), Instagram-Konto-ID + Token (meist derselbe Seiten-Token).
Übernommen und erweitert aus „FXDE84 Werkzeuge“ (social-melden.py: ig_posten, fb_posten, Fehlertipps).
"""
import json, re, time, urllib.parse
from . import netz

FB = "https://graph.facebook.com"
IG_MAX_WARTEN = 60          # Sekunden, bis Instagram das Bild verarbeitet hat
IG_PAUSE = 2
TIPPS = {190: " (Token abgelaufen oder ungültig – im Einrichtungs-Assistenten neu eintragen)",
         10: " (Recht fehlt – pages_manage_posts bzw. instagram_content_publish beim Token angekreuzt?)",
         200: " (Recht fehlt – hat der Token Zugriff auf die Seite mit „Inhalte erstellen“?)",
         368: " (Meta bremst vorübergehend – später nochmal oder pausieren)",
         4: " (zu viele Anfragen – später nochmal)", 17: " (zu viele Anfragen – später nochmal)", 32: " (zu viele Anfragen – später nochmal)",
         613: " (zu viele Anfragen – später nochmal)", 9004: " (Instagram konnte das Bild nicht laden)",
         36003: " (Seitenverhältnis passt nicht – Instagram nimmt 4:5 bis 1,91:1, am sichersten quadratisch)",
         2207026: " (Bildformat wird nicht unterstützt – JPEG oder PNG nehmen)"}
URL = re.compile(r"https?://\S+")

def _q(s): return urllib.parse.quote(str(s), safe="")
def _fehler(s, a, wer):
    f = a.get("error") if isinstance(a.get("error"), dict) else {}
    code = f.get("code")
    return f"{wer}: Fehler {s}" + (f" / Code {code}" if code else "") + TIPPS.get(code, "") + (f" – {f.get('message')}" if f.get("message") else "")
def _form(d): return urllib.parse.urlencode(d).encode()
FORM = {"Content-Type": "application/x-www-form-urlencoded"}

def ig_basis(tok):
    """Instagram-Login-Token (IG…) -> graph.instagram.com, Seiten-/Systemnutzer-Token (EAA…) -> graph.facebook.com"""
    return "https://graph.instagram.com" if str(tok).startswith("IG") else FB

# ---------- Seiten finden (Einrichtung) ----------
def seiten_suchen(token):
    """Alle Seiten, auf die der Token Zugriff hat, mit Seiten-Token und verbundenem Instagram-Konto.
    Rückgabe [{id, name, token, ig_id, ig_name}] – die Tokens bleiben im Programm (api.py gibt sie nicht an die Oberfläche)."""
    token = str(token or "").strip()
    if len(token) < 20 or " " in token: raise ValueError("Das sieht nicht nach einem Meta-Token aus.")
    url = f"{FB}/me/accounts?fields=id,name,access_token,instagram_business_account%7Bid,username%7D&limit=100&access_token={_q(token)}"
    try: s, a, _ = netz.anfrage(url)
    except netz.Unklar as f: raise RuntimeError(f"Meta nicht erreichbar: {f}")
    if s != 200: raise RuntimeError(_fehler(s, a, "Meta"))
    aus = []
    for d in a.get("data") or []:
        ig = d.get("instagram_business_account") or {}
        if d.get("id") and d.get("access_token"):
            aus.append({"id": str(d["id"]), "name": d.get("name") or "?", "token": d["access_token"], "ig_id": str(ig.get("id") or ""), "ig_name": ig.get("username") or ""})
    return aus

# ---------- Facebook ----------
def fb_testen(z):
    s, a, _ = netz.anfrage(f"{FB}/{_q(z['page_id'])}?fields=name&access_token={_q(z['page_token'])}")
    if s == 200 and a.get("name"): return f"Seite „{a['name']}“"
    raise RuntimeError(_fehler(s, a, "Facebook"))

def fb_posten(z, text, bild=None):
    """bild = (name, bytes, typ) oder None. Rückgabe Beitrags-ID."""
    seite, tok = z["page_id"], z["page_token"]
    if bild:
        daten, ct = netz.mehrteilig({"caption": text, "published": "true", "access_token": tok}, [("source", bild[0], bild[1], bild[2])])
        s, a, _ = netz.anfrage(f"{FB}/{_q(seite)}/photos", "POST", daten, {"Content-Type": ct}, timeout=90)
        if s == 200 and (a.get("post_id") or a.get("id")): return str(a.get("post_id") or a["id"])
    else:
        d = {"message": text, "access_token": tok}
        m = URL.search(text)
        if m: d["link"] = m.group(0)            # Facebook baut daraus die Linkkarte
        s, a, _ = netz.anfrage(f"{FB}/{_q(seite)}/feed", "POST", _form(d), FORM)
        if s == 200 and a.get("id"): return str(a["id"])
    raise RuntimeError(_fehler(s, a, "Facebook"))

def hilfsbild_hochladen(z_fb, bild):
    """Bild unveröffentlicht auf die Seite laden. Rückgabe (foto_id, öffentliche Bildadresse)."""
    daten, ct = netz.mehrteilig({"published": "false", "access_token": z_fb["page_token"]}, [("source", bild[0], bild[1], bild[2])])
    try: s, a, _ = netz.anfrage(f"{FB}/{_q(z_fb['page_id'])}/photos", "POST", daten, {"Content-Type": ct}, timeout=90)
    except netz.Unklar as f: raise RuntimeError(f"Hilfsbild für Instagram: {f}")
    if s != 200 or not a.get("id"): raise RuntimeError(_fehler(s, a, "Hilfsbild für Instagram (Facebook)"))
    fid = str(a["id"])
    try: s, b, _ = netz.anfrage(f"{FB}/{_q(fid)}?fields=images&access_token={_q(z_fb['page_token'])}")
    except netz.Unklar as f: s, b = 0, {"error": {"message": str(f)}}
    bilder = sorted(b.get("images") or [], key=lambda i: i.get("width", 0) * i.get("height", 0), reverse=True) if s == 200 else []
    if not bilder or not bilder[0].get("source"):
        hilfsbild_loeschen(z_fb, fid)
        raise RuntimeError(_fehler(s, b, "Hilfsbild für Instagram: keine Bildadresse"))
    return fid, bilder[0]["source"]

def hilfsbild_loeschen(z_fb, fid):
    """True, wenn gelöscht. Fehler werden nicht geworfen (der Post ist dann trotzdem gut)."""
    try: s, a, _ = netz.anfrage(f"{FB}/{_q(fid)}?access_token={_q(z_fb['page_token'])}", "DELETE")
    except netz.Unklar: return False
    return s == 200 and (a.get("success") is True or a == {})

# ---------- Instagram ----------
def ig_testen(z):
    s, a, _ = netz.anfrage(f"{ig_basis(z['token'])}/{_q(z['user_id'])}?fields=username&access_token={_q(z['token'])}")
    if s == 200 and a.get("username"): return "Instagram-Konto @" + a["username"]
    raise RuntimeError(_fehler(s, a, "Instagram"))

def ig_posten(z, z_fb, text, bild, melden=None):
    """Instagram-Post über ein Hilfsbild auf der Facebook-Seite. melden(text) für Protokollzeilen. Rückgabe Medien-ID.
    Netzfehler beim Veröffentlichen -> netz.Unklar (vielleicht schon online); davor -> RuntimeError (sicher nichts gepostet)."""
    melden = melden or (lambda t: None)
    if not bild: raise RuntimeError("Instagram braucht ein Bild (Vorlagen → Instagram → Bild wählen).")
    if len(text) > 2200: raise RuntimeError(f"Text zu lang für Instagram ({len(text)} von 2200 Zeichen).")
    basis, uid, tok = ig_basis(z["token"]), z["user_id"], z["token"]
    fid, adresse = hilfsbild_hochladen(z_fb, bild)
    melden(f"Instagram: Hilfsbild unveröffentlicht auf der Facebook-Seite (Foto-ID {fid})")
    try:
        try:
            s, a, _ = netz.anfrage(f"{basis}/{_q(uid)}/media", "POST", _form({"image_url": adresse, "caption": text, "access_token": tok}), FORM, timeout=60)
        except netz.Unklar as f: raise RuntimeError(f"Instagram: {f} (noch nichts veröffentlicht)")
        cid = a.get("id")
        if s != 200 or not cid: raise RuntimeError(_fehler(s, a, "Instagram"))
        ende = time.time() + IG_MAX_WARTEN
        while True:
            try: s, st, _ = netz.anfrage(f"{basis}/{_q(cid)}?fields=status_code&access_token={_q(tok)}")
            except netz.Unklar: st = {}
            code = st.get("status_code")
            if code == "FINISHED": break
            if code in ("ERROR", "EXPIRED"): raise RuntimeError(f"Instagram konnte das Bild nicht verarbeiten ({code}) – Seitenverhältnis 4:5 bis 1,91:1?")
            if time.time() > ende: raise RuntimeError("Instagram hat das Bild nicht rechtzeitig verarbeitet (noch nichts veröffentlicht).")
            time.sleep(IG_PAUSE)
        s, a, _ = netz.anfrage(f"{basis}/{_q(uid)}/media_publish", "POST", _form({"creation_id": cid, "access_token": tok}), FORM, timeout=60)
        if s == 200 and a.get("id"): return str(a["id"])
        raise RuntimeError(_fehler(s, a, "Instagram"))
    finally:
        if hilfsbild_loeschen(z_fb, fid): melden("Instagram: Hilfsbild auf der Facebook-Seite wieder gelöscht")
        else: melden(f"⚠ Instagram: Hilfsbild (Foto-ID {fid}) ließ sich nicht löschen – es ist unveröffentlicht und für niemanden sichtbar.")
