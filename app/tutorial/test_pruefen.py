"""Tests für pruefen.py. Aufruf im Ordner app/tutorial:  python3 -m unittest test_pruefen -v"""
import os, tempfile, unittest
from pruefen import pruefen, sichtbare_fragen, sichtbare_schritte, vorlage_fuellen, seite_pruefen, fragen_fuer, einstieg_lesen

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
    k = {"titel": "Etwas tun", "ueberspringen_wenn": "programm=obs", "kontrollpunkt": "testen:x", "link": "l1"}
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
    def ordner(self, dateien, **optionen):
        tmp = tempfile.TemporaryDirectory(); self.addCleanup(tmp.cleanup); d = tmp.name
        basis = {"einstieg.md": EINSTIEG, "bilder.md": BILDER, "links.md": LINKS, "begriffe.md": "# Begriffe\n"}
        basis.update(dateien)
        for n, t in basis.items():
            if t is None: continue
            with open(os.path.join(d, n), "w", encoding="utf-8") as f: f.write(t)
        return pruefen(d, **optionen)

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

    def test_bildfeld_gibt_es_nicht_mehr(self):
        self.hat(self.ordner({"test.md": baustein(schritt(kopf={"bild": "b1"}))}), "s1", "bild:", "Marke")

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

    # --- Prüfbericht 2, Befund 7: Geheimnisse in keiner Meldung ---
    def test_geheimnis_in_feldwert_wird_in_keiner_meldung_ausgegeben(self):
        geheim = "EAAB" + "x" * 30
        f = self.ordner({"test.md": baustein(schritt(kopf={"bild": geheim, "link": geheim, "begriffe": geheim}))})
        self.hat(f, "Schlüssel")
        self.hat(f, "Bild")   # die Bild-Meldung gibt es weiterhin – nur ohne den Wert
        self.assertFalse(any(geheim in z or "EAAB" in z for z in f), f)

    def test_geheimnis_meldung_nennt_zeile_und_schritt(self):
        self.hat(self.ordner({"test.md": baustein(schritt("s7", text="Token: EAAB" + "x" * 30))}), "test.md", "Zeile", "Schritt s7")

    # --- Befund 8: Fragen, doppelte Felder, leere Bedingungen, Reihenfolge ---
    def test_unbekanntes_fragefeld(self):
        e = EINSTIEG.replace("art: mehrfach\n", "art: mehrfach\nzeigen_wen: programm=obs\n")
        self.hat(self.ordner({"einstieg.md": e, "test.md": baustein(schritt())}), "posten", "zeigen_wen")

    def test_doppeltes_fragefeld(self):
        e = EINSTIEG.replace("art: mehrfach\n", "art: mehrfach\nart: einfach\n")
        self.hat(self.ordner({"einstieg.md": e, "test.md": baustein(schritt())}), "posten", "art", "mehrfach gesetzt")

    def test_doppeltes_schrittfeld(self):
        t = baustein(schritt()).replace("link: l1\n", "link: l1\nlink: l1\n")
        self.hat(self.ordner({"test.md": t}), "s1", "link", "mehrfach gesetzt")

    def test_doppeltes_kopffeld(self):
        t = baustein(schritt()).replace("titel: Test\n", "titel: Test\ntitel: Nochmal\n")
        self.hat(self.ordner({"test.md": t}), "test.md", "titel", "mehrfach gesetzt")

    def test_leere_kopfbedingung(self):
        self.hat(self.ordner({"test.md": baustein(schritt(), zeigen="")}), "test.md", "zeigen_wenn", "leer")

    def test_leere_fragebedingung(self):
        e = EINSTIEG.replace("art: mehrfach\n", "art: mehrfach\nzeigen_wenn:\n")
        self.hat(self.ordner({"einstieg.md": e, "test.md": baustein(schritt())}), "posten", "leer")

    def test_frage_haengt_von_spaeterer_frage_ab(self):
        e = EINSTIEG.replace("art: einfach\n", "art: einfach\nzeigen_wenn: posten=facebook\n", 1)
        self.hat(self.ordner({"einstieg.md": e, "test.md": baustein(schritt())}), "programm", "posten", "später")

    def test_frage_haengt_von_frueherer_frage_ab_ok(self):
        e = EINSTIEG.replace("art: mehrfach\n", "art: mehrfach\nzeigen_wenn: programm=obs\n")
        self.assertEqual(self.ordner({"einstieg.md": e, "test.md": baustein(schritt())}), [])

    # --- Befund 9: Register, Duplikate, Link-Host, Datum ---
    def test_register_fehlen_bei_vollstaendigkeit(self):
        f = self.ordner({"bilder.md": None, "links.md": None, "begriffe.md": None, "test.md": baustein(schritt(kopf={"bild": None, "link": None}))},
                        vollstaendig=True)
        for r in ("bilder.md", "begriffe.md", "links.md"):
            self.hat(f, r, "fehlt")

    def test_doppelte_bild_kennung(self):
        self.hat(self.ordner({"bilder.md": BILDER + "\n## Bild: b1\nNochmal.\n", "test.md": baustein(schritt())}), "b1", "doppelt")

    def test_doppelte_begriff_kennung(self):
        b = "# Begriffe\n\n## Begriff: x\nA.\n\n## Begriff: x\nB.\n"
        self.hat(self.ordner({"begriffe.md": b, "test.md": baustein(schritt())}), "begriffe.md", "doppelt")

    def test_doppelte_link_kennung(self):
        self.hat(self.ordner({"links.md": LINKS + "- l1: https://example.com/andere\n", "test.md": baustein(schritt())}), "l1", "doppelt")

    def test_link_ohne_host(self):
        f = self.ordner({"links.md": LINKS + "- l2: https://\n", "test.md": baustein(schritt(kopf={"link": "l2"}))})
        self.hat(f, "l2", "Host")

    def test_link_ohne_https(self):
        self.hat(self.ordner({"links.md": LINKS + "- l2: http://example.com\n", "test.md": baustein(schritt())}), "l2", "https")

    def test_offen_blockiert_auslieferung(self):
        t = baustein(schritt(kopf={"bild": None}, text="OFFEN (Entscheidung Entwickler): noch klären."))
        self.assertEqual(self.ordner({"test.md": t}), [])
        self.hat(self.ordner({"test.md": t}, bilder_pruefen=True), "test.md", "Zeile", "OFFEN")

    # --- Pflicht-Schritte und geplante Kontrollpunkte ---
    def test_pflicht_braucht_kontrollpunkt(self):
        self.hat(self.ordner({"test.md": baustein(schritt(kopf={"pflicht": "ja", "kontrollpunkt": "–"}))}), "s1", "pflicht", "Kontrollpunkt")

    def test_pflicht_mit_kontrollpunkt_ok(self):
        self.assertEqual(self.ordner({"test.md": baustein(schritt(kopf={"pflicht": "ja"}))}), [])

    def test_pflicht_falscher_wert(self):
        self.hat(self.ordner({"test.md": baustein(schritt(kopf={"pflicht": "vielleicht"}))}), "pflicht")

    def test_datenschutz_kontrollpunkt_seit_0_9_0_auslieferbar(self):
        t = baustein(schritt(kopf={"kontrollpunkt": "datenschutz:pruefen", "bild": None}))
        self.assertEqual(self.ordner({"test.md": t}), [])
        self.assertFalse([f for f in self.ordner({"test.md": t}, bilder_pruefen=True) if "datenschutz" in f])

    def test_geplanter_kontrollpunkt_ok_aber_nicht_auslieferbar(self):
        import pruefen as P
        alt = set(P.GEPLANTE_KONTROLLPUNKTE); P.GEPLANTE_KONTROLLPUNKTE.add("neu:geplant")
        try:
            t = baustein(schritt(kopf={"kontrollpunkt": "neu:geplant", "bild": None}))
            self.assertEqual(self.ordner({"test.md": t}), [])
            self.hat(self.ordner({"test.md": t}, bilder_pruefen=True), "neu:geplant", "geplant")
        finally:
            P.GEPLANTE_KONTROLLPUNKTE.clear(); P.GEPLANTE_KONTROLLPUNKTE.update(alt)

    def test_begriff_braucht_titel(self):
        self.hat(self.ordner({"begriffe.md": "# Begriffe\n\n## Begriff: x\nNur Text.\n"}), "Begriff x", "titel fehlt")
        self.assertEqual(self.ordner({"begriffe.md": "# Begriffe\n\n## Begriff: x\ntitel: X\n\nText.\n",
                                      "test.md": baustein(schritt())}), [])
        self.hat(self.ordner({"begriffe.md": "# Begriffe\n\n## Begriff: x\ntitel: X\nfarbe: rot\n\nText.\n"}), "unbekanntes Feld 'farbe'")

    # --- Datenschutz-Vorlage ---
    def vorlage(self, felder=None, text="Datenschutzerklärung {{datum}}\n{{name}}\n{{adresse}}\nE-Mail: {{email}}"):
        f = felder if felder is not None else {"name": "art: text\npflicht: ja", "adresse": "art: text\npflicht: nein",
                                               "email": "art: email\npflicht: ja"}
        teile = ["# Vorlage", ""] + [f"## Feld: {k}\ntext: Feld {k} (z. B. Beispiel {k})\n{v}\n" for k, v in f.items()]
        return "\n".join(teile) + "\n## Text\n```text\n" + text + "\n```\n"

    def test_vorlage_ok(self):
        self.assertEqual(self.ordner({"test.md": baustein(schritt()), "datenschutz-vorlage.md": self.vorlage()}), [])

    def test_vorlage_platzhalter_ohne_feld(self):
        self.hat(self.ordner({"test.md": baustein(schritt()), "datenschutz-vorlage.md": self.vorlage(text="{{name}} {{email}} {{adresse}} {{kanal}}")}),
                 "kanal", "kein Feld")

    def test_vorlage_feld_unbenutzt(self):
        self.hat(self.ordner({"test.md": baustein(schritt()), "datenschutz-vorlage.md": self.vorlage(text="{{name}} {{email}}")}),
                 "adresse", "nicht benutzt")

    def test_vorlage_freiwilliges_feld_nicht_allein(self):
        self.hat(self.ordner({"test.md": baustein(schritt()), "datenschutz-vorlage.md": self.vorlage(text="{{name}} {{adresse}}\n{{email}}")}),
                 "adresse", "allein")

    def test_vorlage_braucht_email_pflichtfeld(self):
        v = self.vorlage(felder={"name": "art: text\npflicht: ja"}, text="{{name}}")
        self.hat(self.ordner({"test.md": baustein(schritt()), "datenschutz-vorlage.md": v}), "email")

    def test_vorlage_unbekanntes_feld(self):
        v = self.vorlage(felder={"name": "art: text\npflicht: ja\npflict: nein", "email": "art: email\npflicht: ja"}, text="{{name}} {{email}}")
        self.hat(self.ordner({"test.md": baustein(schritt()), "datenschutz-vorlage.md": v}), "pflict")

    def test_vorlage_fehlt_bei_kontrollpunkt(self):
        t = baustein(schritt(kopf={"kontrollpunkt": "datenschutz:ausfuellen"}))
        self.hat(self.ordner({"test.md": t}, vollstaendig=True), "datenschutz-vorlage.md", "fehlt")

    def test_vorlage_fuellen(self):
        tmp = tempfile.TemporaryDirectory(); self.addCleanup(tmp.cleanup)
        with open(os.path.join(tmp.name, "datenschutz-vorlage.md"), "w", encoding="utf-8") as f: f.write(self.vorlage())
        t = vorlage_fuellen(tmp.name, {"name": "Erika  Beispiel", "email": "erika@example.org"}, datum="27.11.2026")
        self.assertEqual(t, "Datenschutzerklärung 27.11.2026\nErika Beispiel\nE-Mail: erika@example.org")   # leere Adresse → Zeile weg
        for werte, teil in (({"email": "erika@example.org"}, "name: bitte ausfüllen"),
                            ({"name": "Beispiel name", "email": "erika@example.org"}, "Beispiel"),
                            ({"name": "Erika", "email": "keine-mail"}, "E-Mail"),
                            ({"name": "{{name}}", "email": "erika@example.org"}, "Klammern")):
            with self.assertRaises(ValueError) as f:
                vorlage_fuellen(tmp.name, werte)
            self.assertIn(teil, str(f.exception))

    def test_seite_pruefen(self):
        w = {"name": "Erika Beispiel", "email": "erika@example.org"}
        self.assertEqual(seite_pruefen("Datenschutzerklärung … Erika  Beispiel … erika@example.org", w), [])
        self.assertTrue(any("Lücken" in p for p in seite_pruefen("Datenschutzerklärung {{name}} erika@example.org", w)))
        self.assertTrue(any("name" in p for p in seite_pruefen("Datenschutzerklärung erika@example.org", w)))
        self.assertTrue(any("Datenschutz" in p for p in seite_pruefen("Anmelden – Google-Konto", None)))
        self.assertEqual(seite_pruefen("Datenschutzerklärung meiner Website", None), [])

    def test_echte_vorlage_laesst_sich_fuellen(self):
        t = vorlage_fuellen(HIER, {"name": "Erika Beispiel", "email": "erika@example.org", "kanal": "ErikaLive",
                                   "app_name": "FX OnAir Relay", "anbieter": "Google Sites"}, datum="27.11.2026")
        self.assertNotIn("{{", t)
        self.assertEqual(seite_pruefen(t, {"name": "Erika Beispiel", "email": "erika@example.org"}), [])

    def test_youtube_vorlage_fuellen_und_pflichttexte(self):
        w = {"name": "Erika Beispiel", "email": "erika@example.org", "youtube_kanal": "ErikaLive",
             "google_app_name": "FX OnAir Relay", "anbieter": "Google Sites"}
        t = vorlage_fuellen(HIER, w, datum="02.12.2026", datei="datenschutz-vorlage-youtube.md")
        self.assertNotIn("{{", t)
        self.assertEqual(seite_pruefen(t, {"name": "Erika Beispiel", "email": "erika@example.org"}), [])
        for muss in ("YouTube-API-Dienste", "youtube.com/t/terms", "policies.google.com/privacy", "myaccount.google.com/permissions"):
            self.assertIn(muss, t)
        self.assertNotIn("Meta", t)   # eigener Text, kein Meta-Rest
        with self.assertRaises(ValueError) as f:
            vorlage_fuellen(HIER, {k: v for k, v in w.items() if k != "youtube_kanal"}, datei="datenschutz-vorlage-youtube.md")
        self.assertIn("youtube_kanal: bitte ausfüllen", str(f.exception))

    def test_youtube_vorlage_pflichttext_fehlt(self):
        # Fehlt einer der Google-Pflichtpunkte im Text, meldet die Prüfung es.
        tmp = tempfile.TemporaryDirectory(); self.addCleanup(tmp.cleanup)
        for name in ("datenschutz-vorlage-youtube.md",):
            with open(os.path.join(HIER, name), encoding="utf-8") as f: inhalt = f.read()
            with open(os.path.join(tmp.name, name), "w", encoding="utf-8") as f:
                f.write(inhalt.replace("myaccount.google.com/permissions", "example.org/zugriff"))
        fehler = pruefen(tmp.name)
        self.assertTrue(any("Widerruf" in x for x in fehler), fehler)

    def test_gleiche_kennung_in_vorlagen_muss_gleich_sein(self):
        tmp = tempfile.TemporaryDirectory(); self.addCleanup(tmp.cleanup)
        for name in ("datenschutz-vorlage.md", "datenschutz-vorlage-youtube.md"):
            with open(os.path.join(HIER, name), encoding="utf-8") as f: inhalt = f.read()
            if name.endswith("youtube.md"):   # email in der zweiten Vorlage freiwillig machen
                inhalt = inhalt.replace("art: email\npflicht: ja", "art: email\npflicht: nein")
            with open(os.path.join(tmp.name, name), "w", encoding="utf-8") as f: f.write(inhalt)
        fehler = pruefen(tmp.name)
        self.assertTrue(any("Feld email: pflicht weicht" in x for x in fehler), fehler)

    def test_vorlage_youtube_fehlt_bei_kontrollpunkt(self):
        t = baustein(schritt(kopf={"kontrollpunkt": "datenschutz:ausfuellen-youtube"}))
        self.hat(self.ordner({"test.md": t}, vollstaendig=True), "datenschutz-vorlage-youtube.md", "fehlt")

    def test_datum_ohne_bindestriche(self):
        t = baustein(schritt()).replace("geprueft: 2026-11-27", "geprueft: 20261127")
        self.hat(self.ordner({"test.md": t}), "geprueft")


