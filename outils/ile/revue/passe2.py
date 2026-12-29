"""Seconde passe sur le monde, pour les arbres modelés (13 millions de cases : ils ne sont pas dans cache/objets.npz) :

  cache/arbres_louches.npz   cases d'arbre posées juste au-dessus d'une chaussée ou d'une voie (sorte 1), ou sous un toit ou un plancher (sorte 2)
                             x, y, z, i (indice de palette), s (sorte)

  python3 -I passe2.py
"""
import os
import re
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import classes as K  # noqa: E402
import lecteur as L  # noqa: E402

CHAUSSEE = re.compile(r":(couche_asphalte|couche_asphalte_use|marquage_blanc|marquage_jaune|bitume_fissure|beton_piste|voie_pleine|rail)$")


def main():
    M = L.Monde(garde=1)
    K.charger(L.NOMS)
    arbre = K.CAT == K.ARBRE
    rochers = np.array(["arbre_rocher" in b for b in K.BASES])
    arbre &= ~rochers
    ch = np.array([bool(CHAUSSEE.search(b)) for b in K.BASES])
    toit = (K.CAT == K.PLEIN) & ~K.NAT & ~K.FEUILLE
    out = [[], [], [], [], []]
    for rx, rz in L.regions():
        W = M.region(rx, rz)
        d = np.load(L.CACHE / ("sol_%d_%d.npz" % (rx, rz)))
        haut, bloc = d["haut"].astype(np.int32), d["bloc"]
        ys, zs, xs = np.nonzero(arbre[W])
        if not len(ys):
            continue
        dessous = W[np.maximum(ys - 1, 0), zs, xs]
        s1 = ch[dessous]
        s2 = (ys - 64 < haut[zs, xs]) & toit[bloc[zs, xs]]
        m = s1 | s2
        out[0].append((xs[m] + rx * 512).astype(np.int32)); out[1].append((ys[m] - 64).astype(np.int16)); out[2].append((zs[m] + rz * 512).astype(np.int32))
        out[3].append(W[ys[m], zs[m], xs[m]]); out[4].append(np.where(s1[m], 1, 2).astype(np.int8))
        print(rx, rz, int(s1.sum()), int(s2.sum()), flush=True)
    np.savez_compressed(L.CACHE / "arbres_louches.npz", x=np.concatenate(out[0]), y=np.concatenate(out[1]), z=np.concatenate(out[2]), i=np.concatenate(out[3]), s=np.concatenate(out[4]))


if __name__ == "__main__":
    main()
