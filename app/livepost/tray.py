"""Symbol neben der Uhr (Infobereich der Taskleiste) mit pystray. Ohne pystray/Pillow läuft die App trotzdem (dann ohne Symbol).

Grau = nicht live, Rot = live, Gelb = alles pausiert. Menü: Fenster öffnen · Alles pausieren · Beenden.
"""
import threading, time
from . import einstellungen, pfade
from .einstellungen import NAMEN, PLATTFORMEN
from .protokoll import LOG, verlauf

def alles_pausiert():
    e = einstellungen.lesen()["plattformen"]; return all(e[p]["pause"] for p in PLATTFORMEN)

def alles_pausieren(an):
    """Alle Plattformen pausieren bzw. die Pause aufheben. Beim Aufheben bleiben Plattformen pausiert,
    die schon vorher einzeln pausiert waren (Wunsch 18 aus dem Tutorial-Chat). Rückgabe: Liste, die pausiert bleibt."""
    bleibt = einstellungen.alles_pausieren(bool(an))
    if an:
        LOG.schreiben("Alle Plattformen pausiert (Symbol neben der Uhr).", "warn"); verlauf("einstellung", "Alles pausiert")
    else:
        rest = ", ".join(NAMEN[p] for p in bleibt)
        LOG.schreiben("Pause für alle Plattformen aufgehoben." + (f" Einzeln pausiert bleiben (wie vorher): {rest}." if rest else ""), "info")
        verlauf("einstellung", "Pause für alle aufgehoben" + (f" – pausiert bleiben: {rest}" if rest else ""))
    return bleibt

# Zustandspunkt unten rechts auf dem App-Symbol (0.14.0): grau = nicht live, rot = live, bernstein = alles pausiert
PUNKT = {"aus": (125, 142, 148, 255), "live": (229, 72, 92, 255), "pause": (244, 183, 64, 255)}

def symbol_bild(farbe, groesse=64):
    """App-Symbol (ui/marke/app-symbol.png) mit farbigem Punkt; ohne die Datei ein schlichter Kreis in Mint."""
    from PIL import Image, ImageDraw
    try: im = Image.open(pfade.UI / "marke" / "app-symbol.png").convert("RGBA").resize((groesse, groesse), Image.LANCZOS)
    except OSError:
        im = Image.new("RGBA", (groesse, groesse), (0, 0, 0, 0)); ImageDraw.Draw(im).ellipse((4, 4, groesse - 4, groesse - 4), fill=(101, 225, 205, 255))
    z = ImageDraw.Draw(im); d = groesse * 0.34; x = groesse - d - 1
    z.ellipse((x - 3, x - 3, x + d + 3 - 2, x + d + 3 - 2), fill=(16, 20, 23, 255))   # dunkler Rand, damit der Punkt auf jeder Taskleiste sichtbar ist
    z.ellipse((x, x, x + d - 2, x + d - 2), fill=farbe)
    return im

class Tray:
    def __init__(self, oeffnen, beenden, live):
        self.oeffnen, self.beenden, self.live = oeffnen, beenden, live
        self.da, self.icon, self.bilder, self._art = False, None, {}, None
        try:
            import pystray
            from PIL import Image, ImageDraw
        except ImportError:
            LOG.schreiben("Hinweis: Symbol neben der Uhr braucht „pystray“ und „Pillow“ (pip install pystray pillow). Die App läuft auch ohne.", "warn")
            return
        self.bilder = {art: symbol_bild(farbe) for art, farbe in PUNKT.items()}
        menue = pystray.Menu(
            pystray.MenuItem("Fenster öffnen", lambda *_: self.oeffnen(), default=True),
            pystray.MenuItem("Alles pausieren", lambda *_: self._alles_pausieren(), checked=lambda _: self._alles_pausiert()),
            pystray.Menu.SEPARATOR,
            pystray.MenuItem("Beenden", lambda *_: self.beenden()))
        self.icon = pystray.Icon(pfade.SLUG + ("-test" if pfade.TESTPROFIL else ""), self.bilder["aus"], pfade.ANZEIGE, menue)
        self.da = True

    def _alles_pausiert(self): return alles_pausiert()
    def _alles_pausieren(self):
        alles_pausieren(not alles_pausiert())
        self.auffrischen()

    def auffrischen(self):
        if not self.da: return
        art = "pause" if self._alles_pausiert() else "live" if self.live() else "aus"
        if art != self._art:
            self._art = art; self.icon.icon = self.bilder[art]
            self.icon.title = pfade.ANZEIGE + {"aus": " – nicht live", "live": " – LIVE", "pause": " – alles pausiert"}[art]
            try: self.icon.update_menu()
            except Exception: pass

    def melden(self, titel, text):
        """Windows-Benachrichtigung (0.12.0). Rückgabe False, wenn es kein Symbol gibt oder Windows sie nicht zeigt."""
        if not self.da or not getattr(self.icon, "HAS_NOTIFICATION", False): return False
        try:
            try: self.icon.remove_notification()   # alte Meldung weg, sonst bleibt sie stehen
            except Exception: pass
            self.icon.notify(str(text)[:250], str(titel)[:60]); return True
        except Exception as f:
            LOG.schreiben(f"Windows-Benachrichtigung ging nicht: {f}", "warn"); return False

    def starten(self):
        if not self.da: return
        def lauf():
            try: self.icon.run()
            except Exception as f: LOG.schreiben(f"Symbol neben der Uhr ging nicht: {f}", "warn"); self.da = False
        def schauen():
            while self.da:
                try: self.auffrischen()
                except Exception: pass
                time.sleep(3)
        threading.Thread(target=lauf, daemon=True, name="Tray").start()
        threading.Thread(target=schauen, daemon=True).start()

    def stoppen(self):
        if self.da:
            try: self.icon.stop()
            except Exception: pass