class Pfade(unittest.TestCase):
    """Welche Fragen und Schritte sieht ein Nutzer? Läuft gegen die echten Tutorial-Dateien.
    Die Listen sind vollständig und in der richtigen Reihenfolge – jede Änderung an Bedingungen fällt hier auf.
    Ändert sich ein Weg absichtlich: Liste prüfen, anpassen und den Grund in doku/tutorial-fortschritt.md notieren."""
    def antw(self, **a):
        return {k: (v.split(",") if k in ("streamen", "posten") else v) for k, v in a.items()}

    def weg(self, antworten, fragen, schritte):
        self.assertEqual(sichtbare_fragen(HIER, antworten), fragen)
        self.assertEqual(sichtbare_schritte(HIER, antworten), schritte)

    META_ANFANG = ["meta-ueberblick", "meta-fb-konto", "meta-2fa"]
    DATENSCHUTZ = ["meta-datenschutz-text", "meta-datenschutz-seite", "meta-datenschutz-pruefen"]
    META_APP = ["meta-app-anlegen", "meta-app-rechte"] + DATENSCHUTZ + ["meta-app-live", "meta-systemnutzer", "meta-systemnutzer-zuweisen", "meta-token"]
    META_APP_EIGENE_WEBSITE = ["meta-app-anlegen", "meta-app-rechte", "meta-datenschutz-pruefen", "meta-app-live", "meta-systemnutzer",
                               "meta-systemnutzer-zuweisen", "meta-token"]
    KANAL = ["kanal-links", "kanal-einschalten"]
    TWITCH = ["tw-2fa", "tw-app", "tw-in-app"]
    YOUTUBE_EIGENE_WEBSITE = ["yt-ueberblick", "yt-kanal", "yt-seite", "yt-projekt", "yt-api", "yt-zustimmung", "yt-produktion", "yt-client", "yt-in-app"]
    YOUTUBE = ["yt-ueberblick", "yt-kanal", "yt-datenschutz-text"] + YOUTUBE_EIGENE_WEBSITE[2:]

    def test_echte_dateien_fehlerfrei(self):
        self.assertEqual(pruefen(HIER, vollstaendig=True), [])

    def test_weg1_twitch_instagram_alles_neu(self):
        self.weg(self.antw(programm="anderes", streamen="twitch", posten="instagram", ig_konto="keins", fb_profil="nein",
                           fb_seite="keine", meta_business="keins", meta_entwickler="nein"),
                 ["programm", "streamen", "posten", "ig_konto", "fb_profil", "fb_seite", "meta_business", "meta_entwickler", "datenschutz_seite"],
                 ["obs-anderes"] + self.TWITCH + self.META_ANFANG +
                 ["meta-ig-konto", "meta-ig-professionell", "meta-seite-anlegen", "meta-ig-verbinden", "meta-portfolio-anlegen",
                  "meta-portfolio-seite", "meta-portfolio-instagram", "meta-entwickler-registrieren"] + self.META_APP +
                 ["meta-in-app", "meta-in-app-instagram", "meta-sperre"] + self.KANAL)

    def test_weg2_multistream_alles_vorhanden(self):
        self.weg(self.antw(programm="obs", streamen="twitch,youtube,kick", posten="discord,x,facebook,instagram", ig_konto="professionell",
                           fb_profil="ja", fb_seite="eigene", ig_verbunden="ja", meta_business="ja-seite-drin", meta_entwickler="ja",
                           datenschutz_seite="eigene", x_konsole="app-da", discord_server="eigener"),
                 ["programm", "streamen", "posten", "ig_konto", "fb_profil", "fb_seite", "ig_verbunden", "meta_business",
                  "meta_entwickler", "datenschutz_seite", "x_konsole", "discord_server"],
                 ["obs-websocket", "obs-in-app"] + self.TWITCH + self.YOUTUBE_EIGENE_WEBSITE + ["kick-2fa", "kick-app", "kick-in-app",
                  "dc-kanal", "dc-webhook", "dc-rolle", "dc-in-app", "x-ueberblick", "x-rechte", "x-schluessel", "x-guthaben", "x-in-app",
                  "meta-ueberblick", "meta-2fa", "meta-portfolio-instagram"] + self.META_APP_EIGENE_WEBSITE +
                 ["meta-in-app", "meta-in-app-instagram", "meta-sperre"] + self.KANAL)

    def test_weg3_youtube_fremder_discord_mit_fertiger_adresse(self):
        self.weg(self.antw(programm="anderes", streamen="youtube", posten="discord", discord_server="fremd-adresse"),
                 ["programm", "streamen", "posten", "datenschutz_seite", "discord_server"],
                 ["obs-anderes"] + self.YOUTUBE +
                 ["dc-fremd", "dc-rolle", "dc-in-app"] + self.KANAL)

    def test_weg3b_fremder_discord_ohne_adresse_zeigt_webhook(self):
        s = sichtbare_schritte(HIER, self.antw(programm="obs", streamen="twitch", posten="discord", discord_server="fremd"))
        self.assertEqual([n for n in s if n.startswith("dc-")], ["dc-fremd", "dc-kanal", "dc-webhook", "dc-rolle", "dc-in-app"])

    def test_weg4_agenturseite(self):
        self.weg(self.antw(programm="obs", streamen="twitch", posten="instagram", ig_konto="professionell", fb_profil="ja",
                           fb_seite="fremd", meta_business="ja-seite-drin", meta_entwickler="ja"),
                 ["programm", "streamen", "posten", "ig_konto", "fb_profil", "fb_seite", "meta_business", "meta_entwickler", "datenschutz_seite"],
                 ["obs-websocket", "obs-in-app"] + self.TWITCH + ["meta-ueberblick", "meta-2fa", "meta-seite-fremd", "meta-seite-anlegen",
                  "meta-ig-verbinden", "meta-portfolio-seite", "meta-portfolio-instagram"] + self.META_APP +
                 ["meta-in-app", "meta-in-app-instagram", "meta-sperre"] + self.KANAL)

    def test_weg5_nur_facebook(self):
        self.weg(self.antw(programm="anderes", streamen="twitch", posten="facebook", fb_profil="nein", fb_seite="keine",
                           meta_business="keins", meta_entwickler="nein"),
                 ["programm", "streamen", "posten", "fb_profil", "fb_seite", "meta_business", "meta_entwickler", "datenschutz_seite"],
                 ["obs-anderes"] + self.TWITCH + self.META_ANFANG +
                 ["meta-seite-anlegen", "meta-portfolio-anlegen", "meta-portfolio-seite", "meta-entwickler-registrieren"] +
                 self.META_APP + ["meta-in-app", "meta-sperre"] + self.KANAL)

    def test_weiss_nicht_zeigt_mehr(self):
        s = sichtbare_schritte(HIER, self.antw(programm="weiss-nicht", streamen="twitch", posten="discord", discord_server="weiss-nicht"))
        for n in ("programm-finden", "obs-anderes", "dc-server", "dc-fremd", "dc-kanal", "dc-webhook"):
            self.assertIn(n, s)

    def test_seite_unklar_zeigt_klaerung(self):
        s = sichtbare_schritte(HIER, self.antw(programm="obs", streamen="twitch", posten="facebook", fb_seite="weiss-nicht"))
        self.assertIn("meta-seite-fremd", s)
        self.assertIn("meta-seite-anlegen", s)

    def test_ohne_instagram_konto_keine_verbindungsfrage(self):
        # Alte Antwort ig_verbunden=ja (z. B. vor einer Änderung) darf das Verbinden nicht ausblenden
        a = self.antw(programm="obs", streamen="twitch", posten="instagram", ig_konto="keins", fb_seite="eigene", ig_verbunden="ja")
        self.assertNotIn("ig_verbunden", sichtbare_fragen(HIER, a))
        self.assertIn("meta-ig-verbinden", sichtbare_schritte(HIER, a))

    def test_youtube_normaler_weg_ohne_persoenlichen_modus(self):
        # Live 02.12.2026: persönlicher Modus scheitert bei Brand-Kanälen; Hauptweg = normales Projekt, Extern, veröffentlicht
        a = self.antw(programm="obs", streamen="youtube", posten="discord")
        self.assertNotIn("google_cloud", sichtbare_fragen(HIER, a))
        s = sichtbare_schritte(HIER, a)
        for n in ("yt-datenschutz-text", "yt-seite", "yt-projekt", "yt-api", "yt-zustimmung", "yt-produktion", "yt-client", "yt-in-app"):
            self.assertIn(n, s)
        self.assertNotIn("yt-personal", s)
        self.assertLess(s.index("yt-datenschutz-text"), s.index("yt-seite"))
        self.assertLess(s.index("yt-seite"), s.index("yt-zustimmung"))
        self.assertLess(s.index("yt-zustimmung"), s.index("yt-produktion"))
        self.assertLess(s.index("yt-produktion"), s.index("yt-in-app"))

    def test_datenschutz_pflichtschritte(self):
        # Ohne eigene Website (oder „weiß nicht“): alle drei Datenschutz-Schritte, Prüfung immer
        for antwort in ("nein", "weiss-nicht"):
            s = sichtbare_schritte(HIER, self.antw(programm="obs", streamen="twitch", posten="facebook", datenschutz_seite=antwort))
            self.assertEqual([n for n in s if "datenschutz" in n], self.DATENSCHUTZ)
            self.assertLess(s.index("meta-datenschutz-pruefen"), s.index("meta-app-live"))
        s = sichtbare_schritte(HIER, self.antw(programm="obs", streamen="twitch", posten="facebook", datenschutz_seite="eigene"))
        self.assertEqual([n for n in s if "datenschutz" in n], ["meta-datenschutz-pruefen"])

    # --- Programmwahl (Design 07.12.2026; ab App 0.17.0 Baustein „Programm verbinden“): jede Kennung genau ein Weg ---
    OBS = {"obs-websocket", "obs-in-app"}
    DIREKT = {"obs": OBS, "prism": {"prism-websocket", "prism-in-app"},
              "streamlabs": {"streamlabs-fernsteuerung", "streamlabs-in-app"},
              "meld": {"meld-fernsteuerung", "meld-in-app"}, "vmix": {"vmix-in-app"}}
    UEBER_KANAL = {"xsplit", "browser", "konsole", "handy", "anderes", "kanal"}

    def obs_schritte(self, programm):
        """Alle sichtbaren Schritte des Bausteins obs (Programm verbinden)."""
        s = sichtbare_schritte(HIER, self.antw(programm=programm, streamen="twitch", posten="discord"))
        return {n for n in s if n.split("-")[0] in ("obs", "prism", "streamlabs", "meld", "vmix", "programm")}

    def test_programm_jede_kennung_genau_ein_weg(self):
        kennungen = [a for a, _ in next(f for f in einstieg_lesen(HIER)["fragen"] if f["id"] == "programm")["antworten"]]
        self.assertIn("anderes", kennungen)   # alte gespeicherte Antwort bleibt gültig
        self.assertEqual(set(kennungen), set(self.DIREKT) | self.UEBER_KANAL | {"weiss-nicht"})
        for k in kennungen:
            if k == "weiss-nicht":
                continue
            self.assertEqual(self.obs_schritte(k), self.DIREKT.get(k, {"obs-anderes"}), k)

    def test_programm_direkt_ein_test_in_der_app(self):
        """Jedes direkt angebundene Programm endet mit genau einem App-Schritt mit testen:obs (Karte „Programm verbinden“)."""
        for k in self.DIREKT:
            s = [n for n in sichtbare_schritte(HIER, self.antw(programm=k, streamen="twitch", posten="discord"))
                 if n in self.DIREKT[k]]
            self.assertTrue(s[-1].endswith("-in-app"), (k, s))

    def test_programm_setup_direkt_oder_kanal(self):
        setup = einstieg_lesen(HIER)["setup"]["programm"]
        for k in self.DIREKT:
            self.assertTrue(setup[k].startswith("direkt"), k)
        for k in self.UEBER_KANAL:
            self.assertTrue(setup[k].startswith("über deinen Kanal"), k)

    def test_programm_obs(self):
        self.assertEqual(self.obs_schritte("obs"), self.OBS)

    def test_programm_weiss_nicht_erst_waehlen(self):
        """Programm-Wahl (App 0.21.2): „Weiß ich nicht“ behauptet kein OBS – zuerst die Wahl, dazu der Weg über den Kanal."""
        self.assertEqual(self.obs_schritte("weiss-nicht"), {"programm-finden", "obs-anderes"})
        s = sichtbare_schritte(HIER, self.antw(programm="weiss-nicht", streamen="twitch", posten="discord"))
        self.assertLess(s.index("programm-finden"), s.index("obs-anderes"))

    def test_programm_finden_nur_bei_weiss_nicht(self):
        for k in set(self.DIREKT) | self.UEBER_KANAL:
            self.assertNotIn("programm-finden", sichtbare_schritte(HIER, self.antw(programm=k, streamen="twitch", posten="discord")), k)

    def test_nur_facebook_keine_instagram_kontrolle(self):
        s = sichtbare_schritte(HIER, self.antw(programm="obs", streamen="twitch", posten="facebook"))
        self.assertFalse([n for n in s if "-ig-" in n or n.endswith("instagram")], s)


