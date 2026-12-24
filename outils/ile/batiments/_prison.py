"""Aides de la prison : cellules, ailes à coursives, matières communes. S'appuie sur _arctique.py (plans en lettres, meubles en texte, neige non)."""
import sys
from pathlib import Path

ICI = Path(__file__).resolve().parent
for _p in (str(ICI), str(ICI.parent)):
    if _p not in sys.path:
        sys.path.insert(0, _p)
from _arctique import (B, CONT, DROITE, FA, GAUCHE, ID, NOMS, OPP, VEC, Volume, arete, avec, bord_de, bruit, cellule, colonne, eclairer, engin, etage, fermer_pignon,  # noqa: E402,F401
                       garde, habiller, hors_circulation, math, meubler, np, octogone, plein, poser, rect, retrecir, sl, st)

BET, BETE, BETD = "d:beton_banche", "d:beton_banche_escalier", "d:beton_banche_dalle"
HAUT, BAS, SOL = "d:mur_prison", "d:mur_prison_bas", "d:sol_prison"      # enduit beige, soubassement vert, dalles grises
BRIQUE, PIERRE, LISSE = "red_terracotta", "stone_bricks", "smooth_stone"
BAR, TL = "d:barreaux", "d:tole_larmee"
ARD = "deepslate_tile"


def peindre(v, x0, y, z0, x1, y1, z1, bas=1, haut=HAUT, soub=BAS):
    """Murs d'une pièce ou d'un couloir (boîte intérieure) : soubassement vert sur `bas` rangs, beige au-dessus. Ne touche que les blocs pleins qui bordent la pièce,
    et jamais un mur de façade (dehors, on verrait la peinture)."""
    for yy in range(y, y1 + 1):
        e = soub if yy < y + bas else haut
        for x in range(x0, x1 + 1):
            for z, d in ((z0 - 1, -1), (z1 + 1, 1)):
                if plein(v.lire(x, yy, z)) and v.lire(x, yy, z + d) > 0:
                    v.pose(x, yy, z, e)
        for z in range(z0, z1 + 1):
            for x, d in ((x0 - 1, -1), (x1 + 1, 1)):
                if plein(v.lire(x, yy, z)) and v.lire(x + d, yy, z) > 0:
                    v.pose(x, yy, z, e)


def repere(face, x0, z0):
    """Repère d'une cellule : u le long du couloir (0..2), w en profondeur depuis la grille (0 = contre la grille). (x0, z0) : case u=0, w=0. face : côté du couloir."""
    f = FA.get(face, face)
    a = VEC[OPP[f]]
    r = {"south": (1, 0), "north": (1, 0), "east": (0, 1), "west": (0, 1)}[f]
    return lambda u, w: (x0 + r[0] * u + a[0] * w, z0 + r[1] * u + a[1] * w)


LETTRE = {b: a for a, b in FA.items()}


def meubler_cellule(v, y, face, x0, z0, prof, genre, butin=None, miroir=False):
    """Meubles d'une cellule de 3 x prof. genre : superpose, murale, saccagee, vide, brulee."""
    f = FA.get(face, face)
    q = repere(f, x0, z0)
    U = (lambda u: 2 - u) if miroir else (lambda u: u)
    fond = prof - 1
    vers_lit = {"south": "east", "north": "east", "east": "south", "west": "south"}[f]       # côté des u croissants
    droite = OPP[vers_lit] if not miroir else vers_lit                   # un objet au mur u=2 regarde vers u=0

    def p(u, w, nom, fa, h=0):
        x, z = q(U(u), w)
        if v.lire(x, y + h, z) == 1:
            poser(v, x, y + h, z, nom, LETTRE[fa])
    if genre in ("superpose", "saccagee"):
        x, z = q(U(0), fond - 1)
        engin(v, x, y, z, "lit_superpose", f)
    elif genre == "murale":
        # lit accroché le long du mur u=0 : deux moitiés, regarde vers u=2
        fl = vers_lit if not miroir else OPP[vers_lit]
        a, b = q(U(0), fond), q(U(0), fond - 1)
        g = VEC[GAUCHE[fl]]                                              # la moitié droite est à droite de celui qui regarde
        if (a[0] + g[0], a[1] + g[1]) != b:
            a, b = b, a
        v.pose(a[0], y, a[1], "d:lit_prison[facing=%s,cote=gauche]" % fl); v.pose(b[0], y, b[1], "d:lit_prison[facing=%s,cote=droite]" % fl)
    elif genre == "brulee":
        x, z = q(U(0), fond - 1)
        if v.lire(x, y, z) == 1:
            v.meuble(x, y, z, "matelas_brule", f)
    p(2, fond, "d:toilettes_sales", f if False else droite)
    if genre != "vide":
        p(2, fond - 1, "d:lavabo_sale", droite)
    if genre == "murale":
        p(0, 0, "d:tableau_compteur_jours", OPP[droite], 1)
    if genre == "saccagee":
        p(1, 1, "papiers_au_sol", f)
    if butin:
        for u, w in ((2, 0), (0, 0), (2, 1), (0, 1)):
            x, z = q(U(u), w)
            if v.lire(x, y, z) == 1 and v.lire(x, y + 1, z) == 1:
                v.conteneur(x, y, z, butin, droite if u == 2 else OPP[droite])
                break
