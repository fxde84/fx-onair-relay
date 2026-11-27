"""Test-Attrappe für winreg (eigener Name, damit mimetypes & Co. sie nicht für das echte winreg halten) (nur das, was autostart.py braucht): speichert in $LP_AUS/registry.json."""
import json, os, pathlib
AUS = pathlib.Path(os.environ.get("LP_AUS", "/tmp/lp-test/aus")); DATEI = AUS / "registry.json"
HKEY_CURRENT_USER, KEY_SET_VALUE, KEY_READ, REG_SZ = "HKCU", 2, 1, 1
def _lesen():
    try: return json.loads(DATEI.read_text(encoding="utf-8"))
    except (OSError, ValueError): return {}
class _Schl:
    def __init__(self, pfad): self.pfad = pfad
    def __enter__(self): return self
    def __exit__(self, *a): return False
def OpenKey(wurzel, pfad, res=0, zugriff=KEY_READ): return _Schl(f"{wurzel}\\{pfad}")
def QueryValueEx(k, name):
    d = _lesen().get(k.pfad, {})
    if name not in d: raise FileNotFoundError(name)
    return d[name], REG_SZ
def SetValueEx(k, name, res, typ, wert):
    d = _lesen(); d.setdefault(k.pfad, {})[name] = wert; AUS.mkdir(parents=True, exist_ok=True); DATEI.write_text(json.dumps(d), encoding="utf-8")
def DeleteValue(k, name):
    d = _lesen()
    if name not in d.get(k.pfad, {}): raise FileNotFoundError(name)
    del d[k.pfad][name]; DATEI.write_text(json.dumps(d), encoding="utf-8")
