"""Test-Attrappe: fängt ALLE Netzanfragen der App ab (urllib). Nichts geht wirklich hinaus.
Mitschrift: $LP_AUS/netz.log. Schalter (Dateien in $LP_AUS): discord-404, discord-500, discord-429, x-401, x-402, x-media-403, netz-weg
"""
import base64, email.message, hashlib, io, json, os, pathlib, threading, time, urllib.error, urllib.parse, urllib.request, webbrowser
AUS = pathlib.Path(os.environ.get("LP_AUS", "/tmp/lp-test/aus"))
_echt = urllib.request.urlopen

class Antwort(io.BytesIO):
    def __init__(self, daten, status=200, typ="application/json"):
        super().__init__(daten); self.status = status; self.headers = email.message.Message(); self.headers["Content-Type"] = typ
    def getcode(self): return self.status
def log(z):
    AUS.mkdir(parents=True, exist_ok=True)
    with open(AUS / "netz.log", "a", encoding="utf-8") as f: f.write(z + "\n")
def fehler(url, code, daten=b"{}"): return urllib.error.HTTPError(url, code, "Attrappe", email.message.Message(), io.BytesIO(daten))
def schalter(n): return (AUS / n).exists()

def _multipart(daten, kopf):
    """liefert (payload_json, [(dateiname, länge, anfang)])"""
    grenze = kopf.split("boundary=", 1)[1].encode()
    payload, dateien = None, []
    for teil in daten.split(b"--" + grenze):
        if b"\r\n\r\n" not in teil: continue
        k, inhalt = teil.split(b"\r\n\r\n", 1); inhalt = inhalt[:-2] if inhalt.endswith(b"\r\n") else inhalt
        if b'name="payload_json"' in k: payload = json.loads(inhalt)
        elif b"filename=" in k: dateien.append((k.split(b'filename="', 1)[1].split(b'"', 1)[0].decode(), len(inhalt), inhalt[:4]))
    return payload, dateien

