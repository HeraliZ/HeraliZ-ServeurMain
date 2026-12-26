"""Petite oasis : les tentes du camp de nomades abandonné, le camion avalé par la dune et la tombe de pierres."""
import math
import sys
from pathlib import Path

import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
import _desert as D  # noqa: E402
from _desert import batiment  # noqa: E402
from _grands import poser_grand  # noqa: E402
from _petits import butte, champ  # noqa: E402

MAT_ = "dark_oak_fence"                                                # mâts et piquets
NOIR = "brown_wool"                                                    # poil de chèvre
KAKI = "d:bache_kaki"


def _voile(v, x0, z0, h, bloc, dalle=None):
    """Toile posée sur ses mâts. h[z][x] : hauteur du dessus de la toile au-dessus du sol (0 : pas de toile), au demi-bloc si dalle existe.
    Elle descend jusqu'au dessous de sa voisine la plus basse, et jusqu'au sol au dos et aux deux bouts : jamais de jour entre deux cases."""
    P, L = len(h), len(h[0])
    pas = .5 if dalle else 1
    for j in range(P):
        for i in range(L):
            t = h[j][i]
            if t <= 0:
                continue
            vois = [h[j + b][i + a] for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)) if 0 <= j + b < P and 0 <= i + a < L and h[j + b][i + a] > 0]
            bas = 0 if j == 0 or i in (0, L - 1) else min([t - pas] + [q for q in vois if q < t])
            q = t
            while q > bas + 1e-6:
                y = math.ceil(q)                                      # case qui contient la tranche juste sous q
                if dalle and abs(q - math.floor(q) - .5) < 1e-6:
                    v.pose(x0 + i, y, z0 + j, dalle + "[type=bottom]"); q -= .5
                elif dalle and q - 1 < bas - 1e-6:
                    v.pose(x0 + i, y, z0 + j, dalle + "[type=top]"); q -= .5
                else:
                    v.pose(x0 + i, y, z0 + j, bloc); q -= 1


def _hauteurs(L, P, dos, faite, avant, mats, creux=.5, bouts=1.0, demi=True):
    """Hauteurs d'une tente basse : dos (z = 0), faîte au milieu, bord avant ; elle se creuse entre les mâts et tombe aux deux bouts, qui s'arrêtent deux cases avant le bord."""
    m = (P - 1) / 2 + .3
    h = []
    for j in range(P):
        l = []
        for i in range(L):
            t = dos + (faite - dos) * (j / m) if j <= m else faite + (avant - faite) * ((j - m) / (P - 1 - m))
            d = min(abs(i - a) for a in mats)
            t -= creux * min(1.0, d / 2.5) * (1 - abs(j - m) / (P * .9))
            b = min(i, L - 1 - i)
            if j < P - 2:
                t -= bouts * max(0, 1.6 - b)
            t = max(.5, round(t * 2) / 2) if demi else max(1, round(t))
            l.append(0 if b == 0 and j >= P - 2 else max(t, avant) if j >= P - 2 else t)
        h.append(l)
    return h


