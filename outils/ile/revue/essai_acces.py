"""Regarder à la main ce que le marcheur du contrôle 2 atteint : python3 -I essai_acces.py nom_du_batiment [numéro de la pose] [y0 y1]
Par étage : '@' case atteinte, 'x' case où l'on tiendrait debout mais jamais atteinte, '#' plein, '=' bas, 'o' objet, 'P' porte, 'H' échelle."""
import sys, os
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import classes as K, commun as C, c2_acces as A2

Ct = C.Carte(garde=4)
nom = sys.argv[1]
ps = [p for p in Ct.poses if p["nom"] == nom]
p = ps[int(sys.argv[2]) if len(sys.argv) > 2 else 0]
Lg, H, Pr, cave = p["taille"]
M_ = A2.MARGE
x0, z0, x1, z1 = p["x"] - M_, p["z"] - M_, p["x"] + Lg + M_, p["z"] + Pr + M_
y0, y1 = max(-63, p["y"] - cave - 4), min(318, p["y"] + H + 7)
N = Ct.M.boite(x0, z0, x1, z1)[y0 + 64:y1 + 64]
D, P, S, E, cat = C.masques(N)
b = np.zeros(D.shape, bool)
b[:, 0, :] = b[:, -1, :] = b[:, :, 0] = b[:, :, -1] = True
g = [tuple(v) for v in np.argwhere(D & b).tolist()]
for e in p["entrees_m"]:
    ex, ey, ez = e["m"]
    g += [(ey + h - y0, ez + c - z0, ex + a - x0) for a in (-1, 0, 1) for c in (-1, 0, 1) for h in (0, 1, -1)]
At = C.parcours(D, P, E, g)
print(nom, "pose", p["x"], p["y"], p["z"], p["taille"], "entrées", [e["m"] for e in p["entrees_m"]])
ya, yb = (int(sys.argv[3]), int(sys.argv[4])) if len(sys.argv) > 4 else (p["y"], p["y"] + H)
car = {K.VIDE: ".", K.PLEIN: "#", K.BAS: "=", K.OBJET: "o", K.PORTE: "P", K.ECHELLE: "H", K.EAU: "~", K.CLOTURE: "|", K.ARBRE: "T"}
for y in range(yb, ya - 1, -1):
    print("y=%d  (x de %d à %d, z de %d à %d)" % (y, x0, x1 - 1, z0, z1 - 1))
    for z in range(D.shape[1]):
        print("   " + "".join("@" if At[y - y0, z, x] else "x" if D[y - y0, z, x] else car.get(int(cat[y - y0, z, x]), "?") for x in range(D.shape[2])))