def urlopen(req, *a, **k):
    url = getattr(req, "full_url", None) or str(req); methode = req.get_method() if hasattr(req, "get_method") else "GET"
    daten = getattr(req, "data", None) or b""; u = urllib.parse.urlsplit(url)
    if u.hostname in ("127.0.0.1", "localhost"): return _echt(req, *a, **k)
    if schalter("netz-weg"): log(f"NETZWEG {methode} {u.netloc}{u.path}"); raise urllib.error.URLError("Attrappe: keine Verbindung")
    auth = (req.get_header("Authorization") or "") if hasattr(req, "get_header") else ""
    if u.netloc in ("discord.com", "discordapp.com") and u.path.startswith("/api/webhooks/"):
        if methode == "GET":
            log("DISCORD GET hook")
            if schalter("discord-404"): raise fehler(url, 404, b'{"message": "Unknown Webhook", "code": 10015}')
            return Antwort(json.dumps({"id": "1", "name": "Live-Bot", "channel_id": "42", "guild_id": "7"}).encode())
        if methode == "PATCH":   # Nachricht ändern (0.12.0): …/webhooks/<id>/<token>/messages/<msg>
            log(f"DISCORD PATCH hook={u.path.split('/')[3]} msg={u.path.rsplit('/', 1)[-1]} body={daten.decode()} comp={'with_components=true' in u.query}")
            if schalter("discord-404"): raise fehler(url, 404, b'{"message": "Unknown Message", "code": 10008}')
            return Antwort(json.dumps({"id": u.path.rsplit("/", 1)[-1], "channel_id": "42"}).encode())
        ct = req.get_header("Content-type") or ""
        payload = None
        if ct.startswith("multipart/"):
            payload, dateien = _multipart(daten, ct)
            log(f"DISCORD POST wait={'wait=true' in u.query} hook={u.path.split('/')[3]} multipart datei={dateien[0][0] if dateien else '-'} bytes={dateien[0][1] if dateien else 0} body={json.dumps(payload, ensure_ascii=False)} comp={'with_components=true' in u.query}")
        else:
            log(f"DISCORD POST wait={'wait=true' in u.query} hook={u.path.split('/')[3]} body={daten.decode()} comp={'with_components=true' in u.query}")
        if schalter("discord-404"): raise fehler(url, 404, b'{"message": "Unknown Webhook", "code": 10015}')
        if schalter("discord-500"): raise fehler(url, 500)
        if schalter("discord-429"):
            (AUS / "discord-429").unlink(); raise fehler(url, 429, b'{"message": "rate limited", "retry_after": 0.2}')
        if payload is None and daten:
            try: payload = json.loads(daten)
            except ValueError: payload = None
        eb = [{**k, "image": {"url": "https://cdn.discordapp.com/attachments/42/1/" + k["image"]["url"][13:]}} if (k.get("image") or {}).get("url", "").startswith("attachment://") else k
              for k in ((payload or {}).get("embeds") or [])]
        anh = [{"id": "1", "filename": dateien[0][0], "url": "https://cdn.discordapp.com/attachments/42/1/" + dateien[0][0]}] if ct.startswith("multipart/") and dateien else []
        return Antwort(json.dumps({"id": "777000111", "channel_id": "42", "embeds": eb, "attachments": anh}).encode())
    if u.netloc == "api.x.com":
        ok_auth = auth.startswith("OAuth ") and 'oauth_signature="' in auth
        if u.path == "/2/media/upload":
            d = json.loads(daten or b"{}"); roh = base64.b64decode(d.get("media", ""))
            log(f"X MEDIA bytes={len(roh)} kategorie={d.get('media_category')} auth={'ja' if ok_auth else 'nein'}")
            if schalter("x-media-403"): raise fehler(url, 403, b'{"title": "Forbidden", "detail": "Attrappe"}')
            return Antwort(json.dumps({"data": {"id": "m999"}}).encode())
        if u.path == "/2/users/me":
            log(f"X GET users/me auth={'ja' if ok_auth else 'nein'}")
            if schalter("x-401"): raise fehler(url, 401, b'{"title": "Unauthorized", "detail": "Attrappe"}')
            return Antwort(json.dumps({"data": {"id": "5", "username": "fxde84_test"}}).encode())
        if u.path == "/2/tweets" and methode == "POST":
            log(f"X POST tweets auth={'ja' if ok_auth else 'nein'} body={daten.decode()}")
            if schalter("x-402"): raise fehler(url, 402, b'{"title": "Payment Required", "detail": "Attrappe: kein Guthaben"}')
            return Antwort(json.dumps({"data": {"id": "1999", "text": "…"}}).encode(), 201)
    if u.netloc in ("id.twitch.tv", "api.twitch.tv"):
        return _twitch(url, u, methode, daten, req)
    if u.netloc in ("graph.facebook.com", "graph.instagram.com"):
        return _meta(url, u, methode, daten, req)
    if u.netloc == "i.ytimg.com":
        log(f"YTIMG GET {u.path}")
        if schalter("ytimg-404") or (u.path.endswith("maxresdefault.jpg") and schalter("ytimg-kein-maxres")): raise fehler(url, 404, b"")
        return Antwort(_jpeg(1280, 720), typ="image/jpeg")
    if u.netloc in ("oauth2.googleapis.com", "www.googleapis.com"):
        return _google(url, u, methode, daten, req)
    if u.netloc in ("id.kick.com", "api.kick.com"):
        return _kick(url, u, methode, daten, req)
    if u.netloc in ("api.github.com", "github.com"):
        return _github(url, u, methode)
    if u.hostname == "datenschutz.example.org":
        return _ds_seite(url, u, methode, req)
    log(f"GESPERRT {methode} {u.netloc}{u.path}")
    raise urllib.error.URLError("Attrappe: im Test gehen keine echten Anfragen hinaus")
# ---------- Meta (Facebook-Seite 5550, Instagram-Konto 1784) ----------
SEITEN = [{"id": "5550", "name": "FXDE84 Testseite", "access_token": "seite-GEHEIM-token-5550-abcdefgh", "instagram_business_account": {"id": "1784", "username": "fxde84_ig"}},
          {"id": "5551", "name": "Andere Seite", "access_token": "seite-GEHEIM-token-5551-abcdefgh"}]
