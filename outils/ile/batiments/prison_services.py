"""Prison, bâtiments de service : réfectoire et cuisine, ateliers sous sheds, infirmerie, chapelle, douches et blanchisserie."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _prison import *  # noqa: F401,F403,E402
from registre import batiment  # noqa: E402

GRIS = "d:enduit_gris"


def base(v, X0, Z0, X1, Z1, h, mur, soub=PIERRE, sol=SOL, hs=1):
    v.boite(X0, -3, Z0, X1, 0, Z1, PIERRE); v.vide(X0 + 1, 1, Z0 + 1, X1 - 1, h, Z1 - 1)
    v.boite(X0 + 1, 0, Z0 + 1, X1 - 1, 0, Z1 - 1, sol)
    v.murs(X0, 1, Z0, X1, h, Z1, mur); v.murs(X0, 1, Z0, X1, hs, Z1, soub)


def terrasse(v, X0, Z0, X1, Z1, y, bord=LISSE, dessus="gravel"):
    """Toit plat : dalle, gravier, acrotère."""
    v.boite(X0, y, Z0, X1, y, Z1, BET); v.boite(X0 + 1, y + 1, Z0 + 1, X1 - 1, y + 1, Z1 - 1, dessus)
    v.murs(X0, y + 1, Z0, X1, y + 1, Z1, bord); v.murs(X0, y + 2, Z0, X1, y + 2, Z1, "smooth_stone_slab[type=bottom]")


def croupe(v, X0, Z0, X1, Z1, y, mat="deepslate_tile_slab"):
    """Toit en croupe à demi-pente, en dalles."""
    T, i = rect(X0, Z0, X1, Z1), 0
    while T:
        bT = {q for q in T if any((q[0] + p, q[1] + r) not in T for p, r in ((1, 0), (-1, 0), (0, 1), (0, -1)))}
        colonne(v, bT, y + i // 2, y + i // 2, "%s[type=%s]" % (mat, "bottom" if i % 2 == 0 else "top"))
        for q in T - bT:
            if i % 2 == 0 and v.lire(q[0], y + i // 2, q[1]) == 0:
                v.pose(q[0], y + i // 2, q[1], "air")
        T, i = T - bT, i + 1
    return y + (i - 1) // 2


def fen(v, x, y, z, f, l=2, h=2, vitre="glass_pane", cadre=LISSE):
    """Fenêtre au nu du mur, appui et linteau ; (x, z) coin, l vers l'est ou le sud."""
    dx, dz = (1, 0) if f in "ns" else (0, 1)
    for i in range(l):
        a, c = x + dx * i, z + dz * i
        v.boite(a, y, c, a, y + h - 1, c, vitre); v.pose(a, y - 1, c, cadre); v.pose(a, y + h, c, cadre)


def neons(v, pts, y0=2):
    for k, (x, z) in enumerate(pts):
        for y in range(y0, v.h - 1):
            if v.lire(x, y, z) == 1 and v.lire(x, y + 1, z) > 1:
                v.meuble(x, y, z, ("neon_plafonnier", "neon_plafonnier", "neon_plafonnier_eteint", "neon_plafonnier", "neon_decroche")[k % 5], "south" if k % 2 else "east")
                break


@batiment("prison_refectoire", "militaire", (45, 17, 29), niveau=3, zones=("prison",), cave=4, unique=True, variantes=1,
          note="réfectoire (dix tables scellées, coursive de surveillance) et cuisine : fourneaux, marmites, chambre froide, réserve de conserves")