def _dessous(v, x0, z0, x1, z1, noms):
    """Tapis bord à bord sur du sable tassé."""
    for z in range(z0, z1 + 1):
        for x in range(x0, x1 + 1):
            v.pose(x, 0, z, "d:sable_tasse")
            if v.libre(x, 1, z):
                k = noms[((x - x0) // 3 + (z - z0) // 2) % len(noms)]
                if k:
                    v.pose(x, 1, z, k)


def _mettre(v, l):
    """[(x, z, nom, face)] : meubles, conteneurs (préfixe c:) ou blocs, à la place du tapis."""
    for x, z, n, f in l:
        v.pose(x, 1, z, "air")
        if n.startswith("c:"):
            v.conteneur(x, 1, z, n[2:], f)
        elif ":" in n:
            v.pose(x, 1, z, n)
        else:
            v.meuble(x, 1, z, n, f)


def _tente_noire(v):
    """Grande tente en poil de chèvre : quinze blocs de long, devant ouvert sous un bandeau rayé."""
    _voile(v, 1, 1, _hauteurs(15, 8, 1.6, 4.2, 3, (4, 10), 1.0, .9, False), NOIR)
    for x in (2, 6, 10, 14):
        v.boite(x, 1, 8, x, 2, 8, MAT_)
    for x in (5, 11):
        v.boite(x, 1, 5, x, 3, 5, MAT_)
    _dessous(v, 2, 2, 14, 7, ["d:tapis_berbere", "d:tapis_kilim"])
    for x in range(2, 15):
        v.pose(x, 3, 9, "d:auvent_toile_rouge[facing=south]")
    _mettre(v, [(3, 3, "banquette_orientale", "south"), (4, 3, "banquette_orientale", "south"), (7, 5, "table_plateau", "south"), (6, 6, "d:coussin_rouge", ""), (8, 5, "d:coussin_bleu", ""),
                (7, 4, "d:coussin", ""), (10, 3, "rouleaux_tapis", "south"), (13, 3, "c:t2_malle", "south"), (14, 5, "c:t1_etagere_poteries", "west"), (2, 6, "d:jarre[taille=grand]", ""),
                (2, 5, "d:jarre[taille=moyen]", ""), (8, 3, "d:lampe_orientale_sol", ""), (12, 7, "c:nourriture1_sacs_epices", "west")])
    v.pose(16, 1, 9, "d:petite_jarre"); v.pose(4, 1, 10, "d:tapis_kilim"); v.pose(5, 1, 10, "d:tapis_kilim"); v.pose(4, 1, 9, "d:tapis_kilim"); v.pose(5, 1, 9, "d:tapis_kilim")
    v.entree(8, 11)


def _tente_bache(v):
    """Tente de toile kaki, plus petite, ouverte sous un auvent bleu ; on y a dormi récemment."""
    _voile(v, 2, 1, _hauteurs(12, 8, 1.5, 4.0, 3.0, (3, 8), .8, .8), KAKI, KAKI + "_dalle")
    for x in (3, 6, 9, 12):
        v.boite(x, 1, 8, x, 2, 8, MAT_)
    for x in (5, 10):
        v.boite(x, 1, 5, x, 3, 5, MAT_)
    _dessous(v, 3, 2, 12, 7, ["d:tapis_kilim", None, "d:tapis_berbere"])
    for x in range(3, 13):
        v.pose(x, 3, 9, "d:auvent_toile_bleue[facing=south]")
    _mettre(v, [(4, 3, "banquette_orientale", "south"), (6, 4, "d:coussin", ""), (7, 6, "d:jarre[taille=petit]", ""), (9, 3, "c:t2_coffre_bois", "south"), (11, 4, "c:t1_tas_vetements", "west"),
                (3, 6, "c:t2_sac_randonnee", "east"), (8, 4, "d:lampe_orientale_sol", "")])
    v.entree(8, 11)


@batiment("oasis_tente", "petit", (17, 7, 12), niveau=1, zones=(), variantes=2, note="tente nomade basse et longue ; option genre : noire (poil de chèvre) ou bache (toile)")
def oasis_tente(v, alea, o):
    v.boite(0, 0, 0, 16, 0, 11, "")
    v.notes["garnir"] = False
    (_tente_noire if (o.get("genre") or ["noire", "bache"][int(alea.integers(2))]) == "noire" else _tente_bache)(v)


@batiment("oasis_tente_abattue", "petit", (16, 7, 13), niveau=1, zones=(), unique=True, note="tente tombée : la toile a pris la forme de ce qu'elle recouvre, un seul mât tient encore")
def oasis_tente_abattue(v, alea, o):
    v.boite(0, 0, 0, 15, 0, 12, "")
    v.notes["garnir"] = False
    n = champ(v, ech=3.2)
    h = []
    for j in range(9):
        l = []
        for i in range(12):
            d = math.hypot((i - 5.5) / 6.4, (j - 4.2) / 4.6)
            t = 1.25 * (1 - d) + .55 * n[j + 1, i + 2] + 1.7 * max(0, 1 - math.hypot(i - 3, j - 4) / 2.6)
            l.append(0 if d > 1.02 - .16 * n[j + 1, i + 2] else max(.5, round(min(t, 2.5) * 2) / 2))
        h.append(l)
    for j in range(9):
        for i in range(12):
            t = h[j][i]
            for y in range(1, int(t) + 1):
                v.pose(2 + i, y, 1 + j, KAKI)
            if t % 1:
                v.pose(2 + i, int(t) + 1, 1 + j, KAKI + "_dalle[type=bottom]")
    v.boite(5, int(h[4][3]) + 1, 5, 5, 4, 5, MAT_)
    for x, z, k in ((1, 6, "d:tapis_berbere"), (1, 7, "d:tapis_berbere"), (2, 10, "d:tapis_kilim"), (3, 10, "d:tapis_kilim"), (14, 4, "d:tapis_kilim"), (14, 3, "d:tapis_kilim"),
                    (0, 4, "d:jarre[taille=moyen]"), (13, 10, "d:petite_jarre"), (15, 7, "d:coussin_rouge")):
        if v.libre(x, 1, z):
            v.pose(x, 1, z, k)
    v.conteneur(14, 1, 6, "t1_valise_ouverte", "west") if v.libre(14, 1, 6) else None
    v.conteneur(6, 1, 11, "t2_valises_anciennes", "south")
    v.entree(9, 12)


@batiment("oasis_camion", "petit", (26, 8, 20), niveau=2, zones=(), cave=1, unique=True, note="camion militaire avalé par une dune, le nez dans le sable ; derrière, un creux à l'abri des regards")
def oasis_camion(v, alea, o):
    v.boite(0, 0, 0, 25, 0, 19, "")
    v.notes["garnir"] = False
    x0, z0 = 9, 8                                                      # nez à l'ouest, sept blocs de long, l'essieu avant enterré
    poser_grand(v, x0, 1, z0, "camion_militaire_abime", "west")
    v.boite(x0, 0, z0, x0 + 6, 0, z0 + 2, "sand")
    n = champ(v, ech=5)
    h = np.zeros((v.p, v.l))
    for z in range(v.p):
        for x in range(v.l):
            r = math.hypot((x - 9.0) / (8.6 if x < 9 else 9.0), (z - 8.0) / (7.4 if z < 8 else 5.8))
            t = 3.0 * max(0, 1 - r ** 1.7)                            # le dos de la dune : tout le capot et le flanc nord sont pris
            if z == z0 + 3:
                t = min(t, 2.0 - .24 * max(0, x - x0))                # au sud, le sable descend le long de la cabine
            t = max(t, 2.1 * max(0, 1 - math.hypot((x - 18.0) / 6.4, (z - 15.2) / 3.4) ** 1.6))       # une corne au sud cache l'arrière
            t *= min(1, max(0, (math.hypot((x - 18.0) / 3.4, (z - 9.4) / 3.2) - .75) * 2.2))         # creux derrière la ridelle
            h[z, x] = max(0, t + .15 * n[z, x] * min(1, t))
    butte(v, h, 1, "sand", "sand", "d:couche_sable")
    # l'arrière : on a creusé, glissé des planches, puis tout laissé
    for x, z in ((16, 8), (17, 8), (16, 9), (17, 9), (18, 9), (16, 10), (17, 10), (18, 8), (19, 8), (18, 10)):
        v.pose(x, 0, z, "d:sable_tasse")
    v.conteneur(17, 1, 11, "t4_caisse_bois_longue", "north") if v.libre(17, 1, 11) else None
    v.conteneur(16, 1, 7, "t2_caisse_outils", "south") if v.libre(16, 1, 7) else None
    v.entree(20, 6, "north")


@batiment("oasis_tombe", "petit", (11, 5, 9), niveau=1, zones=(), unique=True, note="tombe de pierres sur la butte, face à l'eau : une pierre dressée, un sac, une lanterne qui brûle encore")
def oasis_tombe(v, alea, o):
    v.boite(0, 0, 0, 10, 0, 8, "")
    v.notes["garnir"] = False
    for x in range(2, 8):                                             # le tertre : pierres sèches ramassées autour, tête à l'ouest
        for z in (3, 4, 5):
            v.pose(x, 0, z, "cobblestone")
            v.pose(x, 1, z, "brown_concrete" if z == 4 and 2 < x < 7 else "cobblestone_stairs[facing=%s,half=bottom]" % ("south" if z == 3 else "north" if z == 5 else "east" if x == 2 else "west"))
    v.pose(4, 1, 5, "cobblestone_slab[type=bottom]"); v.pose(6, 1, 3, "cobblestone_slab[type=bottom]")
    v.boite(3, 2, 4, 3, 3, 4, "cobblestone_wall")
    v.pose(5, 2, 4, "cobblestone_slab[type=bottom]"); v.pose(6, 2, 4, "d:rocher[taille=petit]")
    for x, z, t in ((1, 3, "grand"), (1, 5, "moyen"), (8, 3, "moyen"), (4, 6, "petit"), (7, 6, "moyen"), (5, 2, "petit"), (3, 2, "moyen"), (6, 7, "petit")):
        v.pose(x, 1, z, "d:rocher[taille=%s]" % t)
    v.pose(9, 1, 5, "d:lanterne_fer[pose=sol,facing=south]"); v.pose(9, 1, 3, "potted_dead_bush")
    v.conteneur(3, 1, 7, "t2_sac_randonnee", "north")
    v.entree(9, 7)