def _felder(daten, req):
    ct = req.get_header("Content-type") or ""
    if ct.startswith("multipart/"):
        grenze = ct.split("boundary=", 1)[1].encode(); felder, dateien = {}, []
        for teil in daten.split(b"--" + grenze):
            if b"\r\n\r\n" not in teil: continue
            k, inhalt = teil.split(b"\r\n\r\n", 1); inhalt = inhalt[:-2] if inhalt.endswith(b"\r\n") else inhalt
            name = k.split(b'name="', 1)[1].split(b'"', 1)[0].decode()
            if b"filename=" in k: dateien.append((name, len(inhalt)))
            else: felder[name] = inhalt.decode()
        return felder, dateien
    return dict(urllib.parse.parse_qsl(daten.decode())) if daten else {}, []
def _merror(url, code, http=400, text="Attrappe"):
    return fehler(url, http, json.dumps({"error": {"message": text, "type": "OAuthException", "code": code}}).encode())
def _ok(d): return Antwort(json.dumps(d).encode())
def _meta(url, u, methode, daten, req):
    q = dict(urllib.parse.parse_qsl(u.query)); f, dateien = _felder(daten, req); tok = q.get("access_token") or f.get("access_token", "")
    sicht = {k: v for k, v in f.items() if k != "access_token"}
    teile = u.path.strip("/").split("/"); ig = u.netloc == "graph.instagram.com"
    log(f"META {methode} {u.netloc}/{'/'.join(teile)} felder={json.dumps(sicht, ensure_ascii=False, sort_keys=True)} dateien={dateien} token={'ja' if tok else 'nein'}")
    if schalter("meta-368") and methode == "POST": raise _merror(url, 368, 400, "temporarily blocked")
    if teile == ["me", "accounts"]:
        if schalter("meta-190"): raise _merror(url, 190, 400, "Invalid OAuth access token")
        return _ok({"data": SEITEN})
    if teile == ["5550"] and methode == "GET":
        if schalter("fb-190"): raise _merror(url, 190, 400, "Session has expired")
        return _ok({"id": "5550", "name": "FXDE84 Testseite"})
    if teile == ["5550", "photos"] and methode == "POST":
        if not dateien: raise _merror(url, 100, 400, "source fehlt")
        if f.get("published") == "false": return _ok({"id": "foto_hilf_1"})
        return _ok({"id": "foto_9", "post_id": "5550_99"})
    if teile == ["5550", "feed"] and methode == "POST": return _ok({"id": "5550_77"})
    if teile == ["foto_hilf_1"] and methode == "GET":
        return _ok({"images": [{"source": "https://scontent.attrappe/klein.jpg", "width": 320, "height": 320}, {"source": "https://scontent.attrappe/gross.jpg", "width": 1080, "height": 1080}]})
    if teile == ["foto_hilf_1"] and methode == "DELETE":
        if schalter("fb-delete-fehler"): raise _merror(url, 100, 400, "kann nicht löschen")
        return _ok({"success": True})
    if teile == ["1784"] and methode == "GET":
        if schalter("ig-190"): raise _merror(url, 190, 400, "Invalid token")
        return _ok({"id": "1784", "username": "fxde84_ig"})
    if teile == ["1784", "media"] and methode == "POST": return _ok({"id": "container_1"})
    if teile == ["container_1"] and methode == "GET":
        if schalter("ig-status-error"): return _ok({"status_code": "ERROR"})
        zaehler = AUS / "ig-status-zaehler"; n = int(zaehler.read_text()) if zaehler.exists() else 0; zaehler.write_text(str(n + 1))
        return _ok({"status_code": "IN_PROGRESS" if n % 2 == 0 else "FINISHED"})
    if teile == ["1784", "media_publish"] and methode == "POST":
        if schalter("ig-publish-400"): raise _merror(url, 36003, 400, "aspect ratio")
        return _ok({"id": "ig_medien_5"})
    log(f"GESPERRT META {methode} {u.netloc}{u.path}")
    raise _merror(url, 100, 400, "Attrappe kennt diesen Aufruf nicht")

# ---------- Twitch (Nutzer fxde84 / 424242, Client-ID TWITCH_CID) ----------
TWITCH_CID = "abcdefghijklmnopqrstuvwxyz0123"
def _tw_lesen(n, std):
    try: return json.loads((AUS / n).read_text())
    except (OSError, ValueError): return std
