"""Aides des gares : quai (bord, bande jaune, bancs, lampadaires, panneaux), marquise, tour à horloge, repère du quai.

Repère d'une gare : le quai est au NORD du volume (bord à la ligne z = v.bord, la voie est de l'autre côté), la ville au SUD. y = 0 : dessus du quai et plancher du hall (on marche à y = 1) ;
la place devant est un bloc plus bas (on marche à y = 0). L'équipe des routes aplanit le terrain et pose la voie : une gare ne touche jamais à ce qui est au nord du bord."""
import sys
from pathlib import Path

ICI = Path(__file__).resolve().parent
for _p in (str(ICI), str(ICI.parent)):
    if _p not in sys.path:
        sys.path.insert(0, _p)
from _ville import *  # noqa: E402,F401,F403

QUAI = 7                                                             # profondeur du quai
PAVE = "d:couche_trottoir[niveau=8]"
SAC = ("t1_valise_ouverte", "t2_valises_anciennes", "t2_sac_randonnee", "t2_sacoche", "t1_sacs_poubelle")


def mur_quai(v, x0, x1, z, bas=-3, mur="stone_bricks"):
    """Dessus et mur du quai, de x0 à x1, bord à la ligne z."""
    v.boite(x0, bas, z, x1, -1, z, mur)
    v.boite(x0, bas, z + 1, x1, -1, z + QUAI - 1, "stone")
    v.boite(x0, 0, z, x1, 0, z, "smooth_stone")
    v.boite(x0, 0, z + 1, x1, 0, z + QUAI - 1, PAVE)
    v.vide(x0, 1, z, x1, 4, z + QUAI - 1)


def quai(v, z, centre, jaune=40, garde="d:balustrade_fer", noms=(-62, -30, 30, 62), bati=(0, 0), alea=None, lampes=True, bancs=True):
    """Quai complet sur toute la longueur du volume ; bati = (x0, x1) du bâtiment, où il n'y a pas de clôture."""
    L = v.l
    mur_quai(v, 3, L - 4, z)
    for e, f in ((0, "east"), (1, "west")):                           # rampes en marches aux deux bouts
        for k in range(3):
            x = 2 - k if e == 0 else L - 3 + k
            v.boite(x, -3, z, x, -1 - k, z + QUAI - 1, "stone_bricks")
            v.vide(x, -k, z, x, 3, z + QUAI - 1)
            for q in range(z + 1, z + QUAI - 1):
                v.pose(x, -k, q, avec("stone_brick_stairs", facing=f, half="bottom"))
            for q in (z, z + QUAI - 1):
                v.pose(x, -k, q, "stone_bricks")
    v.boite(centre - jaune, 0, z + 1, centre + jaune, 0, z + 1, "d:marquage_jaune")
    for x in range(3, L - 3):
        if not bati[0] - 1 <= x <= bati[1] + 1:
            v.pose(x, 1, z + QUAI - 1, garde)
    if lampes:
        for x in range(centre % 24, L - 3, 24):
            if x > 5 and not bati[0] - 3 <= x <= bati[1] + 3:
                v.pose(x, 1, z + QUAI - 2, "u:lampadaire_pied[facing=north]")
                v.pose(x, 2, z + QUAI - 2, "u:lampadaire_mat[facing=north]")
                v.pose(x, 3, z + QUAI - 2, "u:lampadaire_mat[facing=north]")
                v.pose(x, 4, z + QUAI - 2, "u:lampadaire_tete%s[facing=north]" % ("_allumee" if v.alea.random() < 0.6 else ""))
    if bancs:
        for x in range(centre % 24 + 10, L - 6, 24):
            if not bati[0] - 3 <= x <= bati[1] + 3:
                for k in (0, 1):
                    v.pose(x + k, 1, z + QUAI - 2, "d:banc_parc%s[facing=north]" % ("_casse" if v.alea.random() < 0.15 else ""))
                if v.alea.random() < 0.6:
                    v.meuble(x + 3, 1, z + QUAI - 2, "poubelle_ville", "north")
    for d in noms:                                                   # plaques au nom de la gare, sur deux poteaux
        x = centre + d
        if 4 < x < L - 5 and not bati[0] - 2 <= x <= bati[1] + 2:
            for y in (1, 2):
                v.pose(x, y, z + QUAI - 1, "iron_bars")
            v.pose(x, 3, z + QUAI - 1, "u:tableau_gare[facing=north,genre=nom]")
    v.entree(centre - 60, z + 3, "south", 1, principale=False)
    v.entree(centre + 60, z + 3, "south", 1, principale=False)


def marquise(v, x0, x1, z0, z1, y, poteaux=6, fer="d:tole_grise", verre="glass", casse=0.08, bord="d:tole_grise_dalle[type=bottom]"):
    """Marquise de fer et de verre accrochée à la façade (z1) et portée par des poteaux fins près du bord (z0)."""
    for x in range(x0, x1 + 1):
        travee = (x - x0) % poteaux == 0 or x == x1
        for z in range(z0, z1 + 1):
            if travee or z in (z0, z1):
                v.pose(x, y, z, fer if travee and z not in (z0,) else bord if z == z0 else fer)
            elif v.alea.random() > casse:
                v.pose(x, y, z, verre)
        if travee:
            for k in range(1, y):
                v.pose(x, k, z0 + 1, "d:garde_corps" if False else "iron_bars" if k < y - 1 else "d:treillis_acier")
        v.pose(x, y - 1, z0, "d:guirlande" if False else "air") if v.lire(x, y - 1, z0) == 0 else None


def cadran(v, x, y, z, face="south"):
    """Horloge de tour de 5 x 5 : cadran blanc cerclé de sombre, aiguilles."""
    dx = 1 if face in ("south", "north") else 0
    dz = 1 - dx
    s = 1 if face in ("south", "west") else -1
    for i in range(-2, 3):
        for j in range(-2, 3):
            if abs(i) == 2 and abs(j) == 2:
                continue
            e = "polished_blackstone" if max(abs(i), abs(j)) == 2 else "white_concrete"
            if (i == 0 and j in (0, 1)) or (i == s and j == 0):
                e = "black_concrete"
            v.pose(x + dx * i, y + j, z + dz * i, e)


def perron(v, x0, x1, z, marches=1, bloc="stone_brick_stairs", dalle="smooth_stone"):
    """Marches devant une porte de façade : la place est un bloc plus bas que le hall."""
    for x in range(x0, x1 + 1):
        v.pose(x, 0, z, avec(bloc, facing="north", half="bottom"))
        v.pose(x, -1, z, dalle)
    for x in (x0 - 1, x1 + 1):
        v.pose(x, 0, z, "stone_bricks")
        v.pose(x, 1, z, "stone_brick_wall")
        v.pose(x, -1, z, dalle)


def parvis(v, x0, x1, z0, z1, sol=None):
    """Place devant la gare (y = -1), à la charge du volume seulement au pied du bâtiment."""
    v.boite(x0, -1, z0, x1, -1, z1, sol or "d:couche_pave[niveau=8]")
    v.boite(x0, -2, z0, x1, -2, z1, "gravel")
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            for y in range(0, 6):
                if v.lire(x, y, z) == 0:
                    v.pose(x, y, z, "air")


def bagages(v, pts, z):
    for i, x in enumerate(pts):
        v.conteneur(x, 1, z, SAC[int(v.alea.integers(len(SAC)))], "north" if v.alea.random() < 0.5 else "south")
