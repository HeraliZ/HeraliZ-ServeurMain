"""Grillages d'enceinte (29/12, revue de logique) : jamais moins de trois blocs.

Le propriétaire : « autour des zones militaires, les grillages, il faut au moins qu'ils soient hauts de 3 ». Un seul `grillage_haut` fait 1,5 bloc (le joueur
1,8) ; le bon modèle est celui de la prison : deux `grillage` et un `grillage_haut` (3,5 blocs). Deux usages :

  pile(montee)   les blocs d'une colonne, de bas en haut ; `montee` : de combien le sol voisin le plus haut dépasse le pied (dans une pente, la clôture se mesure
                 depuis le côté haut) ;
  volume(v)      règle générale à la pose d'un bâtiment militaire, d'industrie ou de bunker : toute colonne de grillage à ciel ouvert monte à trois blocs.

Les clôtures basses des jardins de ville (`villes/_urbain.py`, `pile_cloture`) et celles des maisons ne passent pas par ici : elles ne changent pas.
"""
import math
import re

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

# blocs de Minecraft qui ne sont pas du sol (mobilier, clôtures, vitres…) : jamais comptés comme un talus au pied d'une enceinte
_PAS_SOL = re.compile(r"fence|wall|door|pane|bars|chain|lantern|ladder|sign|carpet|button|lever|torch|banner|bed$|chest|barrel|anvil|cauldron|hopper|pot$|head|skull|rail|leaves|log$|_wood$"
                      r"|glass|scaffolding|campfire|composter|bell$|candle|lectern|grindstone|stonecutter|table$|furnace|smoker|bookshelf")


def rehausser(A):
    """Dernier filet, sur les blocs assemblés A[y, z, x] (à l'écriture d'une région, et dans le contrôle `revue/grillages.py`) : une colonne d'enceinte à ciel
    ouvert (deux blocs ou plus, coiffée d'un grillage haut) qui dépasse de moins de trois blocs le sol voisin le plus haut est montée d'autant (deux blocs au
    plus). C'est le cas au bord d'un talus de route, d'un trottoir ou d'un remblai posé après la clôture (29/12 au soir). Le « sol » voisin est du vrai sol :
    un bloc plein ou une couche de rue, qui continue une case plus loin ; jamais un objet posé (bac, vélo, caisse), un muret d'une case ni un mur.
    Rend le nombre de colonnes montées."""
    n = len(B.NOMS)
    bases = [q.partition("[")[0] for q in B.NOMS]
    g = np.array([b in _NOMS for b in bases])
    tete = np.array([b == _NOMS[1] for b in bases])
    if not tete[np.unique(A)].any():
        return 0
    dur = np.array([i > 1 and B.DEFS.get(bases[i], {}).get("dur", True) and not bases[i].startswith("heraliz_decors:arbre_") and "leaves" not in bases[i] for i in range(n)])
    couche = np.array([b.startswith("heraliz_decors:couche_") for b in bases])
    sol = np.array([bool(dur[i]) and (bool(couche[i]) or (B.DEFS[bases[i]].get("plein", False) if bases[i] in B.DEFS else not _PAS_SOL.search(bases[i]))) for i in range(n)])
    frac = np.ones(n)
    for i in range(n):
        if couche[i] and "niveau=" in B.NOMS[i]:
            frac[i] = int(B.decouper(B.NOMS[i])[1]["niveau"]) / 8
    T = tete[A]
    faits = 0
    for z, x in np.argwhere(T.any(0)):
        if not (1 <= z < A.shape[1] - 1 and 1 <= x < A.shape[2] - 1):
            continue
        col = A[:, z, x]
        yt = int(np.flatnonzero(g[col])[-1])
        if not tete[col[yt]] or dur[col[yt + 1:]].any():
            continue
        yb = yt
        while g[col[yb - 1]]:
            yb -= 1
        if yt - yb + 1 < 2:
            continue
        pied = None
        for dz, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            c2 = A[:, z + dz, x + dx]
            if g[c2].any():
                continue
            d = np.flatnonzero(dur[c2])
            if not len(d) or d[-1] > yt or not sol[c2[d[-1]]]:
                continue
            z3, x3 = z + 2 * dz, x + 2 * dx                          # le sol continue une case plus loin (talus, trottoir), sinon c'est un muret
            if 0 <= z3 < A.shape[1] and 0 <= x3 < A.shape[2]:
                d3 = np.flatnonzero(dur[A[:, z3, x3]])
                if not len(d3) or d3[-1] < d[-1] - (1 if couche[c2[d[-1]]] else 0):
                    continue
            h = int(d[-1]) + float(frac[c2[d[-1]]])
            pied = h if pied is None else max(pied, h)
        if pied is None:
            continue
        manque = math.ceil(3.0 - (yt + 1.475 - pied) - 1e-6)
        if not 0 < manque <= 2 or yt + manque >= A.shape[0] or (A[yt + 1:yt + manque + 1, z, x] > 1).any():
            continue
        A[yt + manque, z, x] = A[yt, z, x]
        A[yt:yt + manque, z, x] = A[yt - 1, z, x]
        faits += 1
    return faits
