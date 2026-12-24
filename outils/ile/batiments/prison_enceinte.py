"""Prison : l'enceinte. Mur de béton à chemin de ronde, zone interdite de gravier, grillage intérieur ; modules droit, court, à escalier, brèche ; mirador d'angle.
Repère des murs : l'EXTÉRIEUR est au SUD. z 0 : grillage intérieur ; z 1 à 7 : zone interdite ; z 8 à 12 : mur. On marche en haut sur la dalle y = RONDE."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _prison import *  # noqa: F401,F403,E402
from registre import batiment  # noqa: E402

RONDE = 6


def pan(v, x0, x1):
    """Un pan de mur d'ouest en est : soubassement, corps, chemin de ronde, parapet, barbelés ; bande de gravier et grillage."""
    v.boite(x0, -3, 9, x1, 1, 11, PIERRE)
    v.boite(x0, 2, 9, x1, RONDE - 1, 11, BET)
    v.boite(x0, RONDE, 8, x1, RONDE, 12, LISSE)                          # dalle du chemin de ronde, en débord des deux côtés
    v.boite(x0, RONDE + 1, 12, x1, RONDE + 1, 12, BET); v.boite(x0, RONDE + 2, 12, x1, RONDE + 2, 12, sl(BETD))
    for x in range(x0, x1 + 1):
        garde(v, x, RONDE + 1, 8, "n")
        if x % 7 == 3:                                                   # contreforts dehors et dedans
            v.boite(x, -3, 12, x, 1, 12, PIERRE); v.boite(x, 2, 12, x, RONDE - 1, 12, BET); v.boite(x, 1, 8, x, RONDE - 1, 8, BET)
            v.pose(x, RONDE + 2, 12, BET)
        elif x % 2 == 0:
            v.pose(x, RONDE + 3, 12, 0)
        if x % 7 == 3:
            v.pose(x, RONDE + 3, 12, "u:barbeles[facing=south]")
        v.pose(x, 0, 0, LISSE); v.boite(x, 1, 0, x, 2, 0, "d:grillage"); v.pose(x, 3, 0, "d:grillage_haut")
        for z in range(1, 8):
            v.pose(x, 0, z, "gravel")


@batiment("prison_mur_droit", "militaire", (28, 12, 14), niveau=3, zones=("prison",), cave=4, variantes=4, note="28 m d'enceinte : mur à chemin de ronde, zone interdite, grillage")
def prison_mur_droit(v, alea, o):
    pan(v, 0, 27)
    k = int(alea.integers(0, 4))
    if k != 3:
        v.pose((6, 13, 20)[k], RONDE + 1, 10, "d:projecteur[facing=%s,pose=sol]" % ("south", "north", "south")[k])
    if k == 1:
        v.conteneur(21, RONDE + 1, 9, "t3_caisse_police", "south")
    if k == 2:
        v.meuble(9, RONDE + 1, 11, "sacs_sable", "south"); v.meuble(10, RONDE + 1, 11, "sacs_sable", "south"); v.meuble(11, RONDE + 1, 11, "sacs_sable", "south")
    v.usure(0, 2, 9, 27, RONDE - 1, 12, BET, LISSE, 0.05)
    v.entree(14, 2, "north", 1, False); v.entree(1, 10, "west", RONDE + 1, False)


@batiment("prison_mur_court", "militaire", (14, 12, 14), niveau=3, zones=("prison",), cave=4, variantes=3, note="14 m d'enceinte")
def prison_mur_court(v, alea, o):
    pan(v, 0, 13)
    v.entree(7, 2, "north", 1, False); v.entree(1, 10, "west", RONDE + 1, False)


