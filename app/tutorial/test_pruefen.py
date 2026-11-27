"""Tests für pruefen.py. Aufruf im Ordner app/tutorial:  python3 -m unittest test_pruefen -v"""
import os, tempfile, unittest
from pruefen import pruefen, sichtbare_schritte

HIER = os.path.dirname(os.path.abspath(__file__))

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
        tmp = tempfile.TemporaryDirectory(); self.addCleanup(tmp.cleanup); d = tmp.name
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

    def test_unbekanntes_feld(self):
        self.hat(self.ordner({"test.md": baustein(schritt(kopf={"ueberspringen_wen": "programm=obs"}))}), "ueberspringen_wen")

    def test_leerer_bedingungsteil(self):
        self.hat(self.ordner({"test.md": baustein(schritt(kopf={"ueberspringen_wenn": "programm=obs |"}))}), "leer")

    def test_und_bedingung_ok(self):
        self.assertEqual(self.ordner({"test.md": baustein(schritt(kopf={"ueberspringen_wenn": "programm=obs & posten=facebook"}))}), [])

    def test_doppelte_antwort(self):
        e = EINSTIEG.replace("- obs: OBS\n", "- obs: OBS\n- obs: nochmal\n")
        self.hat(self.ordner({"einstieg.md": e, "test.md": baustein(schritt())}), "programm", "doppelt")

    def test_frage_haengt_von_sich_selbst_ab(self):
        e = EINSTIEG.replace("art: mehrfach\n", "art: mehrfach\nzeigen_wenn: posten=facebook\n")
        self.hat(self.ordner({"einstieg.md": e, "test.md": baustein(schritt())}), "posten", "selbst")

    def test_ungueltiges_datum(self):
        t = baustein(schritt()).replace("geprueft: 2026-11-27", "geprueft: 2026-19-40")
        self.hat(self.ordner({"test.md": t}), "geprueft")

    def test_leere_pflichtueberschrift(self):
        self.hat(self.ordner({"test.md": baustein(schritt(text=""))}), "leer")

    def test_discord_webhook_ist_geheimnis(self):
        url = "https://discord.com/api/webhooks/123456789012345678/" + "Ab1_" * 10
        self.hat(self.ordner({"test.md": baustein(schritt(text="Adresse " + url))}), "Schlüssel")

    def test_geheimnis_wird_nicht_ausgegeben(self):
        f = self.ordner({"test.md": baustein(schritt(text="Token: EAAB" + "x" * 30))})
        self.assertFalse(any("EAAB" in z for z in f), f)

    def test_unbekannter_begriff(self):
        self.hat(self.ordner({"test.md": baustein(schritt(kopf={"begriffe": "gibtsnicht"}))}), "gibtsnicht")


class Pfade(unittest.TestCase):
    """Welche Schritte sieht ein Nutzer? Läuft gegen die echten Tutorial-Dateien."""
    def sicht(self, **a):
        return sichtbare_schritte(HIER, {k: (v.split(",") if k in ("streamen", "posten") else v) for k, v in a.items()})

    def test_echte_dateien_fehlerfrei(self):
        self.assertEqual(pruefen(HIER, vollstaendig=True), [])

    def test_twitch_instagram_alles_neu(self):
        s = self.sicht(programm="anderes", streamen="twitch", posten="instagram", ig_konto="keins", fb_profil="nein",
                       fb_seite="keine", meta_business="keins", meta_entwickler="nein")
        for n in ("meta-fb-konto", "meta-ig-konto", "meta-ig-professionell", "meta-seite-anlegen", "meta-ig-verbinden",
                  "meta-portfolio-anlegen", "meta-portfolio-seite", "meta-portfolio-instagram", "meta-app-live", "tw-app", "obs-anderes"):
            self.assertIn(n, s)
        for n in ("meta-seite-fremd", "obs-websocket", "yt-client", "x-schluessel", "dc-webhook", "kick-app"):
            self.assertNotIn(n, s)

    def test_multistream_alles_vorhanden(self):
        s = self.sicht(programm="obs", streamen="twitch,youtube,kick", posten="discord,x,facebook,instagram", ig_konto="professionell",
                       fb_profil="ja", fb_seite="eigene", ig_verbunden="ja", meta_business="ja-seite-drin", meta_entwickler="ja",
                       x_konsole="app-da", discord_server="eigener", google_cloud="ja")
        for n in ("meta-fb-konto", "meta-ig-professionell", "meta-seite-anlegen", "meta-ig-verbinden", "meta-portfolio-seite",
                  "meta-entwickler-registrieren", "x-konsole", "x-app-anlegen", "yt-projekt", "dc-server", "dc-fremd", "obs-anderes"):
            self.assertNotIn(n, s)
        for n in ("x-rechte", "meta-app-live", "obs-websocket", "yt-in-app", "kick-in-app", "tw-in-app", "dc-in-app"):
            self.assertIn(n, s)

    def test_youtube_discord_fremder_server(self):
        s = self.sicht(programm="anderes", streamen="youtube", posten="discord", discord_server="fremd", google_cloud="nein")
        for n in ("dc-fremd", "yt-kanal", "yt-projekt", "yt-in-app", "obs-anderes", "dc-in-app"):
            self.assertIn(n, s)
        self.assertFalse([n for n in s if n.startswith(("meta-", "x-", "tw-", "kick-", "dc-server"))], s)

    def test_agenturseite_ueberspringt_nichts(self):
        s = self.sicht(programm="obs", streamen="twitch", posten="instagram", ig_konto="professionell", fb_profil="nein",
                       fb_seite="fremd", meta_business="ja-seite-drin", meta_entwickler="nein")
        for n in ("meta-fb-konto", "meta-seite-fremd", "meta-ig-verbinden", "meta-portfolio-seite"):
            self.assertIn(n, s)

    def test_weiss_nicht_zeigt_mehr(self):
        s = self.sicht(programm="weiss-nicht", streamen="twitch", posten="discord", discord_server="weiss-nicht")
        for n in ("obs-websocket", "obs-anderes", "dc-server", "dc-fremd"):
            self.assertIn(n, s)

if __name__ == "__main__":
    unittest.main()
