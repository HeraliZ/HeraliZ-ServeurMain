"""Vertigny, les tours blessées : chantier abandonné et sa grue, tour coupée en deux et son sommet tombé, immeuble éventré par un arbre géant, immeuble couché contre son voisin."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from vertigny_aides import *  # noqa: E402,F401,F403
from vertigny_aides import _disque  # noqa: E402,F401
from diagonales import cable, croix, poutre, treillis  # noqa: E402,F401

JAUNE, BRUT, DALLE = "yellow_terracotta", "d:beton_banche", "d:beton_piste"


# ------------------------------------------------------------------------------------------------ grues
DROIT, PLAT = "d:poutre_pente_jaune[bout=non,facing=east,pente=droite]", "d:poutre_pente_jaune[bout=non,facing=%s,pente=plate]"


def mat(v, x, z, y0, y1, repos=8):
    """Mât de grue 3 x 3 à claire-voie : quatre montants fins, zigzag de barres lisses sur les quatre faces, ceintures tous les 8 blocs, échelle dedans. (x, z) = coin nord-ouest."""
    for y in range(y0, y1 + 1):
        for i, j in ((0, 0), (2, 0), (0, 2), (2, 2)):
            v.pose(x + i, y, z + j, DROIT)
        k = (y - y0) // 2
        p = "2x1_haut" if (y - y0) % 2 else "2x1_bas"
        for (i, j), (f, g) in (((1, 0), ("east", "west")), ((1, 2), ("west", "east")), ((0, 1), ("south", "north")), ((2, 1), ("north", "south"))):
            if (y - y0) % repos == 0 and (y > y0 or (i, j) != (1, 2)):
                v.pose(x + i, y, z + j, PLAT % ("east" if j != 1 else "south"))
            elif y > y0 + 2 or (i, j) != (1, 2):
                v.pose(x + i, y, z + j, "d:poutre_pente_jaune[bout=non,facing=%s,pente=%s]" % (f if k % 2 else g, p))
    for y in range(y0 + 1, y1 + 1):
        v.pose(x + 1, y, z + 1, avec("d:echelle_jaune", facing="south"))


def fleche(v, x, z, y, sens, long_, haut=3, deck=True):
    """Flèche horizontale en treillis lisse, caisson de 3 de large et 4 de haut : membrures plates, zigzag sur les côtés, passerelle de tôle au milieu. Part de (x, z) vers `sens`."""
    dx, dz = VEC[sens]
    rx, rz = VEC[DROITE[sens]]
    op = OPP[sens]
    for k in range(long_):
        a, b = x + dx * k, z + dz * k
        for w in (-1, 1):
            for yy in (y, y + haut):
                if v.dedans(a + rx * w, yy, b + rz * w):
                    v.pose(a + rx * w, yy, b + rz * w, PLAT % sens)
            if haut == 3 and v.dedans(a + rx * w, y + 1, b + rz * w):
                q = k % 4
                v.pose(a + rx * w, y + (1, 2, 2, 1)[q], b + rz * w, "d:poutre_pente_jaune[bout=non,facing=%s,pente=1x1]" % (sens if q < 2 else op))
        if deck and v.dedans(a, y, b):
            v.pose(a, y, b, avec("d:tole_larmee_dalle", type="top"))
        if k % 4 == 0 and v.dedans(a, y + haut, b):
            v.pose(a, y + haut, b, PLAT % DROITE[sens])


def grue(v, x, z, y0, haut, sens="west", portee=30, contre=11, arrachee=False):
    """Grue à tour : mât, cabine, flèche et contre-flèche lestée, haubans. (x, z) coin nord-ouest du mât. arrachee : il ne reste que le départ de la flèche, membrures tordues (elle est tombée ailleurs)."""
    y1 = y0 + haut
    v.boite(x - 1, y0 - 1, z - 1, x + 3, y0, z + 3, "smooth_stone")
    mat(v, x, z, y0 + 1, y1 + 1)
    cx, cz = x + 1, z + 1
    dx, dz = VEC[sens]
    op = OPP[sens]
    v.boite(x, y1 + 2, z, x + 2, y1 + 2, z + 2, "d:tole_larmee"); v.pose(cx, y1 + 2, cz, avec("d:echelle_jaune", facing="south")); v.pose(cx, y1 + 2, z, JAUNE)
    fleche(v, cx + 2 * dx, cz + 2 * dz, y1 + 2, sens, 5 if arrachee else portee)
    if arrachee:                                                     # deux membrures pliées vers le bas, une vers le ciel
        rx, rz = VEC[DROITE[sens]]
        for w, n in ((-1, 2), (1, 3)):
            poutre(v, cx + (6 + n) * dx + rx * w, y1 + 2 - n, cz + (6 + n) * dz + rz * w, op, "1x1", n, "jaune")
        poutre(v, cx + 7 * dx + rx, y1 + 6, cz + 7 * dz + rz, sens, "1x1", 2, "jaune")
    fleche(v, cx - 2 * dx, cz - 2 * dz, y1 + 2, op, contre, haut=1)
    bx, bz = cx - (contre) * dx, cz - (contre) * dz
    v.boite(bx - abs(dz), y1 + 1, bz - abs(dx), bx + abs(dz), y1 + 2, bz + abs(dx), "light_gray_concrete")      # le lest enserre les membrures
    v.boite(bx - abs(dz) - dx, y1 + 1, bz - abs(dx) - dz, bx + abs(dz) - dx, y1 + 2, bz + abs(dx) - dz, "light_gray_concrete")
    # tête de mât et haubans
    for i, j in ((0, 0), (2, 0), (0, 2), (2, 2)):
        for y in range(y1 + 3, y1 + 6):
            v.pose(x + i, y, z + j, DROIT)
    v.boite(x, y1 + 6, z, x + 2, y1 + 6, z + 2, "d:tole_larmee"); v.boite(cx, y1 + 7, cz, cx, y1 + 13, cz, DROIT)
    if not arrachee:
        cable(v, cx + 15 * dx, y1 + 6, cz + 15 * dz, op, "1x2", 14)
    cable(v, cx - contre * dx, y1 + 4, cz - contre * dz, sens, "1x1", contre - 1)
    # cabine à côté du mât, sous la flèche
    rx, rz = VEC[DROITE[sens]]
    a, b = cx + rx * 3, cz + rz * 3
    v.boite(min(a - 1, a + 1), y1 + 1, min(b - 1, b + 1), a + 1, y1 + 5, b + 1, "white_concrete")
    v.vide(a - 1 if dz else a, y1 + 3, b - 1 if dx else b, a + 1 if dz else a, y1 + 4, b + 1 if dx else b)
    for i in (-1, 0, 1):
        for j in (-1, 0, 1):
            v.pose(a + i, y1 + 2, b + j, "d:tole_larmee")
            if abs(i) + abs(j) == 1 or i and j:
                v.pose(a + i, y1 + 3, b + j, "white_concrete" if (i, j) != (dx, dz) else "glass"); v.pose(a + i, y1 + 4, b + j, "glass")
    v.vide(a, y1 + 3, b, a, y1 + 4, b)
    q = (cx + rx * 2, cz + rz * 2)
    v.vide(q[0], y1 + 3, q[1], q[0], y1 + 4, q[1]); v.vide(cx + rx, y1 + 3, cz + rz, cx + rx, y1 + 4, cz + rz)
    v.pose(q[0], y1 + 2, q[1], "d:tole_larmee")
    # crochet au bout d'un câble
    k = portee * 2 // 3
    if not arrachee:
        for y in range(y1 - 12, y1 + 2):
            v.pose(cx + dx * k, y, cz + dz * k, "chain")
        v.pose(cx + dx * k, y1 - 13, cz + dz * k, avec("d:crochet_grue", facing="south") if "facing" in B.DEFS["heraliz_decors:crochet_grue"]["p"] else "d:crochet_grue")
    return (a, y1 + 3, b)


@batiment("vertigny_chantier", "ruine", (52, 88, 44), niveau=4, zones=ZONE, cave=5, unique=True,
          note="tour en chantier de treize dalles, poteaux nus et ferrailles en haut, bungalows en bas ; grue à tour debout, le meilleur butin de la ville dans sa cabine")
def vertigny_chantier(v, alea, o):
    R = X0, Z0, X1, Z1 = (6, 10, 31, 35)
    ys = [0, 5] + [9 + 4 * i for i in range(12)]                     # dalles jusqu'à 53
    boite(v, R, -5, -1, "smooth_stone"); boite(v, R, 0, 0, DALLE)
    pot = [(x, z) for x in (6, 15, 23, 31) for z in (10, 20, 28, 35)]
    for i, y in enumerate(ys[1:], 1):
        fin = {len(ys) - 2: 28, len(ys) - 1: 21}.get(i, Z1)          # les deux dernières dalles s'arrêtent au joint de coulage, ferrailles en attente
        v.boite(X0, y, Z0, X1, y, fin, DALLE)
        if fin < Z1:
            for x in range(X0, X1 + 1):
                if alea.random() < 0.45:
                    fer(v, x, y, fin + 1, "z")
        boite(v, dedans(R, 0), y + 1, y + 3, "air")
        for k, (x, z) in enumerate(pot):
            v.boite(x, ys[i - 1] + 1, z, x, y, z, BRUT)
    for x, z in pot:                                                 # attentes de ferraille au-dessus de la dernière dalle
        for y in range(ys[-1] + 1, ys[-1] + 2 + int(alea.integers(0, 3))):
            v.pose(x, y, z, BRUT)
        fer(v, x, y + 1, z); fer(v, x, y + 2, z)
    v.vide(X0, 1, Z0, X1, 4, Z1)
    for x, z in pot:
        v.boite(x, 1, z, x, 4, z, BRUT)
    # noyau de béton : escalier et trémie d'ascenseur (échelle)
    boite(v, (12, 11, 21, 17), 1, 57, BRUT)
    cage(v, 13, 12, ys, "north", 1, BRUT, porte=None)
    gaine(v, 18, 15, ys, "south", BRUT, ouvertes=1.0, sommet=4)
    v.boite(17, 1, 12, 20, 57, 13, BRUT)
    v.vide(13, 54, 12, 15, 60, 16); v.boite(12, 54, 11, 12, 56, 17, BRUT)
    # façades : parpaings au bas, bâches et échafaudage au sud, garde-corps de planches
    for i, y in enumerate(ys[:-1]):
        H = ys[i + 1] - y

        def rem(u, n, yy, c, i=i, y=y, H=H):
            k = yy - y
            if u in (0, 8, 17, 25) or k == 0:
                return None
            if i < 3 and c in "neo":
                w = (u % 9)
                return "c:parpaing" if not (w in (3, 4, 5) and k in (2, 3)) else None
            if i < 6 and c in "ne" and k == 1:
                return "c:parpaing" if alea.random() < 0.85 else None
            if k == 1 and i and alea.random() < 0.55 and c != "s":
                return "spruce_slab[type=top]"
            return None
        facades(v, R, y + 1, y + H - 1, rem, "neos")
    for i, y in enumerate(ys[1:9], 1):                               # échafaudage : planchers de bois tous les étages, montants, échelles alternées
        for x in range(8, 30):
            for z in (36, 37):
                if alea.random() < 0.94:
                    v.pose(x, y, z, "spruce_slab[type=top]")
            if x % 7 == 1:
                for yy in range(ys[i - 1] + 1, y + 1):
                    v.pose(x, yy, 37, "polished_deepslate_wall")
        xe = 11 if i % 2 else 25
        for yy in range(ys[i - 1] + 1, y + 1):
            v.pose(xe, yy, 36, avec("ladder", facing="south")) if genre(v.lire(xe, yy, 35)) == "plein" or yy == y else v.pose(xe, yy, 36, avec("d:echelle_bois_brut", facing="south"))
    for x0, y0, l, h in ((8, 13, 7, 11), (16, 21, 7, 9), (23, 9, 6, 7)):
        for x in range(x0, x0 + l):
            for y in range(y0, y0 + h):
                if v.lire(x, y, 38) == 0 and not (y < y0 + 3 and alea.random() < 0.35):
                    v.pose(x, y, 38, "d:bache_kaki")
    # base de vie : deux bungalows empilés, outils, sable et palettes
    bungalow(v, 7, 24, 0, "bleu"); bungalow(v, 7, 30, 0, "gris")
    butin(v, [(8, 1, 25, "t1_vestiaire", "south"), (9, 1, 25, "t1_vestiaire", "south"), (13, 1, 26, "t2_caisse_outils", "west"), (8, 1, 31, "t3_malle_balisage", "south"), (13, 1, 32, "t2_servante", "west")])
    v.meuble(10, 1, 25, "banc_eglise", "south"); v.meuble(10, 1, 31, "bureau_metal", "south"); v.meuble(10, 1, 32, "chaise_bureau", "north")
    for x, z in ((25, 13), (26, 13), (25, 14)):
        v.pose(x, 1, z, "c:palettes")
    v.pose(25, 2, 13, "c:palettes"); v.meuble(28, 1, 13, "touret_cable", "south"); v.conteneur(29, 1, 20, "t2_etabli", "west"); v.conteneur(29, 1, 24, "t1_pots_peinture", "west")
    tas(v, 25, 1, 30, 3.2, 2.0, "gravel")
    # étages : ce que l'équipe a laissé
    for i, y in enumerate(ys[1:-1], 1):
        semer(v, (8, 18, 29, 33), y, [("touret_cable", "sacs_sable", "l:t2_caisse_outils", "l:t1_pots_peinture", "l:t2_bac_rangement", "l:t1_jerricans")[int(alea.integers(6))] for _ in range(2)], au_mur=False)
        for _ in range(2):
            F = libres(v, (8, 18, 29, 33), y)
            x, z = F[int(alea.integers(len(F)))]
            v.pose(x, y + 1, z, "c:palettes")
    y = ys[7]
    butin(v, [(9, y + 1, 20, "t4_paquetage", "east"), (9, y + 1, 22, "t3_sac_chasse", "east"), (12, y + 1, 20, "t2_materiel_camping", "south")]); v.meuble(10, y + 1, 26, "tente_igloo", "north"); v.pose(13, y + 1, 24, "campfire[lit=false]")
    v.conteneur(26, ys[12] + 1, 14, "t4_caisse_genie", "south")
    # dégâts : une dalle est tombée sur l'autre
    plancher_effondre(v, 21, 20, 28, 24, ys[6], "east", vegetal=0.4)
    # grue debout, ancrée contre la façade est
    cab = grue(v, 34, 21, 0, 66, "north", 19, 10, arrachee=True)      # sa flèche est tombée en travers de la rivière (vertigny_grue_couchee)
    for y in (17, 33, 49):                                           # ancrages au bâtiment : passerelles vers l'échelle du mât
        v.boite(32, y, 21, 33, y, 23, "d:tole_larmee"); v.vide(32, y + 1, 21, 33, y + 2, 23); v.vide(34, y + 1, 22, 34, y + 2, 22)
        v.vide(31, y + 1, 21, 31, y + 2, 23)
    a, y, b = cab
    v.conteneur(a, y, b, "t5_caisse_optiques", "west")
    # nature
    lierre(v, ["south", "west"], 0.28, y0=1, y1=50, epais=0.5); lierre(v, ["north", "east"], 0.3, y0=1, y1=30, epais=0.5)
    verdure(v, X0, 0, Z0, X1, 56, Z1, 0.22, portee=4)
    for i in (5, 9, 12):
        F = [q for q in libres(v, (7, 19, 30, 34), ys[i])]
        x, z = F[int(alea.integers(len(F)))]
        petit_arbre(v, x, ys[i] + 1, z, 8) if i > 10 else v.pose(x, ys[i] + 1, z, "azalea")
    v.entree(28, 38); v.entree(4, 22, "west", principale=False)
    v.vide(6, 1, 21, 6, 3, 23)
    v.notes["sol"] = ""
    fenetres_boisees(v, R, ys[1:8], 5)
    breches(v, o)


def bungalow(v, x, z, y, coul):
    """Bungalow de chantier 8 x 5 : parois de conteneur, porte et fenêtre."""
    P = "d:conteneur_paroi_" + coul
    v.piece(x, y, z, x + 7, y + 4, z + 4, mur=P, sol=DALLE, plafond=P)
    v.vide(x + 7, y + 1, z + 1, x + 7, y + 2, z + 1); v.porte(x + 7, y + 1, z + 1, "iron_door", "east", ouverte=True)
    v.pose(x + 3, y + 2, z + 4, "glass"); v.pose(x + 4, y + 2, z + 4, "glass"); v.pose(x + 3, y + 2, z, "glass"); v.pose(x + 4, y + 2, z, "glass")


# ------------------------------------------------------------------------------------------------ tour coupée en deux
BL, NV = "quartz_bricks", "black_stained_glass"


def _regle_coupee(ys, toit):
    N = rangs(ys, toit)

    def regle(u, n, y, c):
        if y == toit:
            return BL
        i, k, H = N[y]
        if u % 5 == 0 or u == n - 1:
            return {0: BL, 1: BL if u % 5 == 0 else None}
        if k == 0:
            return BL
        return NV if i or k > 1 else "smooth_stone"
    return regle


def coupe_y(x, z, s=1.0):
    """Hauteur de la cassure de la tour : elle monte d'ouest en est, en dents."""
    return 31 + (x - 5) * 0.95 * s + 2.6 * math.sin(z * 0.55) + 1.8 * math.sin(x * 0.9 + z * 0.35)


