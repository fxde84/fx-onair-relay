"""Test-Attrappe für das Paket keyring (Windows-Anmeldeinformationsverwaltung): speichert in $LP_AUS/tresor.json.
Schalter: Datei $LP_AUS/tresor-kaputt -> jeder Zugriff wirft einen Fehler."""
import json, os, pathlib
AUS = pathlib.Path(os.environ.get("LP_AUS", "/tmp/lp-test/aus")); DATEI = AUS / "tresor.json"
def _lesen():
    if (AUS / "tresor-kaputt").exists(): raise RuntimeError("Attrappe: Tresor kaputt")
    try: return json.loads(DATEI.read_text(encoding="utf-8"))
    except (OSError, ValueError): return {}
def _schreiben(d): AUS.mkdir(parents=True, exist_ok=True); DATEI.write_text(json.dumps(d), encoding="utf-8")
def get_password(dienst, name): return _lesen().get(f"{dienst}|{name}")
def set_password(dienst, name, wert): d = _lesen(); d[f"{dienst}|{name}"] = wert; _schreiben(d)
def delete_password(dienst, name):
    d = _lesen()
    if f"{dienst}|{name}" not in d: raise KeyError(name)
    del d[f"{dienst}|{name}"]; _schreiben(d)
