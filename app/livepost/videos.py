"""Neue YouTube-Videos, Shorts und Premieren erkennen und melden (Discord, X, Facebook, Instagram).

Wie: Jeder Kanal hat automatische Listen, gebildet aus der Kanal-ID ohne „UC“: UULF… = nur normale Videos, UUSH… = nur Shorts.
Die App fragt beide im Abstand „video_intervall“ nach (playlistItems.list, je 1 Einheit) und holt für neue Einträge die Details
(videos.list, 1 Einheit für bis zu 50 Videos). Es braucht dieselbe YouTube-Anmeldung wie die Live-Erkennung (nur Lese-Recht).

Regeln, damit nichts Falsches rausgeht:
- Beim ersten Einschalten (oder bei einem anderen Kanal) wird alles Vorhandene nur gemerkt, nichts gepostet.
- Nur öffentliche, fertig verarbeitete Videos. Private, nicht gelistete und geplante warten, bis sie öffentlich sind.
- Aufzeichnungen von Livestreams werden nicht gemeldet – der Stream wurde schon angekündigt.
- Premieren (ab 0.6.0) sind eine eigene Meldung „Premiere“ und werden beim START gemeldet, nicht bei der Ankündigung:
  Ein Eintrag der Liste „nur Videos“ (UULF…) mit liveStreamingDetails bzw. liveBroadcastContent live/upcoming ist eine Premiere
  (Livestreams stehen in der eigenen Liste UULV…, nicht in UULF…). Geplante Premieren merkt sich die App und fragt kurz vor dem
  Start öfter nach. Läuft sie schon länger als 30 Minuten oder ist sie vorbei: nur merken. Was die Live-Erkennung als YouTube-Stream
  gesehen hat (gleiche Video-ID), ist nie eine Premiere – so wird nichts doppelt gemeldet.
- Älter als 24 Stunden (z. B. PC war aus): nur merken, nicht posten (Hinweis im Protokoll).
- Jedes Video wird vor dem Posten gemerkt → nie doppelt. „Unklar“ wird nie automatisch wiederholt; Fehler kann man von Hand nachsenden.
"""
import datetime, json, os, threading, time
from . import abfrager, ablauf, bilder, einstellungen, hinweis, netz, pfade, tresor, vorlagen, youtube
from .einstellungen import ARTEN, NAMEN, PLATTFORMEN
from .protokoll import LOG, verlauf

GRENZEN = (120, 3600)           # Sekunden zwischen zwei Abfragen
MAX_ALTER = 24 * 3600           # ältere Videos werden nur gemerkt
MAX_GEMERKT, MAX_LISTE = 2000, 20
PREMIERE_SPAET = 30 * 60        # Premiere läuft schon länger → nicht mehr posten
PREMIERE_VERFALL = 24 * 3600    # geplante Premiere ist so lange über der Zeit und nicht gestartet → vergessen
PREMIERE_MAX = 20               # höchstens so viele geplante Premieren merken
PREMIERE_TAKT = 60              # Sekunden zwischen zwei Abfragen rund um den geplanten Start
BEISPIEL = {"video": {"titel": "So baue ich meine Icons", "link": "https://youtu.be/BEISPIEL123", "beschreibung": "Heute zeige ich, wie ein Icon entsteht."},
            "short": {"titel": "Icon in 30 Sekunden", "link": "https://www.youtube.com/shorts/BEISPIEL123", "beschreibung": "Schnell erklärt."},
            "premiere": {"titel": "Das große Icon-Making-of", "link": "https://youtu.be/BEISPIEL123", "beschreibung": "Schau mit – ich bin im Chat dabei."}}

def listen_id(kanal_id, art): return ("UUSH" if art == "short" else "UULF") + kanal_id[2:]
def link(vid, art): return f"https://www.youtube.com/shorts/{vid}" if art == "short" else f"https://youtu.be/{vid}"
def kurz(text):
    z = next((z.strip() for z in str(text or "").splitlines() if z.strip()), "")
    return z if len(z) <= 200 else z[:199].rstrip() + "…"
def zeit_ts(iso):
    try: return datetime.datetime.fromisoformat(str(iso).replace("Z", "+00:00")).timestamp()
    except (TypeError, ValueError): return None
def zeit_text(iso):
    t = zeit_ts(iso)
    return time.strftime("%d.%m. %H:%M", time.localtime(t)) if t else "Zeit unbekannt"