@batiment("vertigny_tour_coupee", "ruine", (38, 70, 38), niveau=4, zones=ZONE, cave=4, unique=True,
          note="tour de bureaux noire et blanche cassée en biais entre le septième et le treizième : plateaux à ciel ouvert, dalles pendantes, poste d'observation au sommet")
def vertigny_tour_coupee(v, alea, o):
    R = X0, Z0, X1, Z1 = (6, 6, 31, 31)
    ys = [0, 6, 11] + [15 + 4 * i for i in range(11)]
    toit = 59
    carcasse(v, R, ys, toit, _regle_coupee(ys, toit), sol="light_gray_concrete")
    v.boite(7, 0, 7, 30, 0, 30, "polished_diorite"); v.boite(7, 6, 7, 30, 6, 30, "d:moquette_grise")
    noy = (14, 14, 24, 20)
    boite(v, noy, 1, toit - 1, "d:enduit_gris")
    cage(v, 15, 15, ys, "north", 1, "d:enduit_gris", porte="acacia_door")
    gaine(v, 20, 18, ys, "south", "d:enduit_gris", cabine=15, ouvertes=0.6, sommet=2)
    v.boite(19, 1, 15, 23, toit - 1, 16, "d:enduit_gris"); v.boite(22, 1, 17, 23, toit - 1, 19, "d:enduit_gris")
    plafonds(v, dedans(R, 1), ys, toit, (0, 1), "d:plafond_dalles", noy)
    leg = {"b": "bureau_travail>n", "B": "bureau_travail>s", "c": "chaise_bureau", "C": "comptoir_accueil>s", "k": "l:t1_classeur_metal", "K": "l:t3_valise_scientifique", "a": "classeur_metal", "A": "classeur_ouvert", "p": "plante_morte", "S": "siege_gare", "x": "papiers_au_sol", "r": "bureau_renverse",
           "D": "l:t1_distributeur_snacks", "s": "l:t2_sacoche", "t": "table_cuisine", "l": "ecran_mural@1", "f": "fontaine_eau", "v": "l:t2_cartons", "P": "photocopieur", "m": "l:t3_caisse_police"}
    plan(v, 7, 21, 0, """
........................
.........c....c.........
.p.....CCCCCCCCCC.....p.
.....................D..
.S.S...................m
........................
.S.S........s......S.S..
........................
........................
.p...................p..
""", leg, h=4)
    plan(v, 7, 21, 6, """
........................
.aa.A.k............P.f..
........................
.cc.cc...cc.cc....cc.r..
.bb.bb...bb.bb....bb....
.BB.BB...BB.BB....BB.BB.
.cc.cc...c..cc....c..cc.
..........x.............
.v.....s................
........................
""", leg)
    plan(v, 7, 7, 6, """
.......#.......#........
.cc.cc.#.tttt..#.bb..a..
.tt.tt.#ltttt..#.c...a..
.cc.c..#.cc.c..#........
.......#.......#.K...x..
##d######d######d#######
........................
""", leg)
    v.vide(17, 1, 31, 20, 4, 31); v.porte_double(18, 1, 31, "birch_door", "south", True); v.boite(17, 1, 31, 17, 3, 31, NV); v.boite(20, 1, 31, 20, 3, 31, NV); v.pose(18, 3, 31, NV); v.pose(19, 3, 31, NV); v.boite(17, 4, 31, 20, 4, 31, BL)
    v.entree(18, 33); v.vide(6, 1, 12, 6, 3, 13); v.entree(5, 12, "west", principale=False)
    for i, y in enumerate(ys[2:], 2):
        colonnes(v, [(11, 11), (26, 11), (11, 26), (26, 26)], y + 1, y + 3, "smooth_stone")
        if i % 2:
            cloisons(v, (7, 21, 30, 30), y, 3, 2)
        semer(v, (7, 7, 30, 30), y, ["bureau_renverse", "chaise_bureau_renversee", "classeur_tombe", "papiers_au_sol"], au_mur=False)
        semer(v, (7, 7, 30, 30), y, [("l:t1_classeur_metal", "l:t2_cartons", "l:t2_sacoche", "l:t1_cartons_ecrases")[int(alea.integers(4))]])
    # la cassure
    for x in range(X0 - 1, X1 + 2):
        for z in range(Z0 - 1, Z1 + 2):
            yc = coupe_y(x, z) + alea.normal() * 0.35
            for y in range(int(math.floor(yc)), v.h):
                if v.lire(x, y, z) > 1:
                    if genre(v.lire(x, y, z)) == "objet":
                        enlever(v, x, y, z)
                    v.pose(x, y, z, "air")
            # dalles et poteaux ébréchés, ferrailles
            y = int(math.floor(yc)) - 1
            if v.dedans(x, y, z) and genre(v.lire(x, y, z)) == "plein" and genre(v.lire(x, y - 1, z)) == "plein" and alea.random() < 0.25:
                fer(v, x, y + 1, z)
    for x in range(X0, X1 + 1):                                      # ce qui ne tient plus à rien tombe
        for z in range(Z0, Z1 + 1):
            for y in range(28, 62):
                if genre(v.lire(x, y, z)) == "vitre" and v.lire(x, y - 1, z) < 2:
                    v.pose(x, y, z, "air")
    for i, y in enumerate(ys):                                       # gravats et verdure sur chaque plateau ouvert au ciel
        bord = [(x, z) for x in range(X0 + 1, X1) for z in range(Z0 + 1, Z1) if y < coupe_y(x, z) - 0.5 < y + 5 and g_de(v, x, y, z) == "plein" and v.lire(x, y + 1, z) == 1]
        if bord:
            for _ in range(3):
                x, z = bord[int(alea.integers(len(bord)))]
                tas(v, x, y + 1, z, 2.0, 1.0, "light_gray_concrete", vegetal=0.8)
    # au-dessus de l'escalier cassé, on continue par les dalles tombées, le long de la façade est
    plancher_effondre(v, 22, 22, 28, 25, 43, "east", vegetal=0.6)
    plancher_effondre(v, 26, 10, 29, 16, 47, "north", vegetal=0.6)
    plancher_effondre(v, 27, 17, 30, 23, 51, "south", vegetal=0.6)
    for x, y, z, n, f in ((29, 52, 28, "t5_poste_observation", "west"), (28, 52, 30, "t4_paquetage_tente", "north"), (30, 52, 26, "t4_caisse_munitions_bois", "west")):
        v.vide(x, y, z, x, y + 1, z); v.conteneur(x, y, z, n, f)
    prairie_ciel(v, R, ys, 0.6)
    plancher_effondre(v, 8, 22, 15, 26, ys[4], "west", vegetal=0.6)
    plancher_effondre(v, 24, 8, 28, 15, ys[7], "north", vegetal=0.6)
    vitres_cassees(v, X0, 1, Z0, X1, toit, Z1, 0.24, 3.0)
    lierre(v, "tout", 0.28, y0=1, y1=44, epais=0.5)
    verdure(v, X0, 6, Z0, X1, 50, Z1, 0.22, portee=3)
    fenetres_boisees(v, R, ys[1:8], 6)
    breches(v, o)


