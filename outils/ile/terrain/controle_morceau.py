"""Contrôle rapide de la végétation et du paysage dans l'assembleur : python controle_morceau.py [x z] ... (morceaux de 96 x 96, terrain seul, sans villes)."""
import os
import sys
from pathlib import Path

ICI = Path(__file__).resolve().parent
sys.path[:0] = [str(ICI.parent), str(ICI)]
import numpy as np

import assembler as AS
import blocs as B

z = np.load(ICI / "terrain.npz"); T = {k: z[k] for k in z.files}; T["occupe"] = np.zeros_like(T["mat"], np.uint8); P = {"T": T, "poses": [], "extra": []}
a = [int(v) for v in sys.argv[1:]] or [-1100, -180, 350, 60, 1357, -338, 846, -1246, 900, 1350]
for x, zz in zip(a[::2], a[1::2]):
    A, _ = AS.zone(P, x // 16 * 16, zz // 16 * 16, 96, 96); u, c = np.unique(A, return_counts=True); n = {}
    for i, k in zip(u, c):
        b = B.NOMS[i].split("[")[0].split(":")[-1]; b = "arbre" if b.startswith("arbre_") else b; n[b] = n.get(b, 0) + int(k)
    print((x, zz), {k: v for k, v in sorted(n.items(), key=lambda t: -t[1]) if k not in ("air", "stone", "deepslate", "bedrock", "water", "dirt")}, flush=True)
print("MORCEAUX OK")