class Wann(unittest.TestCase):
    """Feld wann in einstieg.md: Pop-up (start) oder zu Beginn eines Bausteins (Einbau-Auftrag 02.12.2026)."""
    EIN = EINSTIEG.replace("art: mehrfach\n", "art: mehrfach\nwann: start\n") + """
## Frage: seite
text: Hast du eine Seite?
art: einfach
wann: test
zeigen_wenn: posten=facebook

### Antworten
- ja: Ja
- weiss-nicht: Weiß nicht
"""

    def ordner(self, einstieg, *schritte):
        tmp = tempfile.TemporaryDirectory(); self.addCleanup(tmp.cleanup); d = tmp.name
        for n, x in {"einstieg.md": einstieg, "bilder.md": BILDER, "links.md": LINKS, "begriffe.md": "# Begriffe\n",
                     "test.md": baustein(*schritte)}.items():
            with open(os.path.join(d, n), "w", encoding="utf-8") as f: f.write(x)
        return d

    def test_ok_und_fragen_fuer(self):
        d = self.ordner(self.EIN, schritt(kopf={"ueberspringen_wenn": "seite=ja"}))
        self.assertEqual(pruefen(d), [])
        a = {"programm": "obs", "posten": ["facebook"]}
        self.assertEqual(fragen_fuer(d, a, "start"), ["programm", "posten"])
        self.assertEqual(fragen_fuer(d, a, "test"), ["seite"])
        self.assertEqual(fragen_fuer(d, {"programm": "obs", "posten": ["instagram"]}, "test"), [])

    def test_unbekannter_baustein(self):
        d = self.ordner(self.EIN.replace("wann: test", "wann: gibtsnicht"), schritt())
        self.assertTrue(any("wann 'gibtsnicht'" in f for f in pruefen(d)), pruefen(d))

    def test_startfrage_haengt_von_bausteinfrage_ab(self):
        ein = self.EIN + """
## Frage: spaeter
text: Noch eine?
art: einfach
zeigen_wenn: seite=ja

### Antworten
- ja: Ja
- weiss-nicht: Weiß nicht
"""
        self.assertTrue(any("Frage spaeter" in f and "wann" in f for f in pruefen(self.ordner(ein, schritt()))))

    def test_kopf_braucht_startfrage(self):
        tmp = self.ordner(self.EIN, schritt())
        with open(os.path.join(tmp, "test.md"), "w", encoding="utf-8") as f:
            f.write(baustein(schritt(), zeigen="seite=ja"))
        self.assertTrue(any("Kopf-zeigen_wenn" in f for f in pruefen(tmp)))

    def test_schritt_braucht_frage_aus_anderem_baustein(self):
        d = self.ordner(self.EIN.replace("wann: test", "wann: anderer"), schritt(kopf={"ueberspringen_wenn": "seite=ja"}))
        with open(os.path.join(d, "anderer.md"), "w", encoding="utf-8") as f:
            f.write(baustein(schritt("s2"), name="anderer"))
        self.assertTrue(any("Schritt s1" in f and "Frage seite" in f for f in pruefen(d)), pruefen(d))

    def test_echte_dateien(self):
        a = {"programm": "obs", "streamen": ["youtube"], "posten": ["instagram", "x", "discord"], "ig_konto": "professionell"}
        self.assertEqual(fragen_fuer(HIER, a, "start"), ["programm", "streamen", "posten"])
        meta = fragen_fuer(HIER, a, "meta")
        self.assertIn("datenschutz_seite", meta)
        self.assertNotIn("programm", meta)
        self.assertEqual(fragen_fuer(HIER, a, "youtube"), ["datenschutz_seite"])
        self.assertEqual(fragen_fuer(HIER, a, "x"), ["x_konsole"])
        self.assertEqual(fragen_fuer(HIER, a, "discord"), ["discord_server"])
        self.assertEqual(fragen_fuer(HIER, a, "twitch"), [])