def prairie_ciel(v, R, ys, part):
    """Herbe et arbustes sur les plateaux qui voient le ciel."""
    a = v.alea
    for y in ys[1:]:
        m = v.taches((R[3] - R[1] + 1, R[2] - R[0] + 1), part, 3.2)
        for z in range(R[1] + 1, R[3]):
            for x in range(R[0] + 1, R[2]):
                if m[z - R[1], x - R[0]] and g_de(v, x, y, z) == "plein" and v.lire(x, y + 1, z) == 1 and all(v.lire(x, k, z) < 2 for k in range(y + 1, min(v.h, y + 12))):
                    r = a.random()
                    if r < 0.02:
                        v.pose(x, y, z, "rooted_dirt"); v.pose(x, y + 1, z, "azalea")
                    elif r < 0.45:
                        v.pose(x, y + 1, z, "d:couche_touffe[niveau=1,sol=%s,plante=%s]" % ("herbe" if r < 0.35 else "litiere", "herbe" if a.random() < 0.6 else "fougere"))
                    else:
                        v.pose(x, y + 1, z, "moss_carpet" if r < 0.65 else "d:couche_%s[niveau=1]" % ("herbe" if r < 0.88 else "litiere"))


# ------------------------------------------------------------------------------------------------ immeuble éventré par un arbre
AX, AZ = 30, 28                                                      # pied de l'arbre


