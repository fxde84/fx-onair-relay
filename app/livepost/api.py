"""Schnittstelle für die Oberfläche: Jede öffentliche Methode ist aus JavaScript mit api('name', …) aufrufbar.
Zugangsdaten gehen nur hinein (zugang_speichern), nie heraus – die Oberfläche sieht nur „vorhanden/fehlt“.
"""
import os, re, threading, time, traceback, webbrowser
from . import ablauf as ablauf_mod, abfrager, autostart, bilder, kick, meta, quellen, twitch, verknuepfung, discord, einstellungen, obs, pfade, programme, protokoll, tresor, tutorial, updates, videos, vorlagen, x, youtube
from .einstellungen import NAMEN, PLATTFORMEN
from . import tray as tray_mod
from .protokoll import LOG, verlauf

AUFGABE = {"name": None, "start": None, "ende": None, "ok": None, "text": ""}   # text = Ergebnis bzw. Fehlermeldung für die Oberfläche
_aufgabe_lock = threading.Lock()
def aufgabe(name, f, *a):
    with _aufgabe_lock:
        if AUFGABE["name"] and AUFGABE["ende"] is None: return {"ok": False, "fehler": f"Es läuft noch: {AUFGABE['name']}"}
        AUFGABE.update(name=name, start=time.time(), ende=None, ok=None, text="")
    def lauf():
        ok, text = False, ""
        try:
            r = f(*a); ok = r is not False; text = r if isinstance(r, str) else ""
        except (RuntimeError, ValueError, tresor.TresorFehler, obs.ObsFehler) as e: LOG.schreiben(f"✖ {name}: {e}", "fehler"); text = str(e)
        except Exception as e: LOG.schreiben(f"✖ {name}: {e}\n{traceback.format_exc(limit=3)}", "fehler"); text = f"Unerwarteter Fehler: {e}"
        AUFGABE.update(ende=time.time(), ok=ok, text=protokoll.verbergen(text))
    threading.Thread(target=lauf, daemon=True).start()
    return {"ok": True}
def laeuft(): return bool(AUFGABE["name"]) and AUFGABE["ende"] is None

LINKS = {"x-konsole": "https://console.x.com", "x-doku-preise": "https://docs.x.com/x-api/getting-started/pricing",
         "discord-webhooks": "https://support.discord.com/hc/de/articles/228383668", "obs-download": "https://obsproject.com/de/download",
         "twitch-konsole": "https://dev.twitch.tv/console/apps/create",
         "google-konsole": "https://console.cloud.google.com/apis/credentials", "youtube-api": "https://console.cloud.google.com/apis/library/youtube.googleapis.com",
         "kick-entwickler": "https://kick.com/settings/developer",
         # für das Einrichtungs-Tutorial (app/tutorial/links.md – test_api prüft, dass beide Listen übereinstimmen)
         "fb-registrieren": "https://www.facebook.com/r.php", "fb-sicherheit": "https://accountscenter.facebook.com/password_and_security",
         "fb-seite-erstellen": "https://www.facebook.com/pages/create", "ig-hilfe-professionell": "https://help.instagram.com/502981923235522",
         "meta-hilfe-ig-verbinden": "https://www.facebook.com/business/help/connect-instgram-to-page", "meta-business": "https://business.facebook.com/",
         "meta-business-einstellungen": "https://business.facebook.com/settings", "meta-entwickler": "https://developers.facebook.com/",
         "meta-app-erstellen": "https://developers.facebook.com/apps/creation/", "meta-sharing-debugger": "https://developers.facebook.com/tools/debug/",
         "google-projekt-neu": "https://console.cloud.google.com/projectcreate", "google-auth-platform": "https://console.cloud.google.com/auth/overview",
         "google-zielgruppe": "https://console.cloud.google.com/auth/audience", "google-clients": "https://console.cloud.google.com/auth/clients",
         "youtube-studio": "https://studio.youtube.com/", "google-sites": "https://sites.google.com/new",
         "twitch-sicherheit": "https://www.twitch.tv/settings/security", "twitch-aktivieren": "https://www.twitch.tv/activate",
         "kick-sicherheit": "https://kick.com/settings/security"}
TWITCH_ANMELDUNG = {"status": "", "text": "", "code": "", "uri": "", "ende": 0}   # laufende Gerätecode-Anmeldung (ohne Tokens)
YT_ANMELDUNG = {"status": "", "text": "", "uri": "", "laeuft": None}             # laufende Browser-Anmeldung bei Google (ohne Tokens)
EIGENE_SCHRITTE = ("twitch", "youtube", "kick")   # Zugänge mit eigenem Einrichtungsschritt (nicht über zugang_speichern/-testen)
GRENZEN = {"wartezeit": (0, 3600), "neustart_fenster": (0, 240), "spaet_max": (1, 600)}

def _zahl(v, a, b, name):
    try: v = int(v)
    except (TypeError, ValueError): raise ValueError(f"{name}: bitte eine ganze Zahl eintragen.")
    if not a <= v <= b: raise ValueError(f"{name}: erlaubt sind {a} bis {b}.")
    return v

_GEFUNDEN = {}   # Ergebnis der letzten Seitensuche (mit Seiten-Tokens) – nur im Speicher, nie an die Oberfläche


def _varianten(liste):
    """Weitere Textvarianten (2–5) prüfen: Liste von Texten, leere entfallen, höchstens 4, je höchstens 4000 Zeichen."""
    if not isinstance(liste, list): raise ValueError("Varianten: Liste erwartet.")
    aus = [str(t) for t in liste if str(t or "").strip()]
    if len(aus) > vorlagen.MAX_VARIANTEN - 1: raise ValueError(f"Höchstens {vorlagen.MAX_VARIANTEN} Varianten je Vorlage.")
    if any(len(t) > 4000 for t in aus): raise ValueError("Vorlage zu lang.")
    return aus

class _Teile:   # Verweise auf die laufenden Teile. Absichtlich NICHT als Attribute von Api: pywebview gibt alle Attribute an JavaScript weiter.
    ablauf = waechter = tray = twitch = youtube = kick = videos = beenden = None
K = _Teile()

