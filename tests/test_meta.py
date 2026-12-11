"""MVP 2: Facebook-Seite und Instagram (Meta-Attrappe: Seite 5550, Instagram-Konto 1784).
Seiten suchen per Token (Seiten-Tokens bleiben im Programm), von Hand eintragen, Tests, Bedingungen für Instagram (Bild, Facebook-Zugang,
Facebook-Pause), Posten: Facebook mit/ohne Bild, Instagram über unveröffentlichtes Hilfsbild → Container → warten → veröffentlichen → Hilfsbild löschen,
Fehlerfälle, Oberfläche (Suche, Auswahl, Reiter, Vorschau)."""
import base64, io, json, time
from hilfe import *
from PIL import Image
from playwright.sync_api import sync_playwright

def bild(w=1080, h=1080, art="JPEG"):
    b = io.BytesIO(); Image.new("RGB", (w, h), (200, 30, 30)).save(b, art)
    return f"data:image/{art.lower()};base64," + base64.b64encode(b.getvalue()).decode()
def meta(): return [l for l in netz() if l.startswith("META")]
def sitzung(): return api("zustand")["sitzung"]
def sid(): return (sitzung() or {}).get("id")
def neuer_stream(*st):
    a = sid(); time.sleep(1.1); netz_leeren(); obs("start")
    return warten_bis(lambda: (sitzung() or {}).get("status") in st and sitzung()["id"] != a, 20)
META_TOKEN = "EAA-systemnutzer-GEHEIM-0123456789"

frisch()
z = api("zustand")
k = api("kontrollpunkte_stand")
pruefe("Tutorial-Kontrollpunkte: alle 19 Kennungen der Schnittstelle (0.18.1: + kanal:ausgefuellt, einschalten:eine; 0.21.2: + programm:gewaehlt), frisch alles offen", sorted(k) == sorted(["testen:obs", "testen:discord", "testen:x", "meta:seiten_suchen",
       "meta:seite_waehlen", "testen:facebook", "testen:instagram", "anmelden:twitch", "testen:twitch", "anmelden:youtube", "testen:youtube", "speichern:kick", "testen:kick",
       "datenschutz:ausfuellen", "datenschutz:ausfuellen-youtube", "datenschutz:pruefen", "kanal:ausgefuellt", "einschalten:eine", "programm:gewaehlt"])
       and not any(v["erledigt"] for v in k.values()), k)
pruefe("Facebook und Instagram erscheinen als Plattformen", "facebook" in z["plattformen"] and "instagram" in z["plattformen"])
pruefe("Reihenfolge Discord, X, Facebook, Instagram", list(z["plattformen"]) == ["discord", "x", "facebook", "instagram"])

# ---------- Seiten suchen ----------
pruefe("Suche: Unsinn als Token abgelehnt", "Meta-Token" in (api_fehler("meta_seiten_suchen", "abc") or ""))
schalter("meta-190"); f = api_fehler("meta_seiten_suchen", META_TOKEN); schalter("meta-190", False)
pruefe("Suche: abgelaufener Token -> Fehler 190 mit Tipp", f and "190" in f and "abgelaufen" in f, f)
netz_leeren(); s = api("meta_seiten_suchen", META_TOKEN)
pruefe("Suche: zwei Seiten gefunden, mit Instagram-Namen", [x["name"] for x in s] == ["FXDE84 Testseite", "Andere Seite"] and s[0]["ig_name"] == "fxde84_ig" and not s[1]["ig"])
pruefe("Suche: Antwort enthält KEINE Tokens", "GEHEIM" not in json.dumps(s) and "token" not in json.dumps(s).lower())
pruefe("Suche: nur Lesen (GET me/accounts)", meta() and all(l.startswith("META GET") for l in meta()))
pruefe("Systemnutzer-Token wird nicht gespeichert", META_TOKEN not in (AUS / "tresor.json").read_text() if (AUS / "tresor.json").exists() else True)
pruefe("Wahl einer unbekannten Seite abgelehnt", "nochmal suchen" in (api_fehler("meta_seite_waehlen", "999", True) or ""))
z = api("meta_seite_waehlen", "5550", True)
pruefe("Seite übernommen: Facebook + Instagram vorhanden, ungetestet", z["plattformen"]["facebook"]["zugang"] and z["plattformen"]["instagram"]["zugang"]
       and not z["plattformen"]["facebook"]["geprueft"] and not z["plattformen"]["instagram"]["geprueft"])