def alter_sek(iso):
    try: return (datetime.datetime.now(datetime.timezone.utc) - datetime.datetime.fromisoformat(str(iso).replace("Z", "+00:00"))).total_seconds()
    except (TypeError, ValueError): return 0.0

def intervall(e):
    if abfrager.TEST_SEK: return abfrager.TEST_SEK
    try: n = int(e["youtube"].get("video_intervall") or 300)
    except (TypeError, ValueError): n = 300
    return max(GRENZEN[0], min(GRENZEN[1], n))

def vorschaubild_url(vid):
    """Adresse des Vorschaubilds für die Discord-Karte (Discord lädt es selbst; „hqdefault“ gibt es immer)."""
    vid = str(vid or "")
    return f"https://i.ytimg.com/vi/{vid}/hqdefault.jpg" if vid.replace("-", "").replace("_", "").isalnum() else None

def vorschaubild(vid):
    """Vorschaubild des Videos als JPEG (für Instagram). Große Fassung, sonst die mittlere. None, wenn nicht ladbar."""
    for g in ("maxresdefault", "hqdefault"):
        try: s, roh = netz.herunterladen(f"https://i.ytimg.com/vi/{vid}/{g}.jpg")
        except (netz.Unklar, RuntimeError): continue
        if s == 200 and roh[:3] == b"\xff\xd8\xff" and len(roh) > 3000:   # sehr kleine Datei = Platzhalterbild von YouTube
            m = bilder.masse(roh)
            if m and not 0.8 <= m[0] / m[1] <= 1.91: continue
            return (f"youtube-{vid}.jpg", roh, "image/jpeg")
    return None

def werte(e, v):
    w = vorlagen.werte(e["stream"])
    w.update(titel=str(v.get("titel") or "").strip(), link=v.get("link", ""), plattform="YouTube", spiel="", beschreibung=str(v.get("beschreibung") or "").strip())
    return w

