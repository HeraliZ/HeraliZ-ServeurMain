"""Palmiers tout prêts (équipe des props d'extérieur, 24/12) : dix formes d'un seul bloc, heraliz_decors:arbre_palmier_<n>[facing, case], que les joueurs peuvent couper.

    from _palmiers import palmier, palmier_au_hasard, jeune, palme_au_sol, blocs, TOUS
    palmier(v, x, y, z)                                 au hasard, mais toujours le même au même endroit ; y = premier bloc AU-DESSUS du sable
    palmier(v, x, y, z, hauteur=11, courbe="fort", sens="east")
    jeune(v, x, y, z) ; palme_au_sol(v, x, y, z, "south")
    blocs(hauteur=9, courbe="leger", sens="west")       [(dx, dy, dz, état)] pour poser soi-même, le tronc d'abord ; troncs(...) : combien de cases de tronc

Les réglages choisissent la forme la plus proche (mêmes fonctions qu'avant, rien à changer chez vous). hauteur : blocs de tronc (7 à 14) ; la couronne dépasse de 2 blocs
au-dessus et de 3 à 4 blocs autour. courbe : None (droit), "leger" (le haut est décalé d'un bloc), "fort" (de deux à trois). sens : côté où il penche ; pour un palmier droit,
c'est tour qui le fait tourner. Les palmes ne se posent que dans l'air et n'arrêtent ni joueur ni balle ; le tronc, si. Les mêmes formes, avec leurs fiches :
_arbres3d.blocs("palmier", forme, quarts). Laissez 3 blocs libres autour de la couronne. Une oasis : 5 à 12 palmiers de hauteurs différentes, 3 à 7 blocs entre eux, et
quelques jeunes au pied."""
import numpy as np

import blocs as B

import _arbres3d as A

# états des blocs de palmier (la première valeur est celle d'origine), pour ceux qui n'ont pas encore la liste à jour
for _n, _p, _d in [('palmier_stipe', {'partie': ['milieu', 'pied', 'haut']}, True),
                   ('palmier_stipe_penche', {'facing': ['north', 'east', 'south', 'west'], 'morceau': ['0', '1', '2', '3', '4', '5', '6', '7', '8', '9', '10', '11']}, True),
                   ('palmier_coeur', {'facing': ['north', 'east', 'south', 'west'], 'couronne': ['0', '1', '2'], 'case': ['0', '1', '2', '3', '4', '5', '6', '7', '8', '9', '10', '11', '12', '13']}, False),
                   ('palme', {'facing': ['north', 'east', 'south', 'west']}, False),
                   ('palme_diagonale', {'facing': ['north', 'east', 'south', 'west']}, False),
                   ('palme_retombante', {'facing': ['north', 'east', 'south', 'west']}, False),
                   ('palme_seche', {'facing': ['north', 'east', 'south', 'west'], 'au_sol': ['false', 'true']}, False),
                   ('palmier_jeune', {}, False)]:
    B.DEFS["heraliz_decors:" + _n] = {"p": _p, "lum": 0, "plein": False, "opaque": False, "dur": _d, "be": False}
SENS = {"north": (0, -1), "east": (1, 0), "south": (0, 1), "west": (-1, 0)}
_ORDRE = ("north", "east", "south", "west")


def _mesures():
    o = []
    for d in A.FICHES["palmier"]:
        t = [tuple(c) for c in d["cases"][:d["troncs"]]]
        h = max(c[1] for c in t) + 1
        o.append((h, -min(c[2] for c in t if c[1] == h - 1), any(c[0] < 0 for c in t) and any(c[0] > 0 for c in t)))
    return o


_MESURES = _mesures()                                                   # par forme : (blocs de tronc, avance du haut vers « facing », deux troncs)


def forme(hauteur=9, courbe=None, couronne=0):
    """Numéro de la forme la plus proche (0 pour arbre_palmier_1) ; couronne : fait varier entre deux formes aussi proches."""
    if not 4 <= hauteur <= 20:
        raise ValueError("hauteur de tronc : 7 à 14 conseillé")
    veut = {None: 0, "leger": 1, "fort": 2}[courbe]
    return min(range(len(_MESURES)), key=lambda i: abs(_MESURES[i][0] - hauteur) + 2.2 * abs(min(_MESURES[i][1], 2) - veut) + 1.5 * _MESURES[i][2] + 0.4 * ((i + couronne) % 3))