def _tw_schreiben(n, d): (AUS / n).write_text(json.dumps(d))
def _tw_neue_tokens():
    n = _tw_lesen("twitch-tokens.json", {}).get("n", 0) + 1
    t = {"n": n, "access": f"tw-access-GEHEIM-{n:04d}-abcdefgh", "refresh": f"tw-refresh-GEHEIM-{n:04d}-abcdefgh"}
    _tw_schreiben("twitch-tokens.json", t); (AUS / "twitch-token-abgelaufen").unlink(missing_ok=True); return t
def _tw_fehler(url, code, text): return fehler(url, code, json.dumps({"status": code, "message": text}).encode())
def _twitch(url, u, methode, daten, req):
    f = dict(urllib.parse.parse_qsl(daten.decode())) if daten and (req.get_header("Content-type") or "").startswith("application/x-www") else {}
    auth = (req.get_header("Authorization") or "") if hasattr(req, "get_header") else ""
    tok = _tw_lesen("twitch-tokens.json", {}); gueltig = auth.split(" ", 1)[-1] == tok.get("access") and not schalter("twitch-token-abgelaufen")
    log(f"TWITCH {methode} {u.netloc}{u.path}" + (f" grant={f.get('grant_type','')}" if f.get("grant_type") else "") + (" auth=gueltig" if gueltig else " auth=ungueltig" if auth else ""))
    if u.path == "/oauth2/device":
        if f.get("client_id") != TWITCH_CID: raise _tw_fehler(url, 400, "invalid client")
        (AUS / "twitch-wartet").write_text("1")
        return Antwort(json.dumps({"device_code": "geraet-1", "user_code": "ABCD-EFGH", "verification_uri": "https://www.twitch.tv/activate?device-code=ABCDEFGH",
                                   "expires_in": 1800, "interval": 1}).encode())
    if u.path == "/oauth2/token":
        if f.get("grant_type", "").endswith("device_code"):
            if (AUS / "twitch-wartet").exists(): (AUS / "twitch-wartet").unlink(); raise _tw_fehler(url, 400, "authorization_pending")
            t = _tw_neue_tokens(); return Antwort(json.dumps({"access_token": t["access"], "refresh_token": t["refresh"], "expires_in": 14400, "scope": [], "token_type": "bearer"}).encode())
        if f.get("grant_type") == "refresh_token":
            if schalter("twitch-refresh-kaputt") or f.get("refresh_token") != tok.get("refresh") or f.get("client_id") != TWITCH_CID or "client_secret" in f:
                raise _tw_fehler(url, 400, "Invalid refresh token")
            t = _tw_neue_tokens(); return Antwort(json.dumps({"access_token": t["access"], "refresh_token": t["refresh"], "expires_in": 14400, "scope": [], "token_type": "bearer"}).encode())
    if u.path == "/oauth2/validate":
        if not auth.startswith("OAuth ") or not gueltig: raise _tw_fehler(url, 401, "invalid access token")
        return Antwort(json.dumps({"client_id": TWITCH_CID, "login": "fxde84", "user_id": "424242", "scopes": [], "expires_in": 14000}).encode())
    if u.path == "/oauth2/revoke": log("TWITCH WIDERRUFEN"); return Antwort(b"")
    if u.netloc == "api.twitch.tv":
        if (req.get_header("Client-id") or "") != TWITCH_CID or not gueltig: raise _tw_fehler(url, 401, "Invalid OAuth token")
        q = dict(urllib.parse.parse_qsl(u.query))
        if u.path == "/helix/channels" and q.get("broadcaster_id") == "424242":
            return Antwort(json.dumps({"data": [{"broadcaster_id": "424242", "broadcaster_login": "fxde84", "broadcaster_name": "FXDE84",
                                                 "title": "Twitch-Titel aus der API", "game_name": "Software and Game Development"}]}).encode())
        if u.path == "/helix/streams" and q.get("user_id") == "424242":
            live = (AUS / "twitch-live").read_text() if (AUS / "twitch-live").exists() else None
            return Antwort(json.dumps({"data": [{"type": "live", "started_at": live, "title": "Twitch-Titel aus der API", "game_name": "Software and Game Development"}] if live else []}).encode())
        if u.path == "/helix/eventsub/subscriptions" and methode == "POST":
            d = json.loads(daten); sid = d.get("transport", {}).get("session_id")
            if d.get("transport", {}).get("method") != "websocket" or sid not in _tw_lesen("twitch-sitzungen.json", []): raise _tw_fehler(url, 400, "session does not exist")
            abos = _tw_lesen("twitch-abos.json", [])
            if any(a["session_id"] == sid and a["type"] == d["type"] for a in abos): raise _tw_fehler(url, 409, "subscription already exists")
            abos.append({"type": d["type"], "version": d.get("version"), "session_id": sid, "condition": d.get("condition")}); _tw_schreiben("twitch-abos.json", abos)
            return Antwort(json.dumps({"data": [{"id": f"abo-{len(abos)}", "status": "enabled", "type": d["type"], "cost": 0}], "total": len(abos), "total_cost": 0, "max_total_cost": 10}).encode(), 202)
    log(f"GESPERRT TWITCH {methode} {u.netloc}{u.path}")
    raise _tw_fehler(url, 404, "Attrappe kennt diesen Aufruf nicht")