@batiment("vertigny_arbre", "ruine", (60, 74, 58), niveau=3, zones=ZONE, cave=4, unique=True,
          note="siège d'un journal, neuf niveaux, éventré par un figuier géant qui a poussé dans la cour : imprimerie, rédaction, archives ; on grimpe par l'escalier, les lianes et les branches")
def vertigny_arbre(v, alea, o):
    R = X0, Z0, X1, Z1 = (17, 17, 42, 40)                            # pièces de x 19 à 40, z 19 à 38
    ys, toit = [0, 5] + [9 + 4 * i for i in range(7)], 37
    N = rangs(ys, toit)
    MUR, CADRE = "d:brique_claire", "stone_bricks"

    def regle(u, n, y, c):
        if y == toit:
            return {0: CADRE, 1: "stone_brick_stairs/t", -1: "smooth_stone"}
        i, k, H = N[y]
        w = (u - 1) % 6
        if i == 0:
            if k == 4:
                return {0: CADRE, 1: "stone_brick_slab/h", -1: "d:enduit_blanc"}
            return {-1: "glass"} if w in (1, 2, 4, 5) and k and 1 < u < n - 2 else {0: CADRE, -1: "d:enduit_blanc" if k else None}
        if w == 0 or u in (0, n - 1):
            return {0: CADRE if u in (0, n - 1) else MUR, 1: MUR if w == 0 and 0 < u < n - 1 else None, -1: "d:enduit_blanc" if k else None}
        if w in (2, 3, 4) and k in (1, 2, 3):
            return {-1: "glass"} if k > 1 else {0: "stone_brick_slab/s", -1: "d:enduit_blanc"}
        return {0: MUR, -1: "d:enduit_blanc" if k else None}
    carcasse(v, R, ys, toit, regle, sol="smooth_stone")
    v.boite(19, 0, 19, 40, 0, 38, DALLE); v.boite(19, 5, 19, 40, 5, 38, "d:parquet_sombre")
    boite(v, (18, 18, 27, 24), 1, toit, "d:enduit_blanc")
    cage(v, 20, 19, ys + [toit], "north", 1, "d:enduit_blanc", porte="dark_oak_door")
    gaine(v, 25, 22, ys, "south", "d:enduit_blanc", cabine=9, ouvertes=0.6)
    v.boite(24, 1, 19, 27, toit, 20, "d:enduit_blanc")
    # imprimerie au rez-de-chaussée
    leg = {"M": "moteur_diesel", "c": "convoyeur>s", "J": "l:t1_paquets_journaux", "R": "rouleaux_tapis", "b": "bureau_travail", "h": "chaise_bureau", "k": "l:t1_classeur_metal", "E": "etagere_archives", "e": "etagere_archives_penchee", "C": "l:t2_cartons", "P": "l:t1_presentoir_journaux",
           "a": "classeur_ouvert", "x": "papiers_au_sol", "s": "l:t2_sacoche", "r": "bureau_renverse", "t": "chaise_bureau_renversee", "f": "fontaine_eau", "F": "photocopieur", "v": "l:t3_valise_scientifique", "o": "tableau_liege@1", "T": "etagere_archives_tombee", "S": "l:t1_distributeur_snacks",
           "p": "l:t2_servante", "l": "l:t2_caisse_outils"}
    plan(v, 28, 19, 0, """
.M..M...M...p
.............
.ccccccccccl.
.............
.R.R.......J.
""", leg, h=3)
    plan(v, 19, 26, 0, """
JJ....
......
P.....
......
C.....
......
bb....
.h....
......
""", leg, h=3)
    plan(v, 28, 19, 5, """
.o..bb..bb.k.
....h...h....
.bb..........
..h...bb..bb.
......h...h.S
""", leg, h=3)
    plan(v, 19, 26, 5, """
bb....
.h....
......
bb....
.t....
F.....
bb....
h.....
.a.s..
""", leg, h=3)
    plan(v, 28, 19, 9, """
.EE.EE.EE.EE.
.............
.EE.ee.EE.C..
.............
.............
""", leg, h=3)
    for i, y in enumerate(ys[3:], 3):
        cloisons(v, (28, 19, 40, 24), y, 3, 1)
        semer(v, (19, 19, 40, 38), y, ["bureau_renverse", "chaise_bureau_renversee", "cartons_eventres", "papiers_au_sol"], au_mur=False)
        semer(v, (19, 19, 40, 38), y, [("l:t1_classeur_metal", "l:t2_cartons", "l:t2_sacoche", "l:t2_malle", "l:t3_sac_secours", "l:t2_valise")[(i - 3) % 6]])
    # portes : hall au sud-ouest, quai de livraison à l'est
    v.vide(20, 1, 39, 21, 3, 40); v.entree(20, 41); v.vide(41, 1, 21, 42, 3, 23); v.entree(43, 22, "east", principale=False)
    # le toit
    v.murs(X0, toit + 1, Z0, X1, toit + 1, Z1, CADRE)
    v.murs(18, toit + 1, 18, 24, toit + 3, 24, MUR); v.boite(18, toit + 4, 18, 24, toit + 4, 24, CADRE); v.vide(21, toit + 1, 24, 21, toit + 2, 24)
    v.conteneur(39, toit + 1, 19, "t4_paquetage", "south"); v.conteneur(38, toit + 1, 19, "t3_sac_carabine", "south")
    prairie(v, 19, 26, 40, 38, toit, 0.55)
    # l'arbre : chaque plancher a crevé autour du tronc, le mur sud s'est ouvert sous la poussée
    for i, y in enumerate(ys[1:] + [toit]):
        d = _disque(v, AX, AZ + (1 if i < 3 else 0), 5.4 - 0.22 * i)
        for (x, z), q in d.items():
            if X0 < x < X1 and Z0 < z < Z1 and not (18 <= x <= 27 and z <= 24):
                for k in (y, y + 1, y + 2):
                    if v.lire(x, k, z) > 1:
                        casser(v, x, k, z)
                if q > 0.86 and alea.random() < 0.3:
                    v.pose(x, y, z, "smooth_stone_slab[type=bottom]")
    mur_ouvert(v, 31, 1, 40, "south", 11, 9, vegetal=0.8, gravats=False)
    mur_ouvert(v, 30, 13, 40, "south", 7, 9, vegetal=0.5, gravats=False)
    mur_ouvert(v, 42, 21, 30, "east", 7, 7, vegetal=0.5, gravats=False)
    tas(v, 34, 1, 44, 4.5, 2.0, MUR, vegetal=0.8); tas(v, 27, 1, 43, 3.0, 1.5, MUR, vegetal=0.8)
    v.boite(26, 0, 25, 34, 0, 36, "rooted_dirt")
    figuier(v, AX, 1, AZ, 4, 0, percer=True)
    # branche maîtresse qui sort par la brèche est : on y marche
    p, q = o.get("branche") or ((AX + 2, 20, AZ + 1), (56, 23, 33))
    branche(v, tuple(p), tuple(q), 1.6)
    plancher_effondre(v, 34, 32, 40, 36, 9, "east", vegetal=0.8)
    vitres_cassees(v, X0, 1, Z0, X1, toit - 1, Z1, 0.3, 2.4)
    lierre(v, "tout", 0.5, y0=1, y1=toit, profondeur=24)
    verdure(v, X0, 0, Z0, X1, toit - 1, Z1, 0.32, portee=6)
    oublier_air(v, AX - 5, 6, AZ - 3, AX + 5, 72, AZ + 6)
    fenetres_boisees(v, R, ys[1:8], 4)
    breches(v, o)


