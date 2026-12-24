"""Le bout de la manche du Citadin : d'où vient le trait couleur peau ?"""
import sys
from alleger2 import *
from dix import SORT
Q = Path("TRAVAIL/armures/sortie5/tmp/pn"); W = H = 420; R = []
def vue(n, sauf, r_, po, la, ha, cible=(0, 14, 0), fov=11):
    sc = Scene(); ps = pose(po); corps(sc, ps, image(ICI / "peau_neuve.png"))
    for p in PIECES:
        if p in sauf: continue
        r = Q if r_ == "neuf" else (AVANT if (AVANT / f"armor/{n}/{p}.json").exists() else SORT)
        if (r / f"armor/{n}/{p}.json").exists(): piece(sc, ps, r, n, p)
    return np.asarray(dessiner(sc, W, H, la, ha, 80, fov=fov, cible=cible, fond=Image.new("RGB", (W, H), (150, 155, 160)), ss=2))
for n in sys.argv[2].split(","):
    R.append(np.hstack([vue(n, (), "neuf", "tire", -30, 8, (-3, 19, 6)), vue(n, (), "avant", "tire", -30, 8, (-3, 19, 6)), vue(n, ("hands",), "avant", "tire", -30, 8, (-3, 19, 6)), vue(n, (), "neuf", "debout", 28, -25, (-6, 12, 0)), vue(n, ("hands",), "avant", "debout", 28, -25, (-6, 12, 0))]))
Image.fromarray(np.vstack(R)).save(sys.argv[1])