# ---------- Google/YouTube (Kanal UCtest123 / @fxde84) ----------
YT_CID = "123456789012-abcdefghijklmnop.apps.googleusercontent.com"; YT_SECRET = "GOCSPX-GEHEIM-yt-secret"
YT_SCOPE = "https://www.googleapis.com/auth/youtube.readonly"
def _g_fehler(url, http, fehler, beschr=""): return fehler_(url, http, {"error": fehler, "error_description": beschr})
def fehler_(url, http, d): return fehler(url, http, json.dumps(d).encode())
def _g_api_fehler(url, http, grund, text): return fehler_(url, http, {"error": {"code": http, "message": text, "errors": [{"reason": grund, "message": text}]}})
def _google(url, u, methode, daten, req):
    f = dict(urllib.parse.parse_qsl(daten.decode())) if daten else {}
    auth = (req.get_header("Authorization") or "") if hasattr(req, "get_header") else ""
    tok = _tw_lesen("yt-tokens.json", {}); gueltig = auth == f"Bearer {tok.get('access')}" and not schalter("yt-token-abgelaufen")
    log(f"GOOGLE {methode} {u.netloc}{u.path}" + (f"?{u.query}" if u.query else "") + (f" grant={f.get('grant_type','')}" if f.get("grant_type") else "")
        + (f" scope={f.get('scope')}" if f.get("scope") else "") + (" auth=gueltig" if gueltig else " auth=ungueltig" if auth else ""))
    if u.path == "/token":
        if f.get("client_id") != YT_CID or f.get("client_secret") != YT_SECRET: raise _g_fehler(url, 401, "invalid_client", "Unauthorized")
        if f.get("grant_type") == "authorization_code":
            auf = json.loads((AUS / "yt-auth.json").read_text()) if (AUS / "yt-auth.json").exists() else {}
            pkce = base64.urlsafe_b64encode(hashlib.sha256(f.get("code_verifier", "").encode()).digest()).rstrip(b"=").decode()
            ok = (f.get("code") == "4/yt-code-GEHEIM" and f.get("redirect_uri") == auf.get("redirect_uri")
                  and auf.get("code_challenge_method") == "S256" and pkce == auf.get("code_challenge") and not schalter("yt-code-alt"))
            log(f"GOOGLE PKCE {'ok' if ok else 'FALSCH'}")
            if not ok: raise _g_fehler(url, 400, "invalid_grant", "Bad Request")
            n = tok.get("n", 0) + 1; t = {"n": n, "access": f"ya29-yt-access-GEHEIM-{n:04d}", "refresh": f"1//yt-refresh-GEHEIM-{n:04d}"}
            _tw_schreiben("yt-tokens.json", t); (AUS / "yt-token-abgelaufen").unlink(missing_ok=True)
            return Antwort(json.dumps({"access_token": t["access"], "refresh_token": t["refresh"], "expires_in": 3599, "scope": YT_SCOPE, "token_type": "Bearer"}).encode())
        if f.get("grant_type") == "refresh_token":
            if schalter("yt-refresh-kaputt") or f.get("refresh_token") != tok.get("refresh"): raise _g_fehler(url, 400, "invalid_grant", "Token has been expired or revoked.")
            n = tok.get("n", 0) + 1; tok.update(n=n, access=f"ya29-yt-access-GEHEIM-{n:04d}"); _tw_schreiben("yt-tokens.json", tok)
            (AUS / "yt-token-abgelaufen").unlink(missing_ok=True)
            return Antwort(json.dumps({"access_token": tok["access"], "expires_in": 3599, "scope": YT_SCOPE, "token_type": "Bearer"}).encode())
    if u.path == "/revoke": log("GOOGLE WIDERRUFEN"); return Antwort(b"{}")
    if u.netloc == "www.googleapis.com":
        if not gueltig: raise _g_api_fehler(url, 401, "authError", "Invalid Credentials")
        if schalter("yt-api-aus"): raise _g_api_fehler(url, 403, "accessNotConfigured", "YouTube Data API v3 has not been used in project 1 before or it is disabled.")
        q = dict(urllib.parse.parse_qsl(u.query))
        if u.path == "/youtube/v3/channels" and q.get("mine") == "true":
            return Antwort(json.dumps({"items": [{"id": "UCtest123", "snippet": {"title": "FXDE84", "customUrl": "@fxde84"}}]}).encode())
        if u.path == "/youtube/v3/playlistItems":
            pl = q.get("playlistId", ""); up = _tw_lesen("yt-uploads.json", {})
            art = "video" if pl.startswith("UULF") else "short" if pl.startswith("UUSH") else None
            if pl[4:] != "test123" or not art: raise _g_api_fehler(url, 404, "playlistNotFound", "The playlist identified with the request's playlistId parameter cannot be found.")
            if art == "short" and schalter("yt-keine-shorts-liste"): raise _g_api_fehler(url, 404, "playlistNotFound", "not found")
            liste = sorted(up.get(art, []), key=lambda v: v["published"], reverse=True)[:int(q.get("maxResults", 5))]
            return Antwort(json.dumps({"items": [{"contentDetails": {"videoId": v["id"], "videoPublishedAt": v["published"]}} for v in liste]}).encode())
        if u.path == "/youtube/v3/videos":
            up = _tw_lesen("yt-uploads.json", {}); alle = {v["id"]: v for art in ("video", "short") for v in up.get(art, [])}
            items = []
            for vid in q.get("id", "").split(","):
                v = alle.get(vid)
                if not v or v.get("geloescht"): continue
                it = {"id": vid, "snippet": {"title": v.get("titel", "Video " + vid), "description": v.get("beschreibung", ""), "publishedAt": v["published"],
                                             "liveBroadcastContent": v.get("lbc", "none")},
                      "status": {"privacyStatus": v.get("privacy", "public"), "uploadStatus": v.get("upload", "processed")}}
                if v.get("stream"): it["liveStreamingDetails"] = {"actualStartTime": v["published"]}
                if v.get("lsd") is not None: it["liveStreamingDetails"] = v["lsd"]   # Premiere: scheduled/actualStart/actualEndTime
                items.append(it)
            return Antwort(json.dumps({"items": items}).encode())
        if u.path == "/youtube/v3/liveBroadcasts":
            if schalter("yt-quota"): raise _g_api_fehler(url, 403, "quotaExceeded", "The request cannot be completed because you have exceeded your quota.")
            if q.get("broadcastStatus") != "active" or q.get("broadcastType") != "all" or "mine" in q: raise _g_api_fehler(url, 400, "incompatibleParameters", "Attrappe: falsche Parameter")
            l = _tw_lesen("yt-live.json", None)
            items = [{"id": "vid123", "snippet": {"title": l.get("titel", "YouTube-Titel aus der API"), "actualStartTime": l["start"]},
                      "status": {"lifeCycleStatus": "live", "privacyStatus": "private" if l.get("privat") else "public"}}] if l else []
            return Antwort(json.dumps({"items": items}).encode())
    log(f"GESPERRT GOOGLE {methode} {u.netloc}{u.path}")
    raise _g_api_fehler(url, 404, "notFound", "Attrappe kennt diesen Aufruf nicht")