m = z.get("meta_ergebnis") or {}
pruefe("Erste Übernahme: beide „neu“, Rückmeldung sagt ungetestet und AUSGESCHALTET", m.get("facebook") == "neu" and m.get("instagram") == "neu"
       and "AUSGESCHALTET" in m.get("text", "") and not z["plattformen"]["facebook"]["an"] and not z["plattformen"]["instagram"]["an"], m)
pruefe("Rückmeldung der Übernahme enthält keine Tokens", "GEHEIM" not in json.dumps(m) and "token" not in json.dumps(m).lower())
tresor = (AUS / "tresor.json").read_text()
pruefe("Seiten-Token liegt im Tresor (Attrappe)", "seite-GEHEIM-token-5550" in tresor and "|facebook.page_id" in tresor and "|instagram.user_id" in tresor)
pruefe("Seitenliste nach der Wahl verworfen", "nochmal suchen" in (api_fehler("meta_seite_waehlen", "5550", True) or ""))
api("meta_seiten_suchen", META_TOKEN); z = api("meta_seite_waehlen", "5551", True); m = z.get("meta_ergebnis") or {}
pruefe("Seitenwechsel zu einer Seite ohne Instagram: Facebook neu, alter Instagram-Zugang entfernt", z["plattformen"]["facebook"]["zugang"] and m.get("facebook") == "neu"
       and m.get("instagram") == "entfernt" and not z["plattformen"]["instagram"]["zugang"] and not z["plattformen"]["instagram"]["an"], m)
pruefe("entfernter Instagram-Zugang ist auch aus dem Tresor weg", "|instagram.user_id" not in (AUS / "tresor.json").read_text())
api("meta_seiten_suchen", META_TOKEN); api("meta_seite_waehlen", "5550", True)

# ---------- Von Hand ----------
pruefe("Hand: Seiten-ID mit Buchstaben abgelehnt", "Ziffern" in (api_fehler("zugang_speichern", "facebook", {"page_id": "abc", "page_token": "x" * 30}) or ""))
pruefe("Hand: zu kurzer Token abgelehnt", "sieht nicht richtig aus" in (api_fehler("zugang_speichern", "instagram", {"user_id": "1784", "token": "kurz"}) or ""))

# ---------- Testen ----------
schalter("fb-190"); api("zugang_testen", "facebook"); a = warten_aufgabe(); schalter("fb-190", False)
pruefe("Facebook-Test mit abgelaufenem Token: Fehler mit Tipp", not a["ok"] and "190" in a["text"] and "Einrichtungs-Assistenten" in a["text"], a)
api("zugang_testen", "facebook"); a = warten_aufgabe()
pruefe("Facebook-Test ok: Seitenname", a["ok"] and "FXDE84 Testseite" in a["text"], a)
schalter("ig-190"); api("zugang_testen", "instagram"); a = warten_aufgabe(); schalter("ig-190", False)
pruefe("Instagram-Test mit falschem Token: Fehler", not a["ok"] and "190" in a["text"])
api("zugang_testen", "instagram"); a = warten_aufgabe()
pruefe("Instagram-Test ok: @Konto", a["ok"] and "@fxde84_ig" in a["text"], a)
pruefe("Tests posten nichts", not any(l.startswith("META POST") for l in meta()))
k = api("kontrollpunkte_stand")
pruefe("Tutorial-Kontrollpunkte: Seite übernommen, Facebook und Instagram getestet", k["meta:seite_waehlen"]["erledigt"] and k["testen:facebook"]["erledigt"]
       and k["testen:instagram"]["erledigt"] and "@fxde84_ig" in k["testen:instagram"]["text"] and not k["testen:twitch"]["erledigt"], k)
pruefe("Tutorial-Kontrollpunkte: nichts Geheimes", "GEHEIM" not in json.dumps(k))