def prison_refectoire(v, alea, o):
    # ------------------------------------------------------------------ salle haute à portiques de béton, cuisine basse à l'est
    base(v, 1, 3, 27, 25, 8, GRIS, BET, hs=2)
    base(v, 27, 5, 43, 23, 5, GRIS, BET, "d:carrelage_blanc", hs=2)
    terrasse(v, 1, 3, 27, 25, 9); terrasse(v, 27, 5, 43, 23, 5)
    v.boite(27, 1, 6, 27, 8, 22, HAUT)
    for x in (1, 7, 14, 21, 27):                                         # portiques : poteaux dehors, poutres dedans
        for z in (2, 26):
            v.boite(x, -3, z, x, 9, z, BET); v.pose(x, 10, z, st(BETE, "s" if z == 2 else "n"))
        if 1 < x < 27:
            v.boite(x, 8, 4, x, 8, 24, BET)
    for x in (3, 9, 16, 23):
        for z in (3, 25):
            fen(v, x, 4, z, "s", 3, 4); v.boite(x, 6, z, x + 2, 6, z, LISSE)
    for z in (8, 13, 18):
        v.boite(43, 3, z, 43, 4, z + 1, "glass_pane")
    # portes : rotonde (ouest), cour (sud), cuisine (est, quai de livraison)
    v.vide(1, 1, 13, 1, 3, 15); v.boite(1, 3, 13, 1, 3, 15, BAR); v.pose(1, 1, 13, BAR); v.pose(1, 2, 13, BAR); v.pose(1, 1, 15, BAR); v.pose(1, 2, 15, BAR); v.porte(1, 1, 14, "d:porte_grille", "west", ouverte=True)
    v.boite(1, 4, 12, 1, 4, 16, LISSE); v.entree(0, 14, "west")
    v.vide(14, 1, 25, 14, 2, 25) if False else None
    v.vide(12, 1, 25, 13, 2, 25); v.porte(12, 1, 25, "b:metal_door", "south", "right"); v.porte(13, 1, 25, "b:metal_door", "south", "left", True); v.boite(11, 3, 25, 14, 3, 25, LISSE); v.entree(12, 27, "south", principale=False)
    # ------------------------------------------------------------------ cloisons de la cuisine (i = x - 27, j = z - 5)
    etage(v, 27, 0, 5, [
        "",
        " .........+..... ",
        " .........+..... ",
        " .........D..... ",
        " .........+..... ",
        " .........+++++++",
        " ............... ",
        " ............... ",
        " ............... ",
        " ............... ",
        " ............... ",
        " .........+++D+++",
        " .........+..... ",
        " .........+..... ",
        " .........+..... ",
        " .........+..... ",
        " .........+..... ",
        " .........+..... "], h=4, mur=GRIS, cloison="d:carrelage_blanc", sol="d:carrelage_blanc", plafond=None, portes={(10, 3): ("d:porte_chambre_froide", "o")}, sols=[(11, 1, 15, 4, "d:neige_tassee"), (11, 12, 15, 17, SOL)])
    # passe-plat, porte de service entre salle et cuisine, quai
    v.boite(27, 2, 12, 27, 3, 17, "air"); v.boite(27, 1, 12, 27, 1, 17, TL)
    v.vide(27, 1, 20, 27, 2, 20); v.porte(27, 1, 20, "b:door_office", "west", ouverte=True)
    v.vide(43, 1, 12, 43, 2, 13); v.porte(43, 1, 12, "b:metal_door", "east", "right"); v.porte(43, 1, 13, "b:metal_door", "east", "left"); v.boite(44, 0, 10, 44, 0, 15, BET); v.entree(44, 13, "east", principale=False)
    # ------------------------------------------------------------------ coursive de surveillance le long du mur nord, escalier
    for x in range(2, 27):
        for z in (4, 5):
            v.pose(x, 5, z, TL)
        if x < 22:
            garde(v, x, 6, 5, "s")
    for n in range(5):
        v.vide(22 + n - 0, n + 2, 6, 22 + n, min(8, n + 4), 6) if False else None
    for n in range(5):                                                   # le long du mur de la cuisine, vers le nord
        v.vide(26, 2 + n, 10 - n, 26, min(8, 4 + n), 10 - n); v.vide(25, 2 + n, 10 - n, 25, min(8, 4 + n), 10 - n)
        for x in (25, 26):
            v.pose(x, 1 + n, 10 - n, st("d:tole_larmee_escalier", "n"))
        garde(v, 25, 2 + n, 10 - n, "o")
    for x in (22, 23, 24):
        garde(v, x, 6, 5, "s")
    # ------------------------------------------------------------------ sept longues tables fixes et leurs bancs ; une huitième éventrée ; la barricade contre la porte de la cour
    ce, cd = "d:carlingue_grise_escalier", "d:carlingue_grise_dalle"

    def table(x0, z, n, casse=()):
        for i in range(n):
            x = x0 + i
            if i in casse:
                continue
            v.pose(x, 1, z, st(ce, "o", "top") if i == 0 else st(ce, "e", "top") if i == n - 1 else cd + "[type=top]")
            for dz in (-1, 1):
                v.pose(x, 1, z + dz, "spruce_slab[type=bottom]")
    for x0 in (3, 14):
        for z in (8, 12, 16, 20):
            if (x0, z) == (14, 16):
                table(x0, z, 8, casse=(3, 4, 5))
            else:
                table(x0, z, 8)
    v.pose(17, 1, 16, "d:gravats[taille=petit]"); v.pose(19, 1, 16, "d:gravats[taille=petit]")
    for x, z in ((17, 15), (18, 15), (18, 16), (17, 17), (18, 14), (19, 17)):                                             # un feu a pris ici
        v.pose(x, 0, z, "smooth_red_sandstone")
    meubler(v, 0, 1, 0, """
        10 23 s table_renversee ; 14 23 s table_renversee ; 11 22 s d:barricade ; 14 22 s chaise_bois_renversee ; 9 24 s d:barricade ; 15 24 s t1_fut_brule ; 8 24 s matelas_brule
        25 13 o d:barriere_file_attente ; 25 15 o d:barriere_file_attente ; 25 17 o d:barriere_file_attente ; 2 6 e t3_casier_police ; 2 23 e t1_poubelle_metal ; 3 24 n d:chariot_repas ; 4 24 n d:chariot_repas
        12 14 s papiers_au_sol ; 23 9 s t3_boucliers ; 11 10 s t1_sacs_poubelle ; 2 20 e telephone_mural 1 ; 24 23 n t3_sac_secours ; 2 9 e fontaine_eau ; 21 23 s t3_loot_prison_2 ; 12 18 e d:tache_sang ; 23 22 e t3_loot_police_3
        5 8 s nourriture1_loot_nourriture_10 1 ; 8 16 s nourriture2_loot_nourriture_4 1 ; 16 12 s nourriture1_loot_nourriture_10 1""")
    for x in (5, 12, 19, 24):                                            # grosses lampes d'atelier au bout de leur chaîne
        for z in (10, 18):
            if (x, z) in ((19, 18),):
                continue
            v.boite(x, 6, z, x, 7, z, "chain[axis=y]") if v.lire(x, 8, z) <= 1 else v.boite(x, 6, z, x, 7, z, "chain[axis=y]")
            v.pose(x, 8, z, "chain[axis=y]") if v.lire(x, 8, z) <= 1 else None
            v.pose(x, 5, z, "d:lampe_suspendue[taille=grand]")
    meubler(v, 27, 1, 5, """
        1 1 s cuisine_plaques ; 2 1 s cuisine_plaques ; 3 1 s cuisine_plaques ; 4 1 s cuisine_plaques ; 1-4 1 s cuisine_hotte 1 ; 5 1 s cuisine_meuble_bas ; 6 1 s cuisine_evier ; 7 1 s cuisine_evier ; 8 1 s nourriture2_cuisine_meuble_casse
        4 5 . =d:table_metal ; 5 5 . =d:table_metal ; 6 5 . =d:table_metal ; 4 8 e cuve_inox ; 7 8 e cuve_inox ; 1 14 e nourriture3_refrigerateur_ouvert ; 1 16 e nourriture4_loot_nourriture_3 ; 9 9 o t1_poubelle_cuisine ; 8 17 n machine_a_laver ; 6 17 n t2_congelateur_coffre ; 3 17 n cuisine_meuble_bas ; 9 6 o d:extincteur_mural ; 5 11 s d:rayonnage_renverse
        11 1 s nourriture3_etagere_conserves ; 13 1 s crochet_grue 2 ; 15 2 o nourriture4_refrigerateur ; 14 4 n nourriture3_loot_nourriture_2
        12 17 n nourriture3_etagere_conserves ; 15 17 n nourriture2_etagere_conserves_penchee ; 15 13 o nourriture4_etagere_conserves ; 12 14 s t3_etagere_conserves_tombee ; 11 13 e t2_sacs_grain ; 15 8 o t2_bidons_lait ; 13 6 s d:chariot_repas""".replace("13 1 s crochet_grue 2 ; ", "").replace("12 14 s t3_etagere_conserves_tombee", "13 15 s nourriture2_etagere_conserves_tombee"))
    v.boite(29, 5, 6, 31, 12, 7, 0); v.boite(30, 5, 6, 30, 12, 6, "d:gaine_calorifugee"); v.pose(30, 5, 6, "d:gaine_calorifugee")
    engin(v, 34, 7, 9, "grand_groupe_ventilation", "s"); v.pose(38, 7, 12, "d:groupe_ventilation"); engin(v, 12, 11, 12, "grand_groupe_ventilation", "s")
    neons(v, [(4, 11), (11, 11), (17, 17), (24, 17), (5, 21), (31, 11), (36, 8), (35, 17), (31, 19), (39, 19), (39, 7)])
    eclairer(v, "d:neon_plafonnier", 6, hauteur=9)


