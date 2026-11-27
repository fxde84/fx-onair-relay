"""Tests für pruefen.py. Aufruf im Ordner app/tutorial:  python3 -m unittest test_pruefen -v"""
import os, tempfile, unittest
from pruefen import pruefen

EINSTIEG = """# Einstieg

## Frage: programm
text: Womit streamst du?
art: einfach

### Antworten
- obs: OBS
- weiss-nicht: Weiß nicht

## Frage: posten
text: Wo soll gepostet werden?
art: mehrfach

### Antworten
- facebook: Facebook
- instagram: Instagram
"""

BILDER = "# Bilder\n\n## Bild: b1\nZeigt etwas.\n"
LINKS = "# Links\n\n- l1: https://example.com/seite\n"

def schritt(sid="s1", kopf=None, weg=None, text="Ein Text."):
    k = {"titel": "Etwas tun", "ueberspringen_wenn": "programm=obs", "kontrollpunkt": "testen:x", "bild": "b1", "link": "l1"}
    k.update(kopf or {})
    zeilen = [f"## Schritt: {sid}"] + [f"{a}: {b}" for a, b in k.items() if b is not None] + [""]
    for u in ["Was machst du gerade?", "Warum brauchst du das?", "So geht's", "Woran erkenne ich, dass ich das schon habe?", "Typische Fehler"]:
        if u == weg: continue
        zeilen += [f"### {u}", text, ""]
    return "\n".join(zeilen)

def baustein(*schritte, name="test", zeigen="posten=facebook"):
    return f"""---
baustein: {name}
titel: Test
geprueft: 2026-11-27
zeigen_wenn: {zeigen}
quellen:
  - https://example.com/quelle
---

""" + "\n".join(schritte)

class Pruefen(unittest.TestCase):
    def ordner(self, dateien):
        d = tempfile.mkdtemp()
        basis = {"einstieg.md": EINSTIEG, "bilder.md": BILDER, "links.md": LINKS, "begriffe.md": "# Begriffe\n"}
        basis.update(dateien)
        for n, t in basis.items():
            if t is None: continue
            with open(os.path.join(d, n), "w", encoding="utf-8") as f: f.write(t)
        return pruefen(d)

    def hat(self, fehler, *teile):
        self.assertTrue(any(all(t in f for t in teile) for f in fehler), f"erwartet {teile} in {fehler}")

    def test_gueltiger_baustein_ok(self):
        self.assertEqual(self.ordner({"test.md": baustein(schritt())}), [])

    def test_fehlende_ueberschrift(self):
        self.hat(self.ordner({"test.md": baustein(schritt(weg="Warum brauchst du das?"))}), "test.md", "s1", "Warum brauchst du das?")

    def test_unbekannte_bedingung(self):
        self.hat(self.ordner({"test.md": baustein(schritt(kopf={"ueberspringen_wenn": "ig_konto=gibtsnicht"}))}), "test.md", "ig_konto")

    def test_unbekannte_antwort(self):
        self.hat(self.ordner({"test.md": baustein(schritt(kopf={"ueberspringen_wenn": "programm=xsplit"}))}), "programm=xsplit")

    def test_unbekannter_kontrollpunkt(self):
        self.hat(self.ordner({"test.md": baustein(schritt(kopf={"kontrollpunkt": "testen:tiktok"}))}), "testen:tiktok")

    def test_kontrollpunkt_strich_ok(self):
        self.assertEqual(self.ordner({"test.md": baustein(schritt(kopf={"kontrollpunkt": "–"}))}), [])

    def test_unbekanntes_bild(self):
        self.hat(self.ordner({"test.md": baustein(schritt(kopf={"bild": "b9"}))}), "b9")

    def test_unbekannter_link(self):
        self.hat(self.ordner({"test.md": baustein(schritt(kopf={"link": "l9"}))}), "l9")

    def test_vorhandener_app_link_ok(self):
        self.assertEqual(self.ordner({"test.md": baustein(schritt(kopf={"link": "x-konsole"}))}), [])

    def test_doppelte_schritt_id(self):
        self.hat(self.ordner({"test.md": baustein(schritt("s1")), "zwei.md": baustein(schritt("s1"), name="zwei")}), "s1", "doppelt")

    def test_fehlender_titel(self):
        self.hat(self.ordner({"test.md": baustein(schritt(kopf={"titel": None}))}), "s1", "titel")

    def test_kopf_ohne_quellen(self):
        t = baustein(schritt()).replace("quellen:\n  - https://example.com/quelle\n", "")
        self.hat(self.ordner({"test.md": t}), "test.md", "quellen")

    def test_weiss_nicht_existiert(self):
        e = EINSTIEG.replace("- weiss-nicht: Weiß nicht\n", "")
        self.hat(self.ordner({"einstieg.md": e, "test.md": baustein(schritt())}), "programm", "weiss-nicht")

    def test_weiss_nicht_nie_ueberspringen(self):
        self.hat(self.ordner({"test.md": baustein(schritt(kopf={"ueberspringen_wenn": "programm=weiss-nicht"}))}), "weiss-nicht", "überspring")

    def test_instagram_zieht_facebook(self):
        self.hat(self.ordner({"meta.md": baustein(schritt(), name="meta", zeigen="posten=facebook")}), "meta.md", "posten=instagram")

    def test_meta_mit_beiden_ok(self):
        self.assertEqual(self.ordner({"meta.md": baustein(schritt(), name="meta", zeigen="posten=facebook | posten=instagram")}), [])

    def test_geheimnis_muster(self):
        self.hat(self.ordner({"test.md": baustein(schritt(text="Token: EAAB" + "x" * 30))}), "test.md", "Schlüssel")

    def test_langes_wort_ist_geheimnis(self):
        self.hat(self.ordner({"test.md": baustein(schritt(text="Wert " + "a1" * 25))}), "Schlüssel")

    def test_beispiel_kurz_ok(self):
        self.assertEqual(self.ordner({"test.md": baustein(schritt(text="Er beginnt mit EAA…"))}), [])

if __name__ == "__main__":
    unittest.main()
