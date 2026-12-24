"""Contrôle de la nature sur l'île assemblée (après « assembler.py plan ») : arbres sur une voie ou dans un bâtiment, paysage qui touche une construction, herbier marin au contact de l'air,
objets de plusieurs cases incomplets, nombre d'arbres par espèce et par lieu. VEG=vegetation_essai : essaie une copie de vegetation.py."""
import importlib
import os
import sys
import tempfile
from pathlib import Path

os.environ["NUMBA_CACHE_DIR"] = tempfile.mkdtemp()                       # à part : l'assembleur garde les mêmes fonctions sous un autre nom de module

ICI = Path(__file__).resolve().parent
sys.path[:0] = [str(ICI.parent), str(ICI)]
import numpy as np
from scipy import ndimage as nd

import assembler as AS
import blocs as B
import paysage as PA
import plan as PL

V = importlib.import_module(os.environ.get("VEG", "vegetation")); AS._VEG = V
P = AS.charger_plan(); T = P["T"]; oc = T["occupe"]; F = V.formes(); D = V.disposer(T); O = 2048; N = 4096
print("bâtiments", len(P["poses"]), "; cases prises", int((oc > 0).sum()), "; points hors sol", len(P.get("extra", ())))
A = D[D[:, 4] == 0]; print(len(A), "arbres ;", len(D) - len(A), "buissons, rochers et troncs couchés ; pied sur une case prise :", int((oc[D[:, 1], D[:, 0]] > 0).sum()))
idx = {i + q: n for n, l in F["idx"].items() for i in l for q in range(F["quarts"][i])}; n_ = {}
for i, c in zip(*np.unique(D[:, 2], return_counts=True)): n_[idx[i]] = n_.get(idx[i], 0) + int(c)
print("espèces :", dict(sorted(n_.items(), key=lambda t: -t[1])))
l = []
for q in PL.ZONES + PL.HAMEAUX:
    m = np.hypot(A[:, 0] - O - q["x"], A[:, 1] - O - q["z"]) < q["r"]; e = {}
    for i in A[m, 2]: e[idx[i]] = e.get(idx[i], 0) + 1
    l.append("%s %d (%s)" % (q["id"], m.sum(), ", ".join("%s %d" % t for t in sorted(e.items(), key=lambda t: -t[1])[:4])))
print("arbres par lieu :", " ; ".join(l))
fa = np.zeros((256, 256), np.int64); np.add.at(fa, (D[:, 1] >> 4, D[:, 0] >> 4), F["faces"][D[:, 2]]); ar = np.zeros((256, 256), np.int64); np.add.at(ar, (A[:, 1] >> 4, A[:, 0] >> 4), 1)
for nom, v in (("arbres", ar), ("faces de près", fa)): q = nd.uniform_filter(v.astype(float), 7); print("%s par tronçon : carré le plus dense %.1f, au plus %d" % (nom, q.max(), v.max()))
riv = (T["eau"] > PL.MER).reshape(256, 16, 256, 16).sum((1, 3)) >= 10; w = np.where(riv, fa, -1); i, j = np.unravel_index(w.argmax(), w.shape); de = nd.distance_transform_edt(T["eau"] <= PL.MER)[A[:, 1], A[:, 0]]
print("rivières et lacs : pire tronçon %d faces de près, vers (%d, %d) ; 99 %% à moins de %d ; total %d sur %d tronçons ; arbres à moins de 16 blocs de l'eau douce %d, à moins de 30 : %d" % (w.max(), j * 16 + 8 - O, i * 16 + 8 - O, np.percentile(fa[riv], 99), fa[riv].sum(), riv.sum(), (de < 16).sum(), (de < 30).sum()))
# boîte de chaque bâtiment (hors site du silo, dont la pelouse est rendue à la végétation) : un tronc dedans ?
B_ = np.zeros((N, N), np.uint8)
for p in P["poses"]:
    if p["nom"] != "silo_missile": B_[max(0, p["z"] + O):p["z"] + O + p["p"], max(0, p["x"] + O):p["x"] + O + p["l"]] = 1
