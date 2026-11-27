"""Live-Erkennung durch regelmäßiges Nachfragen – für YouTube und Kick.

Beide schicken Live-Ereignisse nur an einen öffentlich erreichbaren Server (YouTube: gar nicht für Live-Start, Kick: Webhooks).
Den hat die App nicht (Weg a: alles läuft auf deinem PC). Darum fragt sie in einem festen Abstand nach („Polling“).
Ein Wechsel „nicht live → live“ meldet einen Live-Start, „live → nicht live“ ein Ende, solange live: Lebenszeichen.
Fehler beim Nachfragen ändern den Live-Zustand NICHT (ein kurzer Netzaussetzer ist kein Stream-Ende).
"""
import datetime, os, threading, time
from . import einstellungen, netz, tresor
from .protokoll import LOG

TEST_SEK = float(os.environ.get("LP_ABFRAGE_SEK") or 0)   # nur für Tests: kürzerer Abstand
GRENZEN = (30, 600)   # Sekunden, erlaubter Abstand zwischen zwei Abfragen

class Dauerhaft(RuntimeError):
    """Geht erst nach einer Änderung durch dich wieder (neu anmelden, Zugang korrigieren, API aktivieren)."""
class Pause(RuntimeError):
    """Plattform bittet um Pause (Kontingent, zu viele Anfragen): erst nach `sekunden` wieder fragen."""
    def __init__(self, text, sekunden): super().__init__(text); self.sekunden = sekunden

def sekunden_seit(iso):
    """Sekunden seit dem Zeitpunkt (ISO 8601). Unbekannt, kaputt oder unplausibel (> 7 Tage, z. B. „0001-01-01“) = 0."""
    try:
        d = (datetime.datetime.now(datetime.timezone.utc) - datetime.datetime.fromisoformat(str(iso).replace("Z", "+00:00"))).total_seconds()
    except (TypeError, ValueError): return 0.0
    return max(0.0, d) if d < 7 * 86400 else 0.0

def intervall(e):
    if TEST_SEK: return TEST_SEK
    try: n = int(e.get("intervall") or 60)
    except (TypeError, ValueError): n = 60
    return max(GRENZEN[0], min(GRENZEN[1], n))

class Abfrager(threading.Thread):
    quelle = ""      # „youtube“ / „kick“ (Schlüssel in den Einstellungen und für den Ablauf)
    anzeige = ""     # „YouTube“ / „Kick“

    def __init__(self, melden):
        super().__init__(daemon=True, name=self.anzeige)
        self.melden = melden
        self.zustand = {"verbunden": False, "text": "nicht eingerichtet", "live": False, "dauerhaft": False, "zuletzt": ""}
        self.weck = threading.Event(); self.halt = False; self.letzter_fehler = ""

    # von den Unterklassen
    def eingerichtet(self, e): raise NotImplementedError
    def abfragen(self, e): raise NotImplementedError        # None = nicht live, sonst {"start": ISO-Zeit, …}
    def konto(self, e): return ""

    def neu_verbinden(self):
        self.zustand["dauerhaft"] = False; self.weck.set()
    def _warten(self, s):
        self.weck.wait(s); self.weck.clear()

    def einmal(self, e):
        """Eine Abfrage samt Meldungen an den Ablauf (auch direkt aus Tests aufrufbar)."""
        st = self.abfragen(e); war = self.zustand["live"]; n = round(intervall(e))
        self.zustand.update(verbunden=True, zuletzt=time.strftime("%H:%M:%S"),
                            text=f"{'LIVE' if st else 'nicht live'} · fragt alle {n} s nach ({self.konto(e)})")
        if self.letzter_fehler: LOG.schreiben(f"{self.anzeige}: Abfrage klappt wieder.", "ok"); self.letzter_fehler = ""
        if st and not war:
            self.zustand["live"] = True; self.melden("start", dauer=sekunden_seit(st.get("start")), quelle=self.quelle)
        elif st and war:
            self.melden("lebt", quelle=self.quelle)
        elif not st and war:
            self.zustand["live"] = False; self.melden("stop", quelle=self.quelle)
        return st

    def run(self):
        while not self.halt:
            e = einstellungen.lesen()[self.quelle]
            if not (e.get("an") and e.get("erkennung") and self.eingerichtet(e)):
                self.zustand.update(verbunden=False, live=False, text="aus" if self.eingerichtet(e) else "nicht eingerichtet")
                self._warten(5); continue
            if self.zustand["dauerhaft"]: self._warten(30); continue
            warte = intervall(e)
            try:
                self.einmal(e)
            except Dauerhaft as f:
                self.zustand.update(verbunden=False, text=str(f), dauerhaft=True); LOG.schreiben(str(f), "fehler")
            except Pause as f:
                self.zustand.update(verbunden=False, text=str(f)); warte = max(warte, f.sekunden)
                if self.letzter_fehler != str(f): LOG.schreiben(str(f), "warn")
                self.letzter_fehler = str(f)
            except (RuntimeError, ValueError, OSError, netz.Unklar, tresor.TresorFehler) as f:
                self.zustand.update(verbunden=False, text=f"Abfrage ging nicht – neuer Versuch läuft ({f})")
                if self.letzter_fehler != str(f): LOG.schreiben(f"{self.anzeige}: {f} – neuer Versuch gleich.", "warn")
                self.letzter_fehler = str(f)
            self._warten(warte)
