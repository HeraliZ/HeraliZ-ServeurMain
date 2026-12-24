"""Remparts de Mirage : porte monumentale (la rue passe dessous), courtine de 12, tour carrée, pan écroulé. Fondations profondes : le terrain et la rue restent tels quels (« pilotis »)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import _desert as D  # noqa: E402
from _desert import LAMPE, SABLE  # noqa: E402,F401
from _degats import tas  # noqa: E402
from registre import batiment  # noqa: E402

M = SABLE
PS, DAL = "d:pierre_sable", "d:pierre_sable_dalle[type=bottom]"
BAS = -8


def _merlons(v, cases, y):
    for i, (x, z) in enumerate(cases):
        v.pose(x, y, z, M.mur)
        if i % 3 != 2:
            v.pose(x, y + 1, z, M.mur)
            v.pose(x, y + 2, z, DAL)


@batiment("desert_porte_ville", "desert", (28, 25, 14), niveau=3, zones=("mirage",), cave=8, variantes=1, unique=True, note="porte de la ville : grand arc brisé au-dessus de la rue (passage de 12), deux tours, chambre haute")
def desert_porte_ville(v, alea, o):
    v.notes["sol"] = "pilotis"
    mur = M.mur
    # deux tours carrées de 8 x 12, passage de 12 entre elles (la rue n'est pas touchée)
    for x0 in (0, 20):
        v.boite(x0, BAS, 1, x0 + 7, 0, 12, PS)
        v.boite(x0, 1, 1, x0 + 7, 3, 12, PS)
        v.boite(x0, 4, 1, x0 + 7, 16, 12, mur)
        for y in (0, 5, 10):
            v.boite(x0 + 1, y, 2, x0 + 6, y, 11, "d:dallage_sable" if y == 0 else "d:bois_palmier")
            v.vide(x0 + 1, y + 1, 2, x0 + 6, y + 4, 11)
        v.boite(x0 + 1, 15, 2, x0 + 6, 15, 11, "d:bois_palmier")
        v.boite(x0, 16, 1, x0 + 7, 16, 12, "d:dallage_sable")
        v.vide(x0 + 1, 11, 2, x0 + 6, 14, 11)
        for y in (5, 10):
            for x in range(x0, x0 + 8):
                for z in (1, 12):
                    v.pose(x, y, z, "d:pierre_sable_frise")
            for z in range(1, 13):
                for x in (x0, x0 + 7):
                    v.pose(x, y, z, "d:pierre_sable_frise")
        for y in (7, 12):
            for z, f in ((1, "north"), (12, "south")):
                for x in (x0 + 2, x0 + 5):
                    D.fenetre(v, x, y, z, f, "moucharabieh" if y == 12 else "claustra", 2)
            x = x0 if x0 == 0 else x0 + 7
            for z in (4, 9):
                D.fenetre(v, x, y, z, "west" if x0 == 0 else "east", "claustra", 2)
        l = [(x, 0) for x in range(x0 - 0, x0 + 8)] + [(x0 + 7, z) for z in range(1, 13)] + [(x, 13) for x in range(x0 + 7, x0 - 1, -1)] + [(x0, z) for z in range(12, 0, -1)]
        for x in range(x0, x0 + 8):
            for z in (0, 13):
                v.pose(x, 16, z, PS)
                v.pose(x, 15, z, "d:pierre_sable_escalier[facing=%s,half=top]" % ("south" if z == 0 else "north"))
        _merlons(v, [c for c in l if c[1] in (0, 13) or c[0] in (x0, x0 + 7)], 17)
    # escaliers intérieurs de la tour ouest
    v.volee(1, 1, 3, "south", 5, M.esc, sous=PS)
    v.volee(6, 6, 10, "north", 5, "d:bois_palmier_escalier", sous="d:bois_palmier")
    v.volee(1, 11, 3, "south", 6, "d:bois_palmier_escalier", sous="d:bois_palmier")
    v.volee(26, 1, 3, "south", 5, M.esc, sous=PS)
    v.volee(21, 6, 10, "north", 5, "d:bois_palmier_escalier", sous="d:bois_palmier")
    # portes des tours, sous l'arche
    for x, f in ((7, "east"), (20, "west")):
        v.vide(x, 1, 10, x, 2, 10)
        v.porte(x, 1, 10, "d:porte_cloutee_sombre", f)
    # arche : 12 de large, 9 de haut sous la clef
    for z in range(3, 11):
        for a, b, y in ((8, 19, 6), (9, 18, 7), (10, 17, 8), (12, 15, 9)):
            for x in range(8, 20):
                if not a <= x <= b:
                    v.pose(x, y, z, PS if z in (3, 10) else mur)
        v.boite(8, 10, z, 19, 10, z, PS if z in (3, 10) else "d:bois_palmier")
        for x, y, f in ((8, 6, "west"), (19, 6, "east"), (9, 7, "west"), (18, 7, "east"), (10, 8, "west"), (17, 8, "east"), (11, 8, "west"), (16, 8, "east")):
            v.pose(x, y, z, "d:pierre_sable_escalier[facing=%s,half=top]" % f)
        for x, f in ((11, "west"), (16, "east")):
            v.pose(x, 9, z, PS); v.pose(x, 8, z, "d:pierre_sable_escalier[facing=%s,half=top]" % f)
    v.boite(8, 9, 3, 10, 9, 10, mur); v.boite(17, 9, 3, 19, 9, 10, mur)
    # chambre haute au-dessus de l'arche
    v.boite(8, 11, 3, 19, 15, 10, mur)
    v.vide(8, 11, 4, 19, 14, 9)
    v.boite(8, 15, 4, 19, 15, 9, "d:bois_palmier")
    v.boite(8, 16, 3, 19, 16, 10, "d:dallage_sable")
    for x in (7, 20):
        v.vide(x, 11, 6, x, 12, 6)
        v.vide(x, 17, 5, x, 18, 7)
    for z, f in ((3, "north"), (10, "south")):
        for x in (10, 13, 14, 17):
            D.fenetre(v, x, 12, z, f, "moucharabieh", 2)
        v.boite(9, 11, z, 18, 11, z, "d:pierre_sable_frise")
    v.boite(10, 10, 10, 17, 10, 10, "d:zellige_bleu"); v.boite(10, 10, 3, 17, 10, 3, "d:zellige_bleu")
    _merlons(v, [(x, 10) for x in range(8, 20)], 17); _merlons(v, [(x, 3) for x in range(8, 20)], 17)
    # vantaux ouverts contre les tours, lanternes
    for x in (8, 19):
        v.boite(x, 1, 5, x, 5, 8, "dark_oak_planks")
    for x in (3, 24):
        v.pose(x, 4, 13, "d:lanterne_orientale_murale[facing=south]")
    # corps de garde
    v.meuble(3, 1, 3, "ratelier_vide", "south"); v.conteneur(5, 1, 3, "t3_caisse_douane", "south"); v.meuble(4, 1, 10, "bureau_metal", "north"); v.meuble(23, 1, 4, "lit_superpose_bois", "south"); v.conteneur(21, 1, 3, "t3_casier_police", "south")
    v.meuble(23, 1, 10, "table_renversee", "south"); v.conteneur(3, 6, 3, "t3_sac_tactique", "south"); v.meuble(24, 6, 3, "etagere_archives_vide", "south"); v.conteneur(12, 11, 5, "t3_caisse_cartouches", "south"); v.meuble(14, 11, 8, "sacs_sable", "north")
    v.conteneur(4, 17, 6, "t4_sac_a_dos", "south")
    for x in (3, 24):
        for y in (4, 9, 14):
            v.pose(x, y, 6, "d:lanterne_orientale[pose=plafond]")
    v.pose(13, 14, 6, "d:lanterne_orientale[pose=plafond]")
    D.user(v, 0, 4, 0, 27, 16, 13, M, 0.07)
    v.entree(8, 10, "south"); v.entree(19, 10, "south")
    v.notes["passage"] = [8, 19]


def _courtine(v, l, h=8, casse=None):
    """Courtine de l de long (est-ouest), 4 d'épaisseur (z 1 à 4), façade au sud ; casse(x) : hauteur restante."""
    for x in range(l):
        t = casse(x) if casse else h
        v.boite(x, BAS, 1, x, 0, 4, PS)
        v.boite(x, 1, 1, x, min(2, t), 4, PS)
        if t > 2:
            v.boite(x, 3, 1, x, t, 4, M.mur)
        if t >= h:
            v.pose(x, h - 1, 4, "d:pierre_sable_frise")
            v.boite(x, h, 1, x, h, 4, "d:dallage_sable")
    if not casse:
        for x in range(l):
            v.boite(x, BAS, 5, x, 0, 5, PS)
            v.pose(x, 1, 5, "d:pierre_sable_escalier[facing=north,half=bottom]")
        _merlons(v, [(x, 4) for x in range(l)], h + 1)
        for x in range(l):
            v.pose(x, h + 1, 1, M.muret)
        for x in range(2, l, 4):
            v.pose(x, 4, 5, "air") if v.lire(x, 4, 5) else None


