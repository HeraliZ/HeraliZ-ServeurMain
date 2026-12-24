"""Contrôle de la nature sur l'île assemblée (après « assembler.py plan ») : arbres sur une voie ou dans un bâtiment, arbres amputés, paysage qui touche une construction, couronnes contre les façades."""
import os
import sys
import tempfile
from pathlib import Path

os.environ["NUMBA_CACHE_DIR"] = tempfile.mkdtemp()                       # à part : l'assembleur garde les mêmes fonctions sous un autre nom de module

ICI = Path(__file__).resolve().parent
sys.path[:0] = [str(ICI.parent), str(ICI)]
import numpy as np

import assembler as AS
import blocs as B
import paysage as PA
import vegetation as V

P = AS.charger_plan(); T = P["T"]; oc = T["occupe"]; F = V.formes(); D = V.disposer(T); O = 2048
print("bâtiments", len(P["poses"]), "; cases prises", int((oc > 0).sum()), "; points hors sol", len(P.get("extra", ())))
A = D[D[:, 4] == 0]; print(len(A), "arbres ;", len(D) - len(A), "buissons et rochers ; pied sur une case prise :", int((oc[D[:, 1], D[:, 0]] > 0).sum()))
# boîte de chaque bâtiment : un tronc dedans ?
B_ = np.zeros((4096, 4096), np.uint8)
for p in P["poses"]: B_[max(0, p["z"] + O):p["z"] + O + p["p"], max(0, p["x"] + O):p["x"] + O + p["l"]] = 1
k = B_[D[:, 1], D[:, 0]] > 0; print("plantes dont le pied est dans la boîte d'un bâtiment :", int(k.sum()), [(int(x) - O, int(z) - O) for x, z in D[k][:6, :2]])
# troncs amputés : cases de tronc attendues et posées
idx = {i + q: n for n, l in F["idx"].items() for i in l for q in range(F["quarts"][i])}; n_ = {}
for z in range(-O, O, 1024):
    for x in range(-O, O, 1024):
        a = V.planter(T, x, z, 1024, 1024); i, j = a[:, 2] + O, a[:, 0] + O; o = oc[i, j]; haut = a[:, 1] - T["h"][i, j]; nom = np.array([B.NOMS[q].split("[")[0].split(":")[-1].split("_")[0] for q in range(len(B.NOMS))])
        for v in np.unique(nom[a[:, 3]][(o > 0) & (haut < 5) & (haut > 0)]): n_[v] = n_.get(v, 0) + int(((nom[a[:, 3]] == v) & (o > 0) & (haut < 5) & (haut > 0)).sum())
print("blocs de nature à moins de 5 blocs au-dessus d'une case prise :", n_)
# paysage contre constructions
L = PA.places(T); mal = 0
for x, z, y, f in L:
    i, j = f[:, 2] + z + O, f[:, 0] + x + O; q = (i >= 0) & (j >= 0) & (i < 4096) & (j < 4096); c = int((oc[i[q], j[q]] > 0).sum() + (B_[i[q], j[q]] > 0).sum())
    if c: mal += 1; print("  paysage sur une construction :", (x, z), y, c)
print(len(L), "grands morceaux de paysage,", mal, "à revoir ; arches", [(x, z, y) for x, z, y, f in L if y > 62])
print("CONTRÔLE FINI")
