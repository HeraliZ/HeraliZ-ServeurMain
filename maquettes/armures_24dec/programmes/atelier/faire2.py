import sys, time
from pathlib import Path
from reprise import *
import voir, planche
S2 = Path(__file__).parent.parent / "sortie2"
REG = {"titan": dict(cote=(1024, 768))}
def faire(n, ss=2, sortie=S2, **k):
    t = reprendre(n, **k); mo.monter(t, sortie, ss); return t
if __name__ == "__main__":
    for n in sys.argv[1:]:
        faire(n, **REG.get(n, {})); print(n, "avant", planche.compter(voir.AVANT, n))