@batiment("prison_mur_escalier", "militaire", (14, 12, 14), niveau=3, zones=("prison",), cave=4, variantes=2, note="14 m d'enceinte avec l'escalier du chemin de ronde et un portillon dans le grillage")
def prison_mur_escalier(v, alea, o):
    pan(v, 0, 13)
    for n in range(RONDE):                                               # escalier de béton contre le mur, vers l'est, 2 de large
        for z in (6, 7):
            v.pose(2 + n, 1 + n, z, st(BETE, "e"))
            if n:
                v.boite(2 + n, 1, z, 2 + n, n, z, BET)
        garde(v, 2 + n, 2 + n, 6, "n")
    x = 2 + RONDE
    v.boite(x, RONDE, 6, x + 1, RONDE, 7, LISSE); v.boite(x, 1, 6, x + 1, RONDE - 1, 7, BET)
    garde(v, x, RONDE + 1, 6, "n"); garde(v, x + 1, RONDE + 1, 6, "ne"); garde(v, x + 1, RONDE + 1, 7, "e")
    v.pose(x, RONDE + 1, 8, "air"); v.pose(x + 1, RONDE + 1, 8, "air")
    v.vide(5, 1, 0, 5, 2, 0); v.porte(5, 1, 0, "d:porte_grille", "south", "right", True)
    v.entree(5, 0, "north", 1, True)


@batiment("prison_mur_breche", "militaire", (28, 14, 22), niveau=3, zones=("prison",), cave=4, variantes=2, note="enceinte éventrée : un pan de mur s'est couché, on passe entre les blocs")
def prison_mur_breche(v, alea, o):
    pan(v, 0, 27)
    c = 14
    b = bruit(v, (v.h + 4, v.p, v.l), 2.4)
    for x in range(4, 25):
        for z in range(7, 13):
            for y in range(1, 11):
                if abs(x - c) + b[y, z, x] * 0.9 < 2.2 + (y - 1) * 0.72 and v.lire(x, y, z) > 1:
                    v.pose(x, y, z, 0)
    for x in range(10, 19):                                              # grillage couché
        for y in (1, 2, 3):
            v.pose(x, y, 0, 0)
    n = bruit(v, (v.p, v.l), 2.6)                                        # éboulis des deux côtés, blocs de béton ; un passage au milieu
    for x in range(3, 26):
        for z in range(3, 21):
            h = 2.9 - math.hypot((x - c) / 1.25, (z - 11.5) / 1.35) * 0.62 + n[z, x] * 0.75
            if abs(x - c) < 1.6:
                h = min(h, 1.0)
            if h <= 0.15 or v.lire(x, 1, z) > 1:
                continue
            k = int(h)
            for y in range(1, k + 1):
                if v.lire(x, y, z) in (0, 1):
                    v.pose(x, y, z, BET if n[z, x] > -0.3 else "cobblestone")
            if h - k > 0.35 and v.lire(x, k + 1, z) in (0, 1):
                v.pose(x, k + 1, z, sl(BETD) if n[z, x] > 0 else "cobblestone_slab[type=bottom]")
    meubler(v, 0, 1, 0, "21 17 o t3_sac_tactique ; 6 3 e d:barricade")
    v.entree(c, 21, "south", 1, False); v.entree(c, 1, "north", 1, True); v.entree(1, 10, "west", RONDE + 1, False); v.entree(26, 10, "east", RONDE + 1, False)


@batiment("prison_mirador", "militaire", (19, 27, 19), niveau=4, zones=("prison",), cave=4, variantes=4,
          note="mirador d'angle : tour de béton, trois volées, cabine vitrée en débord ; les deux chemins de ronde y entrent")