def _choix(hauteur, courbe, sens, couronne, tour):
    return forme(hauteur, courbe, couronne), _ORDRE.index(sens) if courbe else tour % 4


def blocs(hauteur=9, courbe=None, sens="east", couronne=0, tour=0):
    """[(dx, dy, dz, état court)] depuis le pied, le tronc d'abord."""
    return A.blocs("palmier", *_choix(hauteur, courbe, sens, couronne, tour))


def troncs(hauteur=9, courbe=None, sens="east", couronne=0, tour=0):
    """Nombre de cases de tronc au début de blocs(...)."""
    return A.FICHES["palmier"][forme(hauteur, courbe, couronne)]["troncs"]


def faces(hauteur, couronne):
    return A.FICHES["palmier"][forme(hauteur, None, couronne)]["faces"][0]


def palmier_au_hasard(alea, mini=7, maxi=14):
    """Réglages d'un palmier (dictionnaire pour blocs ou palmier) ; alea : np.random.Generator."""
    h = int(np.clip(round(alea.normal((mini + maxi) / 2 - 0.5, (maxi - mini) / 4)), mini, maxi))
    c = alea.choice(["", "leger", "fort"], p=[0.42, 0.33, 0.25])
    c = "leger" if c == "fort" and h < 9 else c
    k = int(alea.choice([0, 1, 2], p=[0.42, 0.33, 0.25])) if h < 12 else int(alea.choice([1, 2], p=[0.65, 0.35]))
    return dict(hauteur=h, courbe=c or None, sens=str(alea.choice(_ORDRE)), couronne=k, tour=int(alea.integers(4)))


def _graine(x, y, z):
    return np.random.default_rng((x * 73856093 ^ y * 19349663 ^ z * 83492791) & 0x7FFFFFFF)


def palmier(v, x, y, z, hauteur=None, courbe=None, sens="east", couronne=None, tour=None, alea=None):
    """Pose un palmier dans un Volume ; sans hauteur : au hasard. Renvoie faux (et ne pose rien) si le tronc n'a pas la place."""
    if hauteur is None:
        r = palmier_au_hasard(alea if alea is not None else _graine(x, y, z))
    else:
        g = alea if alea is not None else _graine(x, y, z)
        r = dict(hauteur=hauteur, courbe=courbe, sens=sens, couronne=int(g.integers(3)) if couronne is None else couronne, tour=int(g.integers(4)) if tour is None else tour)
    f, q = _choix(**r)
    return A.arbre(v, x, y, z, "palmier", f, q)


def jeune(v, x, y, z):
    """Jeune palmier sans tronc, 2 à 3 blocs de large, sur le sable, la terre ou l'herbe."""
    if v.dedans(x, y, z) and v.libre(x, y, z):
        v.pose(x, y, z, "d:palmier_jeune")


def palme_au_sol(v, x, y, z, sens="north"):
    """Palme sèche tombée, à plat ; elle s'étend d'un bloc vers `sens`."""
    if v.dedans(x, y, z) and v.libre(x, y, z):
        v.pose(x, y, z, "d:palme_seche[facing=%s,au_sol=true]" % sens)


def _tous():
    g, o = np.random.default_rng(2412), {}
    for h in range(7, 15):
        for k, c in enumerate((None, None, "leger", "leger", "fort", "fort")):
            c = "leger" if c == "fort" and h < 9 else c
            r = dict(hauteur=h, courbe=c, sens=_ORDRE[int(g.integers(4))], couronne=(k + h) % 3 if h < 12 else 1 + (k + h) % 2, tour=int(g.integers(4)))
            o["palmier_%d_%s_%s" % (h, c or "droit", "ab"[k % 2] if not (h < 9 and k > 3) else "cd"[k % 2])] = r
    return o


TOUS = _tous()