k = B_[D[:, 1], D[:, 0]] > 0; print("plantes dont le pied est dans la boîte d'un bâtiment :", int(k.sum()), [(int(x) - O, int(z) - O) for x, z in D[k][:6, :2]])
# objets de plusieurs cases : toutes les cases sont-elles posées ? ; blocs de nature au ras d'une case prise
n_ = {}; cases = {}
for z in range(-O, O, 1024):
    for x in range(-O, O, 1024):
        a = V.planter(T, x, z, 1024, 1024); i, j = a[:, 2] + O, a[:, 0] + O; o = oc[i, j]; haut = a[:, 1] - T["h"][i, j]; nom = np.array([B.NOMS[q].split("[")[0].split(":")[-1].split("_")[0] for q in range(len(B.NOMS))])
        for v in np.unique(nom[a[:, 3]][(o > 0) & (haut < 5) & (haut > 0)]): n_[str(v)] = n_.get(str(v), 0) + int(((nom[a[:, 3]] == v) & (o > 0) & (haut < 5) & (haut > 0)).sum())
        for b, c in zip(*np.unique(a[:, 3], return_counts=True)):
            if "case=" in B.NOMS[b] and "tronc" in B.NOMS[b]: cases[B.NOMS[b]] = cases.get(B.NOMS[b], 0) + int(c)
print("blocs de nature à moins de 5 blocs au-dessus d'une case prise :", n_)
if cases: c = list(cases.values()); print("troncs couchés : %d sortes de cases, de %d à %d de chaque" % (len(c), min(c), max(c)), {f: cases.get("heraliz_decors:tronc_couche[case=0,facing=%s]" % f) for f in ("south", "west", "north", "east")})
# paysage contre constructions
L = PA.places(T); mal = 0; B_[:] = 0
for p in P["poses"]: B_[max(0, p["z"] + O):p["z"] + O + p["p"], max(0, p["x"] + O):p["x"] + O + p["l"]] = 1
for x, z, y, f in L:
    i, j = f[:, 2] + z + O, f[:, 0] + x + O; q = (i >= 0) & (j >= 0) & (i < N) & (j < N); c = int((oc[i[q], j[q]] > 0).sum() + (B_[i[q], j[q]] > 0).sum())
    if c: mal += 1; print("  paysage sur une construction :", (x, z), y, c)
print(len(L), "grands morceaux de paysage,", mal, "à revoir ; arches", [(x, z, y) for x, z, y, f in L if y > 62])
# herbier marin : chaque brin porte sa case d'eau ; au contact de l'air dans un bâtiment au sec, il l'inonderait
herb = np.array(["seagrass" in n for n in B.NOMS]); n = 0; mal = []
for p in P["poses"]:
    if p["sol"] != "eau" or p["y"] - p["cave"] > 62: continue
    x0, z0 = p["x"] - 1, p["z"] - 1; A_, _ = AS.zone(P, x0, z0, p["l"] + 2, p["p"] + 2); g = A_[:128]; n += 1
    h = herb[g] if g.max() < len(herb) else np.array(["seagrass" in q for q in B.NOMS])[g]; air = g < 2; v = np.zeros_like(h)
    for ax in range(3):
        for s in (1, -1): r = np.roll(air, s, ax); v |= r
    c = np.argwhere(h & v)
    if len(c): mal.append((p["nom"], p["x"], p["z"], len(c), tuple(int(t) for t in (c[0][2] + x0, c[0][0] - 64, c[0][1] + z0))))
print("bâtiments dans l'eau :", n, "; herbier au contact de l'air :", mal)
# sol : cases seules de leur matière (ou par deux), sur l'île finie, hors voies et bâtiments
import bord as BO  # noqa: E402
m = T["mat"]; libre = (T["eau"] < -90) & (oc == 0); k = BO.seules(m, libre); M_ = BO.sans_case_seule(m.copy(), libre); z, x = np.nonzero(BO.seules(M_, libre))
print("cases de sol seules ou par deux :", int(k.sum()), "; après un dernier passage sur l'île finie :", len(z), [(int(a) - O, int(b) - O) for a, b in zip(x, z)][:8])
print("CONTRÔLE FINI")