_JPEG = {}
def _jpeg(b, h):
    if (b, h) not in _JPEG:
        try:
            from PIL import Image
            import random
            bild = Image.new("RGB", (b, h)); px = bild.load(); r = random.Random(7)
            for x in range(0, b, 8):
                for y in range(0, h, 8): px[x, y] = (r.randrange(256), r.randrange(256), r.randrange(256))
            puffer = io.BytesIO(); bild.save(puffer, "JPEG", quality=90); _JPEG[(b, h)] = puffer.getvalue()
        except Exception:
            _JPEG[(b, h)] = b"\xff\xd8\xff\xe0" + b"0" * 6000
    return _JPEG[(b, h)]

# ---------- Kick (Kanal fxde84 / 99887766) ----------
KICK_CID = "01KICKTESTCLIENT00000001"; KICK_SECRET = "kick-GEHEIM-secret-abcdefgh"
def _kick(url, u, methode, daten, req):
    f = dict(urllib.parse.parse_qsl(daten.decode())) if daten else {}
    auth = (req.get_header("Authorization") or "") if hasattr(req, "get_header") else ""
    tok = _tw_lesen("kick-tokens.json", {}); gueltig = auth == f"Bearer {tok.get('access')}" and not schalter("kick-token-abgelaufen")
    log(f"KICK {methode} {u.netloc}{u.path}" + (f"?{u.query}" if u.query else "") + (f" grant={f.get('grant_type','')}" if f.get("grant_type") else "")
        + (" auth=gueltig" if gueltig else " auth=ungueltig" if auth else ""))
    if u.netloc == "id.kick.com" and u.path == "/oauth/token" and methode == "POST":
        if f.get("grant_type") != "client_credentials" or f.get("client_id") != KICK_CID or f.get("client_secret") != KICK_SECRET:
            raise fehler_(url, 401, {"error": "invalid_client", "error_description": "client authentication failed"})
        n = tok.get("n", 0) + 1; t = {"n": n, "access": f"kick-app-GEHEIM-{n:04d}"}; _tw_schreiben("kick-tokens.json", t)
        (AUS / "kick-token-abgelaufen").unlink(missing_ok=True)
        return Antwort(json.dumps({"access_token": t["access"], "token_type": "Bearer", "expires_in": 7200}).encode())
    if u.netloc == "api.kick.com" and u.path == "/public/v1/channels" and methode == "GET":
        if not gueltig: raise fehler_(url, 401, {"data": {}, "message": "Unauthorized"})
        if schalter("kick-429"): raise fehler_(url, 429, {"data": {}, "message": "Too Many Requests"})
        q = dict(urllib.parse.parse_qsl(u.query))
        if q.get("slug") != "fxde84": return Antwort(json.dumps({"data": [], "message": "OK"}).encode())
        l = _tw_lesen("kick-live.json", None)
        return Antwort(json.dumps({"data": [{"broadcaster_user_id": 99887766, "slug": "fxde84", "stream_title": "Kick-Titel aus der API",
                                             "category": {"id": 15, "name": "Just Chatting"}, "channel_description": "",
                                             "stream": {"is_live": bool(l), "start_time": l["start"] if l else "0001-01-01T00:00:00Z", "viewer_count": 3,
                                                        "key": "", "url": "", "language": "de", "is_mature": False, "custom_tags": []}}], "message": "OK"}).encode())
    log(f"GESPERRT KICK {methode} {u.netloc}{u.path}")
    raise fehler_(url, 404, {"message": "Attrappe kennt diesen Aufruf nicht"})