@batiment("prison_ateliers", "militaire", (45, 18, 29), niveau=3, zones=("prison",), cave=4, unique=True, variantes=1,
          note="ateliers sous trois sheds vitrés : menuiserie, métallerie, couture, magasin d'outils grillagé ; un shed effondré")
def prison_ateliers(v, alea, o):
    X0, X1, Z0, Z1 = 1, 43, 3, 25
    base(v, X0, Z0, X1, Z1, 6, BRIQUE, BET, "d:beton_piste", hs=2)
    # trois sheds est-ouest : pan d'ardoise vers le sud, verrière verticale au nord
    for k, (a, b) in enumerate(((3, 10), (11, 18), (19, 25))):
        prof = b - a
        for x in range(X0, X1 + 1):
            for z in range(a, b + 1):
                y = 7 + int((b - z) * 5 / prof)
                v.pose(x, y, z, "d:tole_grise")
                for yy in range(7, y):
                    e = BRIQUE if x in (X0, X1) else ("d:verriere" if z == a and yy > 7 else (LISSE if z == a else "air"))
                    v.pose(x, yy, z, e)
        for x in range(X0, X1 + 1, 7):
            v.boite(x, 7, a, x, 7 + 5, a, LISSE) if x not in (X0, X1) else None
    for x in range(X0, X1 + 1, 7):                                       # poteaux de rive et poteaux intérieurs
        for z in (2, 26):
            v.boite(x, -3, z, x, 7, z, BET)
        for z in (11, 19):
            if X0 < x < X1:
                v.boite(x, 1, z, x, 6, z, "d:treillis_acier")
    for z in (11, 19):
        for x in range(X0 + 1, X1):
            v.pose(x, 7, z, LISSE)
    for x in (4, 11, 18, 32, 39):
        fen(v, x, 3, 25, "s", 3, 3); fen(v, x, 3, 3, "n", 3, 2)
    for z in (6, 14, 21):
        for x in (X0, X1):
            fen(v, x, 3, z, "e", 2, 3)
    # portes : grande porte au sud, portes de service
    v.boite(24, 1, 25, 30, 5, 25, "air"); v.boite(28, 1, 25, 30, 5, 25, "d:tole_ondulee" if False else "d:tole_grise"); v.boite(23, 1, 25, 23, 6, 25, LISSE); v.boite(31, 1, 25, 31, 6, 25, LISSE); v.boite(23, 6, 25, 31, 6, 25, LISSE)
    v.entree(26, 27, "south")
    v.vide(X0, 1, 12, X0, 2, 12); v.porte(X0, 1, 12, "b:metal_door", "west", ouverte=True); v.entree(0, 12, "west", principale=False)
    v.vide(X1, 1, 17, X1, 2, 17); v.porte(X1, 1, 17, "b:metal_door", "east"); v.entree(44, 17, "east", principale=False)
    # ------------------------------------------------------------------ magasin d'outils grillagé au nord-est, bureau vitré du chef d'atelier au nord-ouest
    v.boite(31, 1, 10, 42, 4, 10, BAR); v.boite(31, 1, 4, 31, 4, 10, BAR); v.vide(35, 1, 10, 35, 2, 10); v.porte(35, 1, 10, "d:porte_grille", "south", ouverte=True)
    v.boite(2, 1, 9, 10, 4, 9, HAUT); v.boite(10, 1, 4, 10, 4, 9, HAUT); v.boite(3, 2, 9, 7, 3, 9, "glass_pane"); v.vide(9, 1, 9, 9, 2, 9); v.porte(9, 1, 9, "b:door_office", "south", ouverte=True); v.boite(2, 5, 4, 10, 5, 9, LISSE)
    meubler(v, 0, 1, 0, """
        3 4 s t3_bureau_travail ; 3 5 n chaise_bureau ; 6 4 s t3_classeur_ouvert ; 7 4 s classeur_metal ; 9 5 o t2_sacoche ; 2 7 e tableau_liege 1 ; 6 7 s papiers_au_sol
        33 4 s t4_etagere_atelier ; 35 4 s t3_etagere_atelier ; 37 4 s etagere_atelier_penchee ; 40 4 s t4_etagere_atelier ; 42 6 o t3_etagere_atelier ; 32 6 e t3_caisse_pieges ; 32 8 e t4_caisse_genie ; 38 8 n t3_etagere_atelier_tombee ; 41 9 n t3_malle_balisage""".replace("41 9 n t3_malle_balisage", "42 9 n t4_caisse_explosifs"))
    # menuiserie (ouest) : établis, piles de planches ; métallerie (est) : tours, établis ; couture au centre nord
    for x, z in ((4, 13), (4, 16), (8, 13), (8, 16)):
        v.conteneur(x, 1, z, "t2_etabli", "south") if (x + z) % 2 else v.meuble(x, 1, z, "etabli_outils", "south") if False else v.conteneur(x, 1, z, "t2_etabli", "north")
    for x, z, l in ((3, 20, 5), (3, 22, 6), (10, 21, 4)):
        for i in range(l):
            v.boite(x + i, 1, z, x + i, 1 + (i % 3 > 0), z, "stripped_oak_log[axis=x]" if z != 22 else "spruce_planks")
    meubler(v, 0, 1, 0, """
        14 22 n t2_outils_jardin ; 13 13 s t3_etabli_outils ; 13 17 s =stonecutter ; 11 15 s =grindstone[face=floor] ; 16 24 n t1_pots_peinture
        13 5 s t2_machine_coudre ; 15 5 s t2_machine_coudre ; 17 5 s t2_machine_coudre ; 21 5 s t2_machine_coudre ; 24 4 s t2_etagere_vetements ; 27 4 s t3_etagere_vetements_penchee ; 13 8 n t1_panier_linge ; 20 8 s table_cuisine ; 23 8 s cartons_eventres ; 13 6 n tabouret_bar ; 15 6 n tabouret_bar ; 17 6 n tabouret_bar
        33 13 s t4_etabli_outils ; 36 13 s etabli_outils ; 40 13 s t3_etabli_outils ; 39 17 s =anvil ; 33 17 s pompe_industrielle ; 36 17 s moteur_diesel ; 40 21 o t3_extincteur_chariot ; 34 23 n t4_futs ; 37 23 n t3_jerricans_essence ; 40 24 n t2_servante ; 32 21 s touret_cable
        21 13 s convoyeur ; 21 14 s convoyeur ; 21 15 s convoyeur ; 21 16 s convoyeur ; 21 17 s convoyeur ; 19 15 s t2_cartons ; 23 16 s t1_palette_cartons ; 21 21 s chariot_elevateur ; 25 14 s papiers_au_sol""")
    neons(v, [(6, 6)])
    for x in (5, 12, 19, 26, 33, 40):                                    # lampes d'atelier pendues aux poutres
        for z in (14, 22) if x < 30 else (7, 14):
            y = next((k for k in range(5, 13) if v.lire(x, k, z) > 1), 0)
            if y > 6 and v.lire(x, 5, z) == 1:
                v.boite(x, 6, z, x, y - 1, z, "chain[axis=y]"); v.pose(x, 5, z, "d:lampe_suspendue[taille=grand]")
    import _degats as G
    G.toit_effondre(v, 32, 19, 42, 24, vers="south", matiere="d:tole_grise")
    hors_circulation(v, X0, 5, Z0, X1, 16, Z1)
    eclairer(v, "d:neon_plafonnier", 5, hauteur=12)