# ---------- Bedingungen für Instagram ----------
api("plattform_schalten", "facebook", True); z = api("plattform_schalten", "instagram", True)
pruefe("Instagram ohne Bild: nicht bereit, Grund „kein Bild“", not z["plattformen"]["instagram"]["bereit"] and "kein Bild" in z["plattformen"]["instagram"]["grund"])
pruefe("Instagram-Bild 16:9 (1,78:1) wird angenommen", api("bild_hochladen", "instagram", bild(1600, 900))["name"].startswith("instagram-"))
pruefe("Instagram-Bild 1:2 (zu hoch) abgelehnt", "Seitenverhältnis" in (api_fehler("bild_hochladen", "instagram", bild(500, 1000)) or ""))
pruefe("Instagram-Bild 3:1 (zu breit) abgelehnt", "Seitenverhältnis" in (api_fehler("bild_hochladen", "instagram", bild(1500, 500)) or ""))
b = io.BytesIO(); Image.new("RGB", (500, 500)).save(b, "GIF")
pruefe("Instagram: GIF abgelehnt", "JPEG oder PNG" in (api_fehler("bild_hochladen", "instagram", "data:image/gif;base64," + base64.b64encode(b.getvalue()).decode()) or ""))
api("bild_hochladen", "instagram", bild())
z = api("zustand"); pruefe("Instagram mit Bild: bereit", z["plattformen"]["instagram"]["bereit"], z["plattformen"]["instagram"])
z = api("pause_setzen", "facebook", True)
pruefe("Facebook pausiert: Instagram nicht bereit (braucht Facebook für das Hilfsbild)", not z["plattformen"]["instagram"]["bereit"] and "Facebook ist pausiert" in z["plattformen"]["instagram"]["grund"])
api("pause_setzen", "facebook", False)

# ---------- Vorschau ----------
v = api("vorschau", "instagram", "Live! https://twitch.tv/x #a")
pruefe("Instagram-Vorschau: Hinweis „Links nicht anklickbar“", any("nicht anklickbar" in h for h in v["hinweise"]) and v["max"] == 2200)
v = api("vorschau", "instagram", " ".join(f"#t{i}" for i in range(31)))
pruefe("Instagram-Vorschau: mehr als 30 Hashtags -> Hinweis", any("30 Hashtags" in h for h in v["hinweise"]))
v = api("vorschau", "facebook", None)
pruefe("Facebook-Vorschau mit Standardvorlage", "Jetzt live" in v["text"] and v["max"] == 5000)

# ---------- Live: Facebook ohne Bild + Instagram ----------
alles_einrichten(wartezeit=1); api("einstellungen_speichern", {"neustart_fenster": 0})   # jeder Start = neuer Stream
pruefe("Live-Start: alle vier Plattformen gepostet", neuer_stream("gepostet"), sitzung())
m = meta(); s = sitzung()["posts"]
feed = [l for l in m if "/5550/feed" in l]
pruefe("Facebook ohne Bild: Text-Beitrag (/feed) mit Link für die Linkkarte", len(feed) == 1 and '"link": "https://twitch.tv/fxde84"' in feed[0] and "Testtitel" in feed[0], m)
hoch = [l for l in m if "POST graph.facebook.com/5550/photos" in l]
pruefe("Instagram: Hilfsbild UNVERÖFFENTLICHT auf die Seite geladen (mit Datei)", len(hoch) == 1 and '"published": "false"' in hoch[0] and "source" in hoch[0], hoch)
cont = [l for l in m if "/1784/media " in l or l.split(" felder=")[0].endswith("/1784/media")]
pruefe("Instagram: Container mit der Facebook-Bildadresse (größte Fassung) und Text", len(cont) == 1 and "https://scontent.attrappe/gross.jpg" in cont[0] and "Testtitel" in cont[0], cont)
i_status = [i for i, l in enumerate(m) if l.startswith("META GET") and "container_1" in l]; i_pub = [i for i, l in enumerate(m) if "media_publish" in l]; i_del = [i for i, l in enumerate(m) if l.startswith("META DELETE")]
pruefe("Instagram: wartet auf FINISHED (mind. 2 Abfragen), dann veröffentlichen", len(i_status) >= 2 and i_pub and i_pub[0] > i_status[-1])
pruefe("Instagram: Hilfsbild danach gelöscht", i_del and i_del[0] > i_pub[0])
pruefe("Sitzung: IDs von Facebook und Instagram", s["facebook"]["id"] == "5550_77" and s["instagram"]["id"] == "ig_medien_5", s)
pruefe("Protokoll: Hilfsbild hoch und wieder gelöscht", any("Hilfsbild unveröffentlicht" in t for t in log()) and any("wieder gelöscht" in t for t in log()))
pruefe("Reihenfolge: Discord, X, Facebook, Instagram", [l.split()[0] for l in netz() if l.startswith(("DISCORD POST", "X POST")) or "/5550/feed" in l or "media_publish" in l] == ["DISCORD", "X", "META", "META"])
obs("stop"); time.sleep(0.4)

