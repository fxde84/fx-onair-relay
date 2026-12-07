"""Vom Live-Start zum Post: Wartezeit, „nur einmal pro Stream“, Pausen, Trockenlauf.

Regeln
- Eine Stream-Sitzung beginnt mit dem Live-Start. Startet der Stream innerhalb von „neustart_fenster“ Minuten nach dem Ende
  (oder nach einer abgerissenen Verbindung zu OBS) erneut, ist es dieselbe Sitzung: kein zweiter Post.
  Ausnahme: Die vorige Sitzung wurde vor dem Posten beendet („abgebrochen“, z. B. kurzer Test-Stream) und der neue Stream
  beginnt erst nach ihrem Ende → neuer Stream, es wird normal gepostet (es gab ja noch keinen Post).
- Gepostet wird erst nach „wartezeit“ Sekunden. Endet der Stream vorher, wird nichts gepostet (z. B. kurzer Test-Stream).
- Bemerkt die App einen Stream erst, wenn er schon länger als „spaet_max“ Minuten läuft, postet sie nicht mehr.
- Eine Plattform postet nur, wenn sie eingeschaltet, nicht pausiert, mit Zugang versehen und erfolgreich getestet ist.
  Die Pause wird direkt vor dem Senden noch einmal frisch gelesen (letzte Sperre).
"""
import datetime, json, os, threading, time
from . import bilder, discord, einstellungen, hinweis, meta, netz, pfade, tresor, vorlagen, x
from .einstellungen import NAMEN, PLATTFORMEN
from .protokoll import LOG, verlauf

ZUSTAND_TEXT = {"ok": "gepostet", "fehler": "Fehler", "unklar": "unklar – bitte nachsehen", "aus": "ausgeschaltet", "pause": "pausiert",
                "ungeprueft": "Zugang nicht getestet", "ohne_zugang": "kein Zugang", "trocken": "Trockenlauf",
                "ohne_bild": "kein Bild – Instagram braucht eins", "ohne_facebook": "braucht den Facebook-Zugang (für das Hilfsbild)",
                "facebook_pause": "Facebook ist pausiert – Instagram braucht es für das Hilfsbild",
                "ohne_ziel": "der gewählte Discord-Kanal fehlt – unter Einrichtung → Discord neu zuordnen"}

QUELLEN = {"obs": "OBS", "twitch": "Twitch", "youtube": "YouTube", "kick": "Kick"}

def ziel_fuer(e, art="live"):
    """Discord-Kanal (Ziel-ID) für die Meldungsart."""
    return str((e["plattformen"]["discord"] if art == "live" else e["meldungen"][art]).get("ziel" if art == "live" else "discord_ziel") or "1")

def ziel_geprueft(e, zid):
    """Test-Ergebnis eines Discord-Ziels. Ziel „1“ = Hauptkanal, sein Test steht wie bisher unter plattformen.discord.geprueft."""
    if zid == "1": return e["plattformen"]["discord"].get("geprueft")
    return (e["discord_ziele"].get(zid) or {}).get("geprueft")

def bereit(p, e=None, art="live"):
    """(True, "") oder (False, Code) – ob p jetzt für diese Meldungsart posten darf.
    Live-Start: Schalter der Plattform. Video/Short: eigener Schalter je Meldungsart. Pause, Test und Zugang gelten für alle Arten."""
    e = e or einstellungen.lesen(); c = e["plattformen"][p]
    if art == "live":
        if not c.get("an"): return False, "aus"
    elif not e["meldungen"][art]["plattformen"].get(p): return False, "aus"
    if c.get("pause"): return False, "pause"
    if p == "discord":
        zid = ziel_fuer(e, art)
        if zid not in e["discord_ziele"]: return False, "ohne_ziel"
        if not ziel_geprueft(e, zid): return False, "ungeprueft"
        if not tresor.webhook_da(zid): return False, "ohne_zugang"
        return True, ""
    if not c.get("geprueft"): return False, "ungeprueft"
    if not tresor.vorhanden(p): return False, "ohne_zugang"
    if p == "instagram":   # Weg a: Bild wird über die Facebook-Seite bereitgestellt (bei Videos: Vorschaubild, wird beim Senden geladen)
        if art == "live" and not bilder.laden(c.get("bild")): return False, "ohne_bild"
        if not tresor.vorhanden("facebook"): return False, "ohne_facebook"
        if e["plattformen"]["facebook"].get("pause"): return False, "facebook_pause"
    return True, ""

