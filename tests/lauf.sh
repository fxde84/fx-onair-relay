#!/bin/bash
# Alle Tests von „FX OnAir Relay“ – für den Linux-Container im Chat, nicht für den PC.
# Nichts geht wirklich hinaus: Discord, X, OBS, Tresor (keyring) und Registry (Autostart) sind Attrappen.
#   bash lauf.sh <ordner mit app/>    kopiert app/ frisch nach /tmp/lp-test/app und testet
set -u
HIER="$(cd "$(dirname "$0")" && pwd)"; T=/tmp/lp-test
QUELLE="${1:-$HIER/..}"
[ -f "$QUELLE/app/FX-OnAir-Relay.pyw" ] || { echo "Aufruf: bash lauf.sh <ordner, in dem app/ liegt>"; exit 2; }
pkill -f "FX-OnAir-Relay.pyw" 2>/dev/null; pkill -f obs_attrappe.py 2>/dev/null; pkill -f twitch_attrappe.py 2>/dev/null; pkill -f programme_attrappe.py 2>/dev/null; sleep 0.5
rm -rf "$T"; mkdir -p "$T/aus" "$T/daten"; cp -r "$QUELLE/app" "$T/app"; find "$T/app" -name __pycache__ -prune -exec rm -rf {} +
python3 -c "import websockets" 2>/dev/null || pip install -q --break-system-packages websockets 2>/dev/null
python3 -c "import websockets, PIL, playwright" || { echo "Es fehlen Pakete (websockets, pillow, playwright)"; exit 2; }
export PLAYWRIGHT_BROWSERS_PATH="${PLAYWRIGHT_BROWSERS_PATH:-/opt/pw-browsers}"
(cd "$T" && OBS_PW="obs-GEHEIM-passwort" nohup python3 "$HIER/obs_attrappe.py" 4466 > "$T/aus/obs.log" 2>&1 &)
(cd "$T" && LP_AUS="$T/aus" nohup python3 "$HIER/twitch_attrappe.py" 4468 > "$T/aus/twitch.log" 2>&1 &)
(cd "$T" && SL_TOKEN="sl-GEHEIM-token-abcdef123456" nohup python3 "$HIER/programme_attrappe.py" 4470 > "$T/aus/programme.log" 2>&1 &)
sleep 1
gesamt=0; fehl=0
for t in test_einheiten.py test_api.py test_live.py test_einzelstart.py test_meta.py test_twitch.py test_quellen.py test_videos.py test_look.py test_ui.py test_updates.py test_tutorial.py test_tutorial_spalte.py test_einrichtung_karten.py test_hinweisband.py test_assistent.py test_programme.py test_testprofil.py test_umzug.py; do
  aus=$(cd "$HIER" && PYTHONPATH="$HIER/attrappen_py" timeout 600 python3 "$t" 2>&1); z=$(echo "$aus" | grep -c "^OK"); gesamt=$((gesamt + z))
  if echo "$aus" | grep -q "Prüfungen bestanden"; then echo "✔ $t: $z Prüfungen"
  else fehl=$((fehl + 1)); echo "✖ $t: nach $z Prüfungen abgebrochen"; echo "$aus" | grep -v "^OK" | tail -8; fi
done
pkill -f "FX-OnAir-Relay.pyw" 2>/dev/null; pkill -f obs_attrappe.py 2>/dev/null; pkill -f twitch_attrappe.py 2>/dev/null; pkill -f programme_attrappe.py 2>/dev/null
# Alle Python-Dateien müssen sich übersetzen lassen (auch die, die unter Linux nicht laufen: tray, Fenster)
if python3 -m py_compile "$T"/app/livepost/*.py "$T/app/FX-OnAir-Relay.pyw"; then echo "✔ py_compile: alle Dateien"; gesamt=$((gesamt + 1)); else echo "✖ py_compile"; fehl=$((fehl + 1)); fi
if grep -q GESPERRT "$T/aus/netz.log" 2>/dev/null; then echo "✖ Anfragen an unbekannte Adressen (siehe $T/aus/netz.log)"; fehl=$((fehl + 1)); fi
echo; if [ $fehl -eq 0 ]; then echo "ALLES BESTANDEN: $gesamt Prüfungen"; else echo "FEHLER in $fehl Teil(en), $gesamt Prüfungen bestanden"; fi
exit $fehl
