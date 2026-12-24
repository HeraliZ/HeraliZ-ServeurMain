"""Arbres modelés (équipe des props d'extérieur, 24/12) : un bloc par forme, heraliz_decors:arbre_<espece>_<n>[facing, case]. Écrit par le programme : ne pas modifier.

    from _arbres3d import ESPECES, FICHES, blocs, arbre
    blocs("epicea", 0, 2)            -> [(dx, dy, dz, état)] depuis le pied (dy = 0 : premier bloc au-dessus du sol), tourné de 2 quarts de tour ; le tronc d'abord
    FICHES["epicea"][0]              -> {"nom", "hauteur", "couronne" (rayon), "tronc" (rayon au sol), "nu" (hauteur sans feuillage), "taille", "faces" (près, loin, horizon),
                                         "tronc_blocs" [(dx, dy, dz)…] : cases à vraie collision, "souche", "brule"}
    arbre(v, x, y, z, "chene", forme=None, quarts=None)      pose dans un Volume ; faux si le tronc n'a pas la place

Posez d'abord les cases du tronc ; les autres (feuillage) seulement dans l'air : une case prise = un bout de feuillage en moins. Rien d'autre à poser (ni feuilles, ni
neige). Le ton du feuillage change tout seul d'un arbre à l'autre (trois tons par espèce, d'après la place du pied)."""
import numpy as np

import blocs as B

