#!/usr/bin/env python3
"""Gravats (heraliz_decors:gravats) : la nappe de petits débris sous les morceaux remplissait le bloc jusqu'aux bords, on voyait un carré posé sur le sol.
Ici elle a un contour irrégulier, avec quelques éclats épars autour, et elle dépasse un peu sur les blocs voisins : un grand tas reste continu.

Repart des fichiers d'origine (maquettes/modeles_24dec/assets) ; seuls changent la transparence de la nappe (tout ou rien, jamais entre les deux) et ses
quatre coins. Mêmes faces, même taille d'image.

    python modules/monde/outils/gravats_bords.py
"""
from pathlib import Path

import numpy as np
from PIL import Image

RACINE = Path(__file__).resolve().parents[3]
ORIGINE = RACINE / "maquettes/modeles_24dec/assets/heraliz_decors"
SORTIE = RACINE / "modules/monde/src/client/resources/assets/heraliz_decors"
N = 75                                                                       # la nappe : les 75 premiers points de l'image, en haut à gauche
# taille : (débord sur les voisins, hauteurs des quatre coins ; un peu inégales pour que deux nappes qui se chevauchent ne clignotent pas)
COINS = {"petit": (.13, (.013, .016, .019, .015)), "moyen": (.18, (.014, .019, .023, .018)), "grand": (.23, (.016, .022, .027, .020))}


def flou(a, s):
    """Flou gaussien, sans dépendance."""
    x = np.arange(-int(3 * s) - 1, int(3 * s) + 2)
    k = np.exp(-x * x / (2 * s * s))
    k /= k.sum()
    for ax in (0, 1):
        a = np.apply_along_axis(lambda v: np.convolve(np.pad(v, len(k) // 2, mode="reflect"), k, "valid"), ax, a)
    return a


def contour(graine=11):
    r = np.random.default_rng(graine)
    y, x = (np.mgrid[0:N, 0:N] + .5) / N * 2 - 1
    d = (np.abs(x) ** 3.2 + np.abs(y) ** 3.2) ** (1 / 3.2)                    # carré très arrondi
    def b(s):
        v = flou(r.normal(size=(N, N)), s)
        return v / v.std()
    limite = .80 + .075 * b(6.5) + .040 * b(2.2)
    m = d < limite
    for _ in range(46):                                                      # éclats épars, de plus en plus rares vers l'extérieur
        a, q = r.uniform(0, 2 * np.pi), r.uniform(.80, 1.02)
        cx, cy = np.sign(np.cos(a)) * abs(np.cos(a)) ** .62 * q, np.sign(np.sin(a)) * abs(np.sin(a)) ** .62 * q
        t = r.uniform(.020, .052) * (1.25 - .6 * (q - .8) / .22)
        m |= np.hypot((x - cx) / r.uniform(.8, 1.3), y - cy) < t
    return m & (np.maximum(np.abs(x), np.abs(y)) < .985)


def main():
    im = np.asarray(Image.open(ORIGINE / "textures/block/gravats_tas.png").convert("RGBA")).copy()
    im[:N, :N, 3] = np.where(contour(), 255, 0)
    Image.fromarray(im, "RGBA").save(SORTIE / "textures/block/gravats_tas.png", "PNG", optimize=True)
    for nom, (q, h) in COINS.items():
        l = (ORIGINE / ("models/block/gravats_%s.obj" % nom)).read_text(encoding="utf-8").split("\n")
        i = l.index("v 0.00000 0.01875 0.00000")
        assert l[i + 1:i + 4] == ["v 0.00000 0.01875 1.00000", "v 1.00000 0.01875 1.00000", "v 1.00000 0.01875 0.00000"], nom
        for k, (x, z) in enumerate(((0, 0), (0, 1), (1, 1), (1, 0))):
            l[i + k] = "v %.5f %.5f %.5f" % (x + (q if x else -q), h[k], z + (q if z else -q))
        (SORTIE / ("models/block/gravats_%s.obj" % nom)).write_bytes("\n".join(l).encode("utf-8"))
    print("[gravats] nappe : %d %% du carré, 3 modèles" % round(100 * contour().mean()))


if __name__ == "__main__":
    main()
