"""Règles générales de pose issues de la revue de logique du 29/12 (voir aussi enceinte.py et epaves.py).

soutenir(a, bas)   jamais de gravier ni de sable au-dessus du vide (règle du propriétaire ; dans le jeu ils tombent à la première mise à jour d'un bloc voisin, et
                   le toit descend dans la pièce) : une dalle haute se glisse dans la case d'air juste dessous (toit plat en gravier d'une gare, gravats d'un
                   plancher crevé, sol au-dessus d'une galerie). Sur un Volume à sa construction (`assembler.volume`), puis sur chaque région une fois tout posé.
"""
import numpy as np

import blocs as B

TOMBE = {"minecraft:gravel": "smooth_stone_slab[type=top,waterlogged=false]", "minecraft:sand": "sandstone_slab[type=top,waterlogged=false]",
         "minecraft:red_sand": "red_sandstone_slab[type=top,waterlogged=false]"}


def soutenir(a, bas=1):
    """a : blocs [y, z, x], modifié sur place ; bas : première couche où une dalle peut être glissée. Renvoie le nombre de dalles posées."""
    n = 0
    ids = {B.ID(k): B.ID(v) for k, v in TOMBE.items()}
    for y in range(max(bas, 0) + 1, a.shape[0]):
        c = a[y]
        for f, dalle in ids.items():
            m = c == f
            if m.any():
                m &= a[y - 1] <= 1
                if m.any():
                    a[y - 1][m] = dalle
                    n += int(m.sum())
    return n