def senden(p, text, bild, art="live", e=None, variante=None, w=None, bild_url=None):
    """Eine Meldung an eine Plattform senden. Rückgabe {"s": ok/fehler/unklar/pause/…, …}. Für Live-Start und Videos gleich.
    variante: Nummer der Textvariante (nur, wenn es mehrere gibt) – steht dann in Protokoll, Verlauf und Ergebnis.
    w: Platzhalter-Werte (für die Embed-Nachricht), bild_url: Vorschaubild des Videos (Bildquelle „vorschaubild“)."""
    e = e or einstellungen.lesen(); zeit = time.strftime("%H:%M:%S")
    was = ("" if art == "live" else f" ({einstellungen.ARTEN[art]})") + (f" (Variante {variante})" if variante else "")
    if not text: return {"s": "fehler", "fehler": "Text ist leer", "zeit": zeit}
    frisch = einstellungen.lesen()["plattformen"]
    if frisch[p].get("pause"):   # letzte Sperre: Pause frisch lesen
        return {"s": "pause", "zeit": zeit}
    if p == "instagram" and frisch["facebook"].get("pause"): return {"s": "facebook_pause", "zeit": zeit}
    mehr = {}
    try:
        if p == "discord":
            c = e["plattformen"]["discord"] if art == "live" else e["meldungen"][art]
            zid = ziel_fuer(e, art); hook = tresor.webhook_lesen(zid)
            if not hook: raise RuntimeError("Für diesen Discord-Kanal ist kein Webhook gespeichert.")
            nb = None
            if c.get("karte"):   # Embed-Nachricht (0.13.0: frei gestaltetes Design, {text} = gewählte Textvariante)
                design = c.get("nachricht") or discord.standard(art)
                if not discord.nutzt_eigenes(design): bild = None   # eigenes Bild nur anhängen, wenn das Design es zeigt
                nb = discord.nachricht_bauen(design, {**(w or {}), "text": text}, art, bild_name=bild[0] if bild else None, vorschaubild_url=bild_url)
                for h in nb["hinweise"]: LOG.schreiben(f"Discord{was}: {h}", "warn")
            info = {}
            pid = discord.senden(hook, text, c.get("rolle", "") if c.get("ping") else "", bild, nachricht=nb, info=info)
            mehr = {"ziel": zid, **({"karte": True, "anhang_url": info.get("anhang_url") or ""} if nb else {})}
        elif p == "x":
            pid = x.posten(tresor.lesen("x"), text, bild[1] if bild else None)
        elif p == "facebook":
            pid = meta.fb_posten(tresor.lesen("facebook"), text, bild)
        else:
            pid = meta.ig_posten(tresor.lesen("instagram"), tresor.lesen("facebook"), text, bild, melden=LOG.schreiben)
        LOG.schreiben(f"✔ {NAMEN[p]}{was}: gepostet (ID {pid})", "ok")
        verlauf("post", f"{NAMEN[p]}{was}: gepostet", plattform=p, id=pid, inhalt=text, meldung=art)
        return {"s": "ok", "id": pid, "zeit": zeit, "text": text, **mehr, **({"variante": variante} if variante else {})}
    except netz.Unklar as f:
        LOG.schreiben(f"{NAMEN[p]}{was}: {f} – vielleicht angekommen. Bitte nachsehen; die App sendet nicht automatisch nochmal.", "fehler")
        verlauf("post", f"{NAMEN[p]}{was}: unklar – {f}", ok=False, plattform=p, meldung=art)
        return {"s": "unklar", "fehler": str(f), "zeit": zeit}
    except (RuntimeError, ValueError, tresor.TresorFehler) as f:
        LOG.schreiben(f"✖ {NAMEN[p]}{was}: {f}", "fehler")
        verlauf("post", f"{NAMEN[p]}{was}: {f}", ok=False, plattform=p, meldung=art)
        return {"s": "fehler", "fehler": str(f), "zeit": zeit}

