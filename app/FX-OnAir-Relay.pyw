"""FX OnAir Relay (bis 0.13.0 „FXDE84 Live-Posting“) – erkennt, wenn du live gehst (OBS), und postet automatisch auf Discord und X.

Start: Doppelklick (Python mit pythonw) oder „Start.bat“. Einmalig: pip install -r requirements.txt
"""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from livepost import start

if __name__ == "__main__":
    start.main()
