"""X (Twitter) über die X API v2 mit OAuth 1.0a (eigene Entwickler-App, Rechte „Read and write“).

Kosten (pay-per-use, geprüft 24.11.2026): Post 0,015 $, Post mit Link 0,20 $; Guthaben kauft man in der X-Developer-Konsole.
Übernommen aus „FXDE84 Werkzeuge“ (social-melden.py): Signatur, Bild-Upload, Fehlertipps.
"""
import base64, hashlib, hmac, json, secrets, time, urllib.parse
from . import netz

X_URL = "https://api.x.com/2/tweets"
X_ICH = "https://api.x.com/2/users/me"
X_MEDIA_URL = "https://api.x.com/2/media/upload"
X_BILD_MAX = 5 * 1024 * 1024
TIPPS = {401: " (Schlüssel falsch oder ungültig?)", 402: " (kein Guthaben: console.x.com → Buy Credits)",
         403: " (Rechte? In der X-App „Read and write“ einstellen und danach Access Token und Secret NEU erzeugen)",
         413: " (Bild zu groß)", 429: " (zu viele Anfragen, später nochmal)"}

def _q(s): return urllib.parse.quote(str(s), safe="~")
def kopf(w, methode, url, query=None):
    o = {"oauth_consumer_key": w["api_key"], "oauth_nonce": secrets.token_hex(16), "oauth_signature_method": "HMAC-SHA1",
         "oauth_timestamp": str(int(time.time())), "oauth_token": w["access_token"], "oauth_version": "1.0"}
    alle = {**o, **(query or {})}
    basis = "&".join([methode, _q(url), _q("&".join(f"{_q(k)}={_q(v)}" for k, v in sorted(alle.items())))])
    schl = f"{_q(w['api_secret'])}&{_q(w['access_secret'])}"
    o["oauth_signature"] = base64.b64encode(hmac.new(schl.encode(), basis.encode(), hashlib.sha1).digest()).decode()
    return {"Authorization": "OAuth " + ", ".join(f'{_q(k)}="{_q(v)}"' for k, v in sorted(o.items()))}

def _fehler(s, a): return f"Fehler {s}{TIPPS.get(s, '')} – {a.get('detail') or a.get('title') or a}"

def testen(w):
    """Liest nur das eigene Konto (postet nichts; laut X-Preisliste kostet „User: Read“ etwa 1 Cent je Test)."""
    s, a, _ = netz.anfrage(X_ICH, kopf=kopf(w, "GET", X_ICH))
    if s == 200 and a.get("data"): return "angemeldet als @" + a["data"].get("username", "?")
    raise RuntimeError("X: " + _fehler(s, a))

def medien(w, roh):
    if len(roh) > X_BILD_MAX: raise RuntimeError("Bild für X ist größer als 5 MB.")
    s, a, _ = netz.anfrage(X_MEDIA_URL, "POST", json.dumps({"media": base64.b64encode(roh).decode(), "media_category": "tweet_image"}).encode(),
                           {**kopf(w, "POST", X_MEDIA_URL), "Content-Type": "application/json"}, timeout=60)
    mid = (a.get("data") or {}).get("id")
    if s in (200, 201) and mid: return str(mid)
    raise RuntimeError("X lehnt das Bild ab: " + _fehler(s, a))

def posten(w, text, bild=None):
    """bild = Bytes oder None. Lehnt X das Bild ab, wird NICHT ohne Bild gepostet. Rückgabe Post-ID."""
    nutz = {"text": text}
    if bild: nutz["media"] = {"media_ids": [medien(w, bild)]}
    s, a, _ = netz.anfrage(X_URL, "POST", json.dumps(nutz).encode(), {**kopf(w, "POST", X_URL), "Content-Type": "application/json"})
    if s in (200, 201) and (a.get("data") or {}).get("id"): return str(a["data"]["id"])
    raise RuntimeError("X lehnt ab: " + _fehler(s, a))