@batiment("desert_rempart", "desert", (12, 13, 7), niveau=2, zones=("mirage",), cave=8, variantes=2, note="courtine de 12 blocs, chemin de ronde à 8 de haut, façade au sud ; se met bout à bout")
def desert_rempart(v, alea, o):
    v.notes["sol"] = "pilotis"
    _courtine(v, 12)
    D.user(v, 0, 3, 1, 11, 8, 4, M, 0.12)
    v.entree(6, 6)
    v.notes["muet"] = True


@batiment("desert_rempart_ruine", "desert", (12, 13, 9), niveau=1, zones=("mirage",), cave=8, variantes=4, note="courtine écroulée de 12 blocs : profil en dents, gravats au pied")
def desert_rempart_ruine(v, alea, o):
    import math
    v.notes["sol"] = "pilotis"
    p, q = float(alea.random() * 6.28), float(alea.random() * 6.28)
    cote = o.get("cote", int(alea.integers(3)))                       # 0 : creux au milieu ; 1 : descend vers l'est ; 2 : vers l'ouest
    def casse(x):
        u = x / 11
        b = abs(u - .5) * 14 - 1 if cote == 0 else (1 - u) * 9 if cote == 1 else u * 9
        return int(max(0, min(7, b + 1.1 * math.sin(x * 1.3 + p) + .8 * math.sin(x * 2.9 + q))))
    _courtine(v, 12, 8, casse)
    for x in range(12):
        t = casse(x)
        for z in range(1, 5):
            if t > 1 and alea.random() < 0.35:
                v.pose(x, t, z, "air")
    c = 6 if cote == 0 else 9 if cote == 1 else 2
    tas(v, c, 1, 6, 3.2, 1.8, M.mur)
    tas(v, c - 2 if c > 3 else c + 3, 1, 0, 2.2, 1.0, M.mur)
    D.user(v, 0, 1, 1, 11, 8, 4, M, 0.2)
    v.entree(6, 8)


