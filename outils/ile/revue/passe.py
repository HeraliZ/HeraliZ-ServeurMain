"""Une passe sur tout le monde (une région à la fois) qui prépare les contrôles 3 à 7 :

  cache/objets.npz     positions (x, y, z, indice de palette) de tous les objets, clôtures, portes, échelles
  cache/sol_X_Z.npz    par région, cartes 512 x 512 :
        haut   y du premier bloc plein en descendant (hors air, plantes, arbres modelés, eau, objets plats), -999 si rien
        bloc   indice de palette de ce bloc
        eau    y de l'eau la plus haute (-999 sans eau)
        creux  nombre de cases vides (ni eau) sous ce premier bloc plein
        fond   la case y = -64 est pleine
        flot   nombre de cases d'eau qui touchent de l'air sur le côté ou dessous (eau qui tient toute seule)
        floty  y de la plus haute de ces cases

  python3 -I passe.py
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import classes as K  # noqa: E402
import lecteur as L  # noqa: E402


def main():
    M = L.Monde(garde=1)
    K.charger(L.NOMS)
    extra = np.array([b in ("heraliz_decors:barreaux", "heraliz_decors:mur_prison", "heraliz_decors:mur_prison_bas") or b.endswith("_mur") or "sacs_sable" in b
                      or b in ("minecraft:polished_blackstone_button", "minecraft:stone_button", "minecraft:lever", "minecraft:oak_leaves", "minecraft:spruce_leaves", "minecraft:azalea_leaves")
                      for b in K.BASES])
    interet = K.DECOR | np.isin(K.CAT, (K.OBJET, K.CLOTURE, K.PORTE, K.ECHELLE)) | extra
    solide = ~K.PASSE
    eau = K.CAT == K.EAU
    # « air » pour l'eau qui flotte : ce qui ne retient pas l'eau
    libre = K.PASSE & ~eau
    X, Y, Z, I = [], [], [], []
    for rx, rz in L.regions():
        W = M.region(rx, rz)
        ys, zs, xs = np.nonzero(interet[W])
        X.append((xs + rx * 512).astype(np.int32)); Y.append((ys - 64).astype(np.int16)); Z.append((zs + rz * 512).astype(np.int32)); I.append(W[ys, zs, xs])
        S = solide[W]
        haut = 383 - np.argmax(S[::-1], axis=0)
        rien = ~S.any(0)
        zz, xx = np.mgrid[0:512, 0:512]
        bloc = W[np.where(rien, 0, haut), zz, xx]
        creux = (haut + 1) - S.sum(0)
        E = eau[W]
        etop = 383 - np.argmax(E[::-1], axis=0)
        sans = ~E.any(0)
        creux = creux - (E & (np.arange(384)[:, None, None] <= haut[None])).sum(0)
        # eau qui flotte : entre y = 40 et 200 seulement
        a, b = 40 + 64, 200 + 64
        Ee, Ll = E[a:b], libre[W[a:b]]
        f = np.zeros(Ee.shape, bool)
        f[:, :, 1:] |= Ee[:, :, 1:] & Ll[:, :, :-1]
        f[:, :, :-1] |= Ee[:, :, :-1] & Ll[:, :, 1:]
        f[:, 1:, :] |= Ee[:, 1:, :] & Ll[:, :-1, :]
        f[:, :-1, :] |= Ee[:, :-1, :] & Ll[:, 1:, :]
        f[1:] |= Ee[1:] & Ll[:-1]
        flot = f.sum(0)
        floty = np.where(flot > 0, (b - 1 - np.argmax(f[::-1], axis=0)) - 64, -999)
        np.savez_compressed(L.CACHE / ("sol_%d_%d.npz" % (rx, rz)), haut=np.where(rien, -999, haut - 64).astype(np.int16), bloc=bloc.astype(np.uint16),
                            eau=np.where(sans, -999, etop - 64).astype(np.int16), creux=creux.astype(np.int16), fond=S[0], flot=flot.astype(np.int16), floty=floty.astype(np.int16))
        print(rx, rz, len(xs), flush=True)
    np.savez_compressed(L.CACHE / "objets.npz", x=np.concatenate(X), y=np.concatenate(Y), z=np.concatenate(Z), i=np.concatenate(I))
    print(sum(len(v) for v in X), "objets")


if __name__ == "__main__":
    main()