# ---------- Facebook mit Bild ----------
api("bild_hochladen", "facebook", bild(1200, 630))
pruefe("Live-Start mit Facebook-Bild", neuer_stream("gepostet"))
foto = [l for l in meta() if "POST graph.facebook.com/5550/photos" in l and '"published": "true"' in l]
pruefe("Facebook mit Bild: Foto-Beitrag (/photos, veröffentlicht, Text als caption)", len(foto) == 1 and '"caption"' in foto[0] and "Testtitel" in foto[0], meta())
pruefe("Facebook-Beitrags-ID = post_id", sitzung()["posts"]["facebook"]["id"] == "5550_99")
obs("stop"); time.sleep(0.4); api("bild_entfernen", "facebook")

# ---------- Fehler ----------
schalter("ig-status-error")
pruefe("Instagram-Verarbeitung ERROR: Stream teilweise", neuer_stream("teilweise", "fehler"))
s = sitzung()["posts"]["instagram"]
pruefe("… Fehler mit Hinweis aufs Seitenverhältnis, nichts veröffentlicht", s["s"] == "fehler" and "Seitenverhältnis" in s["fehler"] and not any("media_publish" in l for l in meta()))
pruefe("… Hilfsbild trotzdem gelöscht", any(l.startswith("META DELETE") for l in meta()))
schalter("ig-status-error", False); obs("stop"); time.sleep(0.4)
schalter("fb-delete-fehler")
pruefe("Hilfsbild lässt sich nicht löschen: Post trotzdem ok", neuer_stream("gepostet") and sitzung()["posts"]["instagram"]["s"] == "ok")
pruefe("… Hinweis im Protokoll (unsichtbar, Foto-ID)", any("ließ sich nicht löschen" in t and "foto_hilf_1" in t for t in log()))
schalter("fb-delete-fehler", False); obs("stop"); time.sleep(0.4)
schalter("meta-368")
pruefe("Meta bremst (368): Facebook und Instagram mit Fehler, Discord/X ok", neuer_stream("teilweise"))
s = sitzung()["posts"]
pruefe("… Tipp „Meta bremst“ und kein Hilfsbild übrig", "368" in s["facebook"]["fehler"] and "bremst" in s["facebook"]["fehler"] and s["instagram"]["s"] == "fehler" and s["discord"]["s"] == "ok")
schalter("meta-368", False); api("jetzt_posten", None); warten_aufgabe()
s = sitzung()["posts"]
pruefe("Jetzt posten holt Facebook und Instagram nach", s["facebook"]["s"] == "ok" and s["instagram"]["s"] == "ok")
obs("stop"); time.sleep(0.4)
api("pause_setzen", "facebook", True)
pruefe("Facebook pausiert: Instagram postet auch nicht (keine Meta-Anfrage)", neuer_stream("gepostet", "teilweise") and not meta() and sitzung()["posts"]["instagram"]["s"] == "facebook_pause", (meta(), sitzung()["posts"]))
api("pause_setzen", "facebook", False); obs("stop"); time.sleep(0.4)

# ---------- Trockenlauf ----------
netz_leeren(); t = {x["plattform"]: x for x in api("trockenlauf")["plattformen"]}
pruefe("Trockenlauf: alle vier würden posten, nichts gesendet", all(x["bereit"] for x in t.values()) and netz() == [], t)