# ---------- Veröffentlichte Datenschutz-Seite (Tutorial, Kontrollpunkt datenschutz:pruefen) ----------
# Seiten in $LP_AUS/ds-seiten.json: {"/pfad": {"status": 200, "html": "…", "location": "…"}}. Unbekannter Pfad = 404.
def _ds_seite(url, u, methode, req):
    log(f"DSSEITE {methode} {u.path} cookie={'ja' if req.get_header('Cookie') else 'nein'} auth={'ja' if req.get_header('Authorization') else 'nein'}")
    try: seiten = json.loads((AUS / "ds-seiten.json").read_text(encoding="utf-8"))
    except (OSError, ValueError): seiten = {}
    s = seiten.get(u.path)
    if not s: raise fehler(url, 404, b"Not Found")
    if s.get("location"):
        m = email.message.Message(); m["Location"] = s["location"]
        raise urllib.error.HTTPError(url, s.get("status", 302), "Weiter", m, io.BytesIO(b""))
    if s.get("status", 200) != 200: raise fehler(url, s["status"], b"")
    return Antwort(s.get("html", "").encode("utf-8"), typ="text/html; charset=utf-8")

# ---------- GitHub Releases (Update-Suche) ----------
# Ohne $LP_AUS/gh-release.json antwortet releases/latest mit 404 (wie ein privates Repo ohne Release).
# gh-release.json = Antwort von releases/latest; Dateien zum Herunterladen liegen in $LP_AUS/gh-dateien/<name>.
# Schalter: gh-500 (Server-Fehler bei der Suche), gh-dl-404 (Download nicht gefunden)
def _github(url, u, methode):
    log(f"GITHUB {methode} {u.netloc}{u.path}")
    if u.netloc == "api.github.com" and u.path == "/repos/fxde84/fxde84-live-posting/releases/latest" and methode == "GET":
        if schalter("gh-500"): raise fehler(url, 500, b'{"message": "Server Error"}')
        f = AUS / "gh-release.json"
        if not f.is_file(): raise fehler(url, 404, b'{"message": "Not Found", "status": "404"}')
        return Antwort(f.read_bytes())
    if u.netloc == "github.com" and u.path.startswith("/fxde84/fxde84-live-posting/releases/download/") and methode == "GET":
        d = AUS / "gh-dateien" / u.path.rsplit("/", 1)[1]
        if schalter("gh-dl-404") or not d.is_file(): raise fehler(url, 404, b"Not Found")
        a = Antwort(d.read_bytes(), typ="application/octet-stream"); a.headers["Content-Length"] = str(d.stat().st_size)
        return a
    log(f"GESPERRT GITHUB {methode} {u.netloc}{u.path}")
    raise urllib.error.URLError("Attrappe: unbekannte GitHub-Adresse")

