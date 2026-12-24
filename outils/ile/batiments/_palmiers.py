"""Palmiers tout prêts (équipe des props d'extérieur, 24/12) : tronc droit ou courbe de 7 à 14 blocs, trois couronnes, tournés dans les quatre sens.

    from _palmiers import palmier, palmier_au_hasard, jeune, palme_au_sol, blocs, TOUS
    palmier(v, x, y, z)                                 au hasard, mais toujours le même au même endroit ; y = premier bloc AU-DESSUS du sable
    palmier(v, x, y, z, hauteur=11, courbe="fort", sens="east", couronne=1, tour=2)
    jeune(v, x, y, z) ; palme_au_sol(v, x, y, z, "south")
    blocs(hauteur=9, courbe="leger", sens="west")       [(dx, dy, dz, état)] pour poser soi-même (équipe du terrain) ; TOUS : 48 palmiers déjà faits
    $S/ile/donnees/palmiers.json                        les mêmes 48, en états complets, avec leur boîte et leur nombre de faces

hauteur : nombre de blocs de tronc (7 à 14) ; la couronne dépasse de 2 blocs au-dessus et de 3 blocs autour. courbe : None (droit), "leger" (le haut est décalé
d'un bloc), "fort" (de deux blocs ; à partir de 9 de haut). sens : côté où il penche. couronne : 0 grande avec dattes, 1 ronde avec dattes (la plus légère, pour les
grands), 2 clairsemée, plus de palmes sèches. Les palmes ne se posent que dans l'air et n'arrêtent ni joueur ni balle ; le tronc, si.
Laissez 3 blocs libres autour de la couronne. Une oasis : 5 à 12 palmiers de hauteurs différentes, 3 à 7 blocs entre eux, et quelques jeunes au pied."""
import numpy as np

import blocs as B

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
COURONNES = (((0, 0, 0), (0, -2, -1), (-2, -1, -1), (0, -1, 2), (2, -1, 2), (-1, 0, -2), (1, 0, -2), (-2, 0, 1), (-1, 1, -1), (1, 1, -1), (-3, 1, 0), (2, 1, 0), (1, 1, 2), (0, 2, 0)), ((0, 0, 0), (-1, -1, -2), (2, -1, 1), (1, 0, -2), (-2, 0, 0), (1, 0, 1), (-1, 0, 2), (1, 0, 3), (2, 1, -1), (0, 1, 0)), ((0, 0, 0), (0, -1, -2), (0, -1, -1), (1, -1, 0), (-1, -1, 1), (-1, 0, -2), (1, 0, -2), (-2, 0, -1), (2, 0, 0), (0, 0, 2), (0, 1, -1), (0, 1, 1)))
COURBES = {"leger": ((0, 0), (1, 1), (1, 2), (1, 3), (1, 4)), "fort": ((0, 0), (1, 1), (1, 2), (2, 3), (2, 4), (2, 5), (2, 6))}          # (cases avancées, hauteur) de chaque morceau
PREMIER = {"leger": 0, "fort": 5}                                      # numéro du premier morceau
SENS = {"north": (0, -1), "east": (1, 0), "south": (0, 1), "west": (-1, 0)}
FACES = {"tronc": 16, "bouts": 48, "couronne": (400, 364, 364)}
_ORDRE = ("north", "east", "south", "west")


def _tour(x, z, q):
    for _ in range(q % 4):
        x, z = -z, x
    return x, z


def blocs(hauteur=9, courbe=None, sens="east", couronne=0, tour=0):
    """[(dx, dy, dz, état court)] depuis le pied ; tour : quarts de tour de la couronne."""
    if not 4 <= hauteur <= 20:
        raise ValueError("hauteur de tronc : 7 à 14 conseillé")
    out, x, z, y = [], 0, 0, 1
    if courbe:
        c = COURBES[courbe]
        if hauteur < len(c) + 1:
            raise ValueError("courbe %s : au moins %d blocs de tronc" % (courbe, len(c) + 1))
        sx, sz = SENS[sens]
        for k, (a, h) in enumerate(c):
            out.append((sx * a, h, sz * a, "d:palmier_stipe_penche[facing=%s,morceau=%d]" % (sens, PREMIER[courbe] + k)))
        x, z, y = sx * c[-1][0], sz * c[-1][0], len(c)
    else:
        out.append((0, 0, 0, "d:palmier_stipe[partie=pied]"))
    for h in range(y, hauteur - 1):
        out.append((x, h, z, "d:palmier_stipe[partie=milieu]"))
    out.append((x, hauteur - 1, z, "d:palmier_stipe[partie=haut]"))
    for k, (dx, dy, dz) in enumerate(COURONNES[couronne]):
        dx, dz = _tour(dx, dz, tour)
        out.append((x + dx, hauteur + dy, z + dz, "d:palmier_coeur[facing=%s,couronne=%d,case=%d]" % (_ORDRE[tour % 4], couronne, k)))
    return out


def faces(hauteur, couronne):
    return FACES["bouts"] + FACES["tronc"] * (hauteur - 2) + FACES["couronne"][couronne]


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
    l = blocs(**r)
    dur = [b for b in l if "stipe" in b[3] or "case=0]" in b[3]]
    if any(not v.dedans(x + a, y + b, z + c) or not v.libre(x + a, y + b, z + c) for a, b, c, _ in dur):
        return False
    for a, b, c, e in l:
        if v.dedans(x + a, y + b, z + c) and v.libre(x + a, y + b, z + c):
            v.pose(x + a, y + b, z + c, e)
    return True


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