# ---------- Schlüssel erneuern / Seite wechseln (Befund 4 + Wunsch 12 aus dem Tutorial) ----------
def an_und_test(z, p): return z["plattformen"][p]["an"] and bool(z["plattformen"][p]["geprueft"]) and z["plattformen"][p]["zugang"]
z = api("zustand"); pruefe("Ausgangslage: Facebook und Instagram an und getestet", an_und_test(z, "facebook") and an_und_test(z, "instagram"))
netz_leeren(); api("meta_seiten_suchen", META_TOKEN); z = api("meta_seite_waehlen", "5550", True); m = z["meta_ergebnis"]
pruefe("Erneuern (gleiche Seite, gleiches Instagram): beide „erneuert“", m["facebook"] == "erneuert" and m["instagram"] == "erneuert", m)
pruefe("Erneuern: Schalter und Test bleiben – Facebook und Instagram weiter an und bereit", an_und_test(z, "facebook") and an_und_test(z, "instagram")
       and z["plattformen"]["facebook"]["bereit"] and z["plattformen"]["instagram"]["bereit"], z["plattformen"])
pruefe("Erneuern: Rückmeldung ohne „AUSGESCHALTET“", "AUSGESCHALTET" not in m["text"] and "erneuert" in m["text"])
pruefe("Erneuern: nichts gepostet", not any(l.startswith("META POST") for l in meta()))
api("meta_seiten_suchen", META_TOKEN); z = api("meta_seite_waehlen", "5550", False); m = z["meta_ergebnis"]
pruefe("Gleiche Seite ohne Haken: Instagram unverändert und weiter an", m["facebook"] == "erneuert" and m["instagram"] == "unveraendert" and an_und_test(z, "instagram"), m)
api("meta_seiten_suchen", META_TOKEN); z = api("meta_seite_waehlen", "5551", True); m = z["meta_ergebnis"]
pruefe("Wechsel auf andere Seite: Facebook neu und aus", m["facebook"] == "neu" and not z["plattformen"]["facebook"]["an"] and not z["plattformen"]["facebook"]["geprueft"], m)
pruefe("Wechsel auf andere Seite: altes Instagram entfernt, aus, kein Zugang", m["instagram"] == "entfernt" and not z["plattformen"]["instagram"]["an"]
       and not z["plattformen"]["instagram"]["zugang"] and not z["plattformen"]["instagram"]["bereit"], m)
api("meta_seiten_suchen", META_TOKEN); z = api("meta_seite_waehlen", "5550", False); m = z["meta_ergebnis"]
pruefe("Zurück zur alten Seite ohne Haken: Facebook neu, kein Instagram", m["facebook"] == "neu" and m["instagram"] == "keins" and not z["plattformen"]["instagram"]["zugang"], m)
api("meta_seiten_suchen", META_TOKEN); z = api("meta_seite_waehlen", "5550", True); m = z["meta_ergebnis"]
pruefe("Instagram nachträglich übernehmen (gleiche Seite): Facebook erneuert, Instagram neu und aus", m["facebook"] == "erneuert" and m["instagram"] == "neu"
       and z["plattformen"]["instagram"]["zugang"] and not z["plattformen"]["instagram"]["an"], m)
pruefe("Protokoll der Übernahmen ohne Tokens", "GEHEIM" not in json.dumps(api("protokoll", 0)))