_F = [
    {'nom': 'epicea_1', 'espece': 'epicea', 'taille': 'grand', 'hauteur': 16, 'couronne': 3.0, 'tronc': 0.49, 'nu': 0.0, 'faces': [441, 76, 8], 'tons': [[0.96, 0.98, 0.96], [0.84, 0.9, 0.92], [1.0, 0.97, 0.8]], 'troncs': 14, 'souche': 'arbre_souche_epicea', 'brule': False, 'dur': [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11], 'cases': [[0, 0, 0], [0, 1, 0], [0, 2, 0], [0, 3, 0], [0, 4, 0], [0, 5, 0], [0, 6, 0], [0, 7, 0], [0, 8, 0], [0, 9, 0], [0, 10, 0], [0, 11, 0], [0, 12, 0], [0, 13, 0], [0, 0, -2], [-1, 0, -1], [1, 0, -1], [-2, 0, 0], [-1, 0, 1], [1, 0, 1], [3, 0, 1], [-1, 1, -2], [1, 1, -1], [-1, 1, 1], [1, 1, 1], [-2, 2, -1], [-1, 2, -1], [1, 2, -1], [-1, 2, 1], [1, 2, 1], [-1, 3, -1], [0, 3, 2], [1, 4, -1], [1, 4, 0], [-1, 4, 1], [0, 5, -2], [-2, 5, 0], [0, 5, 2], [1, 6, 0], [-1, 7, -1], [1, 7, -1], [-1, 7, 1], [0, 15, 0]]},
    {'nom': 'epicea_2', 'espece': 'epicea', 'taille': 'geant', 'hauteur': 21, 'couronne': 3.4, 'tronc': 0.6, 'nu': 0.4, 'faces': [531, 96, 8], 'tons': [[0.96, 0.98, 0.96], [0.84, 0.9, 0.92], [1.0, 0.97, 0.8]], 'troncs': 18, 'souche': 'arbre_souche_epicea', 'brule': False, 'dur': [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16], 'cases': [[0, 0, 0], [0, 1, 0], [0, 2, 0], [0, 3, 0], [0, 4, 0], [0, 5, 0], [0, 6, 0], [0, 7, 0], [0, 8, 0], [0, 9, 0], [0, 10, 0], [0, 11, 0], [0, 12, 0], [0, 13, 0], [0, 14, 0], [0, 15, 0], [0, 16, 0], [0, 17, 0], [-1, 1, -1], [1, 1, -1], [-1, 1, 1], [1, 1, 1], [-1, 1, 2], [0, 2, -2], [-1, 2, -1], [1, 2, -1], [-2, 2, 0], [2, 2, 0], [-1, 2, 1], [1, 2, 1], [0, 2, 2], [0, 3, -2], [-1, 3, -1], [1, 3, -1], [2, 3, 0], [-1, 3, 1], [1, 3, 1], [0, 4, 2], [-1, 5, -1], [1, 5, -1], [-1, 5, 1], [1, 5, 1], [1, 7, -2], [-1, 7, -1], [1, 7, -1], [2, 7, -1], [-1, 7, 1], [1, 7, 1], [1, 9, -1], [-1, 9, 1], [-1, 10, -1], [1, 10, 0], [-1, 11, 1], [1, 13, -1], [-1, 20, 0]]},
    {'nom': 'epicea_3', 'espece': 'epicea', 'taille': 'moyen', 'hauteur': 12, 'couronne': 2.2, 'tronc': 0.41, 'nu': 0.0, 'faces': [311, 60, 8], 'tons': [[0.96, 0.98, 0.96], [0.84, 0.9, 0.92], [1.0, 0.97, 0.8]], 'troncs': 10, 'souche': 'arbre_souche_epicea', 'brule': False, 'dur': [0, 1, 2, 3, 4, 5, 6, 7], 'cases': [[0, 0, 0], [0, 1, 0], [0, 2, 0], [0, 3, 0], [0, 4, 0], [0, 5, 0], [0, 6, 0], [0, 7, 0], [0, 8, 0], [0, 9, 0], [0, 0, -1], [-1, 0, 0], [0, 0, 1], [1, 0, 1], [-1, 1, 0], [0, 2, -1], [1, 2, 0], [0, 2, 1], [-1, 3, -1], [1, 4, 1], [0, 10, 0]]},
    {'nom': 'epicea_4', 'espece': 'epicea', 'taille': 'petit', 'hauteur': 8, 'couronne': 2.1, 'tronc': 0.31, 'nu': 0.0, 'faces': [188, 32, 4], 'tons': [[0.96, 0.98, 0.96], [0.84, 0.9, 0.92], [1.0, 0.97, 0.8]], 'troncs': 6, 'souche': 'arbre_souche_epicea', 'brule': False, 'dur': [0, 1, 2, 3, 4], 'cases': [[0, 0, 0], [0, 1, 0], [0, 2, 0], [0, 3, 0], [0, 4, 0], [0, 5, 0], [0, 0, -1], [-1, 0, 0], [1, 0, 0], [0, 0, 1], [0, 6, 0]]},
    {'nom': 'chene_1', 'espece': 'chene', 'taille': 'grand', 'hauteur': 14, 'couronne': 6.6, 'tronc': 0.54, 'nu': 4.3, 'faces': [448, 72, 8], 'tons': [[0.96, 0.97, 0.94], [0.85, 0.92, 0.86], [1.0, 0.93, 0.74]], 'troncs': 5, 'souche': 'arbre_souche_chene', 'brule': False, 'dur': [0, 1, 2, 3, 4], 'cases': [[0, 0, 0], [0, 1, 0], [0, 2, 0], [0, 3, 0], [0, 4, 0], [0, 5, 0], [-3, 6, -2], [2, 6, -2], [0, 6, 0], [1, 6, 0], [3, 6, 0], [-2, 6, 1], [0, 6, 2], [-1, 6, 3], [-2, 7, -3], [-1, 7, -2], [0, 7, -2], [4, 7, -1], [2, 7, 0], [0, 7, 1], [3, 8, -3], [-3, 8, -2], [-4, 8, 0], [-2, 8, 0], [-2, 8, 2], [2, 8, 2], [-1, 8, 4], [0, 8, 4], [1, 8, 5], [-3, 9, -4], [1, 9, -4], [0, 9, -1], [-1, 9, 0], [4, 9, 0], [-4, 9, 2], [0, 10, -2], [1, 10, -2], [3, 10, -2], [-3, 10, -1], [-3, 10, 1], [-1, 10, 1], [2, 10, 1], [4, 10, 2], [-1, 10, 4], [-2, 11, -3], [2, 11, -3], [-1, 11, 0], [-4, 11, 2], [-2, 11, 2], [1, 11, 3], [1, 12, -1], [-2, 12, 0], [0, 12, 1], [3, 12, 1]]},
    {'nom': 'chene_2', 'espece': 'chene', 'taille': 'moyen', 'hauteur': 13, 'couronne': 5.5, 'tronc': 0.44, 'nu': 4.3, 'faces': [360, 60, 8], 'tons': [[0.96, 0.97, 0.94], [0.85, 0.92, 0.86], [1.0, 0.93, 0.74]], 'troncs': 5, 'souche': 'arbre_souche_chene', 'brule': False, 'dur': [0, 1, 2, 3, 4], 'cases': [[0, 0, 0], [0, 1, 0], [0, 2, 0], [0, 3, 0], [0, 4, 0], [0, 5, -1], [-3, 5, 0], [-1, 5, 0], [0, 5, 2], [2, 6, -3], [-2, 6, -2], [-3, 6, 0], [0, 6, 0], [2, 6, 0], [-1, 6, 3], [1, 6, 3], [0, 7, -3], [-4, 7, -1], [0, 7, -1], [-3, 7, 1], [-1, 7, 1], [3, 7, 2], [0, 7, 4], [-2, 8, -3], [3, 8, -2], [0, 8, -1], [2, 8, 0], [-2, 8, 2], [1, 8, 2], [1, 9, -2], [-1, 9, -1], [-3, 9, 1], [-1, 9, 3], [0, 10, -3], [2, 10, -1], [-2, 10, 0], [0, 10, 0], [3, 10, 1], [0, 10, 2], [0, 11, -1]]},
    {'nom': 'chene_3', 'espece': 'chene', 'taille': 'petit', 'hauteur': 8, 'couronne': 3.5, 'tronc': 0.23, 'nu': 2.2, 'faces': [146, 30, 4], 'tons': [[0.96, 0.97, 0.94], [0.85, 0.92, 0.86], [1.0, 0.93, 0.74]], 'troncs': 3, 'souche': 'arbre_souche_chene', 'brule': False, 'dur': [0, 1, 2], 'cases': [[0, 0, 0], [0, 1, 0], [0, 2, 0], [-1, 3, -1], [1, 3, 0], [0, 3, 1], [1, 4, -1], [0, 4, 2], [0, 5, -2], [-2, 5, 0], [0, 5, 0], [2, 5, 1], [-1, 6, -1], [1, 6, 0], [-1, 6, 1]]},
    {'nom': 'chene_4', 'espece': 'chene', 'taille': 'moyen', 'hauteur': 12, 'couronne': 6.8, 'tronc': 0.51, 'nu': 3.3, 'faces': [348, 58, 8], 'tons': [[0.96, 0.97, 0.94], [0.85, 0.92, 0.86], [1.0, 0.93, 0.74]], 'troncs': 5, 'souche': 'arbre_souche_chene', 'brule': False, 'dur': [0, 1, 2, 3, 4], 'cases': [[0, 0, 0], [0, 1, 0], [0, 2, 0], [1, 3, 0], [1, 4, 0], [0, 4, 1], [2, 4, 1], [2, 5, -1], [1, 5, 0], [0, 5, 2], [4, 5, 2], [0, 6, -2], [3, 6, -2], [0, 6, -1], [4, 6, -1], [2, 6, 0], [4, 6, 0], [-2, 6, 1], [1, 6, 1], [0, 6, 3], [2, 6, 3], [0, 6, 4], [0, 7, -2], [5, 7, -2], [-2, 7, -1], [2, 7, -1], [0, 7, 0], [-1, 7, 2], [1, 7, 5], [0, 8, -3], [-2, 8, 1], [5, 8, 1], [2, 8, 2], [3, 9, -2], [-1, 9, -1], [2, 9, 0], [4, 9, 2], [0, 9, 3], [1, 10, -1], [-1, 10, 1], [3, 10, 1]]}]