def racines(v, x, z, y, long_):
    """Grosses racines qui courent au sol et montent sur les décombres : on marche dessus."""
    a = v.alea
    for k in range(9):
        t = 2 * math.pi * (k + a.uniform(-0.3, 0.3)) / 9
        l = a.uniform(0.6, 1.0) * long_
        cx, cz, d = x + 0.5 + 3 * math.cos(t), z + 0.5 + 3 * math.sin(t), t
        n = int(l)
        for i in range(n):
            d += a.normal() * 0.16
            cx += math.cos(d)
            cz += math.sin(d)
            q = (int(math.floor(cx)), int(math.floor(cz)))
            h = 2 if i < n * 0.3 else 1
            for j in range(h):
                p = (q[0], y + j, q[1])
                if v.dedans(*p) and genre(v.lire(*p)) in ("vide", "plante", "feuille"):
                    v.pose(*p, avec("mangrove_wood" if a.random() < 0.4 else "acacia_wood", axis="x" if abs(math.cos(d)) > abs(math.sin(d)) else "z"))


def lianes_tronc(v, x, z, y0, y1):
    """Lianes accrochées au tronc sur toute la hauteur, côté sud et côté est : un chemin d'étage en étage."""
    for f, (dx, dz) in (("south", (0, 1)), ("east", (1, 0))):
        for w in (-1, 0, 1):
            for y in range(y0, y1):
                a, b = (x + w, z) if dz else (x, z + w)
                for k in range(1, 9):
                    p = (a + dx * k, y, b + dz * k)
                    if not v.dedans(*p):
                        break
                    if v.lire(*p) < 2 and "_wood" in v.nom_de(p[0] - dx, y, p[2] - dz):
                        v.pose(*p, "vine[%s=true]" % OPP[f])
                        break