WILLKOMMEN = """# Willkommen

titel: Willkommen
unterzeile: Kurz gesagt
text: Ein Text.
hinweis: Ein Hinweis.
plan: Ein Satz zum Plan.
hinweis_eingerichtet: Schon eingerichtet?
ueberspringen_hinweis: Später unter Einrichtung.

### Kacheln
- live | Erkennt | Ein Satz.
"""


class Onboarding(unittest.TestCase):
    """Neues Format für Willkommen und Assistent (Wunsch 36, Design 07.12.2026)."""
    def ordner(self, dateien, **optionen):
        return Pruefen.ordner(self, {"test.md": baustein(schritt()), **dateien}, **optionen)

    def hat(self, fehler, *teile):
        Pruefen.hat(self, fehler, *teile)

    def test_erklaerung_ist_bekanntes_feld(self):
        e = EINSTIEG.replace("text: Womit streamst du?\n", "text: Womit streamst du?\nerklaerung: Ein Satz.\n")
        self.assertEqual(self.ordner({"einstieg.md": e}), [])

    def test_karten_ok(self):
        e = EINSTIEG.replace("- weiss-nicht: Weiß nicht\n", "- weiss-nicht: Weiß nicht\n\n### Karten\n- obs | obs | Direkt\n- weiss-nicht | help | Beide Wege\n")
        self.assertEqual(self.ordner({"einstieg.md": e}), [])

    def test_karten_unbekannte_kennung(self):
        e = EINSTIEG.replace("- weiss-nicht: Weiß nicht\n", "- weiss-nicht: Weiß nicht\n\n### Karten\n- xyz | obs | Direkt\n")
        self.hat(self.ordner({"einstieg.md": e}), "programm", "Karten", "xyz")

    def test_karten_falsches_format(self):
        e = EINSTIEG.replace("- weiss-nicht: Weiß nicht\n", "- weiss-nicht: Weiß nicht\n\n### Karten\n- obs | obs\n")
        self.hat(self.ordner({"einstieg.md": e}), "programm", "Karten", "Form")

    def test_hinweise_unbekannte_kennung(self):
        e = EINSTIEG + "\n### Hinweise\n- wenn xyz: Ein Satz.\n"
        self.hat(self.ordner({"einstieg.md": e}), "posten", "Hinweise", "xyz")

    def test_hinweise_falsches_format(self):
        e = EINSTIEG + "\n### Hinweise\n- instagram: Ein Satz.\n"
        self.hat(self.ordner({"einstieg.md": e}), "posten", "Hinweise", "Form")

    def test_so_siehst_du_veraltet(self):
        e = EINSTIEG + "\n### So siehst du es nach\nText.\n"
        self.hat(self.ordner({"einstieg.md": e}), "posten", "### Hilfe")

    def test_unbekannter_abschnitt(self):
        e = EINSTIEG + "\n### Sonstiges\nText.\n"
        self.hat(self.ordner({"einstieg.md": e}), "posten", "Sonstiges")

    def test_start_frage_braucht_erklaerung_und_karten(self):
        f = self.ordner({"willkommen.md": WILLKOMMEN}, vollstaendig=True)
        self.hat(f, "programm", "erklaerung")
        self.hat(f, "programm", "Karte", "obs")

    def test_willkommen_pflichtfelder(self):
        self.hat(self.ordner({"willkommen.md": WILLKOMMEN.replace("titel: Willkommen\n", "")}), "willkommen.md", "titel")
        self.hat(self.ordner({"willkommen.md": WILLKOMMEN.split("### Kacheln")[0]}), "willkommen.md", "Kachel")
        self.hat(self.ordner({"willkommen.md": WILLKOMMEN.replace("- live | Erkennt | Ein Satz.", "- live | Erkennt")}), "willkommen.md", "Form")
        self.hat(self.ordner({"willkommen.md": WILLKOMMEN + "farbe: rot\n"}), "willkommen.md", "farbe")

    def test_willkommen_fehlt_nur_bei_vollstaendigkeit(self):
        self.assertFalse([f for f in self.ordner({}) if "willkommen.md" in f])
        self.hat(self.ordner({}, vollstaendig=True), "willkommen.md", "fehlt")

    def test_willkommen_kein_baustein(self):
        self.assertEqual(self.ordner({"willkommen.md": WILLKOMMEN}), [])

    def test_einstieg_lesen_echt(self):
        d = einstieg_lesen(HIER)
        start = [f for f in d["fragen"] if "start" in f["wann"]]
        self.assertEqual([f["id"] for f in start], ["programm", "streamen", "posten"])
        prog = start[0]
        self.assertEqual(prog["karten"]["obs"], ["obs", "Start wird direkt erkannt"])
        self.assertTrue(prog["erklaerung"] and prog["hilfe"])
        self.assertEqual(len(prog["antworten"]), 12)   # mit vMix (Wunsch 38) und „Nur über meinen Kanal“ (0.21.2)
        self.assertIn("x", start[2]["hinweise"])
        self.assertIn("instagram", start[2]["hinweise"])
        self.assertEqual(d["willkommen"]["titel"], "Willkommen bei FX OnAir Relay")
        self.assertEqual(len(d["willkommen"]["kacheln"]), 4)
        self.assertTrue(d["plan"] and d["hinweis_eingerichtet"])
        self.assertTrue(all(f["hilfe"] for f in d["fragen"]))