_ORDRE = ("north", "east", "south", "west")
ESPECES, FICHES = [], {}


def _tour(x, z, q):
    for _ in range(q % 4):
        x, z = -z, x
    return x, z


for _d in _F:
    B.DEFS["heraliz_decors:arbre_" + _d["nom"]] = {"p": {"facing": list(_ORDRE), "case": [str(i) for i in range(len(_d["cases"]))]}, "lum": 0, "plein": False, "opaque": False, "dur": True, "be": False}
    _d["tronc_blocs"] = [tuple(_d["cases"][i]) for i in _d["dur"]]
    if _d["espece"] not in FICHES:
        ESPECES.append(_d["espece"])
        FICHES[_d["espece"]] = []
    FICHES[_d["espece"]].append(_d)


def blocs(espece, forme=0, quarts=0):
    d, q = FICHES[espece][forme], quarts % 4
    o = []
    for k, (x, y, z) in enumerate(d["cases"]):
        x, z = _tour(x, z, q)
        o.append((x, y, z, "d:arbre_%s[facing=%s,case=%d]" % (d["nom"], _ORDRE[q], k)))
    return o


def arbre(v, x, y, z, espece, forme=None, quarts=None, alea=None):
    """Pose un arbre dans un Volume ; forme et sens au hasard (toujours les mêmes au même endroit) si on ne les donne pas."""
    g = alea if alea is not None else np.random.default_rng((x * 73856093 ^ y * 19349663 ^ z * 83492791) & 0x7FFFFFFF)
    forme = int(g.integers(len(FICHES[espece]))) if forme is None else forme
    l, n = blocs(espece, forme, int(g.integers(4)) if quarts is None else quarts), FICHES[espece][forme]["troncs"]
    if any(not v.dedans(x + a, y + b, z + c) or not v.libre(x + a, y + b, z + c) for a, b, c, _ in l[:n]):
        return False
    for a, b, c, e in l:
        if v.dedans(x + a, y + b, z + c) and v.libre(x + a, y + b, z + c):
            v.pose(x + a, y + b, z + c, e)
    return True
