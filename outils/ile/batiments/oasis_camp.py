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
    h = _hauteurs(15, 8, 1.6, 4.2, 3, (4, 10), 1.0, .9, False)
    _voile(v, 3, 2, h, NOIR)
    for x in (4, 8, 12, 16):
        v.boite(x, 1, 9, x, 2, 9, MAT_)
    for x in (7, 13):
        v.boite(x, 1, 6, x, 3, 6, MAT_)
    _dessous(v, 4, 3, 16, 8, ["d:tapis_berbere", "d:tapis_kilim"])
    for x in range(4, 17):
        v.pose(x, 3, 10, "d:auvent_toile_rouge[facing=south]")
    _mettre(v, [(5, 4, "banquette_orientale", "south"), (6, 4, "banquette_orientale", "south"), (9, 6, "table_plateau", "south"), (8, 7, "d:coussin_rouge", ""), (10, 6, "d:coussin_bleu", ""),
                (9, 5, "d:coussin", ""), (12, 4, "rouleaux_tapis", "south"), (15, 4, "c:t2_malle", "south"), (16, 6, "c:t1_etagere_poteries", "west"), (4, 7, "d:jarre[taille=grand]", ""),
                (4, 6, "d:jarre[taille=moyen]", ""), (10, 4, "d:lampe_orientale_sol", ""), (14, 8, "c:nourriture1_sacs_epices", "west")])
    v.pose(18, 1, 10, "d:petite_jarre"); v.pose(2, 1, 9, "d:rocher[taille=petit]")


def _tente_bache(v):
    """Tente de toile kaki, plus petite, un pan relevé ; on y a dormi récemment."""
    h = _hauteurs(12, 8, 1.5, 4.0, 3.0, (3, 8), .8, .8)
    _voile(v, 4, 2, h, KAKI, KAKI + "_dalle")
    for x in (5, 8, 11, 14):
        v.boite(x, 1, 9, x, 2, 9, MAT_)
    for x in (7, 12):
        v.boite(x, 1, 6, x, 3, 6, MAT_)
    _dessous(v, 5, 3, 14, 8, ["d:tapis_kilim", None, "d:tapis_berbere"])
    for x in range(5, 12):
        v.pose(x, 3, 10, "d:auvent_toile_bleue[facing=south]")
    _mettre(v, [(6, 4, "banquette_orientale", "south"), (8, 5, "d:coussin", ""), (9, 7, "d:jarre[taille=petit]", ""), (11, 4, "c:t2_coffre_bois", "south"), (13, 5, "c:t1_tas_vetements", "west"),
                (5, 7, "c:t2_sac_randonnee", "east"), (10, 5, "d:lampe_orientale_sol", "")])


def _tente_abattue(v):
    """Tente tombée : la toile a pris la forme de ce qu'elle recouvre, un seul mât tient encore."""
    n = champ(v, ech=3.2)
    h = []
    for j in range(9):
        l = []
        for i in range(12):
            d = math.hypot((i - 5.5) / 6.4, (j - 4.2) / 4.6)
            t = 1.25 * (1 - d) + .55 * n[j + 2, i + 4] + 1.7 * max(0, 1 - math.hypot(i - 3, j - 4) / 2.6)
            l.append(0 if d > 1.02 - .16 * n[j + 2, i + 4] else max(.5, round(min(t, 2.5) * 2) / 2))
        h.append(l)
    for j in range(9):
        for i in range(12):
            t = h[j][i]
            for y in range(1, int(t) + 1):
                v.pose(4 + i, y, 2 + j, KAKI)
            if t % 1:
                v.pose(4 + i, int(t) + 1, 2 + j, KAKI + "_dalle[type=bottom]")
    v.boite(7, int(h[4][3]) + 1, 6, 7, 4, 6, MAT_)
    for x, z, k in ((3, 7, "d:tapis_berbere"), (3, 8, "d:tapis_berbere"), (4, 11, "d:tapis_kilim"), (5, 11, "d:tapis_kilim"), (16, 5, "d:tapis_kilim"), (16, 4, "d:tapis_kilim"),
                    (2, 5, "d:jarre[taille=moyen]"), (15, 11, "d:petite_jarre"), (17, 8, "d:coussin_rouge")):
        if v.libre(x, 1, z):
            v.pose(x, 1, z, k)
    v.conteneur(16, 1, 7, "t1_valise_ouverte", "west") if v.libre(16, 1, 7) else None
    v.conteneur(8, 1, 12, "t2_valises_anciennes", "south")


@batiment("oasis_tente", "petit", (21, 7, 15), niveau=1, zones=(), variantes=3, note="tente nomade basse et longue ; option genre : noire (poil de chèvre), bache (toile), abattue")
def oasis_tente(v, alea, o):
    genre = o.get("genre") or ["noire", "bache", "abattue"][int(alea.integers(3))]
    v.boite(0, 0, 0, 20, 0, 14, "")
    v.notes["garnir"] = False
    {"noire": _tente_noire, "bache": _tente_bache, "abattue": _tente_abattue}[genre](v)
    v.entree(10, 13)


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
            r = math.hypot((x - 7.6) / (7.6 if x < 7.6 else 10.5), (z - 7.4) / (6.8 if z < 7.4 else 5.6))
            t = 2.9 * max(0, 1 - r ** 1.6)                            # le dos de la dune, contre le vent d'ouest, sur le capot et le flanc nord
            t = max(t, 2.2 * max(0, 1 - math.hypot((x - 17.5) / 6.4, (z - 14.6) / 3.4) ** 1.6))       # une corne au sud cache l'arrière
            t = min(t, 1.1 + .5 * n[z, x]) if x0 - 1 <= x <= x0 + 7 and z == z0 + 3 else t          # le flanc sud se voit encore
            t *= min(1, max(0, (math.hypot((x - 18.0) / 3.4, (z - 9.4) / 3.2) - .75) * 2.2))         # creux derrière la ridelle
            h[z, x] = max(0, t + .22 * n[z, x] * min(1, t))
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
    e = "d:pierre_sable_escalier[facing=%s,half=bottom]"
    for x in range(2, 8):                                             # le tertre : pierres plates montées à sec, tête à l'ouest
        for z in (3, 4, 5):
            v.pose(x, 0, z, "d:pierre_sable")
            v.pose(x, 1, z, "d:pierre_sable" if z == 4 and 2 < x < 7 else e % ("south" if z == 3 else "north" if z == 5 else "east" if x == 2 else "west"))
    v.pose(4, 1, 5, "d:pierre_sable_dalle[type=bottom]"); v.pose(6, 1, 3, "d:pierre_sable_dalle[type=bottom]")
    v.pose(3, 2, 4, "d:pierre_sable_mur"); v.pose(3, 3, 4, "d:pierre_sable_dalle[type=bottom]")
    v.pose(5, 2, 4, "d:pierre_sable_dalle[type=bottom]"); v.pose(6, 2, 4, "d:pierre_sable_dalle[type=bottom]")
    for x, z, t in ((1, 3, "moyen"), (1, 5, "petit"), (8, 3, "petit"), (4, 6, "petit"), (7, 6, "moyen"), (5, 2, "petit")):
        v.pose(x, 1, z, "d:rocher[taille=%s]" % t)
    v.pose(9, 1, 5, "d:lanterne_fer[pose=sol,facing=south]"); v.pose(9, 1, 3, "potted_dead_bush")
    v.conteneur(3, 1, 7, "t2_sac_randonnee", "north")
    v.entree(9, 7)