class Videos(threading.Thread):
    stream_ids = staticmethod(lambda: set())   # Video-IDs, die die Live-Erkennung als YouTube-Stream gesehen hat (start.py)

    def __init__(self):
        super().__init__(daemon=True, name="YouTube-Videos")
        self.lock = threading.RLock(); self.post_lock = threading.Lock(); self.weck = threading.Event(); self.halt = False
        self.zustand = {"verbunden": False, "text": "aus", "dauerhaft": False, "zuletzt": ""}
        self.letzter_fehler = ""; self.wartend = set(); self.stand = self._lesen()

    # ---------- Datei ----------
    @staticmethod
    def datei(): return pfade.DATEN / "videos.json"
    def _lesen(self):
        try: d = json.loads(self.datei().read_text(encoding="utf-8"))
        except (OSError, ValueError): d = {}
        pr = d.get("premieren") if isinstance(d.get("premieren"), dict) else {}
        bekannt = list(d.get("bekannt") or []); jetzt = time.time()
        g = d.get("gesehen") if isinstance(d.get("gesehen"), dict) else {}
        gesehen = {v: g.get(v, jetzt) for v in bekannt}   # ab 0.7.2: wann zuletzt von YouTube geliefert (ältere Dateien: ab jetzt)
        return {"kanal_id": d.get("kanal_id", ""), "bekannt": bekannt, "gesehen": gesehen, "videos": list(d.get("videos") or []), "premieren": pr}
    def _speichern(self):
        with self.lock:
            self.stand["bekannt"] = self.stand["bekannt"][-MAX_GEMERKT:]; self.stand["videos"] = self.stand["videos"][:MAX_LISTE]
            g = self.stand.setdefault("gesehen", {}); self.stand["gesehen"] = {v: g.get(v, time.time()) for v in self.stand["bekannt"]}
            pr = self.stand.setdefault("premieren", {})
            if len(pr) > PREMIERE_MAX:   # älteste zuerst vergessen
                for vid in sorted(pr, key=lambda v: pr[v].get("seit", 0))[:len(pr) - PREMIERE_MAX]: pr.pop(vid, None)
            pfade.anlegen(); tmp = self.datei().with_suffix(".tmp")
            tmp.write_text(json.dumps(self.stand, ensure_ascii=False, indent=1), encoding="utf-8"); os.replace(tmp, self.datei())
    def _merken(self, vid):
        with self.lock:
            if vid not in self.stand["bekannt"]: self.stand["bekannt"].append(vid)
            self.stand.setdefault("gesehen", {})[vid] = time.time()

    # ---------- Aufbewahrung (YouTube-Richtlinie III.E.4: gespeicherte YouTube-Daten höchstens 30 Tage) ----------
    def aufraeumen(self, tage=30):
        """Video-IDs, die YouTube seit `tage` nicht mehr geliefert hat, und ältere Einträge der Liste/Premieren vergessen.
        Unbedenklich: Was älter als 24 Stunden ist, wird nie gepostet, nur gemerkt. Rückgabe: Anzahl vergessener Einträge."""
        grenze = time.time() - tage * 86400; n = 0
        def erkannt(v):
            if v.get("ts"): return v["ts"]
            try: return time.mktime(time.strptime(v.get("zeit", ""), "%d.%m.%Y %H:%M"))
            except ValueError: return 0
        with self.lock:
            g = self.stand.setdefault("gesehen", {})
            alt = [v for v in self.stand["bekannt"] if g.get(v, 0) < grenze]
            self.stand["bekannt"] = [v for v in self.stand["bekannt"] if v not in alt]
            for v in alt: g.pop(v, None)
            liste = [v for v in self.stand["videos"] if erkannt(v) >= grenze]
            pr = self.stand.get("premieren") or {}
            alte_pr = [v for v in pr if (pr[v].get("seit") or 0) < grenze]
            for v in alte_pr: pr.pop(v, None)
            n = len(alt) + len(self.stand["videos"]) - len(liste) + len(alte_pr); self.stand["videos"] = liste
        if n: self._speichern()
        return n

    def vergessen(self):
        """„Zugang ganz entfernen“: alles Gemerkte löschen (Datei weg)."""
        with self.lock:
            self.stand = {"kanal_id": "", "bekannt": [], "gesehen": {}, "videos": [], "premieren": {}}
            try: self.datei().unlink(missing_ok=True)
            except OSError: pass
    def eintrag(self, vid):
        with self.lock: return next((v for v in self.stand["videos"] if v["id"] == vid), None)
    def liste(self, n=5):
        with self.lock: return json.loads(json.dumps(self.stand["videos"][:n]))

    # ---------- Abfrage ----------
    def neu_verbinden(self):
        self.zustand["dauerhaft"] = False; self.weck.set()

    def _details(self, ids):
        details = {}
        for i in range(0, len(ids), 50):
            a = youtube.aufruf("/videos?part=snippet,status,liveStreamingDetails&id=" + ",".join(ids[i:i + 50]))
            details.update({it.get("id"): it for it in a.get("items") or []})
        return details

    @staticmethod
    def _premierenartig(info):
        sn = info.get("snippet") or {}
        return bool(info.get("liveStreamingDetails")) or sn.get("liveBroadcastContent") in ("live", "upcoming")

    def _vormerken(self, vid, info):
        sn, ld = info.get("snippet") or {}, info.get("liveStreamingDetails") or {}
        with self.lock:
            neu = vid not in self.stand["premieren"]
            self.stand["premieren"][vid] = {"titel": sn.get("title", ""), "geplant": ld.get("scheduledStartTime") or "",
                                            "seit": (self.stand["premieren"].get(vid) or {}).get("seit") or time.time()}
        if neu: LOG.schreiben(f"YouTube: Premiere „{sn.get('title', '')}“ geplant ({zeit_text(ld.get('scheduledStartTime'))}) – wird beim Start gemeldet.")

    def _vergessen(self, vid):
        with self.lock: return self.stand["premieren"].pop(vid, None)

    def _premiere(self, vid, info, gemeldet):
        """Premiere prüfen: geplant → vormerken; läuft (≤ 30 Min.) → melden; vorbei/zu spät/weg → vergessen."""
        alt = (self.stand["premieren"].get(vid) or {})
        if not info:
            if self._vergessen(vid): LOG.schreiben(f"YouTube: Premiere „{alt.get('titel', vid)}“ ist nicht mehr da (gelöscht oder privat) – nicht gemeldet.", "warn")
            return
        sn, st, ld = info.get("snippet") or {}, info.get("status") or {}, info.get("liveStreamingDetails") or {}
        titel, lbc = sn.get("title", ""), sn.get("liveBroadcastContent")
        start, ende = ld.get("actualStartTime"), ld.get("actualEndTime")
        laeuft = (lbc == "live" or bool(start)) and not ende and lbc != "none"
        if vid in self.stream_ids():
            self._vergessen(vid); LOG.schreiben(f"YouTube: „{titel}“ läuft als Live-Stream (Live-Erkennung) – wird nicht als Premiere gemeldet."); return
        if lbc == "upcoming" or (not start and not ende and lbc != "none"):
            geplant = zeit_ts(ld.get("scheduledStartTime"))
            if (geplant and time.time() - geplant > PREMIERE_VERFALL) or time.time() - (alt.get("seit") or time.time()) > 30 * 86400:
                self._vergessen(vid); LOG.schreiben(f"YouTube: Premiere „{titel}“ hat nicht begonnen – nicht mehr vorgemerkt.", "warn"); return
            self._vormerken(vid, info); return
        if not laeuft:
            self._vergessen(vid)
            LOG.schreiben(f"YouTube: „{titel}“ ist eine Stream-Aufzeichnung oder eine schon beendete Premiere – nicht gemeldet.", "warn" if alt else "info"); return
        if st.get("privacyStatus") != "public":
            self._vergessen(vid); LOG.schreiben(f"YouTube: Premiere „{titel}“ ist nicht öffentlich – nicht gemeldet.", "warn"); return
        if start and alter_sek(start) > PREMIERE_SPAET:
            self._vergessen(vid); LOG.schreiben(f"YouTube: Premiere „{titel}“ läuft schon länger als 30 Minuten (App lief vermutlich nicht) – nicht gepostet.", "warn"); return
        self._vergessen(vid); self._melden(vid, "premiere", sn); gemeldet.append(vid)

    def _melden(self, vid, art, sn):
        self._merken(vid); self.wartend.discard(vid)
        titel = sn.get("title", "")
        v = {"id": vid, "art": art, "titel": titel, "link": link(vid, art), "beschreibung": kurz(sn.get("description")),
             "zeit": time.strftime("%d.%m.%Y %H:%M"), "ts": time.time(), "posts": {}}
        with self.lock: self.stand["videos"].insert(0, v)
        self._speichern()   # erst merken und speichern, dann posten → nie doppelt
        LOG.schreiben(f"{'🎞️' if art == 'premiere' else '🎬'} {ARTEN[art]} erkannt: „{titel}“", "titel")
        verlauf("video", f"{ARTEN[art]} erkannt: {titel}", meldung=art, id=vid)
        self.alle_posten(vid)

    def einmal(self, e):
        kid = e["youtube"]["kanal_id"]
        erster = self.stand["kanal_id"] != kid
        gefunden = {}
        for art in ("video", "short"):
            a = youtube.aufruf(f"/playlistItems?part=contentDetails&playlistId={listen_id(kid, art)}&maxResults={50 if erster else 10}", leer_bei_404=True)
            for it in a.get("items") or []:
                vid = (it.get("contentDetails") or {}).get("videoId")
                if vid: gefunden.setdefault(vid, art)
        self.zustand.update(verbunden=True, zuletzt=time.strftime("%H:%M:%S"), text=f"fragt alle {round(intervall(e))} s nach neuen Videos, Shorts und Premieren")
        if self.letzter_fehler: LOG.schreiben("YouTube-Videos: Abfrage klappt wieder.", "ok"); self.letzter_fehler = ""
        if erster:
            with self.lock: self.stand = {"kanal_id": kid, "bekannt": list(gefunden), "gesehen": {v: time.time() for v in gefunden}, "videos": [], "premieren": {}}
            LOG.schreiben(f"YouTube-Videos: {len(gefunden)} vorhandene Videos/Shorts gemerkt – gemeldet werden nur neue.", "ok")
            kandidaten = [v for v, art in gefunden.items() if art == "video"]
            if kandidaten:   # geplante Premieren unter den vorhandenen trotzdem beim Start melden
                for vid, info in self._details(kandidaten).items():
                    if self._premierenartig(info) and (info.get("snippet") or {}).get("liveBroadcastContent") == "upcoming" and vid not in self.stream_ids():
                        self._vormerken(vid, info)
            self._speichern()
            return []
        with self.lock:
            g = self.stand.setdefault("gesehen", {})
            for v in gefunden:
                if v in g: g[v] = time.time()   # wieder von YouTube geliefert = aufgefrischt
            neu = [v for v in gefunden if v not in self.stand["bekannt"]]
            offen = [v for v in self.stand["premieren"] if v not in neu]
        if not neu and not offen: return []
        details = self._details(neu + offen)
        gemeldet = []
        for vid in sorted(neu, key=lambda v: ((details.get(v) or {}).get("snippet") or {}).get("publishedAt", "")):
            art, info = gefunden[vid], details.get(vid)
            if not info: self._merken(vid); continue   # gelöscht oder nicht mehr da
            sn, st = info.get("snippet") or {}, info.get("status") or {}
            titel = sn.get("title", "")
            if self._premierenartig(info):
                self._merken(vid)
                if art == "video": self._premiere(vid, info, gemeldet)
                else: LOG.schreiben(f"YouTube: „{titel}“ ist eine Stream-Aufzeichnung – wird nicht als Short gemeldet.")
                continue
            if st.get("privacyStatus") != "public" or st.get("uploadStatus") != "processed":
                if vid not in self.wartend:
                    self.wartend.add(vid); LOG.schreiben(f"YouTube: „{titel}“ ist noch nicht öffentlich bzw. noch in Verarbeitung – wird gemeldet, sobald es öffentlich ist.")
                continue
            if alter_sek(sn.get("publishedAt")) > MAX_ALTER:
                self._merken(vid); LOG.schreiben(f"YouTube: „{titel}“ ist älter als 24 Stunden (App lief vermutlich nicht) – nicht gepostet.", "warn"); continue
            self._melden(vid, art, sn); gemeldet.append(vid)
        for vid in offen: self._premiere(vid, details.get(vid), gemeldet)
        self._speichern()
        return gemeldet

    def wartezeit(self, e):
        """Abstand bis zur nächsten Abfrage. Rund um eine geplante Premiere (ab kurz davor bis 30 Min. danach) jede Minute."""
        warte = intervall(e)
        if abfrager.TEST_SEK: return warte
        jetzt = time.time()
        with self.lock: geplant = [zeit_ts(p.get("geplant")) for p in self.stand["premieren"].values()]
        for g in filter(None, geplant):
            if g - jetzt > warte: continue                       # noch weit weg
            if jetzt - g > PREMIERE_SPAET: continue              # schon lange drüber
            warte = min(warte, PREMIERE_TAKT if g <= jetzt + PREMIERE_TAKT else g - jetzt + 15)
        return max(30, warte)

    def run(self):
        while not self.halt:
            e = einstellungen.lesen(); y = e["youtube"]
            if not (y.get("an") and y.get("videos") and y.get("kanal_id") and y.get("client_id")):
                self.zustand.update(verbunden=False, text="aus" if y.get("kanal_id") else "YouTube nicht angemeldet")
                self.weck.wait(5); self.weck.clear(); continue
            if self.zustand["dauerhaft"]: self.weck.wait(30); self.weck.clear(); continue
            warte = intervall(e)
            try:
                self.einmal(e); warte = self.wartezeit(e)
            except abfrager.Dauerhaft as f:
                self.zustand.update(verbunden=False, text=str(f), dauerhaft=True); LOG.schreiben(f"YouTube-Videos: {f}", "fehler")
            except abfrager.Pause as f:
                self.zustand.update(verbunden=False, text=str(f)); warte = max(warte, f.sekunden)
                if self.letzter_fehler != str(f): LOG.schreiben(f"YouTube-Videos: {f}", "warn")
                self.letzter_fehler = str(f)
            except (RuntimeError, ValueError, OSError, netz.Unklar, tresor.TresorFehler) as f:
                self.zustand.update(verbunden=False, text=f"Abfrage ging nicht – neuer Versuch läuft ({f})")
                if self.letzter_fehler != str(f): LOG.schreiben(f"YouTube-Videos: {f} – neuer Versuch gleich.", "warn")
                self.letzter_fehler = str(f)
            self.weck.wait(warte); self.weck.clear()

    # ---------- Posten ----------
    def alle_posten(self, vid, nur=None, von_hand=False):
        with self.post_lock:
            e = einstellungen.lesen(); v = self.eintrag(vid)
            if not v: raise RuntimeError("Dieses Video kennt die App nicht (mehr).")
            art = v["art"]; w = werte(e, v); bild = None; runde = {}
            for p in (nur or PLATTFORMEN):
                alt = v["posts"].get(p) or {}
                if alt.get("s") in ("ok", "unklar"):
                    if von_hand: LOG.schreiben(f"{NAMEN[p]}: für dieses Video schon {'gepostet' if alt['s'] == 'ok' else 'gesendet (unklar)'} – übersprungen.", "warn")
                    continue
                ok, code = ablauf.bereit(p, e, art)
                if not ok:
                    with self.lock: v["posts"][p] = {"s": code, "zeit": time.strftime("%H:%M:%S")}
                    if code != "aus": LOG.schreiben(f"{NAMEN[p]} ({ARTEN[art]}): {ablauf.ZUSTAND_TEXT[code]} – nicht gepostet.", "warn"); runde[p] = v["posts"][p]
                    continue
                liste = ablauf.liste_fuer(p, e, art)
                with self.lock: nr = ablauf.variante_merken(v.setdefault("varianten", {}), p, liste, e, art, self._speichern)
                t = ablauf.text_fuer(p, e, w, nr, art)
                b = None
                if p == "instagram":
                    bild = bild or vorschaubild(vid); b = bild
                    if not b:
                        LOG.schreiben(f"✖ Instagram ({ARTEN[art]}): Vorschaubild des Videos nicht ladbar – nicht gepostet.", "fehler")
                        with self.lock: v["posts"][p] = {"s": "fehler", "fehler": "Vorschaubild nicht ladbar", "zeit": time.strftime("%H:%M:%S")}
                        runde[p] = v["posts"][p]; self._speichern(); continue
                try: erg = ablauf.senden(p, t["text"], b, art, e, variante=nr if len(liste) > 1 else None, w=w, bild_url=vorschaubild_url(vid))
                except Exception as f:
                    LOG.schreiben(f"✖ {NAMEN[p]} ({ARTEN[art]}): unerwarteter Fehler: {f}", "fehler"); erg = {"s": "fehler", "fehler": str(f), "zeit": time.strftime("%H:%M:%S")}
                with self.lock: v["posts"][p] = erg
                runde[p] = erg; self._speichern()
        hinweis.runde(f"{ARTEN[art]} „{v.get('titel', '')[:60]}“", runde)

    def nachposten(self, vid):
        """Von Hand: Plattformen, die beim Video einen Fehler hatten oder nicht bereit waren, nochmal versuchen (nie „ok“ oder „unklar“)."""
        v = self.eintrag(vid)
        if not v: raise RuntimeError("Dieses Video kennt die App nicht (mehr).")
        with self.lock:
            for p in list(v["posts"]):
                if v["posts"][p].get("s") not in ("ok", "unklar"): v["posts"].pop(p)
        self.alle_posten(vid, von_hand=True); self._speichern()
        return self.eintrag(vid)

    def unklar_klaeren(self, vid, p, angekommen):
        v = self.eintrag(vid)
        if not v or (v["posts"].get(p) or {}).get("s") != "unklar": raise RuntimeError("Nichts zu klären.")
        with self.lock:
            v["posts"][p] = {"s": "ok", "zeit": time.strftime("%H:%M:%S"), "id": "von Hand bestätigt"} if angekommen else \
                            {"s": "fehler", "fehler": "laut dir nicht angekommen", "zeit": time.strftime("%H:%M:%S")}
        self._speichern(); return self.eintrag(vid)

    def beispiel(self, art):
        """Werte für Vorschau/Trockenlauf: das zuletzt erkannte Video dieser Art, sonst ein Beispiel."""
        with self.lock: v = next((x for x in self.stand["videos"] if x["art"] == art), None)
        return v or dict(BEISPIEL[art])

    def trockenlauf(self, art):
        e = einstellungen.lesen(); v = self.beispiel(art); w = werte(e, v); aus = []
        LOG.schreiben(f"▶ Trockenlauf „{ARTEN[art]}“ mit „{v['titel']}“ – so würde gepostet (nichts wird gesendet):", "titel")
        for p in PLATTFORMEN:
            ok, code = ablauf.bereit(p, e, art); t = ablauf.text_fuer(p, e, w, 1, art)
            an = ablauf.ansicht(p, e, w, art)
            aus.append({"plattform": p, "name": NAMEN[p], "bereit": ok, "grund": ablauf.ZUSTAND_TEXT.get(code, ""), "varianten": len(ablauf.liste_fuer(p, e, art)),
                        "bild": "Vorschaubild des Videos" if p == "instagram" or an.get("karte") else "", "beispielbild": p == "instagram" or bool(an.get("karte")), **an, **t})
            LOG.schreiben(f"— {NAMEN[p]}: {'würde posten' if ok else 'würde NICHT posten (' + ablauf.ZUSTAND_TEXT[code] + ')'}")
            for z in (t["text"] or "(leer)").split("\n"): LOG.schreiben("   " + z)
            for h in t["hinweise"]: LOG.schreiben("   ⚠ " + h, "warn")
        LOG.schreiben("Trockenlauf fertig, nichts gesendet.", "ok"); verlauf("trockenlauf", f"Trockenlauf {ARTEN[art]} (nichts gesendet)")
        return {"plattformen": aus, "art": art, "video": {k: v.get(k) for k in ("titel", "link")}}