@batiment("desert_rempart_tour", "desert", (11, 19, 11), niveau=3, zones=("mirage",), cave=8, variantes=2, note="tour carrée de rempart, trois niveaux, reliée aux chemins de ronde à 8 de haut")
def desert_rempart_tour(v, alea, o):
    v.notes["sol"] = "pilotis"
    mur = M.mur
    v.boite(1, BAS, 1, 9, 2, 9, PS)
    v.murs(0, BAS, 0, 10, 1, 10, PS)
    for k in range(11):
        for x, z, f in ((k, 0, "south"), (k, 10, "north"), (0, k, "east"), (10, k, "west")):
            v.pose(x, 1, z, "d:pierre_sable_escalier[facing=%s,half=bottom]" % f)
    v.boite(1, 3, 1, 9, 12, 9, mur)
    for y, s in ((0, "d:dallage_sable"), (4, "d:bois_palmier"), (8, "d:bois_palmier"), (12, "d:dallage_sable")):
        v.boite(2, y, 2, 8, y, 8, s)
        if y < 12:
            v.vide(2, y + 1, 2, 8, y + 3, 8)
    v.murs(1, 8, 1, 9, 8, 9, "d:pierre_sable_frise")
    v.boite(1, 12, 1, 9, 12, 9, PS); v.boite(2, 12, 2, 8, 12, 8, "d:dallage_sable")
    v.volee(3, 1, 8, "east", 4, M.esc, sous=PS)
    v.volee(7, 5, 2, "west", 4, "d:bois_palmier_escalier", sous="d:bois_palmier")
    v.volee(3, 9, 8, "east", 4, "d:bois_palmier_escalier", sous="d:bois_palmier")
    _merlons(v, [(x, 1) for x in range(1, 10)] + [(9, z) for z in range(2, 10)] + [(x, 9) for x in range(8, 0, -1)] + [(1, z) for z in range(8, 1, -1)], 13)
    for y in (6, 10):
        D.fenetre(v, 5, y, 9, "south", "claustra", 1); D.fenetre(v, 5, y, 1, "north", "claustra", 1)
        if y == 6:
            D.fenetre(v, 1, y, 5, "west", "claustra", 1); D.fenetre(v, 9, y, 5, "east", "claustra", 1)
    for x, f in ((1, "west"), (9, "east")):                            # vers les chemins de ronde (z 3 à 5 pour une courtine posée à z + 2)
        v.vide(x, 9, 4, x, 10, 4)
    v.vide(5, 1, 0, 5, 2, 1); v.porte(5, 1, 1, "d:porte_cloutee_sombre", "north")
    v.pose(5, 0, 0, PS)
    v.conteneur(7, 1, 3, "t3_caisse_cartouches", "west"); v.meuble(2, 1, 4, "etagere_archives_vide", "east"); v.meuble(3, 5, 6, "table_cuisine", "south"); v.conteneur(8, 5, 6, "t3_housse_fusil", "west"); v.conteneur(7, 13, 3, "t4_sacs_sable", "south")
    for y in (3, 7, 11):
        v.pose(5, y, 5, "d:lanterne_orientale[pose=plafond]")
    D.user(v, 0, 3, 0, 10, 12, 10, M, 0.1)
    v.entree(5, 0, "north")