urllib.request.urlopen = urlopen


# ---------- Browser (webbrowser.open): öffnet nichts; spielt bei der Google-Anmeldung den Rücksprung nach ----------
# Schalter: yt-browser-still (Nutzer tut nichts), yt-abgelehnt (Abbrechen), yt-falscher-state (fremde Antwort zuerst)
_direkt = urllib.request.build_opener(urllib.request.ProxyHandler({}))
def _browser(url, *a, **k):
    u = urllib.parse.urlsplit(url); log(f"BROWSER {u.netloc}{u.path}")
    if u.netloc == "accounts.google.com" and u.path == "/o/oauth2/v2/auth":
        q = dict(urllib.parse.parse_qsl(u.query)); (AUS / "yt-auth.json").write_text(json.dumps(q))
        log("GOOGLE AUTH " + " ".join(f"{k}={q.get(k, '')}" for k in ("scope", "code_challenge_method", "access_type", "prompt", "response_type")))
        if schalter("yt-browser-still") or q.get("client_id") != YT_CID: return True   # unbekannter Client: Google zeigt nur eine Fehlerseite
        def zurueck():
            time.sleep(0.4)
            def holen(par):
                try: r = _direkt.open(q["redirect_uri"] + "?" + urllib.parse.urlencode(par), timeout=30); return r.status, r.read().decode()
                except urllib.error.HTTPError as f: return f.code, f.read().decode()
            if schalter("yt-falscher-state"):
                st, t = holen({"code": "4/fremd-GEHEIM", "state": "fremd"}); (AUS / "yt-browser-fremd.html").write_text(f"{st}\n{t}")
            par = {"error": "access_denied", "state": q["state"]} if schalter("yt-abgelehnt") else {"code": "4/yt-code-GEHEIM", "scope": q.get("scope", ""), "state": q["state"]}
            st, t = holen(par); (AUS / "yt-browser.html").write_text(f"{st}\n{t}")
        threading.Thread(target=zurueck, daemon=True).start()
    return True
webbrowser.open = _browser
