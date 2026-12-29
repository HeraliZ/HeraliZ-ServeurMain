"""Grillages d'enceinte (29/12, revue de logique) : jamais moins de trois blocs.

Le propriétaire : « autour des zones militaires, les grillages, il faut au moins qu'ils soient hauts de 3 ». Un seul `grillage_haut` fait 1,5 bloc (le joueur
1,8) ; le bon modèle est celui de la prison : deux `grillage` et un `grillage_haut` (3,5 blocs). Deux usages :

  pile(montee)   les blocs d'une colonne, de bas en haut ; `montee` : de combien le sol voisin le plus haut dépasse le pied (dans une pente, la clôture se mesure
                 depuis le côté haut) ;
  volume(v)      règle générale à la pose d'un bâtiment militaire, d'industrie ou de bunker : toute colonne de grillage à ciel ouvert monte à trois blocs.

Les clôtures basses des jardins de ville (`villes/_urbain.py`, `pile_cloture`) et celles des maisons ne passent pas par ici : elles ne changent pas.
"""
import math

import numpy as np

import blocs as B

BAS, TETE, RANGS = "d:grillage", "d:grillage_haut", 3
GENRES = ("militaire", "industrie", "bunker", "souterrain", "arctique", "ouvrage")      # ailleurs : seulement les colonnes coiffées d'un grillage haut
_NOMS = ("heraliz_decors:grillage", "heraliz_decors:grillage_haut")


def pile(montee=0):
    return [BAS] * (RANGS - 1 + max(0, min(int(montee), 3))) + [TETE]


def colonne(T, x, z, y, sauf=None):
    """Blocs d'une colonne de grillage posée en (x, z), première case à la hauteur y, sur le terrain T : assez haute pour dépasser de trois blocs le sol voisin le
    plus haut (couche fine comprise), comme la mesure du contrôle (du sol voisin le plus haut jusqu'au sommet). sauf(x, z) : voisins à ne pas compter (bâtiment)."""
    h = float(y)
    for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        a, b = z + j + 2048, x + i + 2048
        if 0 <= a < 4096 and 0 <= b < 4096 and not (sauf and sauf(x + i, z + j)):
            h = max(h, float(T["h"][a, b]) + 1 + float(T["n"][a, b]) / 8)
    return pile(math.ceil(h - y - 0.475 - 1e-6))


def volume(v, genre=""):
    """Monte à trois blocs les colonnes de grillage à ciel ouvert d'un Volume (sur place). Renvoie le nombre de colonnes changées."""
    ids = np.unique(v.a)
    g = [int(i) for i in ids if i > 1 and B.base(int(i)) in _NOMS]
    if not g:
        return 0
    tete = [i for i in g if B.base(i) == _NOMS[1]]
    tout = genre in GENRES
    m = np.isin(v.a, g)
    libre = v.a <= 1
    bas_id, tete_id = B.ID(BAS), B.ID(TETE)
    n = 0
    for z, x in np.argwhere(m.any(0)):
        ys = np.flatnonzero(m[:, z, x])
        yt = int(ys[-1])
        if not libre[yt + 1:, z, x].all():                               # sous un toit : fenêtre grillagée, cage, garde-fou d'étage
            continue
        if not tout and int(v.a[yt, z, x]) not in tete:
            continue
        yb = yt
        while yb > 0 and m[yb - 1, z, x]:
            yb -= 1
        if yb - 1 > v.cave and libre[yb - 1, z, x]:                      # grillage tenu en l'air (rien dessous, au-dessus du sol du lieu) : ce n'est pas une clôture
            continue
        if yt - yb + 1 >= RANGS:
            continue
        if yb + RANGS > v.a.shape[0]:
            k = yb + RANGS - v.a.shape[0]
            v.a = np.concatenate([v.a, np.zeros((k,) + v.a.shape[1:], v.a.dtype)])
            m = np.concatenate([m, np.zeros((k,) + m.shape[1:], bool)])
            libre = np.concatenate([libre, np.ones((k,) + libre.shape[1:], bool)])
            v.h += k
        v.a[yb:yb + RANGS - 1, z, x] = bas_id
        v.a[yb + RANGS - 1, z, x] = tete_id
        n += 1
    return n