def ansicht(p, e, w, art="live", text=""):
    """Für die Vorschau im Plattform-Look: Ping und – als Embed-Nachricht – die fertig gebaute Nachricht (Bildplätze als Marken)."""
    if p != "discord": return {}
    c = e["plattformen"]["discord"] if art == "live" else e["meldungen"][art]
    r = {"ping": bool(c.get("ping") and c.get("rolle")), "karte": bool(c.get("karte"))}
    if r["karte"]: r["nachricht"] = discord.nachricht_bauen(c.get("nachricht") or discord.standard(art), {**w, "text": text}, art, vorschau=True)
    return r

def liste_fuer(p, e, art="live"):
    """Alle Textvarianten der Vorlage (Variante 1 = bisheriger Text)."""
    if art == "live": c = e["plattformen"][p]; return vorlagen.varianten(c["text"], c.get("varianten"))
    m = e["meldungen"][art]; return vorlagen.varianten(m["texte"][p], (m.get("varianten") or {}).get(p))

def text_fuer(p, e, w=None, nr=1, art="live"):
    liste = liste_fuer(p, e, art)
    return vorlagen.bauen(p, liste[nr - 1] if isinstance(nr, int) and 1 <= nr <= len(liste) else liste[0], w or vorlagen.werte(e["stream"]))

def variante_merken(gemerkt, p, liste, e, art, merken):
    """Nummer der Variante für Plattform p: die schon gemerkte (gleicher Stream/gleiches Video), sonst neu gewählt –
    nie die zuletzt benutzte. gemerkt: dict der Sitzung/des Videos; merken(): speichert die Sitzung/die Videos."""
    if len(liste) <= 1: return 1   # nur eine Variante: nichts zu wählen, nichts zu speichern
    nr = gemerkt.get(p)
    if isinstance(nr, int) and 1 <= nr <= len(liste): return nr
    schluessel = f"{art}:{p}"
    nr = vorlagen.variante_waehlen(len(liste), (e.get("zuletzt_variante") or {}).get(schluessel))
    gemerkt[p] = nr; merken()
    einstellungen.aendern(lambda d: d.setdefault("zuletzt_variante", {}).__setitem__(schluessel, nr))
    return nr

