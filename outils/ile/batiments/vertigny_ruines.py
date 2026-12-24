"""Vertigny, les tours blessées : chantier abandonné et sa grue, tour coupée en deux et son sommet tombé, immeuble éventré par un arbre géant, immeuble couché contre son voisin."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from vertigny_aides import *  # noqa: E402,F401,F403
from vertigny_aides import _disque  # noqa: E402,F401

JAUNE, BRUT, DALLE = "yellow_terracotta", "d:beton_banche", "d:beton_piste"


# ------------------------------------------------------------------------------------------------ grues
def mat(v, x, z, y0, y1, repos=8):
    """Mât de grue 3 x 3 à claire-voie : montants pleins, ceintures tous les 4 blocs, échelle dedans et palier de repos troué tous les `repos` blocs. (x, z) = coin nord-ouest."""
    for y in range(y0, y1 + 1):
        for i, j in ((0, 0), (2, 0), (0, 2), (2, 2)):
            v.pose(x + i, y, z + j, JAUNE)
        if (y - y0) % 4 == 0:
            for i, j in ((1, 0), (0, 1), (2, 1), (1, 2)):
                if y - y0 or (i, j) != (1, 2):
                    v.pose(x + i, y, z + j, JAUNE)
    for y in range(y0 + 1, y1 + 1):
        v.pose(x + 1, y, z, JAUNE)                                   # montant de l'échelle
        v.pose(x + 1, y, z + 1, avec("d:echelle_jaune", facing="south"))


def fleche(v, x, z, y, sens, long_, haut=3, deck=True):
    """Flèche horizontale en treillis, section triangulaire : deux membrures en bas, une en haut, passerelle de tôle au milieu. Part de (x, z) vers `sens`."""
    dx, dz = VEC[sens]
    rx, rz = VEC[DROITE[sens]]
    for k in range(long_):
        a, b = x + dx * k, z + dz * k
        for w in (-1, 1):
            if v.dedans(a + rx * w, y, b + rz * w):
                v.pose(a + rx * w, y, b + rz * w, JAUNE)
        if deck and v.dedans(a, y, b):
            v.pose(a, y, b, avec("d:tole_larmee_dalle", type="top"))
        if v.dedans(a, y + haut, b) and k < long_ - 2:
            v.pose(a, y + haut, b, JAUNE)
        if k % 4 == 0 and k < long_ - 2:
            for w in (-1, 1):
                if v.dedans(a + rx * w, y + 1, b + rz * w):
                    v.pose(a + rx * w, y + 1, b + rz * w, JAUNE); v.pose(a + rx * w, y + 2, b + rz * w, JAUNE)
            v.pose(a, y + haut, b, JAUNE)


def grue(v, x, z, y0, haut, sens="west", portee=30, contre=11):
    """Grue à tour : mât, cabine, flèche et contre-flèche lestée, haubans. (x, z) coin nord-ouest du mât."""
    y1 = y0 + haut
    v.boite(x - 1, y0 - 1, z - 1, x + 3, y0, z + 3, "smooth_stone")
    mat(v, x, z, y0 + 1, y1 + 1)
    cx, cz = x + 1, z + 1
    dx, dz = VEC[sens]
    op = OPP[sens]
    v.boite(x, y1 + 2, z, x + 2, y1 + 2, z + 2, "d:tole_larmee"); v.pose(cx, y1 + 2, cz, avec("d:echelle_jaune", facing="south")); v.pose(cx, y1 + 2, z, JAUNE)
    fleche(v, cx + 2 * dx, cz + 2 * dz, y1 + 2, sens, portee)
    fleche(v, cx - 2 * dx, cz - 2 * dz, y1 + 2, op, contre, haut=1)
    bx, bz = cx - (contre) * dx, cz - (contre) * dz
    v.boite(bx - abs(dz), y1, bz - abs(dx), bx + abs(dz), y1 + 1, bz + abs(dx), "light_gray_concrete")
    v.boite(bx - abs(dz) - dx, y1, bz - abs(dx) - dz, bx + abs(dz) - dx, y1 + 1, bz + abs(dx) - dz, "light_gray_concrete")
    # tête de mât et haubans
    for i, j in ((0, 0), (2, 0), (0, 2), (2, 2)):
        v.boite(x + i, y1 + 3, z + j, x + i, y1 + 5, z + j, JAUNE)
    v.boite(x, y1 + 6, z, x + 2, y1 + 6, z + 2, JAUNE); v.boite(cx, y1 + 7, cz, cx, y1 + 10, cz, JAUNE)
    for k in range(3, portee - 6, 1):
        h = y1 + 10 - int(round(k * 5.0 / (portee - 6)))
        q = (cx + dx * k, h, cz + dz * k)
        if v.dedans(*q) and v.lire(*q) == 0:
            v.pose(*q, avec("chain", axis="x" if dx else "z"))
    for k in range(2, contre):
        q = (cx - dx * k, y1 + 10 - int(round(k * 7.0 / contre)), cz - dz * k)
        if v.dedans(*q) and v.lire(*q) == 0:
            v.pose(*q, avec("chain", axis="x" if dx else "z"))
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
                    v.pose(x, y, fin + 1, "chain[axis=z]")
        boite(v, dedans(R, 0), y + 1, y + 3, "air")
        for k, (x, z) in enumerate(pot):
            v.boite(x, ys[i - 1] + 1, z, x, y, z, BRUT)
    for x, z in pot:                                                 # attentes de ferraille au-dessus de la dernière dalle
        for y in range(ys[-1] + 1, ys[-1] + 2 + int(alea.integers(0, 3))):
            v.pose(x, y, z, BRUT)
        v.pose(x, y + 1, z, "chain"); v.pose(x, y + 2, z, "chain")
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
    cab = grue(v, 34, 21, 0, 66, "north", 19, 10)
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
.tt.tt.l.tttt..#.c...a..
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
                v.pose(x, y + 1, z, "chain")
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
    breches(v, o)


def prairie_ciel(v, R, ys, part):
    """Herbe et arbustes sur les plateaux qui voient le ciel."""
    a = v.alea
    for y in ys[1:]:
        m = v.taches((R[3] - R[1] + 1, R[2] - R[0] + 1), part, 3.2)
        for z in range(R[1] + 1, R[3]):
            for x in range(R[0] + 1, R[2]):
                if m[z - R[1], x - R[0]] and g_de(v, x, y, z) == "plein" and v.lire(x, y + 1, z) == 1 and all(v.lire(x, k, z) < 2 for k in range(y + 1, min(v.h, y + 12))):
                    v.pose(x, y, z, "grass_block" if a.random() < 0.5 else "moss_block")
                    r = a.random()
                    if r < 0.03:
                        v.pose(x, y + 1, z, "azalea")
                    elif r < 0.5:
                        v.pose(x, y + 1, z, ("grass", "fern", "grass")[int(a.integers(3))])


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
    geant(v, AX, AZ, 0, 64, 5, percer=True, etages=((0.82, 6, 13.5, 4), (0.96, 3, 6.5, 6)), basses=((95, 26, 17, 3, 3), (158, 30, 17, 3, 1), (290, 28, 15, 4, 2)), tour=20)
    racines(v, AX, AZ, 1, 11)
    lianes_tronc(v, AX, AZ, 1, 44)
    # branche maîtresse qui sort par la brèche est : on y marche
    if o.get("branche", 1):
        branche(v, (AX + 2, 20, AZ + 1), (56, 23, 33), 1.6)
    plancher_effondre(v, 34, 32, 40, 36, 9, "east", vegetal=0.8)
    vitres_cassees(v, X0, 1, Z0, X1, toit - 1, Z1, 0.3, 2.4)
    lierre(v, "tout", 0.5, y0=1, y1=toit, profondeur=24)
    verdure(v, X0, 0, Z0, X1, toit - 1, Z1, 0.32, portee=6)
    oublier_air(v, AX - 5, 6, AZ - 3, AX + 5, 72, AZ + 6)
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
PENTE = math.radians(20)


@batiment("vertigny_penche", "ruine", (46, 56, 30), niveau=3, zones=ZONE, cave=6, unique=True,
          note="immeuble de onze niveaux couché à vingt degrés contre son voisin : planchers en pente (calculés), meubles glissés contre le mur bas, échelles de survivants d'un étage à l'autre")
def vertigny_penche(v, alea, o):
    W, D, H = 18, 18, 46                                             # l'immeuble droit, avant de basculer vers l'est
    s = Volume(W, H + 1, D, cave=1, graine=3)
    BET, DAL = "light_gray_concrete", "smooth_stone"
    fl = [4 * i for i in range(12)]
    for y in range(H):
        for z in range(D):
            for x in range(W):
                if y in fl:
                    s.pose(x, y, z, DAL)
                elif x in (0, W - 1) or z in (0, D - 1):
                    u = x if z in (0, D - 1) else z
                    s.pose(x, y, z, BET if u in (0, 1, 6, 11, 16, 17) or y % 4 == 1 else "glass")
                elif z == 8 and x not in (4, 5, 12) or x == 9 and z not in (3, 4, 13, 14):
                    s.pose(x, y, z, "d:enduit_blanc")
    s.boite(0, H, 0, W - 1, H, D - 1, DAL)
    vitres_cassees(s, 0, 0, 0, W - 1, H - 1, D - 1, 0.20, 3.6)       # quelques grands pans de vitres tombés, le reste tient
    s.a[s.a == 1] = 0
    co, si = math.cos(PENTE), math.sin(PENTE)
    PX, Z0 = 20, 6                                                   # arête de pivot (angle bas, côté est)
    libre = {}

    def src(X, yy):
        dx = X + 0.5 - PX
        return dx * co - yy * si + W, dx * si + yy * co
    dans_dalle = lambda t: 0 <= math.floor(t[0]) < W and (math.floor(t[1]) in fl or math.floor(t[1]) == H)  # noqa: E731
    for X in range(v.l):
        for Y in range(-4, v.h):
            m, q1, q2 = src(X, Y + 0.5), src(X, Y + 0.25), src(X, Y + 0.75)
            a, b = math.floor(m[0]), math.floor(m[1])
            p1, p2 = dans_dalle(q1), dans_dalle(q2)
            dedans_ = 0 <= a < W and 0 <= b <= H
            if not (dedans_ or p1 or p2):
                continue
            for z in range(D):
                i = s.lire(a, b, z) if dedans_ else 0
                if p1 and p2:
                    v.pose(X, Y, Z0 + z, DAL)
                elif (p1 or p2) and (i < 2 or genre(i) == "vitre"):
                    v.pose(X, Y, Z0 + z, "smooth_stone_slab[type=%s]" % ("bottom" if p1 else "top"))
                elif i > 1:
                    v.pose(X, Y, Z0 + z, i)
                elif dedans_ and 0 < a < W - 1 and 0 < z < D - 1:
                    v.pose(X, Y, Z0 + z, "air")
                    libre[(X, Y, Z0 + z)] = b // 4
            # façades nord et sud : chaque dalle dépasse d'un bloc, d'une seule ligne penchée, avec les deux poteaux d'angle
            for z in (Z0 - 1, Z0 + D):
                if p1 and p2:
                    v.pose(X, Y, z, DAL)
                elif p1 or p2:
                    v.pose(X, Y, z, "smooth_stone_slab[type=%s]" % ("bottom" if p1 else "top"))
                elif dedans_ and a in (0, W - 1):
                    v.pose(X, Y, z, BET)
    # le pied : dalle de fondation arrachée côté ouest, terre soulevée ; côté est, les deux premiers étages se sont écrasés
    for x in range(2, PX + 1):
        for z in range(Z0 - 1, Z0 + D + 1):
            for y in range(-3, 1):
                if v.lire(x, y, z) == 0:
                    v.pose(x, y, z, "rooted_dirt" if y > -2 else DAL)
    for x, z, r, h in ((14, 10, 3.5, 1.5), (12, 19, 3.5, 1.5), (5, 13, 3.0, 1.5)):
        tas(v, x, 1, z, r, h, DAL, vegetal=0.7, garder=1)
    for z in range(3, Z0 + D + 3, 4):                                # bourrelet de gravats tout le long du mur qui touche terre
        tas(v, PX + 2 + int(alea.integers(0, 2)), 1, z, 3.6, 3.0, DAL, vegetal=0.6, garder=0)
        tas(v, PX + 6, 1, z + 1, 2.6, 1.5, DAL, vegetal=0.7, garder=0)

    def sol_(x, z, etage):
        """Plus haute case où l'on marche sur le plancher incliné `etage`, dans la colonne (x, z)."""
        c = [Y for Y in range(-3, v.h) if libre.get((x, Y, z)) == etage and genre(v.lire(x, Y - 1, z)) in ("plein", "demi")]
        return min(c) if c else None
    marche = lambda x, z, y, e: y is not None and all(libre.get((x, y + k, z)) == e and v.lire(x, y + k, z) < 2 for k in (0, 1))  # noqa: E731
    # chemins : une échelle par étage, dressée à la verticale contre un poteau, alternée nord et sud
    for i in range(0, 10):
        fait = False
        for z in ([Z0 + 4, Z0 + 3, Z0 + 5] if i % 2 else [Z0 + 13, Z0 + 14, Z0 + 12]):
            xs = [x for x in range(3, v.l - 3) if all(marche(q, z, sol_(q, z, i), i) for q in (x, x - 1)) and all(marche(q, z, sol_(q, z, i + 1), i + 1) for q in (x, x - 1, x + 1))]
            if not xs:
                continue
            x = xs[len(xs) * (1 if i % 4 < 2 else 2) // 3]
            y0, y1 = sol_(x, z, i), sol_(x, z, i + 1)
            for y in range(y0, y1 + 1):
                v.pose(x, y, z, "air")
            for y in range(y0, y1):
                if genre(v.lire(x + 1, y, z)) != "plein":
                    v.pose(x + 1, y, z, "spruce_log")
            for y in range(y0, y1 + (1 if v.lire(x + 1, y1, z) > 1 else 0)):
                v.pose(x, y, z, avec("d:echelle_bois_brut", facing="west"))
            fait = True
            break
        if not fait:
            v.avis.append("penché : pas d'échelle de l'étage %d au suivant" % i)
    # meubles glissés au bas de chaque pente
    BUT = ("l:t2_cartons", "l:t1_classeur_metal", "l:t2_commode", "l:t2_sacoche", "l:t3_caisse_preuves", "l:t2_malle", "l:t1_tiroir_tombe", "l:t2_valise", "l:t4_cantine", "l:t3_sac_police", "l:t2_bac_rangement")
    for i in range(0, 11):
        for k in range(5):
            z = Z0 + 2 + int(alea.integers(0, D - 4))
            for x in range(v.l - 2, 2, -1):
                y = sol_(x, z, i)
                if y is not None and libre.get((x, y + 1, z)) == i and genre(v.lire(x, y - 1, z)) == "plein":
                    n = ("bureau_renverse", "chaise_bureau_renversee", "classeur_tombe", "table_renversee", "cartons_eventres")[int(alea.integers(5))] if k else BUT[i]
                    if poser(v, x, y, z, n, ("west", "north", "south")[int(alea.integers(3))]):
                        break
    # entrées : par le côté soulevé, et par une fenêtre du bas côté rue
    v.entree(3, Z0 + 12, "west"); v.entree(16, Z0 + D + 2, "south", principale=False)
    for x in range(1, 9):
        for z in range(Z0 + 10, Z0 + 15):
            for y in range(1, 4):
                if v.lire(x, y, z) > 1 and genre(v.lire(x, y, z)) != "objet":
                    v.pose(x, y, z, "air")
    v.vide(PX - 6, 1, Z0 + D - 1, PX - 3, 3, Z0 + D + 1)
    # le mur du haut a éclaté contre le voisin : on passe chez lui aux trois derniers étages
    for z in range(Z0 + 3, Z0 + D - 3):
        for x in range(27, v.l):
            for y in range(30, 47):
                if v.lire(x, y, z) > 1 and genre(v.lire(x, y, z)) in ("vitre", "plein") and v.lire(x + 1, y, z) == 0 and libre.get((x - 1, y, z)) is not None and not v.nom_de(x, y, z).endswith(DAL):
                    v.pose(x, y, z, "air")
    lierre(v, ["south", "north"], 0.22, y0=1, y1=40); lierre(v, "west", 0.35, y0=6, y1=50)
    breches(v, o)
