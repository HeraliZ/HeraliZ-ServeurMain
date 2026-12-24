import sys
from planche_dz import *
import voir
def habille(racine, nom, ps, peau=NEUVE, sauf=()):
    sc = Scene(); corps(sc, ps, image(peau)); sc.faces = sum(piece(sc, ps, racine, nom, p) for p in PIECES if p not in sauf); return sc
if __name__ == "__main__":
    voir.L0 = voir.L0; ps = pose("debout"); W, H = 560, 860; im = Image.new("RGB", (W * 4, H)); sc = habille(S5, "titan", ps)
    for i, a in enumerate((25, -35, 90, 205)): im.paste(jour(sc, W, H, a, 16.5, 38), (i * W, 0))
    im.save(S5 / "z_titan_corps.png"); print(sc.faces)