def prison_mirador(v, alea, o):
    """Angle SUD-OUEST de l'enceinte : l'extérieur est au sud et à l'ouest. Le mur sud part vers l'est, le mur ouest vers le nord."""
    # ------------------------------------------------------------------ bouts des deux murs, gravier, grillage d'angle
    X0, X1, Z0, Z1 = 4, 12, 6, 14                                        # tour 9 x 9 dehors (dans le repère : mur sud z 9..11, mur ouest x 6..8)
    for x in range(X1 + 1, 19):
        v.boite(x, -3, 9, x, 1, 11, PIERRE); v.boite(x, 2, 9, x, RONDE - 1, 11, BET); v.boite(x, RONDE, 8, x, RONDE, 12, LISSE)
        v.pose(x, RONDE + 1, 12, BET); v.pose(x, RONDE + 2, 12, sl(BETD)); garde(v, x, RONDE + 1, 8, "n")
    for z in range(0, Z0):
        v.boite(6, -3, z, 8, 1, z, PIERRE); v.boite(6, 2, z, 8, RONDE - 1, z, BET); v.boite(5, RONDE, z, 9, RONDE, z, LISSE)
        v.pose(5, RONDE + 1, z, BET); v.pose(5, RONDE + 2, z, sl(BETD)); garde(v, 9, RONDE + 1, z, "e")
    for x in range(9, 19):
        for z in range(0, 8):
            if v.lire(x, 0, z) == 0 and not (x == 17 and z == 0):
                v.pose(x, 0, z, "gravel")
    for x in range(17, 19):
        v.pose(x, 0, 0, LISSE); v.boite(x, 1, 0, x, 2, 0, "d:grillage"); v.pose(x, 3, 0, "d:grillage_haut")
    # ------------------------------------------------------------------ la tour
    v.boite(X0, -3, Z0, X1, 0, Z1, PIERRE); v.murs(X0, 1, Z0, X1, 2, Z1, PIERRE); v.murs(X0, 3, Z0, X1, 15, Z1, BET)
    v.vide(X0 + 1, 1, Z0 + 1, X1 - 1, 15, Z1 - 1); v.boite(X0 + 1, 0, Z0 + 1, X1 - 1, 0, Z1 - 1, SOL)
    for x, z in ((X0, Z0), (X1, Z0), (X0, Z1), (X1, Z1)):                # contreforts d'angle
        sx, sz = (-1 if x == X0 else 1), (-1 if z == Z0 else 1)
        for a, b in ((x + sx, z), (x, z + sz)):
            if v.lire(a, 3, b) == 0:
                v.boite(a, -3, b, a, 11, b, BET); v.boite(a, 1, b, a, 2, b, PIERRE); v.pose(a, 12, b, st(BETE, {(1, 0): "o", (-1, 0): "e", (0, 1): "n", (0, -1): "s"}[(a - x, b - z)]))
    for y in (RONDE, 11):
        v.boite(X0 + 1, y, Z0 + 1, X1 - 1, y, Z1 - 1, LISSE); v.murs(X0, y, Z0, X1, y, Z1, LISSE)
    v.boite(X0, 16, Z0, X1, 16, Z1, LISSE)

    def volee(cases, y0, f):
        """cases : liste de couples de cases (2 de large), une marche par rang ; dégage 3 au-dessus."""
        for n, c2 in enumerate(cases):
            for x, z in c2:
                v.vide(x, y0 + n + 1, z, x, y0 + n + 3, z); v.pose(x, y0 + n, z, st(BETE, f))
    a, b = X0 + 1, Z0 + 1                                                # intérieur x 5..11, z 7..13
    volee([[(a, z), (a + 1, z)] for z in range(b + 6, b, -1)], 1, "n")                    # rez -> y 6, contre le mur ouest, vers le nord
    volee([[(x, b + 5), (x, b + 6)] for x in range(a + 6, a + 1, -1)], RONDE + 1, "o")    # y 6 -> 11, contre le mur sud, vers l'ouest
    volee([[(x, b), (x, b + 1)] for x in range(a + 1, a + 6)], 12, "e")                   # y 11 -> 16, contre le mur nord, vers l'est
    for z in range(b + 2, b + 7):                                        # garde-corps des trémies
        garde(v, a + 2, RONDE + 1, z, "o") if v.lire(a + 2, RONDE + 1, z) == 1 and v.lire(a + 2, RONDE, z) > 1 else None
    for x in range(a + 3, a + 7):
        garde(v, x, 12, b + 4, "s") if v.lire(x, 12, b + 4) == 1 else None
    # portes : cour (est), deux chemins de ronde
    v.vide(X1, 1, Z0 + 1, X1, 2, Z0 + 1); v.porte(X1, 1, Z0 + 1, "b:metal_door", "east", ouverte=True); v.entree(X1 + 1, Z0 + 1, "east")
    for (x, z), f in (((X1, 10), "east"), ((7, Z0), "north")):
        v.vide(x, RONDE + 1, z, x, RONDE + 2, z); v.porte(x, RONDE + 1, z, "b:metal_door", f, ouverte=alea.random() < 0.6)
    for y in (3, 9, 13):                                                 # meurtrières
        for x, z in ((X0, 10), (8, Z1), (X1, 12) if y != 9 else (X0, 8), (6, Z0) if y == 13 else (X0, 12)):
            v.boite(x, y, z, x, y + 1, z, "iron_bars")
    # ------------------------------------------------------------------ cabine en débord, vitrée, balcon, toit à quatre pans
    G = rect(X0 - 2, Z0 - 2, X1 + 2, Z1 + 2)
    g = bord_de(G)
    colonne(v, G - rect(X0, Z0, X1, Z1), 16, 16, LISSE)
    for x, z in bord_de(rect(X0 - 1, Z0 - 1, X1 + 1, Z1 + 1)):
        f = [k for k in FA.values() if (x + VEC[k][0], z + VEC[k][1]) not in rect(X0 - 1, Z0 - 1, X1 + 1, Z1 + 1)]
        v.pose(x, 15, z, st(BETE, OPP[f[0]], "top")) if f and v.lire(x, 15, z) == 0 else None
    I = rect(X0 - 1 + 1, Z0 - 1 + 1, X1, Z1)
    h = bord_de(I)
    colonne(v, I - h, 16, 16, TL)
    colonne(v, h, 17, 17, BET); colonne(v, h, 18, 19, "glass_pane"); colonne(v, I - h, 17, 19, "air")
    for x, z in h:
        if (x in (X0, X1)) and (z in (Z0, Z1)) or (x - 8) % 4 == 0 and z in (Z0, Z1) or (z - 10) % 4 == 0 and x in (X0, X1):
            v.boite(x, 17, z, x, 19, z, BET)
    for x, z in g:
        co = "".join(k for k, f in FA.items() if (x + VEC[f][0], z + VEC[f][1]) not in G)
        garde(v, x, 17, z, co)
    T, i = {(x + p, z + q) for x, z in I for p in (-1, 0, 1) for q in (-1, 0, 1)}, 0
    while T:
        bT = {q for q in T if any((q[0] + p, q[1] + r) not in T for p, r in ((1, 0), (-1, 0), (0, 1), (0, -1)))}
        colonne(v, bT, 20 + i // 2, 20 + i // 2, "deepslate_tile_slab[type=%s]" % ("bottom" if i % 2 == 0 else "top"))
        T, i = T - bT, i + 1
    for x in range(a + 1, a + 6):                                        # trémie de la cabine
        for z in (b, b + 1):
            if v.lire(x, 16, z) > 1 and "escalier" not in v.nom_de(x, 16, z):
                v.pose(x, 16, z, "air")
    volee([[(x, b), (x, b + 1)] for x in range(a + 1, a + 6)], 12, "e")
    v.boite(a + 6, 16, b, a + 6, 16, b + 1, TL); v.boite(a, 16, b, a, 16, b + 1, TL)
    for x in range(a + 1, a + 6):
        garde(v, x, 17, b + 2, "n")
    v.vide(X1, 17, 11, X1, 18, 11); v.porte(X1, 17, 11, "b:door_office", "east", ouverte=True)
    # ------------------------------------------------------------------ dedans et dehors
    p = [("t4_caisses_munitions", "t4_poste_radio"), ("t3_armoire_fusils", "t4_caisse_munitions_bois"), ("t4_table_armurier", "t3_sac_tactique"), ("t5_mitrailleuse_trepied", "t4_caisse_lampes")][int(alea.integers(0, 4))]
    meubler(v, 0, 17, 0, "10 13 n %s ; 5 13 e %s ; 7 13 n chaise_bureau" % p)
    meubler(v, 0, 12, 0, "11 9 o t3_casier_militaire_ouvert ; 11 10 o t3_caisse_police")
    meubler(v, 0, RONDE + 1, 0, "11 8 o casier_militaire ; 10 7 s banc_eglise".replace("10 7 s banc_eglise", "9 7 s d:extincteur_mural"))
    v.pose(8, 19, 10, "c:ampoule_fil"); v.pose(9, 5, 10, "c:ampoule_fil"); v.pose(9, 10, 9, "c:ampoule_fil")
    for x, z, f in ((X0 - 2, Z0 - 2, "west"), (X1 + 2, Z1 + 2, "south"), (X1 + 2, Z0 - 2, "east")):
        v.pose(x, 17, z, "d:projecteur[facing=%s,pose=sol]" % f)
    v.entree(18, 10, "east", RONDE + 1, False); v.entree(7, 0, "north", RONDE + 1, False)
    eclairer(v, "c:lampe_grillagee", 6)
