"""Test-Attrappe für den Installer (LP_UPDATE_STARTER): installiert nichts, schreibt nur Pfad und SHA-256 der Datei
nach $LP_AUS/installer.txt."""
import hashlib, os, pathlib, sys
p = pathlib.Path(sys.argv[1]); aus = pathlib.Path(os.environ.get("LP_AUS", "/tmp/lp-test/aus"))
(aus / "installer.txt").write_text(f"{p}\n{hashlib.sha256(p.read_bytes()).hexdigest()}\n", encoding="utf-8")
