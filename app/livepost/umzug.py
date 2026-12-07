"""Umzug von „FXDE84 Live-Posting“ (bis 0.13.0) nach „FX OnAir Relay“ (ab 0.14.0) – einmalig beim ersten Start.

Reihenfolge in start.main():
  1. alte_app_laeuft(): Läuft die alte App noch (Port 42084, alter Gruß), startet die neue nicht – sonst posten beide.
  2. daten_umziehen(): alten Datenordner in den neuen KOPIEREN (der alte bleibt als Sicherung). Vorhandenes im neuen
     Ordner wird nie überschrieben. Läuft vor allem anderen, damit nichts den neuen Ordner vorher mit Standardwerten füllt.
  3. rest_umziehen(): Tresor-Einträge (Zugänge) unter den neuen Namen kopieren, zurücklesen, erst dann die alten löschen;
     Autostart-Eintrag und Desktop-Verknüpfung ersetzen (nicht im Testprofil).
Der Vermerk umzug.json im neuen Datenordner hält fest, was erledigt ist; ein Teil, der scheitert, wird beim nächsten Start
noch einmal versucht. Zurück kommt ein Bericht (Liste von Sätzen) – ohne Werte, die Zugänge tauchen nirgends auf.
"""
import datetime, json, os, shutil, socket
from . import pfade

ALT_GRUSS, ALT_ANTWORT = b"FXDE84-Live-Posting: zeigen\n", b"FXDE84-Live-Posting: ok\n"
VERMERK = "umzug.json"

def _vermerk_lesen():
    try: return json.loads((pfade.DATEN / VERMERK).read_text(encoding="utf-8"))
    except (OSError, ValueError): return {}

def _vermerk(**teile):
    v = {**_vermerk_lesen(), **teile, "am": datetime.datetime.now().isoformat(timespec="seconds")}
    pfade.DATEN.mkdir(parents=True, exist_ok=True)
    (pfade.DATEN / VERMERK).write_text(json.dumps(v, ensure_ascii=False, indent=1), encoding="utf-8")

def alte_app_laeuft(port):
    """True, wenn auf dem Port die alte App (bis 0.13.0) antwortet. Die neue App antwortet auf den alten Gruß mit „neu“,
    damit ein zweiter Start der neuen App hier nicht warten muss."""
    try:
        with socket.create_connection(("127.0.0.1", port), timeout=1) as c:
            c.settimeout(3); c.sendall(ALT_GRUSS)
            return c.recv(64) == ALT_ANTWORT
    except OSError: return False

def meldung_alte_app():
    return (f"{pfade.NAME}: Die alte Version „{pfade.ALT_NAME}“ läuft noch. Bitte sie beenden (Symbol neben der Uhr → Beenden) "
            f"und {pfade.NAME} danach noch einmal starten. Sonst würden beide Programme posten.")

def daten_umziehen():
    """Kopiert den alten Datenordner, solange der neue noch keine Einstellungen hat. Rückgabe: Bericht."""
    alt, neu = pfade.ALT_DATEN, pfade.DATEN
    if not alt or alt == neu or not alt.is_dir(): return []
    if (neu / "einstellungen.json").exists() or _vermerk_lesen().get("daten"): return []
    def kopieren(quelle, ziel):
        if not os.path.exists(ziel): shutil.copy2(quelle, ziel)
    shutil.copytree(alt, neu, dirs_exist_ok=True, copy_function=kopieren, ignore=shutil.ignore_patterns("letzte-adresse.txt", "update"))
    _vermerk(daten=True, von=str(alt))
    return [f"Datenordner übernommen von „{pfade.ALT_NAME}“ (Einstellungen, Vorlagen, Bilder, Verlauf). Der alte Ordner bleibt als Sicherung: {alt}"]

def _tresor_namen():
    from . import tresor
    namen = [f"{p}.{f}" for p, felder in tresor.FELDER.items() for f in felder]
    ziele = set(map(str, range(2, 21)))
    try: ziele |= {str(z) for z in json.loads(pfade.EINST.read_text(encoding="utf-8-sig")).get("discord_ziele", {}) if str(z).isdigit()}
    except (OSError, ValueError, AttributeError): pass
    return namen + [f"discord.webhook-{z}" for z in sorted(ziele - {"1"}, key=int)]

def tresor_umziehen():
    """Kopiert alle bekannten Einträge vom alten Dienst zum neuen (vorhandene neue bleiben), liest zurück und löscht erst dann die alten."""
    from . import protokoll, tresor
    if tresor.ALT_DIENST == tresor.DIENST: return []
    try:
        kr = tresor._kr(); alt = {}
        for n in _tresor_namen():
            w = kr.get_password(tresor.ALT_DIENST, n)
            if w: alt[n] = w
        protokoll.geheim_merken(*alt.values())
        neu, schon = 0, 0
        for n, w in alt.items():
            if kr.get_password(tresor.DIENST, n): schon += 1; continue
            kr.set_password(tresor.DIENST, n, w); neu += 1
        if any(not kr.get_password(tresor.DIENST, n) for n in alt):
            return ["Zugänge im Tresor: Umzug nicht vollständig – die alten Einträge bleiben, nächster Versuch beim nächsten Start."]
        for n in alt:
            try: kr.delete_password(tresor.ALT_DIENST, n)
            except Exception: pass
    except Exception as f:
        return [f"Zugänge im Tresor konnten nicht umgezogen werden ({type(f).__name__}) – nächster Versuch beim nächsten Start."]
    _vermerk(tresor=True)
    if not alt: return []
    return [f"Zugänge im Tresor umgezogen nach „{tresor.DIENST}“: {neu} übernommen" + (f", {schon} schon vorhanden" if schon else "")
            + ". Die alten Einträge sind gelöscht."]

def rest_umziehen():
    v = _vermerk_lesen(); bericht = []
    if not v.get("tresor"): bericht += tresor_umziehen()
    if pfade.TESTPROFIL: return bericht
    if not v.get("autostart"):
        from . import autostart
        try:
            if autostart.umziehen(): bericht.append("Autostart mit Windows auf den neuen Namen umgestellt.")
            _vermerk(autostart=True)
        except Exception as f: bericht.append(f"Autostart umstellen ging nicht: {f}")
    if not v.get("verknuepfung"):
        from . import verknuepfung
        try:
            pfad = verknuepfung.umziehen()
            if pfad: bericht.append(f"Desktop-Verknüpfung ersetzt: {pfad}")
            _vermerk(verknuepfung=True)
        except Exception as f: bericht.append(f"Desktop-Verknüpfung ersetzen ging nicht: {f}")
    return bericht