@batiment("prison_infirmerie", "militaire", (37, 17, 29), niveau=4, zones=("prison",), cave=4, unique=True, variantes=1,
          note="infirmerie en L, enduit blanc : accueil, soins, dortoir de six lits, pharmacie grillagée, chambre d'isolement, bureau du médecin")
def prison_infirmerie(v, alea, o):
    B0 = "d:enduit_blanc"
    base(v, 2, 3, 34, 14, 4, B0, PIERRE, "d:linoleum_gris"); base(v, 2, 14, 14, 25, 4, B0, PIERRE, "d:linoleum_gris")
    v.vide(3, 1, 14, 13, 4, 14)
    S = rect(2, 3, 34, 14) | rect(2, 14, 14, 25)
    for x, z in ((2, 3), (34, 3), (34, 14), (2, 25), (14, 25), (14, 14)):
        v.boite(x, 1, z, x, 4, z, LISSE)
    v.boite(2, 5, 3, 34, 5, 14, LISSE); v.boite(2, 5, 14, 14, 5, 25, LISSE)
    T, i = {(x + a, z + b) for x, z in S for a in (-1, 0, 1) for b in (-1, 0, 1)}, 0
    while T:
        bT = {q for q in T if any((q[0] + p, q[1] + r) not in T for p, r in ((1, 0), (-1, 0), (0, 1), (0, -1)))}
        colonne(v, bT, 6 + i // 2, 6 + i // 2, "deepslate_tile_slab[type=%s]" % ("bottom" if i % 2 == 0 else "top"))
        for q in T - bT:
            if i % 2 == 0 and v.lire(q[0], 6 + i // 2, q[1]) == 0:
                v.pose(q[0], 6 + i // 2, q[1], "air")
        T, i = T - bT, i + 1
    etage(v, 2, 0, 3, [
        "",
        " .....+........+...............  ",
        " .....+........+...............  ",
        " .....+........+...............  ",
        " .....+........+...............  ",
        " ++D+++++D++++++...............  ",
        " .............._...............  ",
        " .............._...............  ",
        " ..........+++++++D++++++D+++++  ",
        " ..........+.......+...........  ",
        " ..........+.......+...........  ".replace("  ", "  "),
        "", "", "", "", "", "",
        " ........... ", " ........... "], h=4, mur=B0, cloison="d:carrelage_vert", sol="d:linoleum_gris", plafond=LISSE, porte="d:porte_sanitaires")
    return infirmerie_suite(v, alea, B0)


def infirmerie_suite(v, alea, B0):
    # aile sud : accueil et attente ; cloison du bureau du médecin
    v.boite(3, 1, 20, 13, 4, 20, "d:carrelage_vert"); v.vide(8, 1, 20, 8, 2, 20); v.porte(8, 1, 20, "b:door_office", "south", ouverte=True)
    # façade sud de l'aile : porte, croix blanche dans un carré vert
    v.vide(5, 1, 25, 6, 2, 25); v.porte(5, 1, 25, "b:metal_door", "south", "right"); v.porte(6, 1, 25, "b:metal_door", "south", "left", True); v.entree(5, 27, "south")
    v.boite(4, 0, 26, 7, 0, 26, LISSE); v.boite(4, 3, 26, 7, 3, 26, "smooth_stone_slab[type=bottom]")
    v.vide(34, 1, 9, 34, 2, 9); v.porte(34, 1, 9, "b:metal_door", "east"); v.entree(35, 9, "east", principale=False)
    v.boite(16, 1, 14, 20, 5, 14, BAS)
    for a, b in ((18, 2), (18, 3), (18, 4), (17, 3), (19, 3)):
        v.pose(a, b, 14, "quartz_pillar")
    for x in (10,):
        fen(v, x, 2, 25, "s", 2, 2)
    for z in (17, 22):
        fen(v, 2, 2, z, "e", 2, 2); fen(v, 14, 2, z, "e", 2, 2)
    for x in (4, 10, 19, 24, 29):
        fen(v, x, 2, 3, "n", 2, 2)
    for x in (23, 29):
        fen(v, x, 2, 14, "s", 2, 2)
    fen(v, 34, 2, 5, "e", 2, 2)
    meubler(v, 2, 1, 3, """
        1 1 s soins4_etagere_medicale ; 3 1 s soins5_armoire_pharmacie ; 4 1 s soins4_armoire_pharmacie ; 1 3 s soins3_etagere_medicale_penchee ; 5 3 o soins4_cartons_medicaux_eventres ; 4 4 n t4_caisse_medicale
        7 1 s lit_hopital ; 7 1 s d:lampe_suspendue 3 ; 9 1 s moniteur_medical ; 11 1 s armoire_pharmacie ; 12 1 s paillasse_labo ; 13 3 o soins4_chariot_soins_renverse ; 14 1 s lavabo_colonne ; 7 4 e fauteuil_roulant_renverse ; 10 3 e d:tache_sang
        17 2 s lit_hopital ; 20 2 s lit_hopital ; 23 2 s lit_hopital_renverse ; 26 2 s lit_hopital ; 29 2 s lit_hopital ; 18 1 s table_chevet ; 21 1 s pied_perfusion ; 24 1 s soins2_loot_medical_3 ; 27 1 s table_chevet ; 30 1 s t3_trousse_soins ; 19 4 s paravent_hopital ; 28 5 s t3_brancard ; 31 6 o fauteuil_roulant ; 25 6 s matelas_brule
        12 9 s lit_hopital ; 17 9 o toilettes ; 17 10 o lavabo_colonne ; 12 10 s d:tableau_compteur_jours 1
        20 9 s t4_bureau_travail ; 20 10 n chaise_bureau ; 23 9 s t3_classeur_ouvert ; 24 9 s bibliotheque ; 30 10 n t4_sac_infirmier ; 27 10 n soins5_etagere_medicale_tombee ; 30 9 o t5_glaciere_vaccins ; 25 10 s papiers_au_sol
        1 8 e d:siege_gare ; 1 11 e d:siege_gare ; 9 12 o comptoir_accueil ; 9 13 o comptoir_accueil ; 9 14 o comptoir_accueil ; 11 13 o t3_classeur_metal ; 10 15 n chaise_bureau_renversee ; 3 15 n plante_morte ; 9 10 o fontaine_eau
        1 19 e casier_militaire ; 1 20 e t3_casier_police ; 11 21 n telephone_mural 1 ; 11 18 o t1_distributeur_snacks ; 9 21 n banc_eglise ; 6 19 s papiers_au_sol""".replace("7 1 s d:lampe_suspendue 3 ;", "").replace("7 1 s lit_hopital ; ", "7 2 s lit_hopital ; ").replace("12 9 s lit_hopital", "12 10 s lit_hopital").replace("12 10 s d:tableau_compteur_jours 1", "15 9 s d:tableau_compteur_jours 1").replace("27 10 n soins5_etagere_medicale_tombee", "26 10 s soins5_etagere_medicale_tombee").replace("25 10 s papiers_au_sol", "22 10 s papiers_au_sol"))
    neons(v, [(5, 6), (12, 6), (22, 7), (30, 7), (8, 10), (15, 13), (26, 13), (8, 17), (8, 23)])
    hors_circulation(v, 1, 5, 2, 35, 12, 26)
    eclairer(v, "d:neon_plafonnier", 6)


@batiment("prison_chapelle", "militaire", (17, 28, 31), niveau=3, zones=("prison",), cave=4, unique=True, variantes=1,
          note="petite chapelle de pierre : clocheton, bancs, toit crevé au-dessus du chœur, cachette derrière l'autel")
def prison_chapelle(v, alea, o):
    X0, X1, Z0, Z1 = 2, 14, 3, 25
    v.boite(X0, -3, Z0, X1, 0, Z1, PIERRE); v.vide(X0 + 1, 1, Z0 + 1, X1 - 1, 7, Z1 - 1); v.boite(X0 + 1, 0, Z0 + 1, X1 - 1, 0, Z1 - 1, SOL)
    v.murs(X0, 1, Z0, X1, 7, Z1, PIERRE)
    for z in range(Z0 + 2, Z1, 5):                                       # contreforts, fenêtres hautes entre eux
        for x, s in ((X0 - 1, "e"), (X1 + 1, "o")):
            v.boite(x, -3, z, x, 5, z, PIERRE); v.pose(x, 6, z, st("stone_brick_stairs", s))
        if z + 2 < Z1 - 1:
            for x in (X0, X1):
                v.boite(x, 3, z + 2, x, 6, z + 3, "light_blue_stained_glass_pane" if (z // 5) % 2 else "yellow_stained_glass_pane")
    v.toit_pentes(X0, Z0, X1, Z1, 8, "deepslate_tile_stairs", axe="z", pignon=PIERRE, debord=1)
    # façade sud : portail en ogive, rosace, clocheton
    v.vide(7, 1, Z1, 9, 3, Z1); v.pose(8, 4, Z1, "glass_pane"); v.pose(7, 3, Z1, st("stone_brick_stairs", "o", "top")); v.pose(9, 3, Z1, st("stone_brick_stairs", "e", "top"))
    v.porte(8, 1, Z1, "dark_oak_door", "south", ouverte=True); v.pose(7, 1, Z1, PIERRE); v.pose(7, 2, Z1, PIERRE); v.pose(9, 1, Z1, PIERRE); v.pose(9, 2, Z1, PIERRE); v.pose(8, 3, Z1, "glass_pane")
    for a in (7, 8, 9):                                                  # rosace : bleu aux coins, jaune en rayons
        for b in (8, 9, 10):
            v.pose(a, b, Z1, "light_blue_stained_glass_pane" if a != 8 and b != 9 else "yellow_stained_glass_pane")
    for a in (6, 10):                                                    # portail en avancée : piédroits, arc, larmier
        v.boite(a, 0, Z1 + 1, a, 3, Z1 + 1, PIERRE)
    v.pose(6, 4, Z1 + 1, st("stone_brick_stairs", "e")); v.pose(10, 4, Z1 + 1, st("stone_brick_stairs", "o")); v.boite(7, 4, Z1 + 1, 9, 4, Z1 + 1, PIERRE); v.pose(7, 3, Z1 + 1, st("stone_brick_stairs", "o", "top")); v.pose(9, 3, Z1 + 1, st("stone_brick_stairs", "e", "top"))
    v.boite(7, 5, Z1 + 1, 9, 5, Z1 + 1, "stone_brick_slab[type=bottom]")
    v.boite(6, 0, Z1 + 1, 10, 0, Z1 + 3, LISSE); v.entree(8, Z1 + 5, "south")
    for y in range(14, 20):
        v.murs(7, y, Z1 - 4, 9, y, Z1 - 2, PIERRE) if y < 15 or y == 19 else None
        if 15 <= y < 19:
            for x, z in ((7, Z1 - 4), (9, Z1 - 4), (7, Z1 - 2), (9, Z1 - 2)):
                v.pose(x, y, z, PIERRE)
    v.pose(8, 18, Z1 - 3, "chain[axis=y]"); v.pose(8, 17, Z1 - 3, "d:lanterne_fer[facing=south,pose=plafond]") if False else v.pose(8, 17, Z1 - 3, "gold_block") if False else v.pose(8, 17, Z1 - 3, "anvil[facing=south]") if False else None
    arete(v, rect(6, Z1 - 5, 10, Z1 - 1), 20, "deepslate_tile_stairs", "bottom", "deepslate_tiles"); arete(v, rect(7, Z1 - 4, 9, Z1 - 2), 21, "deepslate_tile_stairs", "bottom", "deepslate_tiles"); v.pose(8, 22, Z1 - 3, "deepslate_tiles"); v.pose(8, 23, Z1 - 3, "lightning_rod[facing=up]")
    # porte de côté, sacristie derrière l'autel
    v.boite(X0 + 1, 1, 8, X1 - 1, 5, 8, "d:lambris_blanc" if False else HAUT); v.vide(4, 1, 8, 4, 2, 8); v.porte(4, 1, 8, "dark_oak_door", "south", ouverte=True)
    v.vide(X1, 1, 5, X1, 2, 5); v.porte(X1, 1, 5, "dark_oak_door", "east"); v.entree(X1 + 1, 5, "east", principale=False)
    v.boite(X0 + 1, 0, 9, X1 - 1, 0, 11, "polished_diorite"); v.boite(7, 1, 10, 9, 1, 10, "polished_diorite")
    for z in range(14, 23, 2):
        for x in (4, 10):
            if (x, z) != (10, 18):
                v.meuble(x, 1, z, "banc_eglise", "north")
    meubler(v, 0, 1, 0, """
        6 9 s bougeoir ; 10 9 s bougeoir ; 12 10 s =lectern ; 10 18 s d:gravats ; 13 23 o t1_paquets_journaux ; 3 23 e d:siege_gare ; 8 16 s papiers_au_sol
        12 4 s t3_etagere_vetements ; 3 4 e t4_cantine ; 3 6 e t4_sac_a_dos ; 7 4 s t3_valise_arme ; 9 4 s bibliotheque ; 10 7 n t4_caisse_munitions_bois ; 6 7 n chaise_bois_renversee""".replace("10 18 s d:gravats ;", "").replace("3 23 e d:siege_gare ;", ""))
    import _degats as G
    G.trou_toit(v, 9, 14, rayon=3, matiere="cobbled_deepslate")
    for z in (6, 12, 17, 22):                                            # quatre lampes au bout de leur chaîne, une a disparu avec le toit
        y = next((k for k in range(6, 20) if v.lire(8, k, z) > 1), 0)
        if y > 7:
            v.boite(8, 7, z, 8, y - 1, z, "chain[axis=y]"); v.pose(8, 6, z, "d:lampe_suspendue[taille=moyen]")
    hors_circulation(v, X0, 6, Z0, X1, 22, Z1)


@batiment("prison_blanchisserie", "militaire", (39, 28, 25), niveau=3, zones=("prison",), cave=4, unique=True, variantes=1,
          note="douches collectives, vestiaire, blanchisserie et chaufferie avec sa haute cheminée de brique")
def prison_blanchisserie(v, alea, o):
    M = "d:brique_claire"
    base(v, 2, 3, 29, 20, 5, M, BET, SOL); terrasse(v, 2, 3, 29, 20, 5 + 1)
    base(v, 29, 6, 36, 20, 7, M, BET, "d:beton_piste"); terrasse(v, 29, 6, 36, 20, 8)
    for x in (2, 11, 20, 29):
        v.boite(x, -3, 21, x, 6, 21, BET); v.boite(x, -3, 2, x, 6, 2, BET)
    etage(v, 2, 0, 3, [
        "",
        " ...........+............. ",
        " ...........+............. ",
        " ...........+............. ",
        " ...........+............. ",
        " ...........+............. ",
        " ...........+............. ",
        " ...........+............. ",
        " ++++_++++_++............. ",
        " ...........+............. ",
        " ...........+............. ",
        " ...........D............. ",
        " ...........+............. ",
        " ...........+............. ",
        " ...........+............. ",
        " ...........+............. ",
        " ...........+............. "], h=5, mur=M, cloison="d:carrelage_blanc", sol=SOL, plafond=None, porte="b:metal_door", sols=[(1, 1, 11, 8, "d:carrelage_blanc")])
    v.murs(2, 1, 3, 14, 3, 10, "d:carrelage_blanc") if False else None
    # douches : pommeaux le long de trois murs, caniveau, paroi basse au milieu
    for x in range(4, 13, 2):
        v.meuble(x, 1, 4, "douche_murale", "south")
    for z in (6, 8):
        v.meuble(3, 1, z, "douche_murale", "east"); v.meuble(13, 1, z, "douche_murale", "west")
    v.boite(5, 1, 7, 11, 1, 7, "d:carrelage_blanc"); v.boite(5, 0, 8, 11, 0, 8, "d:grille_toit") if False else None
    # vestiaire, blanchisserie
    meubler(v, 2, 1, 3, """
        1 9 e casiers_ecole ; 1 10 e t2_casiers_ecole ; 1 11 e casiers_ecole_ouverts ; 1 13 e t3_casiers_ecole_ouverts ; 1 14 e casiers_ecole ; 5 12 s banc_eglise ; 5 14 s banc_eglise ; 10 9 o lavabo_colonne ; 11 14 o t1_tas_vetements ; 9 16 n t1_sacs_poubelle ; 4 16 n t3_sac_police ; 8 10 s papiers_au_sol
        13 1 s machine_a_laver ; 14 1 s t1_machine_a_laver ; 15 1 s machine_a_laver ; 16 1 s machine_a_laver ; 17 1 s t1_machine_a_laver ; 18 1 s machine_a_laver ; 20 1 s t2_etagere_vetements ; 22 1 s etagere_vetements ; 24 1 s t3_etagere_vetements_penchee
        16 6 s table_cuisine ; 18 6 s table_cuisine ; 16 9 s t1_panier_linge ; 21 6 s t1_panier_linge ; 23 6 s t2_etagere_vetements_tombee ; 15 12 s portant_vetements ; 18 12 s portant_vetements ; 22 12 s t2_etagere_vetements ; 14 15 n t1_chariot_menage ; 20 16 n t3_etagere_vetements ; 24 15 n t2_bac_rangement ; 17 15 s cartons_eventres""")
    # chaufferie : deux chaudières, charbon, cheminée
    ce = "d:carlingue_grise_escalier"
    for z in (9, 14):                                                    # deux chaudières couchées : corps riveté aux angles arrondis, porte de foyer, cadrans, volant, départ de vapeur
        v.boite(32, 1, z, 34, 3, z + 2, "d:carlingue_grise")
        for x in (32, 33, 34):
            v.pose(x, 3, z, st(ce, "s")); v.pose(x, 3, z + 2, st(ce, "n")); v.pose(x, 1, z, st(ce, "s", "top")); v.pose(x, 1, z + 2, st(ce, "n", "top"))
        v.pose(32, 2, z, "d:panneau_carlingue_brule"); v.pose(32, 2, z + 2, "d:panneau_carlingue_brule"); v.pose(32, 1, z + 1, "d:panneau_carlingue_brule"); v.pose(32, 2, z + 1, "d:panneau_cadrans" if "heraliz_decors:panneau_cadrans" in B.DEFS and B.DEFS["heraliz_decors:panneau_cadrans"]["plein"] else "d:carlingue_grise")
        v.pose(31, 2, z + 1, "d:vanne_volant[facing=west]") if "panneau_cadrans" not in v.nom_de(32, 2, z + 1) else None
        v.pose(33, 4, z + 1, "d:gros_tuyau_gris"); v.pose(33, 5, z + 1, "d:gros_tuyau_gris")
    for z in range(10, 16):
        v.pose(33, 6, z, "d:gros_tuyau_gris")
    for x, z in ((34, 18), (35, 18), (35, 17), (34, 19), (35, 19)):
        v.pose(x, 1, z, "d:tas_charbon[taille=%s]" % ("grand" if x == 35 else "moyen"))
    for y in range(-3, 25):                                              # la cheminée, dehors au nord
        w = 1
        for x in range(31, 34):
            for z in range(3, 6):
                if (x, z) != (32, 4) or y < 1:
                    v.pose(x, y, z, "gray_terracotta" if y < 23 else LISSE)
    v.boite(32, 1, 4, 32, 24, 4, 0)
    meubler(v, 0, 1, 0, "30 8 e armoire_electrique ; 30 18 e t3_etabli_outils ; 30 16 e t3_extincteurs ; 32 19 n t4_caisse_explosifs ; 35 12 o t3_jerricans_essence ; 30 12 e pompe_industrielle")
    # portes et fenêtres
    v.vide(8, 1, 20, 8, 2, 20); v.porte(8, 1, 20, "b:metal_door", "south"); v.entree(8, 22, "south")
    v.vide(20, 1, 20, 21, 2, 20); v.porte(20, 1, 20, "b:metal_door", "south", "right", True); v.porte(21, 1, 20, "b:metal_door", "south", "left", True); v.entree(20, 22, "south", principale=False)
    v.vide(29, 1, 14, 29, 2, 14); v.porte(29, 1, 14, "b:metal_door", "west", ouverte=True)
    v.vide(36, 1, 10, 36, 2, 10); v.porte(36, 1, 10, "b:metal_door", "east"); v.entree(37, 10, "east", principale=False)
    for x in (4, 11, 14, 24):
        fen(v, x, 3, 20, "s", 3, 2)
    for x in (5, 9, 17, 23):
        fen(v, x, 4, 3, "n", 3, 1)
    for z in (7, 14):
        fen(v, 2, 4, z, "e", 3, 1)
    fen(v, 36, 4, 14, "e", 3, 2); fen(v, 31, 4, 20, "s", 3, 2)
    v.pose(18, 8, 8, "d:groupe_ventilation"); engin(v, 22, 8, 10, "grand_groupe_ventilation", "s")
    neons(v, [(8, 6), (8, 15), (18, 7), (25, 7), (18, 16), (32, 17)])
    hors_circulation(v, 30, 4, 7, 35, 7, 19)
    eclairer(v, "d:neon_plafonnier", 6, hauteur=8)