class Ablauf:
    def __init__(self):
        self.lock = threading.RLock(); self.post_lock = threading.Lock(); self.timer = None; self.ende_timer = None
        self.stand = self._lesen()

    # ---------- Stand (Datei) ----------
    def _lesen(self):
        try: d = json.loads(pfade.STAND.read_text(encoding="utf-8"))
        except (OSError, ValueError): d = {}
        return {"sitzung": d.get("sitzung"), "alte": d.get("alte") or []}
    def _speichern(self):
        pfade.anlegen(); tmp = pfade.STAND.with_suffix(".tmp")
        tmp.write_text(json.dumps(self.stand, ensure_ascii=False, indent=1), encoding="utf-8"); os.replace(tmp, pfade.STAND)
    def sitzung(self):
        with self.lock:
            s = self.stand["sitzung"]
            if not s: return None
            s = json.loads(json.dumps(s)); s["wartet_noch"] = max(0, round(s["geplant"] - time.time())) if s.get("status") == "wartet" and s.get("geplant") else 0
            return s

    # ---------- Ereignisse von OBS ----------
    obs_verbunden = staticmethod(lambda: False)   # wird in start.py gesetzt: OBS ist die maßgebliche Quelle, solange verbunden
    zusatz_daten = staticmethod(lambda frisch=False: {})   # Titel/Kategorie von Twitch/YouTube/Kick (start.py → quellen.daten)
    weitere_live = staticmethod(lambda quelle: [])          # andere Plattformen (twitch/youtube/kick), die gerade noch live sind (start.py)

    def melden(self, art, quelle="obs", **d):
        try:
            if art in ("start", "laeuft_schon"): self.live_start(quelle, dauer=float(d.get("dauer") or 0))
            elif art == "stop":
                andere = self.weitere_live(quelle) if quelle != "obs" else []
                if quelle != "obs" and self.obs_verbunden():
                    LOG.schreiben(f"{QUELLEN.get(quelle, quelle)} meldet das Stream-Ende – OBS ist verbunden und entscheidet.")
                elif andere:
                    LOG.schreiben(f"{QUELLEN.get(quelle, quelle)} meldet das Stream-Ende – auf {' und '.join(QUELLEN.get(q, q) for q in andere)} läuft der Stream noch.")
                else: self.live_stop("Stream beendet")
            elif art == "getrennt": self.live_stop("Verbindung zu OBS weg", getrennt=True)
            elif art == "lebt": self.lebenszeichen()
        except Exception as f:
            LOG.schreiben(f"Fehler beim Verarbeiten von „{art}“: {f}", "fehler")

    def live_start(self, quelle, dauer=0.0):
        e = einstellungen.lesen()
        with self.lock:
            jetzt = time.time(); start = jetzt - max(0.0, dauer); s = self.stand["sitzung"]
            if s and s.get("ende") is None and quelle not in s.get("quellen", [s.get("quelle")]) \
                    and jetzt - max(s["start"], s.get("gesehen", s["start"])) < 15 * 60:
                # Zweite Quelle meldet denselben laufenden Stream (z. B. erst OBS, dann Twitch): nur vermerken
                s["quellen"] = s.get("quellen", [s.get("quelle")]) + [quelle]
                LOG.schreiben(f"{QUELLEN.get(quelle, quelle)} bestätigt den Live-Start (kein zweiter Post).")
                self._speichern(); return
            # Spielraum für die Uhrzeit, die Twitch/YouTube/Kick als Startzeit liefern (OBS meldet den Start sofort, Uhr der App)
            if s and s.get("status") == "abgebrochen" and s.get("ende") is not None and start > s["ende"] + (0 if quelle == "obs" else 10) \
                    and not any((v or {}).get("s") in ("ok", "unklar") for v in (s.get("posts") or {}).values()):
                # Vorige Sitzung ohne Post abgebrochen (Test-Stream) und dieser Stream beginnt NACH ihrem Ende = neuer Stream.
                # Meldet eine Plattform den alten Stream nur verspätet (Startzeit vor dem Ende), bleibt es dieselbe Sitzung (unten).
                LOG.schreiben("Der vorige Start wurde vor dem Posten beendet (z. B. Test-Stream) – dieser Start gilt als neuer Stream.")
            elif s and s.get("status") == "abgebrochen" and s.get("ende") is not None and quelle != "obs" and self.obs_verbunden():
                # Twitch/YouTube/Kick melden den schon beendeten Test-Stream verspätet. OBS ist verbunden und hat das Ende gemeldet:
                # nichts wieder öffnen (sonst gälte der nächste echte Start als derselbe Stream).
                LOG.schreiben(f"{QUELLEN.get(quelle, quelle)} meldet den schon beendeten Stream verspätet – OBS ist verbunden und entscheidet, nichts geändert.")
                return
            elif s:
                # derselbe laufende Stream (App/OBS neu verbunden): Startzeit passt UND der Stream wurde nicht regulär beendet
                gleich_start = dauer > 0 and abs(start - s["start"]) < 120 and (s.get("ende") is None or s.get("ende_grund") == "Verbindung zu OBS weg")
                # Ende = gemeldetes Ende, sonst das letzte Lebenszeichen (App war zu oder OBS abgestürzt)
                ende = s["ende"] if s.get("ende") is not None else s.get("gesehen", s["start"])
                neustart = -120 <= start - ende <= e["neustart_fenster"] * 60   # Start lange VOR dem alten Ende passt nicht dazu
                if gleich_start or neustart:
                    if s.get("status") == "abgebrochen":   # derselbe Stream, aber es wurde noch nichts gepostet
                        LOG.schreiben("Der Stream läuft (wieder) – für ihn wurde noch nichts gepostet. Posten geht von Hand: Übersicht → „Jetzt posten“.", "warn")
                        verlauf("start", "Stream läuft weiter, noch nichts gepostet – „Jetzt posten“ möglich", sitzung=s["id"])
                    elif gleich_start and s.get("ende_grund") == "Verbindung zu OBS weg":
                        LOG.schreiben("OBS wieder verbunden – der Stream läuft weiter (kein neuer Post).")
                    elif s.get("ende") is not None or not gleich_start:
                        LOG.schreiben(f"Stream wieder gestartet ({round(max(0, start - ende) / 60, 1)} Min. nach dem Ende) – gilt als derselbe Stream, es wird nicht erneut gepostet.", "warn")
                        verlauf("start", "Neustart – derselbe Stream, kein neuer Post", sitzung=s["id"])
                    s["ende"] = None; s.pop("ende_grund", None)
                    if s.get("status") == "wartet" and not self.timer:   # App wurde in der Wartezeit neu gestartet
                        self._planen(s, max(0, s["start"] + e["wartezeit"] - jetzt))
                    self._speichern(); return
            if s: self.stand["alte"] = ([s] + self.stand["alte"])[:20]
            sid = datetime.datetime.fromtimestamp(start).strftime("%Y-%m-%d-%H%M%S")
            s = {"id": sid, "start": start, "start_text": datetime.datetime.fromtimestamp(start).strftime("%d.%m.%Y %H:%M:%S"),
                 "quelle": quelle, "quellen": [quelle], "ende": None, "status": "wartet", "posts": {}}
            self.stand["sitzung"] = s
            if dauer > e["spaet_max"] * 60:
                s["status"] = "zu_spaet"
                LOG.schreiben(f"Stream läuft schon seit {round(dauer / 60)} Min. – zu spät für den Live-Post (Grenze {e['spaet_max']} Min.). Nichts gepostet; „Jetzt posten“ geht von Hand.", "warn")
                verlauf("start", f"Live bemerkt nach {round(dauer / 60)} Min. – kein automatischer Post", sitzung=sid)
                self._speichern(); return
            warte = max(0, e["wartezeit"] - dauer)
            LOG.schreiben(f"🔴 Live-Start erkannt ({QUELLEN.get(quelle, quelle)}). Posten in {round(warte)} s.", "titel")
            verlauf("start", "Live-Start erkannt", sitzung=sid, quelle=quelle)
            self._planen(s, warte); self._speichern()

    def _planen(self, s, warte):
        if self.timer: self.timer.cancel()
        s["geplant"] = time.time() + warte
        self.timer = threading.Timer(warte, self._faellig, [s["id"]]); self.timer.daemon = True; self.timer.start()

    def lebenszeichen(self):
        """Stream läuft noch (alle 30 s von OBS-Wächter). Dient als Ende, falls nie ein Stop ankommt."""
        with self.lock:
            s = self.stand["sitzung"]
            if s and s.get("ende") is None: s["gesehen"] = time.time(); self._speichern()

    def live_stop(self, grund, getrennt=False):
        with self.lock:
            s = self.stand["sitzung"]
            if not s or s.get("ende") is not None: return
            s["ende"] = s["gesehen"] = time.time(); s["ende_grund"] = grund
            if s.get("status") == "wartet" and not getrennt:
                if self.timer: self.timer.cancel(); self.timer = None
                s["status"] = "abgebrochen"
                LOG.schreiben("Stream vor Ablauf der Wartezeit beendet – nichts gepostet.", "warn")
                verlauf("stop", "Stream vor Ablauf der Wartezeit beendet – nichts gepostet", sitzung=s["id"])
            elif not getrennt:
                LOG.schreiben("⏹ Stream beendet."); verlauf("stop", "Stream beendet", sitzung=s["id"])
                self._ende_planen(s)
            else:
                LOG.schreiben("Verbindung zu OBS getrennt, während der Stream lief.", "warn")
            self._speichern()

    # ---------- Nach dem Stream-Ende: Discord-Nachricht ändern (0.12.0) ----------
    def _ende_offen(self, s, e):
        """Gesendete Discord-Nachricht, die nach dem Ende geändert werden soll – oder None."""
        d = (s.get("posts") or {}).get("discord") or {}
        if not e["plattformen"]["discord"].get("ende_aendern") or s.get("ende_geaendert"): return None
        if s.get("ende") is None or s.get("ende_grund") != "Stream beendet": return None
        if d.get("s") != "ok" or not str(d.get("id") or "").isdigit(): return None
        if time.time() - s["ende"] > 24 * 3600: return None   # zu alt: nicht mehr anfassen
        return d

    def _ende_planen(self, s):
        """Erst ändern, wenn das Neustart-Fenster ohne Neustart vorbei ist (sonst stünde nach einem OBS-Absturz kurz „war live“ da)."""
        e = einstellungen.lesen()
        if not self._ende_offen(s, e): return
        if self.ende_timer: self.ende_timer.cancel()
        warte = max(0.0, s["ende"] + e["neustart_fenster"] * 60 - time.time())
        self.ende_timer = threading.Timer(warte, self._ende_faellig, [s["id"]]); self.ende_timer.daemon = True; self.ende_timer.start()

    def ende_nachholen(self):
        """Beim Start der App: war die App zu, als das Fenster ablief, jetzt nachholen bzw. neu planen."""
        with self.lock:
            s = self.stand["sitzung"]
            if s: self._ende_planen(s)

    def _ende_faellig(self, sid):
        e = einstellungen.lesen()
        with self.lock:
            self.ende_timer = None; s = self.stand["sitzung"]
            if not s or s["id"] != sid: return
            d = self._ende_offen(s, e)
            if not d: return
            if time.time() < s["ende"] + e["neustart_fenster"] * 60 - 1:   # Fenster inzwischen länger eingestellt
                self._ende_planen(s); return
            s["ende_geaendert"] = {"zeit": time.strftime("%H:%M:%S"), "ok": False}; self._speichern()   # nur ein Versuch
            werte = dict(s.get("werte") or vorlagen.werte(e["stream"])); start, ende = s["start"], s["ende"]
        if e["plattformen"]["discord"].get("pause"):
            LOG.schreiben("Discord ist pausiert – die Nachricht vom Live-Start wird nach dem Stream nicht geändert.", "warn"); return
        try:
            werte["dauer"] = discord.dauer_text(ende - start)
            dc = e["plattformen"]["discord"]
            text = vorlagen.bauen("discord", dc.get("ende_text") or "", werte)["text"]
            if not text.strip(): raise RuntimeError("Der Text für nach dem Stream ist leer.")
            hook = tresor.webhook_lesen(d.get("ziel") or ziel_fuer(e))
            if not hook: raise RuntimeError("Für diesen Discord-Kanal ist kein Webhook mehr gespeichert.")
            nb = None
            if d.get("karte"):   # als Embed gesendet → eigenes Design „Nach dem Stream“ (0.13.0); eigenes Bild über die gemerkte Anhang-Adresse
                design = dc.get("ende_nachricht") or discord.standard_ende(dc.get("nachricht") or discord.standard("live"))
                nb = discord.nachricht_bauen(design, {**werte, "text": text}, "live", anhang_url=d.get("anhang_url") or d.get("bild_url") or None)
            discord.aendern(hook, d["id"], text, nachricht=nb)
        except (RuntimeError, ValueError, netz.Unklar, tresor.TresorFehler) as f:
            LOG.schreiben(f"✖ Discord: Nachricht nach dem Stream-Ende nicht geändert: {f}", "fehler")
            verlauf("post", f"Discord: Nachricht nach dem Stream-Ende nicht geändert – {f}", ok=False, plattform="discord", sitzung=sid); return
        with self.lock:
            if s is self.stand["sitzung"]: s["ende_geaendert"]["ok"] = True; self._speichern()
        LOG.schreiben("✔ Discord: Nachricht vom Live-Start nach dem Stream-Ende geändert (ohne Ping).", "ok")
        verlauf("post", "Discord: Nachricht nach dem Stream-Ende geändert", plattform="discord", sitzung=sid, inhalt=text)

    def _faellig(self, sid):
        with self.lock:
            self.timer = None; s = self.stand["sitzung"]
            if not s or s["id"] != sid or s.get("status") != "wartet": return
            if s.get("ende") is not None:   # Stream zu Ende oder OBS nicht mehr erreichbar: lieber nicht posten
                s["status"] = "abgebrochen"
                LOG.schreiben(f"Wartezeit vorbei, aber der Stream läuft nicht mehr ({s.get('ende_grund', '')}) – nichts gepostet.", "warn")
                verlauf("stop", "Nach der Wartezeit kein Stream mehr – nichts gepostet", sitzung=s["id"]); self._speichern(); return
        self.alle_posten(sid)

    # ---------- Posten ----------
    def alle_posten(self, sid, nur=None, von_hand=False):
        """Postet für die Sitzung sid auf alle bereiten Plattformen (oder nur=[…]). Schon Gepostetes wird übersprungen."""
        with self.post_lock:
            e = einstellungen.lesen(); w = vorlagen.werte(e["stream"], extra=self.zusatz_daten(frisch=True))
            with self.lock:
                s = self.stand["sitzung"]
                if not s or s["id"] != sid: return
                s["status"] = "postet"; s["werte"] = w; self._speichern()   # Werte für die Nachricht nach dem Ende
            runde = {}
            for p in (nur or PLATTFORMEN):
                with self.lock:
                    alt = s["posts"].get(p) or {}
                if alt.get("s") in ("ok", "unklar"):
                    if von_hand: LOG.schreiben(f"{NAMEN[p]}: für diesen Stream schon {'gepostet' if alt['s'] == 'ok' else 'gesendet (unklar)'} – übersprungen.", "warn")
                    continue
                ok, code = bereit(p, e)
                if not ok:
                    with self.lock: s["posts"][p] = {"s": code, "zeit": time.strftime("%H:%M:%S")}
                    if code not in ("aus",): LOG.schreiben(f"{NAMEN[p]}: {ZUSTAND_TEXT[code]} – nicht gepostet.", "warn")
                    if code != "aus": runde[p] = s["posts"][p]
                    continue
                liste = liste_fuer(p, e)
                with self.lock: nr = variante_merken(s.setdefault("varianten", {}), p, liste, e, "live", self._speichern)
                try: erg = self._senden(p, e, w, nr, len(liste))
                except Exception as f:   # unerwarteter Fehler: festhalten, die anderen Plattformen trotzdem versuchen
                    LOG.schreiben(f"✖ {NAMEN[p]}: unerwarteter Fehler: {f}", "fehler"); erg = {"s": "fehler", "fehler": str(f), "zeit": time.strftime("%H:%M:%S")}
                with self.lock: s["posts"][p] = erg; self._speichern()
                runde[p] = erg
            with self.lock:
                st = [v.get("s") for v in s["posts"].values()]
                s["status"] = "gepostet" if "ok" in st and not any(x in ("fehler", "unklar") for x in st) else "teilweise" if "ok" in st else "fehler" if any(x in ("fehler", "unklar") for x in st) else "nichts"
                self._speichern()
        hinweis.runde("Jetzt posten" if von_hand else "Live-Start", runde)

    def _senden(self, p, e, w, nr=1, anzahl=1):
        t = text_fuer(p, e, w, nr)
        return senden(p, t["text"], bilder.laden(e["plattformen"][p].get("bild")), "live", e, variante=nr if anzahl > 1 else None, w=w)

    def trockenlauf(self):
        """Zeigt, was jetzt gepostet würde – sendet nichts."""
        e = einstellungen.lesen(); w = vorlagen.werte(e["stream"], extra=self.zusatz_daten(frisch=True)); aus = []
        LOG.schreiben("▶ Trockenlauf – so würde gepostet (nichts wird gesendet):", "titel")
        for p in PLATTFORMEN:
            ok, code = bereit(p, e); t = text_fuer(p, e, w); b = e["plattformen"][p].get("bild")
            eintrag = {"plattform": p, "name": NAMEN[p], "bereit": ok, "grund": ZUSTAND_TEXT.get(code, ""), "bild": b if bilder.laden(b) else "", **t,
                       "varianten": len(liste_fuer(p, e)), **ansicht(p, e, w, text=t.get("text", ""))}
            aus.append(eintrag)
            LOG.schreiben(f"— {NAMEN[p]}: {'würde posten' if ok else 'würde NICHT posten (' + ZUSTAND_TEXT[code] + ')'}" + (f", mit Bild" if eintrag["bild"] else ""))
            for z in (t["text"] or "(leer)").split("\n"): LOG.schreiben("   " + z)
            for h in t["hinweise"]: LOG.schreiben("   ⚠ " + h, "warn")
        LOG.schreiben(f"Wartezeit nach dem Live-Start: {e['wartezeit']} s. Trockenlauf fertig, nichts gesendet.", "ok")
        verlauf("trockenlauf", "Trockenlauf (nichts gesendet)")
        return {"plattformen": aus, "wartezeit": e["wartezeit"]}

    def jetzt_posten(self, nur=None):
        """Von Hand für den laufenden Stream nachposten (z. B. nach einem Fehler oder „zu spät“)."""
        with self.lock:
            s = self.stand["sitzung"]
            if not s or s.get("ende") is not None: raise RuntimeError("Gerade läuft kein Stream – nachposten geht nur während eines Streams.")
            if s.get("status") == "wartet": raise RuntimeError("Die Wartezeit läuft noch – gleich wird automatisch gepostet.")
            for p in (nur or PLATTFORMEN):
                if (s["posts"].get(p) or {}).get("s") not in ("ok", "unklar"): s["posts"].pop(p, None)
            sid = s["id"]
        self.alle_posten(sid, nur, von_hand=True)
        return self.sitzung()

    def unklar_klaeren(self, p, angekommen):
        with self.lock:
            s = self.stand["sitzung"]
            if not s or (s["posts"].get(p) or {}).get("s") != "unklar": raise RuntimeError("Nichts zu klären.")
            if angekommen: s["posts"][p] = {"s": "ok", "zeit": time.strftime("%H:%M:%S"), "id": "von Hand bestätigt"}
            else: s["posts"][p] = {"s": "fehler", "fehler": "laut dir nicht angekommen", "zeit": time.strftime("%H:%M:%S")}
            self._speichern()
        verlauf("post", f"{NAMEN[p]}: unklarer Post von Hand als {'angekommen' if angekommen else 'nicht angekommen'} markiert", plattform=p)
        return self.sitzung()