# ---------- Oberfläche ----------
frisch(); basis, schl = adresse(); fehler = []
with sync_playwright() as pw:
    br = pw.chromium.launch(args=["--no-proxy-server"]); s = br.new_page(viewport={"width": 1280, "height": 900})
    s.on("console", lambda m: fehler.append(m.text) if m.type == "error" else None); s.on("pageerror", lambda e: fehler.append(str(e)))
    s.goto(f"{basis}/index.html#schluessel={schl}"); s.wait_for_timeout(1200); popup_zu(s)   # 0.15.0: Willkommen/Assistent
    karte(s, "meta")
    pruefe("UI: Karte Facebook & Instagram mit Anleitung", "instagram_content_publish" in s.text_content('#ei-lb-inhalt [data-schritt="meta"]'))
    s.fill("#ei-meta-token", META_TOKEN); s.click("#ei-meta-suchen"); s.wait_for_selector("#ei-meta-uebernehmen")
    pruefe("UI: Token-Feld nach der Suche leer", s.input_value("#ei-meta-token") == "")
    pruefe("UI: beide Seiten zur Auswahl, Instagram-Name angezeigt", "FXDE84 Testseite" in s.inner_text("#ei-meta-liste") and "@fxde84_ig" in s.inner_text("#ei-meta-liste"))
    pruefe("UI: Haken „Instagram mit übernehmen“ beim ersten Einrichten nicht vorausgewählt", not s.is_checked("#ei-meta-ig"))
    s.check("#ei-meta-ig")
    s.click("#ei-meta-uebernehmen"); s.wait_for_function("document.querySelector('#ei-facebook-stand').textContent.includes('bitte testen')", timeout=8000)
    pruefe("UI: übernommen, beide Stände „bitte testen“", "bitte testen" in s.inner_text("#ei-instagram-stand"))
    pruefe("UI: Rückmeldung sagt deutlich „ungetestet und AUSGESCHALTET“ (gelb)", "AUSGESCHALTET" in s.inner_text("#ei-facebook-ergebnis")
           and "warn" in (s.get_attribute("#ei-facebook-ergebnis", "class") or ""), s.inner_text("#ei-facebook-ergebnis"))
    s.click('[data-testen="facebook"]'); s.wait_for_function("document.querySelector('#ei-facebook-stand').textContent.includes('getestet')", timeout=10000)
    s.click('[data-testen="instagram"]'); s.wait_for_function("document.querySelector('#ei-instagram-stand').textContent.includes('getestet')", timeout=10000)
    pruefe("UI: Testergebnisse am Schritt", "FXDE84 Testseite" in s.inner_text("#ei-facebook-ergebnis") and "@fxde84_ig" in s.inner_text("#ei-instagram-ergebnis"))
    s.fill("#ei-meta-token", META_TOKEN); s.click("#ei-meta-suchen"); s.wait_for_selector("#ei-meta-uebernehmen")
    pruefe("UI: Haken vorausgewählt, wenn Instagram schon eingerichtet ist", s.is_checked("#ei-meta-ig"))
    s.click("#ei-meta-uebernehmen"); s.wait_for_function("document.querySelector('#ei-facebook-ergebnis').textContent.includes('erneuert')", timeout=8000)
    pruefe("UI: Erneuern – Rückmeldung „erneuert“ (grün), Stände bleiben „getestet“", "ok" in (s.get_attribute("#ei-facebook-ergebnis", "class") or "")
           and "getestet" in s.inner_text("#ei-facebook-stand") and "getestet" in s.inner_text("#ei-instagram-stand"), s.inner_text("#ei-facebook-ergebnis"))
    s.click('[data-seite="vorlagen"]'); s.wait_for_timeout(600)
    s.click('.reiter-knopf[data-vorlage="instagram"]'); s.wait_for_timeout(700)
    pruefe("UI: Instagram-Reiter zeigt Pflicht-Hinweis fürs Bild", "PFLICHT" in s.inner_text("#vo-bild-hinweis") and "Ohne Bild postet Instagram nicht" in s.inner_text("#vo-vorschau"))
    pruefe("UI: Instagram-Zähler 2200", "/ 2200 Zeichen" in s.inner_text("#vo-zaehler"))
    s.click('.reiter-knopf[data-vorlage="facebook"]'); s.wait_for_timeout(700)
    pruefe("UI: Facebook-Reiter mit Vorschau", "Deine Seite" in s.inner_text("#vo-vorschau") and "/ 5000 Zeichen" in s.inner_text("#vo-zaehler"))
    s.click('[data-seite="uebersicht"]'); s.wait_for_timeout(400)
    s.click('#ue-plattformen [data-an="instagram"]'); s.wait_for_selector("#dialog:not([hidden])"); s.click("#dl-ja"); s.wait_for_timeout(600)
    pruefe("UI: Instagram eingeschaltet ohne Bild zeigt den Grund", "kein Bild" in s.inner_text('[data-zustand="instagram"]'), s.inner_text('[data-zustand="instagram"]'))
    pruefe("UI: „GEHEIM“ nie im Fenster", "GEHEIM" not in s.content())
    br.close()
pruefe("UI: keine Fehler in der Browser-Konsole", not fehler, fehler)
pruefe("„GEHEIM“ in keiner Datei der App-Daten", not geheim_suchen(), geheim_suchen())
pruefe("„GEHEIM“ nicht im Protokoll", "GEHEIM" not in json.dumps(api("protokoll", 0)))
pruefe("kein Zugriff auf unbekannte Adressen", not any("GESPERRT" in l for l in netz()))
fertig()