class Api:

    # ---------- Übersicht ----------
    def zustand(self):
        z = self._zustand(); z["anzeigen"] = self._anzeigen(z, einstellungen.lesen()); return z
    def _anzeigen(self, z, e):
        """Was die Übersicht zeigt (0.12.0): Quellen und Post-Plattformen aus den Einstiegsfragen, dazu alles Eingerichtete
        und alles Eingeschaltete (wie die Karten der Einrichtung). Ohne beantwortete Fragen (0.13.0): nur Eingerichtetes/Eingeschaltetes."""
        quellen, alle_p = ["obs", "twitch", "youtube", "kick"], list(PLATTFORMEN)
        a = tutorial.bereinigt(e["tutorial"].get("antworten") or {}); start = tutorial.fragen_fuer(a, "start")
        if not (start and all(a.get(f) for f in start)): a = {}
        ein = self._eingerichtet(z)
        q = set(a.get("streamen") or []) | (ein & set(quellen))
        if a.get("programm") in (*programme.PROGRAMME, "weiss-nicht") or (z.get("obs") or {}).get("verbunden"): q.add("obs")
        pl = set(a.get("posten") or []) | (ein & set(alle_p)) | {p for p in alle_p if z["plattformen"][p]["an"]}
        return {"quellen": [x for x in quellen if x in q], "plattformen": [x for x in alle_p if x in pl]}
    def _zustand(self):
        e = einstellungen.lesen(); platt = {}
        for p in PLATTFORMEN:
            c = e["plattformen"][p]; st = tresor.stand(p); ok, code = ablauf_mod.bereit(p, e)
            platt[p] = {"name": NAMEN[p], "an": c["an"], "pause": c["pause"], "geprueft": c["geprueft"], "zugang": st["da"], "felder": st["felder"],
                        "bereit": ok, "grund": ablauf_mod.ZUSTAND_TEXT.get(code, ""), "bild": bool(bilder.laden(c.get("bild")))}
        o = tresor.stand("obs"); pa = programme.art(e); pp = programme.PROGRAMME[pa]
        # „obs“ steht seit 0.17.0 für das gewählte Streaming-Programm (OBS, PRISM, Streamlabs, Meld, vMix); obs_passwort = Passwort/Token vorhanden
        return {"version": pfade.VERSION, "obs": dict(K.waechter.zustand) if K.waechter else {}, "obs_passwort": programme.geheim_da(pa),
                "obs_geprueft": e[pa]["geprueft"],
                "programm": {"art": pa, "name": pp["name"], "kurz": pp["kurz"], "geheim": pp["geheim"], "host": e[pa]["host"], "port": e[pa]["port"],
                             "gewaehlt": e["programm"]["art"], "wahl": programme.wahl(e), "liste": [[k, v["name"]] for k, v in programme.PROGRAMME.items()]}, "sitzung": K.ablauf.sitzung(), "plattformen": platt, "aufgabe": self.aufgabe_status(),
                "autostart": autostart.stand(), "autostart_moeglich": autostart.moeglich(), "verknuepfung_moeglich": verknuepfung.moeglich(), "daten": str(pfade.fuer_explorer(pfade.DATEN)), "portabel": pfade.PORTABEL, "testprofil": pfade.TESTPROFIL,
                "update": {"status": updates.STAND["status"], "neu": updates.STAND["neu"], "laden": updates.LADEN["status"]},
                "tray": bool(K.tray and K.tray.da), "tresor_fehler": o.get("fehler"),
                "twitch": {**(dict(K.twitch.zustand) if K.twitch else {}), "angemeldet": tresor.stand("twitch")["da"], "login": e["twitch"]["login"],
                           "an": e["twitch"]["an"], "client_id": bool(e["twitch"]["client_id"]), "geprueft": e["twitch"]["geprueft"],
                           "erkennung": e["twitch"]["erkennung"], "titel_spiel": e["twitch"]["titel_spiel"]},
                "youtube": {**(dict(K.youtube.zustand) if K.youtube else {}), "angemeldet": tresor.stand("youtube")["da"] and bool(e["youtube"]["kanal_id"]),
                            "unvollstaendig": bool(tresor.stand("youtube")["felder"].get("refresh_token")) and not e["youtube"]["kanal_id"],
                            "secret": tresor.stand("youtube")["felder"].get("client_secret", False), "kanal": e["youtube"]["handle"] or e["youtube"]["kanal_name"],
                            "an": e["youtube"]["an"], "client_id": bool(e["youtube"]["client_id"]), "geprueft": e["youtube"]["geprueft"],
                            "erkennung": e["youtube"]["erkennung"], "titel": e["youtube"]["titel"], "intervall": e["youtube"]["intervall"]},
                "kick": {**(dict(K.kick.zustand) if K.kick else {}), "eingerichtet": bool(e["kick"]["client_id"] and e["kick"]["slug"] and tresor.stand("kick")["da"]),
                         "secret": tresor.stand("kick")["da"], "slug": e["kick"]["slug"], "an": e["kick"]["an"], "geprueft": e["kick"]["geprueft"],
                         "erkennung": e["kick"]["erkennung"], "titel_spiel": e["kick"]["titel_spiel"], "intervall": e["kick"]["intervall"]},
                "discord_ziele": self._ziele(e),
                "meldungen": {art: {p: dict(zip(("bereit", "grund"), (lambda r: (r[0], ablauf_mod.ZUSTAND_TEXT.get(r[1], "")))(ablauf_mod.bereit(p, e, art))),
                                            an=bool(e["meldungen"][art]["plattformen"].get(p))) for p in PLATTFORMEN} for art in einstellungen.VIDEO_ARTEN},
                "videos": {**(dict(K.videos.zustand) if K.videos else {}), "an": e["youtube"]["videos"], "intervall": e["youtube"]["video_intervall"],
                           "liste": K.videos.liste(5) if K.videos else []}}

    def _ziele(self, e):
        """Discord-Kanäle für die Oberfläche – ohne Webhook-Adressen (nur „vorhanden“)."""
        aus = []
        for zid, z in sorted(e["discord_ziele"].items(), key=lambda kv: int(kv[0]) if str(kv[0]).isdigit() else 0):
            aus.append({"id": zid, "name": z.get("name") or f"Kanal {zid}", "webhook": tresor.webhook_da(zid), "geprueft": ablauf_mod.ziel_geprueft(e, zid),
                        "fuer": [a for a in ("live",) + einstellungen.VIDEO_ARTEN if ablauf_mod.ziel_fuer(e, a) == zid]})
        return aus
    def kontrollpunkte_stand(self):
        """Für das Einrichtungs-Tutorial (Wunsch 13): welche Kontrollpunkte schon erledigt sind – gespeichert bzw. getestet.
        Schlüssel = Kennungen aus doku/tutorial-schnittstelle.md. Nur ja/nein und ein kurzer Text, nie Zugangsdaten."""
        z = self.zustand(); pl = z["plattformen"]
        def g(geprueft, voraus=True):
            ok = bool(voraus and geprueft)
            return {"erledigt": ok, "text": (f"getestet am {geprueft.get('zeit', '')}: {geprueft.get('info', '')}".strip(": ") if ok and isinstance(geprueft, dict) else "")}
        def da(ok, text): return {"erledigt": bool(ok), "text": text if ok else ""}
        tw, yt, ki = z["twitch"], z["youtube"], z["kick"]
        st = einstellungen.lesen()["stream"]; an = [p for p in PLATTFORMEN if pl[p]["an"]]
        pw = z["programm"]["wahl"]
        return {
            "testen:obs": g(z["obs_geprueft"]),
            "testen:discord": g(pl["discord"]["geprueft"], pl["discord"]["zugang"]),
            "testen:x": g(pl["x"]["geprueft"], pl["x"]["zugang"]),
            "meta:seiten_suchen": da(pl["facebook"]["zugang"], "Facebook-Seite schon übernommen"),
            "meta:seite_waehlen": da(pl["facebook"]["zugang"], "Facebook-Seite schon übernommen"),
            "testen:facebook": g(pl["facebook"]["geprueft"], pl["facebook"]["zugang"]),
            "testen:instagram": g(pl["instagram"]["geprueft"], pl["instagram"]["zugang"]),
            "anmelden:twitch": da(tw["angemeldet"] and tw["login"], f"angemeldet als {tw['login']}"),
            "testen:twitch": g(tw["geprueft"], tw["angemeldet"]),
            "anmelden:youtube": da(yt["angemeldet"], f"angemeldet als {yt['kanal']}"),
            "testen:youtube": g(yt["geprueft"], yt["angemeldet"]),
            "speichern:kick": da(ki["eingerichtet"], f"Kanal „{ki['slug']}“ eingetragen"),
            "testen:kick": g(ki["geprueft"], ki["eingerichtet"]),
            # 0.18.1 (Wunsch 39): Baustein „Kanal“ – Karte „Dein Kanal“ ausgefüllt (Name und mindestens ein Link), mindestens eine Plattform „An“
            "kanal:ausgefuellt": da(st["kanal"] and any(st["links"].values()), f"Kanal „{st['kanal']}“ mit Link gespeichert"),
            "einschalten:eine": da(an, "An: " + ", ".join(NAMEN[p] for p in an)),
            # 0.21.2: Programm gewählt oder „nur über den Kanal“ – offen nur, solange nichts gewählt ist (z. B. „Weiß ich nicht“)
            "programm:gewaehlt": da(pw != "offen", "nur über deinen Kanal" if pw == "kanal" else f"gewählt: {z['programm']['name']}"),
            **self._datenschutz_kp(),
        }
    def _datenschutz_kp(self):
        t = einstellungen.lesen()["tutorial"]; ok = t.get("formular_ok") or {}; s = t.get("seite") or {}
        return {"datenschutz:ausfuellen": {"erledigt": bool(ok.get("datenschutz:ausfuellen")), "text": "Datenschutz-Text erzeugt" if ok.get("datenschutz:ausfuellen") else ""},
                "datenschutz:ausfuellen-youtube": {"erledigt": bool(ok.get("datenschutz:ausfuellen-youtube")),
                                                   "text": "Datenschutz-Text erzeugt" if ok.get("datenschutz:ausfuellen-youtube") else ""},
                "datenschutz:pruefen": {"erledigt": bool(s.get("geprueft")), "text": f"geprüft am {s['geprueft']}: {s.get('url', '')}" if s.get("geprueft") else ""}}

    # ---------- Einrichtungs-Tutorial (tutorial.py, Texte aus app/tutorial/) ----------
    def _eingerichtet(self, z):
        """Plattformen mit vorhandenem Zugang (Wunsch 31b: ihre Karten bleiben sichtbar, Vorbelegung im Pop-up)."""
        pl, aus = z["plattformen"], set()
        if z["obs_passwort"] or z["obs_geprueft"]: aus.add("obs")
        for p in PLATTFORMEN:
            if pl[p]["zugang"]: aus.add(p)
        if z["twitch"]["angemeldet"] or z["twitch"]["client_id"]: aus.add("twitch")
        if z["youtube"]["angemeldet"] or z["youtube"]["unvollstaendig"] or z["youtube"]["client_id"]: aus.add("youtube")
        if z["kick"]["eingerichtet"] or z["kick"]["secret"]: aus.add("kick")
        return aus
    def tutorial_inhalt(self):
        """Alle Texte des Tutorials (unverändert aus app/tutorial/) – Links nur als Kennungen aus LINKS, mit Adresse zur Anzeige."""
        i = tutorial.inhalt()
        links = {k: re.sub(r"^https://(www\.)?", "", u).split("/")[0] for k, u in LINKS.items()}
        return {**i, "links": links, "karte_baustein": tutorial.KARTE_BAUSTEIN, "karte_kp": tutorial.KARTE_KP,
                "karte_schritt": tutorial.KARTE_SCHRITT, "kp_karte": tutorial.KP_KARTE}
    def tutorial_stand(self):
        z = self.zustand()
        kp = {k: v["erledigt"] for k, v in self.kontrollpunkte_stand().items()}
        ein = self._eingerichtet(z)
        tut = einstellungen.lesen()["tutorial"]
        s = tutorial.stand(tut, kp, ein)
        s.pop("popup_weg", None)
        s.update(willkommen_gesehen=bool(tut.get("willkommen_gesehen")), uebersprungen=bool(tut.get("uebersprungen")),
                 eingerichtet=sorted(ein))   # eingerichtet: für den Hinweis „Postet die App bei dir schon?“ oben im Tutorial
        if not s["start_fertig"]:
            # 0.13.0: Fragen noch offen (z. B. „Später“) → nur Karten schon eingerichteter Plattformen (dann auch Kanal und Einschalten),
            # sonst nur „Plattform hinzufügen“; Tutorial ohne Schritt-Plan (nur der Hinweis). tutorial.py bleibt unverändert (Tutorial-Chat).
            k = {"meta" if x in ("facebook", "instagram") else x for x in ein}
            if k: k |= {"stream", "an"}
            s["karten"] = [x for x in tutorial.KARTEN if x in k]; s["plan"] = []
        elif s["antworten"].get("programm") in programme.PROGRAMME and "obs" not in s["karten"]:
            # 0.17.0: Streamlabs, PRISM, Meld, vMix werden direkt angebunden → Karte „Programm verbinden“ (Kennung obs) wie bei OBS
            s["karten"] = ["obs"] + s["karten"]
        return s
    def start_ziel(self):
        """Wohin die Oberfläche beim Start geht (Wunsch 36). Den Update-Start (Fenster „Versionen“) erkennt die Oberfläche selbst
        und fragt dann gar nicht. → {"ziel": "uebersicht" | "willkommen" | "assistent" | "einrichtung", "baustein": aktiver Baustein}"""
        s = self.tutorial_stand()
        if s["aus"]: ziel = "uebersicht"
        elif not s["willkommen_gesehen"]: ziel = "willkommen"
        elif s["start_fertig"] and s["plan"]:
            ziel = "uebersicht" if all(p["status"] == "fertig" for p in s["plan"]) else "einrichtung"
        elif s["uebersprungen"] and not s["start_fertig"]: ziel = "assistent"
        else: ziel = "uebersicht"
        return {"ziel": ziel, "baustein": s["aktiv"] if ziel == "einrichtung" else ""}
    def tutorial_plan(self, antworten):
        """„Dein Setup“ im Assistenten: Bausteine mit Schrittzahl für diese Start-Antworten (zusammen mit den gespeicherten
        späteren Antworten), gezählt wie sichtbare_schritte(). Speichert nichts."""
        alt = einstellungen.lesen()["tutorial"]["antworten"]
        neu = tutorial.antworten_pruefen(antworten, alt, "start")
        return [{"id": b["id"], "titel": b["titel"], "schritte": len(l)} for b, l in tutorial.sichtbare_bausteine(neu) if l]
    def tutorial_antworten(self, antworten, wann="start"):
        if wann != "start" and wann not in {b["id"] for b in tutorial.inhalt()["bausteine"]}: raise ValueError("Unbekannter Baustein.")
        alt = einstellungen.lesen()["tutorial"]["antworten"]
        neu = tutorial.antworten_pruefen(antworten, alt, wann)
        def f(d):
            d["tutorial"].update(antworten=neu)
            # 0.21.0 (UI-Chat): {plattform} folgt den Einstiegsantworten – eine nicht gewählte Plattform ohne gespeicherten Link fällt heraus
            # (sonst bliebe der Standard „Twitch“ bei Nutzern, die nur auf Kick oder YouTube streamen); bleibt nichts, gelten die gewählten.
            gew = [p for p in (neu.get("streamen") or []) if p in einstellungen.STREAM_PLATTFORMEN]
            if wann != "start" or not gew: return
            st = d["stream"]; links = st.get("links") or {}
            pl = [p for p in st.get("plattformen") or [] if p in gew or links.get(p)] or gew
            st["plattformen"] = pl
            if st.get("hauptlink") not in pl and not links.get(st.get("hauptlink")): st["hauptlink"] = pl[0]
        einstellungen.aendern(f)
        return self.tutorial_stand()
    def tutorial_merken(self, teil):
        """Tutorial-Zustand merken: aus (ausgeblendet = Schalter „Einrichtungs-Tutorial“ aus), zu (Inhalt eingeklappt, Leiste bleibt –
        Wunsch 40, unabhängig von aus), willkommen_gesehen, uebersprungen,
        aktiv (Baustein), stelle {baustein: schritt}, erledigt {schritt: ja/nein}."""
        teil = teil or {}; bs = {b["id"]: {s["id"] for s in b["schritte"]} for b in tutorial.inhalt()["bausteine"]}
        def f(d):
            t = d["tutorial"]
            for k in ("aus", "zu", "willkommen_gesehen", "uebersprungen"):
                if k in teil: t[k] = bool(teil[k])
            if "aktiv" in teil:
                if teil["aktiv"] not in bs: raise ValueError("Unbekannter Baustein.")
                t["aktiv"] = teil["aktiv"]
            for b, sid in (teil.get("stelle") or {}).items():
                if b not in bs or sid not in bs[b]: raise ValueError("Unbekannter Schritt.")
                t["stelle"][b] = sid
            for sid, an in (teil.get("erledigt") or {}).items():
                _, s = tutorial.schritt_baustein(sid)
                if not s: raise ValueError("Unbekannter Schritt.")
                if an and s["pflicht"]: raise ValueError("Dieser Schritt ist Pflicht: Er ist erst erledigt, wenn seine Prüfung geklappt hat.")
                if an: t["erledigt"][sid] = True
                else: t["erledigt"].pop(sid, None)
        einstellungen.aendern(f)
        return self.tutorial_stand()
    def tutorial_formular(self, kp, werte):
        """Datenschutz-Formular (Wünsche 23/30): Werte merken (gleiche Kennungen teilen ihren Wert), prüfen, Text erzeugen."""
        if kp not in tutorial.FORMULARE: raise ValueError("Unbekanntes Formular.")
        v = tutorial.inhalt()["vorlagen"].get(kp)
        if not v: raise ValueError("Die Datenschutz-Vorlage fehlt.")
        ids = {f["id"] for f in v["felder"]}
        werte = {k: " ".join(str(w or "").split())[:300] for k, w in (werte or {}).items() if k in ids}
        try: text, probleme = tutorial.vorlage_fuellen(kp, werte), []
        except ValueError as f: text, probleme = "", str(f).split("\n")
        def f(d): d["tutorial"]["formular"].update(werte); d["tutorial"]["formular_ok"][kp] = not probleme
        einstellungen.aendern(f)
        if not probleme: LOG.schreiben("Tutorial: Datenschutz-Text erzeugt.", "ok")
        return {"ok": not probleme, "text": text, "probleme": probleme, "stand": self.tutorial_stand()}
    def tutorial_seite_pruefen(self, url):
        """Veröffentlichte Datenschutz-Seite einmal lesend abrufen und prüfen (Wunsch 24)."""
        try:
            url = tutorial.adresse_pruefen(url)
            text = tutorial.seite_holen(url)
            t = einstellungen.lesen()["tutorial"]
            werte = t["formular"] if any((t.get("formular_ok") or {}).values()) else None
            probleme = tutorial.seite_pruefen(text, werte)
            if probleme and len(text) < 200:
                probleme.append("Die Seite liefert ohne JavaScript kaum Text – die App kann sie so nicht lesen. Bitte dem Entwickler melden.")
        except ValueError as f:
            probleme = [str(f)]; url = str(url or "").strip()[:500]
        einstellungen.aendern(lambda d: d["tutorial"].update(seite={"url": url, "geprueft": "" if probleme else tutorial.jetzt()}))
        if not probleme: LOG.schreiben("Tutorial: Datenschutz-Seite geprüft.", "ok")
        return {"ok": not probleme, "probleme": probleme, "stand": self.tutorial_stand()}
    def tutorial_bild(self, kennung):
        return tutorial.bild_daten(kennung)

    def aufgabe_status(self):
        a = dict(AUFGABE); a["laeuft"] = laeuft(); return a
    def protokoll(self, seit=0): return LOG.seit(int(seit))
    def verlauf(self, n=200): return protokoll.verlauf_lesen(int(n))

    # ---------- Einstellungen ----------
    def einstellungen(self):
        e = einstellungen.lesen()
        return {**e, "platzhalter": [{"name": k, "text": vorlagen.BESCHREIBUNG[k], "text_video": vorlagen.BESCHREIBUNG_VIDEO.get(k, vorlagen.BESCHREIBUNG[k]),
                                      "nur_video": k in vorlagen.NUR_VIDEO} for k in vorlagen.PLATZHALTER], "arten": einstellungen.ARTEN,
                "stream_plattformen": einstellungen.STREAM_PLATTFORMEN, "max": vorlagen.MAX}

    def _programm_antworten(self):
        """Antworten, die die Einstiegsfrage „Womit gehst du live?“ kennt (Kennungen aus app/tutorial/einstieg.md)."""
        f = next((x for x in tutorial.inhalt()["fragen"] if x["id"] == "programm"), None)
        return {a for a, _ in f["antworten"]} if f else set()
    def programm_waehlen(self, wahl):
        """0.21.2: Auswahl in der Karte „Programm verbinden“, solange noch nichts gewählt ist („Weiß ich nicht“): eines der Programme
        oder „kanal“ (kein Programm – Erkennung nur über Twitch, YouTube oder Kick). Einstellung und Antwort der Einstiegsfrage werden
        zusammen gesetzt, damit Karte, Übersicht und Tutorial dasselbe sagen. Kennt die Einstiegsfrage „kanal“ noch nicht, gilt „anderes“."""
        wahl = str(wahl or ""); erlaubt = self._programm_antworten()
        if wahl != "kanal" and wahl not in programme.PROGRAMME: raise ValueError("Unbekanntes Programm.")
        antwort = wahl if wahl in erlaubt else "anderes" if wahl == "kanal" and "anderes" in erlaubt else ""
        if wahl == "kanal" and not antwort: raise ValueError("„Nur über Kanal“ ist in den Einstiegsfragen nicht vorgesehen.")
        self.einstellungen_speichern({"programm": {"art": "" if wahl == "kanal" else wahl}})
        if antwort: einstellungen.aendern(lambda d: d["tutorial"]["antworten"].update(programm=antwort))
        return self.tutorial_stand()
    def einstellungen_speichern(self, teil):
        teil = teil or {}; neu_obs = [False]; neu_twitch = [False]; neu_quelle = set(); geaendert = []; schaltungen = []
        prog_antworten = self._programm_antworten() if "programm" in teil else set()
        def f(d):
            for k, (a, b) in GRENZEN.items():
                if k in teil: d[k] = _zahl(teil[k], a, b, {"wartezeit": "Wartezeit", "neustart_fenster": "Neustart-Fenster", "spaet_max": "Grenze „zu spät“"}[k]); geaendert.append(k)
            if "stream" in teil:
                s = teil["stream"] or {}
                for k in ("kanal", "titel", "spiel"):
                    if k in s: d["stream"][k] = str(s[k] or "")[:300]
                if "plattformen" in s: d["stream"]["plattformen"] = [p for p in s["plattformen"] if p in einstellungen.STREAM_PLATTFORMEN]
                if "hauptlink" in s and s["hauptlink"] in einstellungen.STREAM_PLATTFORMEN: d["stream"]["hauptlink"] = s["hauptlink"]
                for p, u in (s.get("links") or {}).items():
                    if p not in einstellungen.STREAM_PLATTFORMEN: continue
                    u = str(u or "").strip()
                    if u and not re.match(r"^https://\S+$", u): raise ValueError(f"Link für {einstellungen.STREAM_PLATTFORMEN[p]} muss mit https:// beginnen.")
                    d["stream"]["links"][p] = u
                geaendert.append("stream")
            if "programm" in teil:   # 0.17.0: gewähltes Streaming-Programm ("" = aus der Einstiegsfrage)
                pa = str((teil["programm"] or {}).get("art") or "")
                if pa and pa not in programme.PROGRAMME: raise ValueError("Unbekanntes Programm.")
                if pa != d["programm"]["art"]: d["programm"]["art"] = pa; neu_obs[0] = True
                # 0.21.2: Karte und Antwort sagen dasselbe – eine vorhandene Antwort der Einstiegsfrage zieht mit (das Tutorial zeigt dann
                # die Schritte dieses Programms). Ohne Antwort bleibt es dabei: Die Einstellung allein entscheidet.
                if pa in prog_antworten and "programm" in d["tutorial"]["antworten"]: d["tutorial"]["antworten"]["programm"] = pa
                geaendert.append("programm")
            for pk in programme.PROGRAMME:   # Adresse/Port je Programm (OBS zusätzlich „an“ = Live-Erkennung über das Programm)
                if pk not in teil: continue
                o, kurz = teil[pk] or {}, programme.PROGRAMME[pk]["kurz"]
                if "an" in o and pk == "obs": d["obs"]["an"] = bool(o["an"]); neu_obs[0] = True
                if "host" in o:
                    h = str(o["host"] or "").strip() or "127.0.0.1"
                    if not re.match(r"^[\w.\-]+$", h): raise ValueError(f"{kurz}-Adresse: nur Name oder IP, z. B. 127.0.0.1")
                    if h != d[pk]["host"]: d[pk]["host"] = h; d[pk]["geprueft"] = None; neu_obs[0] = True
                if "port" in o:
                    pt = _zahl(o["port"], 1, 65535, f"{kurz}-Port")
                    if pt != d[pk]["port"]: d[pk]["port"] = pt; d[pk]["geprueft"] = None; neu_obs[0] = True
                geaendert.append(pk)
            if "twitch" in teil:
                tw = teil["twitch"] or {}
                for k in ("an", "erkennung", "titel_spiel"):
                    if k in tw: d["twitch"][k] = bool(tw[k])
                if "an" in tw and tw["an"] and not d["twitch"]["user_id"]: raise ValueError("Twitch: erst anmelden.")
                neu_twitch[0] = True; geaendert.append("Twitch")
            for q, schalter in (("youtube", ("an", "erkennung", "titel", "videos")), ("kick", ("an", "erkennung", "titel_spiel"))):
                if q not in teil: continue
                t = teil[q] or {}
                for k in schalter:
                    if k in t: d[q][k] = bool(t[k])
                if "intervall" in t: d[q]["intervall"] = _zahl(t["intervall"], *abfrager.GRENZEN, "Abstand der Abfragen (Sekunden)")
                if q == "youtube" and "video_intervall" in t: d[q]["video_intervall"] = _zahl(t["video_intervall"], *videos.GRENZEN, "Abstand der Video-Abfragen (Sekunden)")
                if q == "youtube" and t.get("videos") and not d["youtube"]["kanal_id"]: raise ValueError("YouTube: erst anmelden.")
                if t.get("an") and q == "youtube" and not d["youtube"]["kanal_id"]: raise ValueError("YouTube: erst anmelden.")
                if t.get("an") and q == "kick" and not d["kick"]["geprueft"]: raise ValueError("Kick: erst eintragen und erfolgreich testen.")
                neu_quelle.add(q); geaendert.append(NAMEN[q])
            if "emoji" in teil:
                em = teil["emoji"] or {}
                if "zuletzt" in em:
                    d["emoji"]["zuletzt"] = [str(z)[:32] for z in (em["zuletzt"] or []) if str(z).strip()][:24]
                if "hautfarbe" in em:
                    h = em["hautfarbe"]
                    if not isinstance(h, int) or isinstance(h, bool) or not 0 <= h <= 5: raise ValueError("Hautfarbe: erlaubt sind 0 bis 5.")
                    d["emoji"]["hautfarbe"] = h
            if "benachrichtigung" in teil:
                for k in ("fehler", "erfolg"):
                    if k in (teil["benachrichtigung"] or {}): d["benachrichtigung"][k] = bool(teil["benachrichtigung"][k])
                geaendert.append("Benachrichtigung")
            if "fenster" in teil and "in_leiste" in (teil["fenster"] or {}): d["fenster"]["in_leiste"] = bool(teil["fenster"]["in_leiste"])
            if "fenster" in teil:   # 0.13.0: Navigation oben oder seitlich, Seitenleiste eingeklappt
                f = teil["fenster"] or {}
                if "navigation" in f:
                    if f["navigation"] not in ("oben", "seite"): raise ValueError("Navigation: oben oder seite.")
                    d["fenster"]["navigation"] = f["navigation"]; geaendert.append("Navigation")
                if "seite_zu" in f: d["fenster"]["seite_zu"] = bool(f["seite_zu"])
                if "thema" in f:   # 0.14.0: Erscheinungsbild
                    if f["thema"] not in ("system", "hell", "dunkel"): raise ValueError("Erscheinungsbild: system, hell oder dunkel.")
                    if d["fenster"].get("thema") != f["thema"]: geaendert.append("Erscheinungsbild")
                    d["fenster"]["thema"] = f["thema"]
            if "updates" in teil and "pruefen" in (teil["updates"] or {}):
                d["updates"]["pruefen"] = bool(teil["updates"]["pruefen"]); geaendert.append("Update-Suche")
            for p, c in (teil.get("plattformen") or {}).items():
                if p not in PLATTFORMEN: continue
                if "text" in c:
                    t = str(c["text"] or "")
                    if len(t) > 4000: raise ValueError("Vorlage zu lang.")
                    d["plattformen"][p]["text"] = t; geaendert.append(f"Vorlage {NAMEN[p]}")
                if "varianten" in c:
                    d["plattformen"][p]["varianten"] = _varianten(c["varianten"]); geaendert.append(f"Varianten {NAMEN[p]}")
                if p == "discord" and "rolle" in c: d["plattformen"][p]["rolle"] = discord.rolle_pruefen(c["rolle"])
                if p == "discord" and "ping" in c: d["plattformen"][p]["ping"] = bool(c["ping"])
                if p == "discord":   # 0.12.0: Karte (Embed), Nachricht nach dem Stream-Ende ändern
                    for k in ("karte", "ende_aendern"):
                        if k in c: d["plattformen"][p][k] = bool(c[k]); geaendert.append("Discord " + {"karte": "Karte", "ende_aendern": "nach dem Stream"}[k])
                    if "ende_text" in c:
                        t = str(c["ende_text"] or "")
                        if len(t) > 2000: raise ValueError("Text nach dem Stream zu lang (höchstens 2000 Zeichen).")
                        d["plattformen"][p]["ende_text"] = t; geaendert.append("Discord-Text nach dem Stream")
                    for k, was in (("nachricht", "Embed-Design Live-Start"), ("ende_nachricht", "Embed-Design nach dem Stream")):   # 0.13.0; None = Standard
                        if k in c: d["plattformen"][p][k] = None if c[k] is None else discord.nachricht_pruefen(c[k]); geaendert.append(was)
                if p == "discord" and "ziel" in c:
                    if str(c["ziel"]) not in d["discord_ziele"]: raise ValueError("Diesen Discord-Kanal gibt es nicht.")
                    d["plattformen"]["discord"]["ziel"] = str(c["ziel"]); geaendert.append("Discord-Kanal Live-Start")
            for art, m in (teil.get("meldungen") or {}).items():
                if art not in einstellungen.VIDEO_ARTEN: continue
                ziel = d["meldungen"][art]; m = m or {}
                for p, t in (m.get("texte") or {}).items():
                    if p not in PLATTFORMEN: continue
                    t = str(t or "")
                    if len(t) > 4000: raise ValueError("Vorlage zu lang.")
                    ziel["texte"][p] = t; geaendert.append(f"Vorlage {einstellungen.ARTEN[art]} {NAMEN[p]}")
                for p, vl in (m.get("varianten") or {}).items():
                    if p not in PLATTFORMEN: continue
                    ziel.setdefault("varianten", {})[p] = _varianten(vl); geaendert.append(f"Varianten {einstellungen.ARTEN[art]} {NAMEN[p]}")
                if "rolle" in m: ziel["rolle"] = discord.rolle_pruefen(m["rolle"])
                if "ping" in m: ziel["ping"] = bool(m["ping"])
                if "karte" in m: ziel["karte"] = bool(m["karte"]); geaendert.append(f"Discord-Embed {einstellungen.ARTEN[art]}")
                if "nachricht" in m: ziel["nachricht"] = None if m["nachricht"] is None else discord.nachricht_pruefen(m["nachricht"]); geaendert.append(f"Embed-Design {einstellungen.ARTEN[art]}")
                if "discord_ziel" in m:
                    if str(m["discord_ziel"]) not in d["discord_ziele"]: raise ValueError("Diesen Discord-Kanal gibt es nicht.")
                    ziel["discord_ziel"] = str(m["discord_ziel"]); geaendert.append(f"Discord-Kanal {einstellungen.ARTEN[art]}")
                for p, an in (m.get("plattformen") or {}).items():
                    if p not in PLATTFORMEN: continue
                    if an:   # einschalten nur mit getestetem Zugang (bei Discord: getesteter Kanal)
                        if p == "discord":
                            zid = ziel["discord_ziel"]
                            if not tresor.webhook_da(zid) or not ablauf_mod.ziel_geprueft(d, zid):
                                raise ValueError(f"Discord: Den Kanal „{d['discord_ziele'][zid].get('name')}“ erst eintragen und erfolgreich testen.")
                        elif not tresor.vorhanden(p) or not d["plattformen"][p]["geprueft"]:
                            raise ValueError(f"{NAMEN[p]}: Erst den Zugang eintragen und erfolgreich testen, dann einschalten.")
                    if bool(an) != bool(ziel["plattformen"].get(p)):
                        ziel["plattformen"][p] = bool(an); schaltungen.append((art, p, bool(an)))
        d = einstellungen.aendern(f)
        if neu_obs[0] and K.waechter: K.waechter.neu_verbinden()
        if neu_twitch[0] and K.twitch: K.twitch.neu_verbinden()
        for q in neu_quelle:
            w = getattr(K, q)
            if w: w.neu_verbinden()
        if "youtube" in teil and K.videos: K.videos.neu_verbinden()
        for art, p, an in schaltungen:
            LOG.schreiben(f"{NAMEN[p]}: Posten bei „{einstellungen.ARTEN[art]}“ {'EINGESCHALTET' if an else 'ausgeschaltet'}.", "ok" if an else "info")
            verlauf("einstellung", f"{NAMEN[p]}: {einstellungen.ARTEN[art]} {'eingeschaltet' if an else 'ausgeschaltet'}", plattform=p, meldung=art)
        if geaendert: LOG.schreiben("Einstellungen gespeichert: " + ", ".join(dict.fromkeys(geaendert)))
        return self.einstellungen()

    def plattform_schalten(self, p, an):
        if p not in PLATTFORMEN: raise ValueError("Unbekannte Plattform.")
        an = bool(an)
        def f(d):
            if an:
                if not tresor.vorhanden(p): raise ValueError(f"{NAMEN[p]}: Erst den Zugang im Einrichtungs-Assistenten eintragen.")
                if not d["plattformen"][p]["geprueft"]: raise ValueError(f"{NAMEN[p]}: Erst den Zugang erfolgreich testen, dann einschalten.")
            d["plattformen"][p]["an"] = an
        einstellungen.aendern(f)
        LOG.schreiben(f"{NAMEN[p]}: Posten beim Live-Start {'EINGESCHALTET' if an else 'ausgeschaltet'}.", "ok" if an else "info")
        verlauf("einstellung", f"{NAMEN[p]} {'eingeschaltet' if an else 'ausgeschaltet'}", plattform=p)
        return self.zustand()

    def pause_setzen(self, p, an):
        if p not in PLATTFORMEN: raise ValueError("Unbekannte Plattform.")
        def f(d):
            d["plattformen"][p]["pause"] = bool(an)
            if not an:   # einzeln aufgehoben = beim späteren Aufheben von „Alles pausieren“ nicht wieder pausieren
                d["pause_vorher"] = [q for q in (d.get("pause_vorher") or []) if q != p]
        einstellungen.aendern(f)
        LOG.schreiben(f"{NAMEN[p]}: {'pausiert – es wird nichts an ' + NAMEN[p] + ' gesendet' if an else 'Pause aufgehoben'}.", "warn" if an else "info")
        verlauf("einstellung", f"{NAMEN[p]} {'pausiert' if an else 'Pause aufgehoben'}", plattform=p)
        if K.tray: K.tray.auffrischen()
        return self.zustand()

    def alles_pausieren(self, an):
        """Wie „Alles pausieren“ im Symbol neben der Uhr (Einzelpausen bleiben beim Aufheben erhalten)."""
        bleibt = tray_mod.alles_pausieren(bool(an))
        if K.tray: K.tray.auffrischen()
        return {**self.zustand(), "pausiert_bleiben": bleibt}

    def verknuepfung_erstellen(self):
        pfad = verknuepfung.erstellen()
        LOG.schreiben(f"Desktop-Verknüpfung angelegt: {pfad}", "ok"); return pfad

    def autostart_setzen(self, an):
        r = autostart.setzen(bool(an))
        LOG.schreiben(f"Autostart mit Windows {'an' if r else 'aus'}."); return r

    # ---------- Vorlagen ----------
    def vorschau(self, p, text=None, stream=None, art="live", nachricht=None):
        """Vorschau einer Vorlage. Discord + nachricht (Embed-Design aus dem Editor, auch ungespeichert): fertig gebaute Embed-Nachricht dazu."""
        r = self._vorschau(p, text, stream, art)
        if p == "discord" and nachricht is not None:
            r["nachricht"] = discord.nachricht_bauen(nachricht, {**r.pop("_werte"), "text": r["text"]}, art, vorschau=True)
        r.pop("_werte", None); return r
    def embed_standard(self, art="live", ende=False, live=None):
        """Startwert eines Embed-Designs (0.13.0). ende: „Nach dem Stream“ als Kopie von live (oder dem gespeicherten Live-Design)."""
        if art not in ("live",) + tuple(einstellungen.VIDEO_ARTEN): raise ValueError("Unbekannte Meldung.")
        if not ende: return discord.standard(art)
        return discord.standard_ende(live or einstellungen.lesen()["plattformen"]["discord"].get("nachricht") or discord.standard("live"))
    def _vorschau(self, p, text=None, stream=None, art="live"):
        if p not in PLATTFORMEN: raise ValueError("Unbekannte Plattform.")
        e = einstellungen.lesen()
        if art in einstellungen.VIDEO_ARTEN:
            m = e["meldungen"][art]
            v = K.videos.beispiel(art) if K.videos else dict(videos.BEISPIEL[art])
            r = vorlagen.bauen(p, m["texte"][p] if text is None else text, videos.werte(e, v))
            w = videos.werte(e, v)
            r["bild"] = ""; r["vorschaubild"] = p == "instagram"; r["beispiel"] = v.get("titel", "")
            if p == "discord": r.update(ping=bool(m.get("ping") and m.get("rolle")), karte=bool(m.get("karte")), _werte=w)
            return r
        s = {**e["stream"], **(stream or {})} if stream else e["stream"]
        w = vorlagen.werte(s, extra=quellen.daten())
        r = vorlagen.bauen(p, e["plattformen"][p]["text"] if text is None else text, w)
        b = e["plattformen"][p].get("bild")
        r["bild"] = b if bilder.laden(b) else ""
        if p == "discord":
            c = e["plattformen"]["discord"]; r.update(ping=bool(c.get("ping") and c.get("rolle")), karte=bool(c.get("karte")), _werte=w)
        return r
    def ende_vorschau(self, text=None, nachricht=None):
        """Vorschau der Discord-Nachricht nach dem Stream-Ende – mit Beispiel-Dauer; mit nachricht (Design „Nach dem Stream“) als Embed-Nachricht."""
        e = einstellungen.lesen(); w = {**vorlagen.werte(e["stream"], extra=quellen.daten()), "dauer": discord.dauer_text(2 * 3600 + 15 * 60)}
        r = vorlagen.bauen("discord", e["plattformen"]["discord"].get("ende_text", "") if text is None else text, w)
        if nachricht is not None: r["nachricht"] = discord.nachricht_bauen(nachricht, {**w, "text": r["text"]}, "live", vorschau=True)
        return r

    def bild_hochladen(self, p, daten_url):
        if p not in PLATTFORMEN: raise ValueError("Unbekannte Plattform.")
        name = bilder.speichern(p, daten_url)
        einstellungen.aendern(lambda d: d["plattformen"][p].update(bild=name))
        LOG.schreiben(f"{NAMEN[p]}: eigenes Bild gesetzt ({name})."); return {"name": name, "url": bilder.daten_url(name)}
    def bild_entfernen(self, p):
        einstellungen.aendern(lambda d: d["plattformen"][p].update(bild=""))
        LOG.schreiben(f"{NAMEN[p]}: Bild entfernt (es wird ohne Bild gepostet)."); return True
    def bild(self, p):
        return bilder.daten_url(einstellungen.lesen()["plattformen"][p].get("bild"))

    # ---------- Zugänge (Einrichtungs-Assistent) ----------
    def _programm_speichern(self, werte):
        """Karte „Programm verbinden“ (p = "obs"): Passwort bzw. Token für das gewählte Programm."""
        e = einstellungen.lesen(); a = programme.art(e); P = programme.PROGRAMME[a]
        if not P["geheim"]: raise ValueError(f"{P['name']} braucht kein Passwort – einfach „Verbindung testen“.")
        werte = werte or {}
        v = str(werte.get(P["geheim"]) or werte.get("passwort") or "").strip()
        if not v: raise ValueError("Nichts eingetragen.")
        if P["geheim"] == "token" and (len(v) < 8 or " " in v): raise ValueError(f"{P['kurz']}: Der Token sieht nicht richtig aus (zu kurz oder mit Leerzeichen).")
        tresor.speichern(a, {P["geheim"]: v})
        einstellungen.aendern(lambda d: d[a].update(geprueft=None))
        if K.waechter: K.waechter.neu_verbinden()
        LOG.schreiben(f"{P['kurz']}: {'Token' if P['geheim'] == 'token' else 'Passwort'} gespeichert (Windows-Anmeldeinformationsverwaltung). Jetzt bitte testen.", "ok")
        verlauf("einstellung", f"{P['kurz']}: Zugang gespeichert", plattform="obs")
        return self.zustand()
    def zugang_speichern(self, p, werte):
        if p == "obs": return self._programm_speichern(werte)
        if p not in tresor.FELDER or p in EIGENE_SCHRITTE or p in programme.PROGRAMME: raise ValueError("Unbekannter Zugang.")
        w = {k: str(v or "").strip() for k, v in (werte or {}).items() if k in tresor.FELDER[p]}
        if p == "discord" and w.get("webhook"): w["webhook"] = discord.adresse_pruefen(w["webhook"])
        if p in ("x", "facebook", "instagram"):
            alt = tresor.stand(p)["felder"]
            fehlt = [k for k in tresor.FELDER[p] if not w.get(k) and not alt.get(k)]
            if fehlt: raise ValueError({"x": "X braucht alle vier Werte: API Key, API Key Secret, Access Token, Access Token Secret.",
                                        "facebook": "Facebook braucht Seiten-ID und Seiten-Token.",
                                        "instagram": "Instagram braucht Konto-ID und Token."}[p])
            for k, v in w.items():
                if not v: continue
                if k in ("page_id", "user_id"):
                    if not v.isdigit(): raise ValueError(f"{NAMEN[p]}: Die ID besteht nur aus Ziffern.")
                elif len(v) < (20 if p != "x" else 10) or " " in v: raise ValueError(f"{NAMEN[p]}: „{k}“ sieht nicht richtig aus (zu kurz oder mit Leerzeichen).")
        if not any(w.values()): raise ValueError("Nichts eingetragen.")
        tresor.speichern(p, w)
        if p == "obs":
            einstellungen.aendern(lambda d: d["obs"].update(geprueft=None))
            if K.waechter: K.waechter.neu_verbinden()
        else:   # neuer Zugang = erst wieder testen, dann einschalten
            einstellungen.aendern(lambda d: d["plattformen"][p].update(geprueft=None, an=False))
        LOG.schreiben(f"{NAMEN[p]}: Zugang gespeichert (Windows-Anmeldeinformationsverwaltung). Jetzt bitte testen.", "ok")
        verlauf("einstellung", f"{NAMEN[p]}: Zugang gespeichert", plattform=p)
        return self.zustand()

    # ---------- Discord-Kanäle (mehrere Webhooks) ----------
    def _ziel_name(self, name, d, ausser=None):
        name = str(name or "").strip()
        if not 1 <= len(name) <= 40: raise ValueError("Name des Kanals: 1 bis 40 Zeichen, z. B. „Live-Ankündigungen“.")
        if any((z.get("name") or "").lower() == name.lower() for k, z in d["discord_ziele"].items() if k != ausser):
            raise ValueError("Diesen Namen gibt es schon.")
        return name

    def discord_ziel_anlegen(self, name, webhook):
        url = discord.adresse_pruefen(webhook)
        def f(d):
            n = self._ziel_name(name, d)
            zid = str(max(int(k) for k in d["discord_ziele"] if str(k).isdigit()) + 1)
            d["discord_ziele"][zid] = {"name": n, "geprueft": None}; neu.append((zid, n))
        neu = []; einstellungen.aendern(f); zid, n = neu[0]
        tresor.webhook_speichern(zid, url)
        LOG.schreiben(f"Discord: Kanal „{n}“ angelegt. Jetzt bitte testen.", "ok"); verlauf("einstellung", f"Discord: Kanal „{n}“ angelegt", plattform="discord")
        return self.zustand()

    def discord_ziel_aendern(self, zid, name=None, webhook=""):
        zid = str(zid)
        url = discord.adresse_pruefen(webhook) if str(webhook or "").strip() else ""
        def f(d):
            if zid not in d["discord_ziele"]: raise ValueError("Diesen Discord-Kanal gibt es nicht.")
            if name is not None: d["discord_ziele"][zid]["name"] = self._ziel_name(name, d, ausser=zid)
            if url:   # neuer Webhook = erst wieder testen
                if zid == "1": d["plattformen"]["discord"].update(geprueft=None, an=False)
                else: d["discord_ziele"][zid]["geprueft"] = None
        e = einstellungen.aendern(f)
        if url: tresor.webhook_speichern(zid, url)
        LOG.schreiben(f"Discord: Kanal „{e['discord_ziele'][zid]['name']}“ geändert" + (" – neuer Webhook, bitte testen." if url else "."), "ok")
        return self.zustand()

    def discord_ziel_testen(self, zid):
        zid = str(zid)
        def test():
            e = einstellungen.lesen()
            if zid not in e["discord_ziele"]: raise RuntimeError("Diesen Discord-Kanal gibt es nicht.")
            name = e["discord_ziele"][zid].get("name"); hook = tresor.webhook_lesen(zid)
            try:
                if not hook: raise RuntimeError("Kein Webhook eingetragen.")
                info = discord.testen(hook)
            except Exception as f:
                if zid == "1": einstellungen.aendern(lambda d: d["plattformen"]["discord"].update(geprueft=None))
                else: einstellungen.aendern(lambda d: d["discord_ziele"][zid].update(geprueft=None))
                verlauf("test", f"Discord-Kanal „{name}“: Test fehlgeschlagen – {f}", ok=False, plattform="discord"); raise
            g = {"zeit": time.strftime("%d.%m.%Y %H:%M"), "info": info}
            if zid == "1": einstellungen.aendern(lambda d: d["plattformen"]["discord"].update(geprueft=g))
            else: einstellungen.aendern(lambda d: d["discord_ziele"][zid].update(geprueft=g))
            LOG.schreiben(f"✔ Discord-Kanal „{name}“: {info}", "ok"); verlauf("test", f"Discord-Kanal „{name}“: OK – {info}", plattform="discord")
            return f"Kanal „{name}“ funktioniert – {info}"
        return aufgabe("Discord-Kanal testen", test)

    def discord_ziel_loeschen(self, zid):
        zid = str(zid)
        if zid == "1": raise ValueError("Der Hauptkanal bleibt – du kannst nur seinen Webhook ändern oder löschen.")
        umgehaengt = []
        def f(d):
            if zid not in d["discord_ziele"]: raise ValueError("Diesen Discord-Kanal gibt es nicht.")
            umgehaengt.append(d["discord_ziele"].pop(zid).get("name"))
            if str(d["plattformen"]["discord"].get("ziel")) == zid: d["plattformen"]["discord"]["ziel"] = "1"; umgehaengt.append("live")
            for art in einstellungen.VIDEO_ARTEN:
                if str(d["meldungen"][art].get("discord_ziel")) == zid: d["meldungen"][art]["discord_ziel"] = "1"; umgehaengt.append(art)
        einstellungen.aendern(f); tresor.webhook_loeschen(zid)
        name, arten = umgehaengt[0], umgehaengt[1:]
        LOG.schreiben(f"Discord: Kanal „{name}“ gelöscht." + (f" {', '.join(einstellungen.ARTEN[a] for a in arten)} geht jetzt in den Hauptkanal." if arten else ""), "warn" if arten else "info")
        verlauf("einstellung", f"Discord: Kanal „{name}“ gelöscht", plattform="discord")
        return self.zustand()

    # ---------- Meta: Seite per Token finden (Einrichtung Facebook/Instagram) ----------
    def meta_seiten_suchen(self, token):
        """Sucht mit einem Systemnutzer- oder Nutzer-Token die Seiten. Gibt nur Namen und IDs zurück, die Seiten-Tokens bleiben hier."""
        seiten = meta.seiten_suchen(token)
        _GEFUNDEN.clear(); _GEFUNDEN.update({s["id"]: s for s in seiten})
        LOG.schreiben(f"Meta: {len(seiten)} Seite(n) gefunden" + (": " + ", ".join(s["name"] for s in seiten) if seiten else " – ist der Token der Seite zugewiesen?"), "ok" if seiten else "warn")
        return [{"id": s["id"], "name": s["name"], "ig_name": s["ig_name"], "ig": bool(s["ig_id"])} for s in seiten]

    def meta_seite_waehlen(self, seiten_id, mit_instagram=True):
        """Übernimmt eine gefundene Seite. Drei Fälle je Plattform:
        - dieselbe Seite / dasselbe Instagram-Konto wie bisher = nur der Schlüssel wird erneuert, Schalter und Test bleiben
          (sonst würden Meldungen nach dem Erneuern des 60-Tage-Schlüssels unbemerkt ausbleiben);
        - andere Seite / anderes Konto = neu: ungetestet und ausgeschaltet;
        - ein gespeicherter Instagram-Zugang, der nicht zu dieser Seite gehört (Seite gewechselt, Haken aus, anderes Konto),
          wird gelöscht und ausgeschaltet – sonst könnte der nächste Post aufs alte Konto gehen."""
        s = _GEFUNDEN.get(str(seiten_id))
        if not s: raise ValueError("Seite nicht (mehr) in der Liste – bitte nochmal suchen.")
        try: alt_fb = tresor.lesen("facebook"); alt_ig = tresor.lesen("instagram")
        except tresor.TresorFehler: alt_fb = alt_ig = {}
        gleiche_seite = bool(alt_fb.get("page_id")) and alt_fb.get("page_id") == s["id"] and bool(alt_fb.get("page_token"))
        ig_neu = bool(mit_instagram and s["ig_id"])
        gleiches_ig = ig_neu and gleiche_seite and alt_ig.get("user_id") == s["ig_id"] and bool(alt_ig.get("token"))
        ergebnis = {}
        if gleiche_seite:
            tresor.speichern("facebook", {"page_token": s["token"]}); ergebnis["facebook"] = "erneuert"
        else:
            self.zugang_speichern("facebook", {"page_id": s["id"], "page_token": s["token"]}); ergebnis["facebook"] = "neu"
        if gleiches_ig:
            tresor.speichern("instagram", {"token": s["token"]}); ergebnis["instagram"] = "erneuert"
        elif ig_neu:
            self.zugang_speichern("instagram", {"user_id": s["ig_id"], "token": s["token"]}); ergebnis["instagram"] = "neu"
        elif any(alt_ig.values()) and not (gleiche_seite and alt_ig.get("user_id") and alt_ig.get("user_id") == s["ig_id"]):
            tresor.loeschen("instagram")
            einstellungen.aendern(lambda d: d["plattformen"]["instagram"].update(geprueft=None, an=False))
            ergebnis["instagram"] = "entfernt"
        else:
            ergebnis["instagram"] = "unveraendert" if any(alt_ig.values()) else "keins"
        _GEFUNDEN.clear()
        ig_text = {"erneuert": f"Instagram @{s['ig_name']}: Schlüssel erneuert, Einstellungen bleiben.",
                   "neu": f"Instagram @{s['ig_name']}: neu übernommen – ungetestet und AUSGESCHALTET.",
                   "entfernt": "Der bisherige Instagram-Zugang gehörte nicht zu dieser Seite und wurde entfernt (Instagram ist aus).",
                   "unveraendert": "Instagram unverändert (alter Schlüssel – zum Erneuern den Haken setzen).",
                   "keins": ""}[ergebnis["instagram"]]
        fb_text = (f"Facebook „{s['name']}“: Schlüssel erneuert, Einstellungen bleiben." if ergebnis["facebook"] == "erneuert"
                   else f"Facebook „{s['name']}“: neu übernommen – ungetestet und AUSGESCHALTET.")
        text = " ".join(t for t in (fb_text, ig_text) if t)
        neu = "neu" in ergebnis.values()
        text += " Jetzt testen" + (" und danach wieder einschalten (Übersicht bzw. Einrichtung 9)." if neu else " – zur Sicherheit einmal.")
        LOG.schreiben("Meta: " + text, "warn" if neu or ergebnis["instagram"] == "entfernt" else "ok")
        verlauf("einstellung", f"Meta: Seite „{s['name']}“ übernommen (Facebook {ergebnis['facebook']}, Instagram {ergebnis['instagram']})", plattform="facebook")
        return {**self.zustand(), "meta_ergebnis": {**ergebnis, "text": text}}

    # ---------- Twitch (Anmeldung per Gerätecode) ----------
    def twitch_anmelden_start(self, client_id):
        cid = twitch.client_id_pruefen(client_id)
        einstellungen.aendern(lambda d: d["twitch"].update(client_id=cid))
        a = twitch.geraet_start(cid)
        TWITCH_ANMELDUNG.update(status="wartet", text="Code auf twitch.tv/activate eingeben und zustimmen …", code=a.get("user_code", ""),
                                uri=a.get("verification_uri", "https://www.twitch.tv/activate"), ende=time.time() + int(a.get("expires_in") or 1800))
        intervall = max(1, int(a.get("interval") or 5)); dc = a["device_code"]
        def abholen():
            nonlocal intervall
            while TWITCH_ANMELDUNG["status"] == "wartet":
                if time.time() > TWITCH_ANMELDUNG["ende"]:
                    TWITCH_ANMELDUNG.update(status="abgelaufen", text="Der Code ist abgelaufen – bitte nochmal „Mit Twitch anmelden“."); return
                time.sleep(intervall)
                try: r = twitch.geraet_abholen(cid, dc)
                except Exception as f:
                    TWITCH_ANMELDUNG.update(status="fehler", text=str(f)); LOG.schreiben(f"Twitch-Anmeldung: {f}", "fehler"); return
                if r == "langsamer": intervall += 5; continue
                if not r: continue
                try:
                    info = twitch.pruefen(r["access_token"])
                    if not info: raise RuntimeError("Token von Twitch ungültig.")
                    tresor.speichern("twitch", {"access_token": r["access_token"], "refresh_token": r.get("refresh_token", "")})
                    def setzen(d):
                        d["twitch"].update(login=info.get("login", ""), user_id=str(info.get("user_id", "")), an=True,
                                           geprueft={"zeit": time.strftime("%d.%m.%Y %H:%M"), "info": f"angemeldet als {info.get('login')}"})
                        if not d["stream"]["links"].get("twitch") and info.get("login"): d["stream"]["links"]["twitch"] = f"https://twitch.tv/{info['login']}"
                    einstellungen.aendern(setzen)
                except Exception as f:
                    TWITCH_ANMELDUNG.update(status="fehler", text=str(f)); LOG.schreiben(f"Twitch-Anmeldung: {f}", "fehler"); return
                TWITCH_ANMELDUNG.update(status="ok", text=f"Angemeldet als {info.get('login')}.", code="")
                LOG.schreiben(f"✔ Twitch: angemeldet als {info.get('login')} (ohne besondere Rechte).", "ok")
                verlauf("test", f"Twitch: angemeldet als {info.get('login')}", plattform="twitch")
                if K.twitch: K.twitch.neu_verbinden()
                return
        threading.Thread(target=abholen, daemon=True, name="Twitch-Anmeldung").start()
        LOG.schreiben("Twitch-Anmeldung gestartet – den Code aus dem Fenster auf twitch.tv/activate eingeben.")   # Code nie ins Protokoll (wird zur Fehlersuche geteilt)
        return self.twitch_anmelde_status()

    def twitch_anmelde_status(self):
        return {k: TWITCH_ANMELDUNG[k] for k in ("status", "text", "code", "uri")}

    def twitch_seite_oeffnen(self):
        u = TWITCH_ANMELDUNG.get("uri") or ""
        if not u.startswith("https://www.twitch.tv/activate"): return {"ok": False, "fehler": "Keine Twitch-Anmeldeseite offen."}
        webbrowser.open(u); return {"ok": True}

    def twitch_testen(self):
        def test():
            e = einstellungen.lesen()["twitch"]
            if not e.get("user_id"): raise RuntimeError("Twitch: nicht angemeldet.")
            k = twitch.kanal(e["user_id"]); st = twitch.stream(e["user_id"])
            info = f"{e.get('login')}: Titel „{k['titel'] or '–'}“, Kategorie „{k['spiel'] or '–'}“, {'gerade LIVE' if st else 'nicht live'}"
            einstellungen.aendern(lambda d: d["twitch"].update(geprueft={"zeit": time.strftime("%d.%m.%Y %H:%M"), "info": info}))
            LOG.schreiben(f"✔ Twitch: {info}", "ok"); return info
        return aufgabe("Twitch testen", test)

    def twitch_abmelden(self):
        e = einstellungen.lesen()["twitch"]
        try:
            z = tresor.lesen("twitch")
            if z.get("access_token") and e.get("client_id"): twitch.widerrufen(e["client_id"], z["access_token"])
        except tresor.TresorFehler: pass
        tresor.loeschen("twitch")
        einstellungen.aendern(lambda d: d["twitch"].update(an=False, login="", user_id="", geprueft=None))
        TWITCH_ANMELDUNG.update(status="", text="", code="")
        if K.twitch: K.twitch.neu_verbinden()
        LOG.schreiben("Twitch: abgemeldet (Anmeldung bei Twitch widerrufen)."); verlauf("einstellung", "Twitch abgemeldet", plattform="twitch")
        return self.zustand()

    # ---------- YouTube (Anmeldung im Browser bei Google, ab 0.7.0) ----------
    def youtube_anmelden_start(self, client_id, client_secret=""):
        cid = youtube.client_id_pruefen(client_id); sec = youtube.secret_pruefen(client_secret)
        if sec: tresor.speichern("youtube", {"client_secret": sec})
        sec = tresor.lesen("youtube").get("client_secret")
        if not sec: raise ValueError("Bitte auch den Clientschlüssel (Client Secret) eintragen.")
        einstellungen.aendern(lambda d: d["youtube"].update(client_id=cid))
        alt = YT_ANMELDUNG.get("laeuft")
        if alt: alt.schliessen()                       # eine ältere, noch offene Anmeldung beenden
        def fertig(r):
            if not r.get("refresh_token"): raise RuntimeError("Google hat kein Refresh-Token geschickt – bitte unter myaccount.google.com → Sicherheit → Drittanbieter-Zugriff die App entfernen und neu anmelden.")
            tresor.speichern("youtube", {"access_token": r["access_token"], "refresh_token": r["refresh_token"]})
            youtube.ZUGANG.gesetzt(r.get("expires_in"))
            try: k = youtube.kanal_info()
            except Exception as f:   # Wunsch 29: Anmeldung gespeichert, aber Kanal nicht lesbar → Grund nennen, mit „Testen“ abschließen
                raise RuntimeError(f"Bei Google angemeldet, aber den Kanal konnte die App nicht lesen: {f} Danach in der App „Testen“ drücken – "
                                   "eine neue Anmeldung ist nur nötig, wenn das falsche Konto oder der falsche Kanal gewählt war.")
            wer = self._yt_kanal_uebernehmen(k)
            YT_ANMELDUNG.update(status="ok", text=f"Angemeldet als {wer}.", uri="", laeuft=None)
            return f"YouTube: angemeldet als {wer}."
        def fehler(text, abgelaufen=False):
            if YT_ANMELDUNG.get("laeuft") is not anm: return   # inzwischen neu gestartet
            YT_ANMELDUNG.update(status="abgelaufen" if abgelaufen else "fehler", text=text, uri="", laeuft=None)
            LOG.schreiben(f"YouTube-Anmeldung: {text}", "warn" if abgelaufen else "fehler")
        anm = youtube.BrowserAnmeldung(cid, sec, fertig, fehler)
        YT_ANMELDUNG.update(status="wartet", uri=anm.adresse, laeuft=anm,
                            text="Im Browser bei Google anmelden: Warnseite „Google hat diese App nicht überprüft“ → „Erweitert“ → „… öffnen (unsicher)“ "
                                 "(bei deiner eigenen Google-App normal), dann Konto bzw. Kanal wählen und „Weiter“. Zeigt Google einen Fehler wie "
                                 "„invalid_request“ oder „redirect_uri_mismatch“, ist der Client nicht vom Typ „Desktopanwendung“.")
        try: webbrowser.open(anm.adresse)
        except Exception: pass                         # Knopf „Anmeldeseite öffnen“ bleibt
        LOG.schreiben("YouTube-Anmeldung gestartet – die Google-Seite öffnet sich im Browser.")
        return self.youtube_anmelde_status()

    def _yt_kanal_uebernehmen(self, k):
        """Kanal nach erfolgreicher Anmeldung eintragen (Anmeldung oder „Testen“ nach unvollständiger Anmeldung)."""
        wer = k["handle"] or k["name"]
        def setzen(d):
            d["youtube"].update(kanal_id=k["id"], kanal_name=k["name"], handle=k["handle"], an=True,
                                geprueft={"zeit": time.strftime("%d.%m.%Y %H:%M"), "info": f"angemeldet als {wer}"})
            if not d["stream"]["links"].get("youtube"): d["stream"]["links"]["youtube"] = youtube.kanal_link(k["handle"], k["id"])
        einstellungen.aendern(setzen)
        LOG.schreiben(f"✔ YouTube: angemeldet als {wer} (nur Lese-Recht).", "ok")
        verlauf("test", f"YouTube: angemeldet als {wer}", plattform="youtube")
        if K.youtube: K.youtube.neu_verbinden()
        return wer

    def youtube_anmelde_status(self):
        return {k: YT_ANMELDUNG[k] for k in ("status", "text", "uri")}

    def youtube_seite_oeffnen(self):
        u = YT_ANMELDUNG.get("uri") or ""
        if YT_ANMELDUNG.get("status") != "wartet" or not u.startswith(youtube.AUTH + "?"): return {"ok": False, "fehler": "Keine Google-Anmeldung offen."}
        webbrowser.open(u); return {"ok": True}

    def youtube_testen(self):
        def test():
            e = einstellungen.lesen()["youtube"]
            if not e.get("kanal_id"):
                try: hat_token = bool(tresor.lesen("youtube").get("refresh_token"))
                except tresor.TresorFehler: hat_token = False
                if not hat_token: raise RuntimeError("YouTube: nicht angemeldet.")
                wer = self._yt_kanal_uebernehmen(youtube.kanal_info())   # Anmeldung war gespeichert, Kanal fehlte noch (Wunsch 29)
                YT_ANMELDUNG.update(status="ok", text=f"Angemeldet als {wer}.", uri="", laeuft=None)
            k = youtube.kanal_info(); l = youtube.live()
            jetzt = "gerade LIVE: „" + l["titel"] + "“" + (" (privat – wird nicht gemeldet)" if l["privat"] else "") if l else "nicht live"
            info = f"{k['handle'] or k['name']}: {jetzt}"
            einstellungen.aendern(lambda d: d["youtube"].update(kanal_name=k["name"], handle=k["handle"], geprueft={"zeit": time.strftime("%d.%m.%Y %H:%M"), "info": info}))
            if K.youtube: K.youtube.neu_verbinden()
            LOG.schreiben(f"✔ YouTube: {info}", "ok"); return info
        return aufgabe("YouTube testen", test)

    def youtube_abmelden(self):
        try:
            z = tresor.lesen("youtube")
            if z.get("refresh_token") or z.get("access_token"): youtube.widerrufen(z.get("refresh_token") or z["access_token"])
        except tresor.TresorFehler: pass
        tresor.loeschen("youtube", nur=("access_token", "refresh_token"))   # Clientschlüssel bleibt für die nächste Anmeldung
        einstellungen.aendern(lambda d: d["youtube"].update(an=False, kanal_id="", kanal_name="", handle="", geprueft=None))
        if YT_ANMELDUNG.get("laeuft"): YT_ANMELDUNG["laeuft"].schliessen()
        YT_ANMELDUNG.update(status="", text="", uri="", laeuft=None)
        if K.youtube: K.youtube.neu_verbinden()
        LOG.schreiben("YouTube: abgemeldet (Anmeldung bei Google widerrufen)."); verlauf("einstellung", "YouTube abgemeldet", plattform="youtube")
        return self.zustand()

    # ---------- Kick (App-Token, kein Login) ----------
    def kick_speichern(self, client_id, client_secret, kanal):
        cid = kick.client_id_pruefen(client_id); sec = kick.secret_pruefen(client_secret); slug = kick.slug_pruefen(kanal)
        if not sec and not tresor.stand("kick")["da"]: raise ValueError("Bitte auch das Client-Secret eintragen.")
        if sec: tresor.speichern("kick", {"client_secret": sec})
        kick.TOKEN.vergessen()
        def f(d):
            d["kick"].update(client_id=cid, slug=slug, user_id="", geprueft=None, an=False)
            if not d["stream"]["links"].get("kick"): d["stream"]["links"]["kick"] = f"https://kick.com/{slug}"
        einstellungen.aendern(f)
        if K.kick: K.kick.neu_verbinden()
        LOG.schreiben(f"Kick: Zugang für Kanal „{slug}“ gespeichert. Jetzt bitte testen.", "ok"); verlauf("einstellung", "Kick: Zugang gespeichert", plattform="kick")
        return self.zustand()

    def kick_testen(self):
        def test():
            e = einstellungen.lesen()["kick"]
            if not (e.get("client_id") and e.get("slug")): raise RuntimeError("Kick: erst Client-ID, Client-Secret und Kanal speichern.")
            try:
                k = kick.kanal(e["slug"])
            except Exception:
                einstellungen.aendern(lambda d: d["kick"].update(geprueft=None, an=False)); raise
            info = f"{k['slug']}: Titel „{k['titel'] or '–'}“, Kategorie „{k['spiel'] or '–'}“, {'gerade LIVE' if k['live'] else 'nicht live'}"
            erstes = not e.get("geprueft")
            einstellungen.aendern(lambda d: d["kick"].update(user_id=k["user_id"], geprueft={"zeit": time.strftime("%d.%m.%Y %H:%M"), "info": info},
                                                             **({"an": True} if erstes else {})))
            if K.kick: K.kick.neu_verbinden()
            LOG.schreiben(f"✔ Kick: {info}", "ok"); verlauf("test", f"Kick: Zugang OK – {info}", plattform="kick"); return info
        return aufgabe("Kick testen", test)

    def youtube_entfernen(self):
        """„Zugang ganz entfernen“: abmelden (Widerruf bei Google) und zusätzlich Clientschlüssel, Client-ID, Kanal und gemerkte Videos löschen."""
        self.youtube_abmelden()
        tresor.loeschen("youtube")
        einstellungen.aendern(lambda d: d["youtube"].update(client_id="", an=False, kanal_id="", kanal_name="", handle="", geprueft=None))
        if K.videos: K.videos.vergessen()
        else: (pfade.DATEN / "videos.json").unlink(missing_ok=True)
        LOG.schreiben("YouTube: Zugang ganz entfernt (Clientschlüssel, Client-ID, Kanal und gemerkte Videos gelöscht).")
        verlauf("einstellung", "YouTube: Zugang ganz entfernt", plattform="youtube")
        return self.zustand()

    def twitch_entfernen(self):
        """„Zugang ganz entfernen“: abmelden (Widerruf bei Twitch) und zusätzlich die Client-ID löschen."""
        self.twitch_abmelden()
        einstellungen.aendern(lambda d: d["twitch"].update(client_id=""))
        LOG.schreiben("Twitch: Zugang ganz entfernt (Client-ID gelöscht)."); verlauf("einstellung", "Twitch: Zugang ganz entfernt", plattform="twitch")
        return self.zustand()

    # ---------- Aufbewahrung und Löschen (Wünsche 32/33, YouTube-Richtlinie III.E.4) ----------
    def taeglich_pflegen(self):
        """Beim Start und einmal täglich: Protokoll/Verlauf älter als 30 Tage löschen, gemerkte Videos aufräumen,
        YouTube-Kanalname und @Handle neu lesen (1 Einheit Kontingent)."""
        dateien, eintraege = protokoll.aufraeumen()
        videos_n = K.videos.aufraeumen() if K.videos else 0
        kanal = ""
        e = einstellungen.lesen()["youtube"]
        if e.get("kanal_id") and tresor.stand("youtube")["felder"].get("refresh_token"):
            try:
                k = youtube.kanal_info()
                if k["id"] == e["kanal_id"]:
                    einstellungen.aendern(lambda d: d["youtube"].update(kanal_name=k["name"], handle=k["handle"]))
                    kanal = k["handle"] or k["name"]
                else: LOG.schreiben("YouTube: Die Anmeldung gehört inzwischen zu einem anderen Kanal – bitte unter Einrichtung prüfen.", "warn")
            except Exception as f: LOG.schreiben(f"YouTube: Kanalname nicht aufgefrischt – {f}", "warn")
        if dateien or eintraege or videos_n:
            LOG.schreiben(f"Aufgeräumt (älter als {protokoll.AUFBEWAHRUNG_TAGE} Tage): {dateien} Protokoll-Datei(en), {eintraege} Verlauf-Einträge, {videos_n} gemerkte Video-Einträge.")
        installer = updates.aufraeumen()
        update = updates.pruefen()["status"] if updates.an() else "aus"
        return {"protokoll_dateien": dateien, "verlauf": eintraege, "videos": videos_n, "kanal": kanal, "update": update, "installer": installer}

    # ---------- Versionen und Updates ----------
    def versionen(self):
        """Versionsverlauf (app/versionen.md), Stand der Update-Suche und – einmal nach einem Update – was neu ist."""
        return {"version": pfade.VERSION, "eintraege": updates.verlauf_lesen(), "neu": updates.neu_seit_abholen(), "update": updates.status_fuer_ui()}
    def update_status(self): return updates.status_fuer_ui()
    def update_pruefen(self): return updates.pruefen()
    def update_seite_oeffnen(self):
        webbrowser.open(updates.STAND["seite"] or updates.SEITE); return {"ok": True}
    def update_installieren(self):
        if self._stream_laeuft():
            raise ValueError("Gerade läuft ein Stream oder es wird gepostet – das Update bitte danach installieren.")
        if not K.beenden: raise ValueError("Die App kann sich hier nicht selbst beenden.")
        return updates.installieren(K.beenden)
    def _stream_laeuft(self):
        if laeuft() or (K.ablauf and K.ablauf.post_lock.locked()): return True
        s = K.ablauf.sitzung() if K.ablauf else None
        if s and s.get("ende") is None and s.get("status") in ("wartet", "postet", "gepostet", "teilweise", "fehler", "nichts", "zu_spaet", "abgebrochen"): return True
        return any(w and w.zustand.get("live") for w in (K.waechter, K.twitch, K.youtube, K.kick))

    def verlauf_protokoll_loeschen(self):
        protokoll.alles_loeschen()
        LOG.schreiben("Verlauf und Protokoll gelöscht (Knopf in den Einstellungen).")
        return {"ok": True}

    def kick_entfernen(self):
        tresor.loeschen("kick"); kick.TOKEN.vergessen()
        einstellungen.aendern(lambda d: d["kick"].update(an=False, client_id="", slug="", user_id="", geprueft=None))
        if K.kick: K.kick.neu_verbinden()
        LOG.schreiben("Kick: Zugang entfernt."); verlauf("einstellung", "Kick: Zugang entfernt", plattform="kick")
        return self.zustand()

    def zugang_loeschen(self, p):
        if p not in tresor.FELDER or p in EIGENE_SCHRITTE or (p in programme.PROGRAMME and p != "obs"): raise ValueError("Unbekannter Zugang.")
        name = NAMEN[p]
        if p == "obs":   # das gewählte Programm (OBS, PRISM, Streamlabs …)
            a = programme.art(einstellungen.lesen()); name = programme.PROGRAMME[a]["kurz"]
            if programme.PROGRAMME[a]["geheim"]: tresor.loeschen(a)
            einstellungen.aendern(lambda d: d[a].update(geprueft=None))
            if K.waechter: K.waechter.neu_verbinden()
        else:
            tresor.loeschen(p); einstellungen.aendern(lambda d: d["plattformen"][p].update(geprueft=None, an=False))
        LOG.schreiben(f"{name}: Zugang gelöscht."); verlauf("einstellung", f"{name}: Zugang gelöscht", plattform=p)
        return self.zustand()

    def zugang_testen(self, p):
        if p not in tresor.FELDER or p in EIGENE_SCHRITTE or (p in programme.PROGRAMME and p != "obs"): raise ValueError("Unbekannter Zugang.")
        e0 = einstellungen.lesen(); a = programme.art(e0)
        name = programme.PROGRAMME[a]["kurz"] if p == "obs" else NAMEN[p]
        def test():
            LOG.schreiben(f"▶ {name}: Zugang testen (es wird nichts gepostet)", "titel")
            e = einstellungen.lesen()
            if p == "obs":   # 0.17.0: das gewählte Programm
                try: info = programme.testen(a, e[a]["host"], e[a]["port"], programme.geheim(a))
                except ConnectionRefusedError: raise RuntimeError(f"{name} antwortet nicht.")
                einstellungen.aendern(lambda d: d[a].update(geprueft={"zeit": time.strftime("%d.%m.%Y %H:%M"), "info": info}))
                if K.waechter: K.waechter.neu_verbinden()
            else:
                if not tresor.vorhanden(p): raise RuntimeError("Kein Zugang eingetragen.")
                z = tresor.lesen(p)
                info = {"discord": lambda: discord.testen(z["webhook"]), "x": lambda: x.testen(z),
                        "facebook": lambda: meta.fb_testen(z), "instagram": lambda: meta.ig_testen(z)}[p]()
                einstellungen.aendern(lambda d: d["plattformen"][p].update(geprueft={"zeit": time.strftime("%d.%m.%Y %H:%M"), "info": info}))
            LOG.schreiben(f"✔ {name}: Zugang funktioniert – {info}", "ok")
            verlauf("test", f"{name}: Zugang OK – {info}", plattform=p)
            return f"Zugang funktioniert – {info}"
        def mit_fehler():
            try: return test()
            except Exception as f:
                if p == "obs": einstellungen.aendern(lambda d: d[a].update(geprueft=None))
                else:   # nicht getestet = postet nicht (bereit() verlangt den Test); der Schalter bleibt, wie er ist
                    einstellungen.aendern(lambda d: d["plattformen"][p].update(geprueft=None))
                    LOG.schreiben(f"{NAMEN[p]}: Bis zu einem erfolgreichen Test wird nicht gepostet.", "warn")
                verlauf("test", f"{name}: Test fehlgeschlagen – {f}", ok=False, plattform=p)
                raise
        return aufgabe(f"{name} testen", mit_fehler)

    def obs_neu_verbinden(self):
        if K.waechter: K.waechter.neu_verbinden()
        return True

    # ---------- Posten ----------
    def trockenlauf(self, art="live"):
        if art in einstellungen.VIDEO_ARTEN: return K.videos.trockenlauf(art)
        return K.ablauf.trockenlauf()
    def video_nachposten(self, vid):
        return aufgabe("Video nachposten", lambda: K.videos.nachposten(str(vid)))
    def video_unklar_klaeren(self, vid, p, angekommen): return K.videos.unklar_klaeren(str(vid), p, bool(angekommen))
    def jetzt_posten(self, p=None):
        nur = [p] if p else None
        if p and p not in PLATTFORMEN: raise ValueError("Unbekannte Plattform.")
        return aufgabe("Jetzt posten" + (f" ({NAMEN[p]})" if p else ""), lambda: K.ablauf.jetzt_posten(nur))
    def unklar_klaeren(self, p, angekommen): return K.ablauf.unklar_klaeren(p, bool(angekommen))

    # ---------- Sonstiges ----------
    def ordner_oeffnen(self, was):
        ziel = {"daten": pfade.DATEN, "protokolle": pfade.PROTOKOLLE}.get(was)
        if ziel and ziel.exists() and hasattr(os, "startfile"): os.startfile(str(pfade.fuer_explorer(ziel))); return {"ok": True}
        return {"ok": False, "fehler": f"Ordner: {ziel}"}
    def link_oeffnen(self, name):
        u = LINKS.get(name)
        if not u: return {"ok": False, "fehler": "Unbekannter Link."}
        webbrowser.open(u); return {"ok": True}