class Ansicht(unittest.TestCase):
    """Bildmarken, ### Setup, ueberspringen_hinweis (Wunsch 37, Design 07.12.2026)."""
    def ordner(self, dateien, **optionen):
        return Pruefen.ordner(self, dateien, **optionen)

    def hat(self, fehler, *teile):
        Pruefen.hat(self, fehler, *teile)

    def mit_text(self, text, **kopf):
        return baustein(schritt(kopf={"bild": None, **kopf}, text=text))

    def test_bildmarke_ok(self):
        self.assertEqual(self.ordner({"test.md": self.mit_text("1. Etwas.\n[[bild: b1]]\n2. Weiter.")}), [])

    def test_bildmarke_unbekannt(self):
        self.hat(self.ordner({"test.md": self.mit_text("1. Etwas.\n[[bild: gibtsnicht]]")}), "s1", "gibtsnicht", "bilder.md")

    def test_bildmarke_mitten_in_zeile(self):
        self.hat(self.ordner({"test.md": self.mit_text("1. Etwas [[bild: b1]] weiter.")}), "s1", "eigenen Zeile")

    def test_bildmarke_und_altes_bildfeld(self):
        self.hat(self.ordner({"test.md": self.mit_text("1. Etwas.\n[[bild: b1]]", bild="b1")}), "s1", "bild:", "gibt es nicht mehr")

    def test_auslieferung_bild_ohne_marke(self):
        f = self.ordner({"test.md": self.mit_text("1. Etwas.")}, bilder_pruefen=True)
        self.assertTrue([x for x in f if "b1" in x and "Marke" in x], f)

    def test_auslieferung_bild_mit_marke(self):
        f = self.ordner({"test.md": self.mit_text("1. Etwas.\n   [[bild: b1]]")}, bilder_pruefen=True)
        self.assertFalse([x for x in f if "Marke" in x], f)

    def test_setup_ok(self):
        e = EINSTIEG.replace("- weiss-nicht: Weiß nicht\n", "- weiss-nicht: Weiß nicht\n\n### Setup\n- obs: direkt über OBS\n- weiss-nicht: über OBS oder deinen Kanal\n")
        self.assertEqual(self.ordner({"einstieg.md": e, "test.md": baustein(schritt())}), [])

    def test_setup_unbekannte_kennung(self):
        e = EINSTIEG.replace("- weiss-nicht: Weiß nicht\n", "- weiss-nicht: Weiß nicht\n\n### Setup\n- obs: direkt\n- weiss-nicht: beides\n- xyz: gibt es nicht\n")
        self.hat(self.ordner({"einstieg.md": e, "test.md": baustein(schritt())}), "programm", "Setup", "xyz")

    def test_setup_fehlt_fuer_antwort(self):
        e = EINSTIEG.replace("- weiss-nicht: Weiß nicht\n", "- weiss-nicht: Weiß nicht\n\n### Setup\n- obs: direkt\n")
        self.hat(self.ordner({"einstieg.md": e, "test.md": baustein(schritt())}), "programm", "Setup", "weiss-nicht")

    def test_setup_echt(self):
        d = einstieg_lesen(HIER)
        prog = next(f for f in d["fragen"] if f["id"] == "programm")
        self.assertEqual(set(d["setup"]["programm"]), {a for a, _ in prog["antworten"]})
        self.assertIn("vmix", d["setup"]["programm"])
        self.assertEqual(prog["karten"]["vmix"][0], "monitor")
        self.assertNotIn("setup", prog)   # bleibt oben im Ergebnis (Vergleichstest der App)

    def test_ueberspringen_hinweis_pflicht(self):
        f = self.ordner({"test.md": baustein(schritt()), "willkommen.md": WILLKOMMEN.replace("ueberspringen_hinweis: Später unter Einrichtung.\n", "")})
        self.hat(f, "willkommen.md", "ueberspringen_hinweis")
        self.assertTrue(einstieg_lesen(HIER)["ueberspringen_hinweis"])


if __name__ == "__main__":
    unittest.main()
