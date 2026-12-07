"""Test-Attrappe für PowerShell (Desktop-Verknüpfung): schreibt die übergebenen Werte nach $LP_AUS/verknuepfung.json.
Schalter: Datei $LP_AUS/ps-fehler -> Fehlercode 1 mit Fehlertext.
Umzug (LP_SKRIPT=umzug): nur wenn $LP_AUS/alte-verknuepfung existiert (= alte .lnk liegt auf dem Desktop), sonst keine Ausgabe."""
import json, os, pathlib, sys
AUS = pathlib.Path(os.environ.get("LP_AUS", "/tmp/lp-test/aus"))
if (AUS / "ps-fehler").exists(): print("Zugriff verweigert (Attrappe)", file=sys.stderr); sys.exit(1)
if os.environ.get("LP_SKRIPT") == "umzug" and not (AUS / "alte-verknuepfung").exists(): sys.exit(0)
werte = {k: os.environ.get(k, "") for k in ("LP_NAME", "LP_ZIEL", "LP_ARG", "LP_ORDNER", "LP_SYMBOL", "LP_ALT_NAME", "LP_SKRIPT")}
werte["befehl"] = sys.argv[1] if len(sys.argv) > 1 else ""
(AUS / "verknuepfung.json").write_text(json.dumps(werte, ensure_ascii=False), encoding="utf-8")
print("C:\\Users\\test\\Desktop\\" + werte["LP_NAME"] + ".lnk")