def branche(v, p, q, r=1.6, essence="figuier", bout=True, large=2):
    """Branche maîtresse presque horizontale : dessus plat de `large` blocs, on y marche d'un immeuble à l'autre. Rend la ligne du dessus."""
    return arbre_couche(v, p, q, large, essence, cime=0.72, racines=False, feuillage=0.55, percer=True, marches=None, mousse=0.45, lianes=0.12, bouts=bout)


# ------------------------------------------------------------------------------------------------ immeuble couché contre son voisin
@batiment("vertigny_penche", "ruine", (52, 58, 32), niveau=3, zones=ZONE, cave=8, unique=True,
          note="immeuble de dix étages basculé d'un seul bloc contre son voisin (pente d'un bloc pour deux) : lignes de planchers et poteaux de béton bien droits, premier étage écrasé, meubles glissés au bas de chaque pente")
def vertigny_penche(v, alea, o):
    """Tout est sur la même grille penchée : le long d'un plancher on avance de 2 et on descend de 1 ; d'un étage au suivant on avance de 2 et on monte de 4. px : arête qui touche terre (à l'est)."""
    px, y0, N, K, Z0, D = 27, -2, 10, 16, 6, 20
    Z1 = Z0 + D - 1
    MUR, DAL = "white_concrete", "d:beton_banche"
    Xk = lambda i, k: px + 2 * i - 1 - k  # noqa: E731                 colonne du rang k (0 : bout bas) à l'étage i
    Yk = lambda i, k: y0 + 4 * i + k // 2  # noqa: E731                première case libre au-dessus du plancher
    POT = (0, 6, 10, 16)                                             # poteaux de façade : lignes penchées de 1 pour 2
    casse = [(2.5, 11.0, 2.6, 5.0), (7.2, 4.5, 2.0, 4.0), (4.6, 2.2, 1.5, 3.4)]      # pans de façade tombés : (étage, rang, étages, rangs)
    v_ = v.taches((N * 4 + 8, K + 6), 0.10, 3.2)
    VIT = "gray_stained_glass"                                       # vitres sombres : de loin, des bandes nettes, sans le détail des pièces

    def ouvert(i, k, r, cote):
        t = i + r / 4.0
        return any(((t - a) / h) ** 2 + ((k + r / 2.0 - b) / w) ** 2 < 1 for a, b, h, w in casse[:2 if cote else 3][cote::1])
    for i in range(N + 1):
        for k in range(-1, K + 1):
            x, y = Xk(i, k), Yk(i, k)
            for z in range(Z0, Z1 + 1):
                v.pose(x, y - 1, z, DAL)
                if i < N:
                    for r in range(4 if k >= 0 else 2):
                        if Z0 < z < Z1 and k < K:
                            v.pose(x, y + r, z, "air")
                if k % 2:
                    v.pose(x, y, z, "d:beton_banche_dalle[type=bottom]")
    for i in range(N):
        for k in range(0, K):                                        # grandes façades : allège, vitres, poteaux
            x, y = Xk(i, k), Yk(i, k)
            for c, z in enumerate((Z0, Z1)):
                for r in range(4):
                    u = k + r / 2.0
                    pot = any(abs(u - p) < 0.9 for p in POT)
                    if ouvert(i, k, r, c) and not pot:
                        if v.lire(x, y + r, z) != 0 and not (r == 0 and k % 2):
                            v.pose(x, y + r, z, "air")
                        continue
                    v.pose(x, y + r, z, MUR if r == 0 or pot else "air" if v_[min(i * 4 + r, v_.shape[0] - 1), k] else VIT)
        for z in range(Z0, Z1 + 1):                                  # petits côtés : le mur recule d'un bloc tous les deux rangs
            w = (z - Z0 + 1) % 7
            for r in range(4):
                e = MUR if r < 2 or w == 0 or z in (Z0, Z1) else VIT
                xa, ya = px + 2 * i + r // 2, y0 + 4 * i + r
                xb, yb = px + 2 * i - K - 1 + r // 2, y0 + 4 * i + K // 2 + r
                v.pose(xa, ya, z, e); v.pose(xb, yb, z, e if not (i == 5 and 4 < z - Z0 < 13 and r) else 0)
                if r == 1:
                    v.pose(xa + 1, ya, z, "smooth_stone_slab[type=top]"); v.pose(xb, yb + 1, z, MUR) if e == MUR else None
    # cloisons : couloir au milieu, dans le sens de la pente, chambres des deux côtés
    for i in range(1, N):
        cloison = "d:enduit_blanc" if i > 4 else ("d:papier_peint_rayures", "d:papier_peint_fleurs", "d:papier_peint_vert")[i % 3]
        for k in range(0, K):
            x, y = Xk(i, k), Yk(i, k)
            for z in (Z0 + 8, Z0 + 11):
                if k in (4, 5, 12, 13) or k == 0 or (i * 7 + k * 3 + z) % 23 == 0:
                    continue
                for r in range(4):
                    if v.lire(x, y + r, z) == 1:
                        v.pose(x, y + r, z, cloison)
        for r in range(4):
            x, y = Xk(i, 8) + r // 2, Yk(i, 8) + r
            for z in [q for q in range(Z0 + 1, Z1) if not Z0 + 8 < q < Z0 + 11]:
                if v.lire(x, y, z) == 1:
                    v.pose(x, y, z, cloison)
    # arêtes de béton lisses : poteaux, puis nez de planchers
    for z in (Z0 - 1, Z1 + 1):
        for c in POT:
            poutre(v, px - c, y0 + c // 2, z, "east", "2x1", 2 * 2 * N, "beton")
        for i in range(N + 1):
            poutre(v, px + 2 * i - 1, y0 + 4 * i, z, "west", "1x2", K, "beton")
    # le pied : semelle arrachée, pieux cassés et fers qui pendent ; la terre s'est soulevée côté ouest
    for k in range(-1, K + 1):
        x, y = Xk(0, k), Yk(0, k)
        for z in range(Z0, Z1 + 1):
            v.pose(x, y - 2, z, "smooth_stone")
            if k in (6, 7, 13, 14) and (z - Z0) % 6 in (1, 2):
                for d in range(3, 3 + (2 if k < 9 else 3)):
                    v.pose(x, y - d, z, DAL)
            elif alea.random() < 0.05 and k > 5:
                fer(v, x, y - 3, z)
    for x in range(px - K - 5, px + 2):
        for z in range(Z0 - 1, Z1 + 2):
            for y in range(-5, 1):
                if v.lire(x, y, z) == 0:
                    v.pose(x, y, z, "rooted_dirt" if y > -3 else "dirt")
    for z in range(Z0 - 2, Z1 + 4, 4):                               # gravats : bourrelet haut devant l'arête, plus bas en s'éloignant
        tas(v, px + 3 + int(alea.integers(0, 2)), 1, z, 3.6, 3.0, "stone", vegetal=0.6, garder=0)
        tas(v, px + 8, 1, z + 1, 2.8, 1.5, "stone", vegetal=0.7, garder=0)
    for x, z, r, h in ((px - 8, Z0 - 1, 3.4, 2.0), (px - 10, Z1 + 1, 3.4, 2.0), (px - 5, Z1 - 5, 2.6, 1.0), (px - 20, Z0 + 5, 2.4, 1.0)):
        tas(v, x, 1, z, r, h, "stone", vegetal=0.8, garder=1)
    # échelles de survivants, d'un étage à l'autre, dans le couloir
    for i in range(1, N):
        z = Z0 + 9 + i % 2
        k = (3, 11, 7, 13)[i % 4]
        x, y = Xk(i, k), Yk(i, k)
        yy = Yk(i + 1, k + 2)                                        # plancher du dessus, dans la même colonne
        for q in range(y, yy + 1):
            v.pose(x, q, z, "air")
        for q in range(y, yy):
            v.pose(x + 1, q, z, "spruce_log"); v.pose(x, q, z, avec("d:echelle_bois_brut", facing="west"))
        if k % 2:
            v.pose(x, y, z, avec("d:echelle_bois_brut", facing="west"))
        for q in (yy, yy + 1):
            for dx in (-1, 0, 1):
                if v.lire(x + dx, q, z) > 1 and not v.nom_de(x + dx, q, z).endswith("dalle[type=bottom]"):
                    v.pose(x + dx, q, z, "air")
    # meubles glissés au bas de chaque pièce, en tas contre la cloison : des appartements jusqu'au quatrième étage, des bureaux au-dessus
    LOGIS = ("refrigerateur_tombe", "table_renversee", "chaise_bois_renversee", "armoire_renversee", "fauteuil_renverse", "bibliotheque_renversee", "plante_renversee", "matelas_brule", "chaise_bois_renversee")
    BUREAU = ("bureau_renverse", "chaise_bureau_renversee", "classeur_tombe", "cartons_eventres", "etagere_archives_tombee", "chaise_bureau_renversee", "papiers_au_sol", "bureau_renverse", "plante_renversee")
    BUT = ("l:t2_cartons", "l:t2_commode", "l:t2_sacoche", "l:t3_caisse_preuves", "l:t2_malle", "l:t3_sac_police", "l:t2_valise", "l:t4_cantine", "l:t2_bac_rangement")
    for i in range(1, N):
        for bas, haut_ in ((0, 7), (10, 15)):
            for c, (za, zb) in enumerate(((Z0 + 1, Z0 + 7), (Z0 + 12, Z1 - 1))):
                sortes = LOGIS if i < 5 else BUREAU
                l = [sortes[(3 * i + 5 * c + bas + q) % len(sortes)] for q in range(3)]
                if (i + c + bas) % 3 == 0:
                    l.insert(0, BUT[(i + c) % len(BUT)])
                for n in l:                                          # chacun aussi bas qu'il peut aller
                    for k, z in ((k, int(z)) for k in range(bas, haut_, 2) for z in alea.permutation(np.arange(za, zb + 1))):
                        if poser(v, Xk(i, k), Yk(i, k), z, n, ("west", "north", "south")[int(alea.integers(3))]):
                            break
    # sous la semelle soulevée : une planque
    for x in range(px - K - 1, px - 8):
        for z in range(Z0 + 6, Z0 + 14):
            for y in range(1, 4):
                if v.lire(x, y, z) == 0:
                    v.pose(x, y, z, "air")
    butin(v, [(px - 16, 1, Z0 + 7, "t4_paquetage", "west"), (px - 16, 1, Z0 + 12, "t3_sac_chasse", "west")]); v.pose(px - 18, 1, Z0 + 10, "campfire[lit=false]")
    # entrées : par l'arête basse (premier étage au ras des gravats), et par le côté soulevé
    i, k = 1, 1
    for z in (Z0 + 9, Z0 + 10):
        for x in range(px, px + 5):
            for y in range(2, 5):
                v.pose(x, y, z, "air")
        for x, y, e in ((px + 1, 1, DAL), (px + 2, 1, DAL), (px + 3, 1, "d:beton_banche_dalle[type=bottom]"), (px + 4, 1, "air")):
            v.pose(x, y, z, e)
        for x in (px + 5, px + 6, px + 7, px + 8, px + 9):
            for y in (1, 2, 3):
                v.pose(x, y, z, "air")
    v.entree(px + 9, Z0 + 9, "east"); v.entree(px - K - 3, Z0 + 10, "west", principale=False)
    # contre le voisin : les trois derniers étages ont crevé son mur, planches et gravats en travers du vide
    for i in range(N - 2, N):
        for z in range(Z0 + 6, Z0 + 14):
            for r in range(4):
                v.pose(px + 2 * i + r // 2, y0 + 4 * i + r, z, "air")
            v.pose(px + 2 * i + 1, y0 + 4 * i + 1, z, "air")
        for x in range(px + 2 * i, px + 2 * N + 3):
            for z in (Z0 + 9, Z0 + 10):
                for r in range(0, 3):
                    v.pose(x, y0 + 4 * i + r, z, "air")
                v.pose(x, y0 + 4 * i - 1, z, "spruce_slab[type=top]" if x > px + 2 * i else DAL)
    # toit : graviers, herbe, une gaine qui a glissé
    for k in range(1, K):
        for z in range(Z0 + 1, Z1):
            x, y = Xk(N, k), Yk(N, k)
            if k % 2 == 0 and alea.random() < 0.30:
                v.pose(x, y, z, "d:couche_touffe[niveau=1,sol=herbe,plante=%s]" % ("herbe" if alea.random() < 0.7 else "fougere"))
    poser(v, Xk(N, 2), Yk(N, 2), Z0 + 5, "groupe_ventilation", "west"); poser(v, Xk(N, 2), Yk(N, 2), Z0 + 14, "l:t3_caisse_securite_civile", "west")
    breches(v, o)
