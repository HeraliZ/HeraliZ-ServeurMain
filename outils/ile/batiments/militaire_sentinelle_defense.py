"""Base Sentinelle : portail à chicane, deux miradors, abri radio enterré, dépôt à demi enterré (salle à carte bleue), groupe électrogène, héliport."""
import math

from _militaire import *  # noqa: F401,F403
from _militaire import batiment, avec, etage, coin, ventilation, lampes, rail, rampe, sacs, socle, hazard, arche, pignon, porte_salle, engin, butte, loger, Volume  # noqa: F401

VUES = {"sentinelle_portail": [("Arrivée par la route", 20.0, 2.62, 41.0, 180, 2), ("La chicane", 14.5, 2.62, 30.0, 200, 6), ("Poste de garde", 34.4, 2.62, 18.4, 130, 8)],
        "sentinelle_mirador_beton": [("Cabine", 8.4, 15.62, 8.4, 135, 10)], "sentinelle_mirador_acier": [("Plate-forme", 8.6, 11.62, 8.6, 140, 12)],
        "sentinelle_abri_radio": [("Salle radio", 19.4, 0.62, 13.4, 120, 6), ("Chiffre et batteries", 9.4, 0.62, 8.5, 80, 8)],
        "sentinelle_depot_enterre": [("Première alvéole", 19.0, 2.62, 36.5, 180, 0), ("Porte de la soute", 37.0, 2.62, 36.0, 180, 0), ("Dans la soute", 41.4, 2.62, 30.4, 145, 6), ("Couloir du fond", 14.0, 2.62, 15.0, 270, 4)],
        "sentinelle_generateurs": [("Salle des machines", 3.6, 2.62, 12.4, 225, 4), ("Tableau électrique", 18.4, 2.62, 12.4, 125, 8)],
        "sentinelle_heliport": [("Le H", 15.5, 2.62, 30.0, 180, 10), ("Abri", 30.4, 2.62, 13.4, 130, 6)]}
TERRE, SABLE_T = "coarse_dirt", "d:sable_tasse"


@batiment("sentinelle_portail", "militaire", (40, 13, 44), niveau=4, zones=("base_sentinelle", "aerodrome"), cave=3, unique=True,
          note="portail : barrières, chicane de blocs de béton et de sacs de sable, poste de garde avec toit-terrasse, abri de contrôle, projecteurs ; la route passe au milieu (x 15 à 24)")
def sentinelle_portail(v, alea, o):
    M, P, S = SABLE, BETON, SOMBRE
    v.notes["passage"] = [{"p": [19, 0, 43], "face": "south"}, {"p": [19, 0, 0], "face": "north"}]
    # chaussée et accotements
    v.boite(15, 0, 0, 24, 0, 43, "black_wool")
    v.usure(15, 0, 0, 24, 0, 43, "black_wool", "d:bitume_fissure", 0.10)
    v.boite(14, 0, 0, 14, 0, 43, "gravel")
    v.boite(25, 0, 0, 25, 0, 43, "gravel")
    for z in (14, 15, 22, 23):
        for x in range(15, 25):
            v.pose(x, 0, z, "d:marquage_jaune" if z in (14, 23) else "black_wool")
    # mur d'enceinte de part et d'autre (raccord à x = 0 et x = 39), portique
    for x in list(range(0, 14)) + list(range(26, 40)):
        if not 27 <= x <= 37:
            mur_t(v, x, 18, x % 3 == 1)
    for x in (13, 26):
        v.boite(x, -3, 17, x, 7, 19, P)
    v.boite(12, 7, 18, 27, 8, 18, P)
    v.boite(12, 9, 17, 27, 9, 19, "d:beton_banche_dalle[type=bottom]")
    for x in (14, 19, 25):
        v.pose(x, 6, 18, "d:projecteur[pose=plafond,facing=south]")
    v.pose(19, 8, 19, "d:projecteur[pose=mur,facing=south]")
    # barrières levantes : une baissée, une levée cassée ; grille coulissante à demi ouverte
    for x in range(15, 20):
        if x % 2:
            v.pose(x, 1, 23, "d:barrage_routier[facing=south]")
    v.boite(14, 1, 23, 14, 1, 23, S)
    v.boite(25, 1, 14, 25, 1, 14, S)
    for i in range(5):
        v.pose(25, 2 + i, 14, "red_concrete" if i % 2 == 0 else "white_concrete")
    v.boite(15, 1, 18, 18, 4, 18, "iron_bars")
    # chicane : blocs de béton en quinconce sur la route, sacs et hérissons
    for x, z in ((15, 27), (16, 27), (17, 27), (18, 27), (24, 31), (23, 31), (22, 31), (21, 31), (15, 35), (16, 35), (17, 35), (18, 35), (24, 10), (23, 10), (22, 10), (15, 6), (16, 6), (17, 6)):
        v.pose(x, 1, z, P)
        v.pose(x, 2, z, "d:beton_banche_dalle[type=bottom]")
    for x, z in ((21, 38), (24, 38), (13, 30), (26, 27), (27, 33)):
        v.pose(x, 1, z, "u:herisson[facing=%s]" % ("south" if x % 2 else "east"))
    for x in list(range(4, 13)) + list(range(27, 36)):
        if x % 2 == 0:
            v.pose(x, 1, 24, "u:barbeles[facing=south]")
    # nid de mitrailleuse à l'ouest
    sacs(v, [(8, 26), (8, 27), (8, 28), (9, 29), (10, 29), (11, 29), (12, 28), (12, 27)], 1, 2)
    v.pose(10, 2, 29, AIR)
    v.boite(8, 0, 25, 12, 0, 29, SABLE_T)
    coin(v, 9, 1, 27, "t5_mitrailleuse_trepied", "south")
    coin(v, 9, 1, 25, "t4_caisses_munitions", "south")
    v.pose(10, 3, 27, "u:filet_camouflage[facing=south]")
    # poste de garde à l'est (x 27..37, z 9..19), toit accessible
    L = ["####==#####", "#G,.B,.C.c#", "#...n.....#", "#.........=", "%....d,...=", "%.........#", "<.........#", "%......++v#", "%......#.t#", "%......#l.#", "##%%%%#####"]
    L[7], L[8], L[9] = "%.S,...+v+#", "%......+.t#", "%......+l.#"
    etage(v, 0, 3, L, {"G": "t4_etagere_militaire s", "B": "t4_bureau_militaire s; ecran_mural s 3", "C": "t4_armoire_fusils_ouverte s", "c": "t4_casier_militaire s", "n": "chaise_bureau n", "d": "t5_table_tactique s", "S": "canape_use n",
                       "t": "toilettes w", "l": "lavabo_colonne e"}, 27, 9, mur=M, cloison=CREPI, sol="d:linoleum_gris", vitre=VITRE_G, porte="b:door_office", portes={"<": "d:porte_douane w"}, bas=None, lum=0.8, plafond=P)
    v.boite(26, 4, 8, 38, 4, 20, P)
    v.murs(26, 5, 8, 38, 5, 20, M)
    v.murs(27, -3, 9, 37, -1, 19, P)
    socle(v, 27, 9, 37, 19, P, 1, de=M)
    for i in range(4):                                               # escalier extérieur au nord vers le toit
        v.boite(33 - i, 1 + i, 7, 33 - i, 1 + i, 7, "d:beton_banche_escalier[facing=west]")
        for y in range(1, 1 + i):
            v.pose(33 - i, y, 7, P)
    v.boite(26, 1, 7, 29, 4, 7, P)
    v.boite(27, 5, 8, 29, 5, 8, AIR)
    rail(v, 26, 7, 29, 7, 5, "north")
    for x, z in ((29, 18), (30, 18), (31, 18), (36, 18), (36, 17)):
        v.pose(x, 5, z, "c:sacs_sable")
        v.pose(x, 6, z, "c:sacs_sable")
    coin(v, 33, 5, 17, "t5_mitrailleuse_trepied", "south")
    coin(v, 30, 5, 13, "t4_caisse_munitions_bois", "south")
    v.pose(35, 5, 11, "d:antenne_parabolique[facing=south]")
    # aubette de contrôle à l'ouest
    v.piece(9, 0, 19, 12, 4, 22, mur=M, sol=LINO, plafond=P)
    v.boite(9, 4, 19, 13, 4, 23, "d:beton_banche_dalle[type=bottom]")
    v.boite(10, 2, 22, 11, 3, 22, VITRE)
    v.boite(12, 2, 20, 12, 3, 21, VITRE)
    v.porte(10, 1, 19, "d:porte_douane", "north")
    coin(v, 10, 1, 21, "t4_bureau_militaire", "north")
    v.murs(9, -3, 19, 12, -1, 22, P)
    v.boite(9, 0, 17, 12, 0, 18, LINO)
    v.vide(9, 1, 17, 12, 3, 18)
    for x in (9, 10, 11):
        v.pose(x, 0, 17, LINO)
    for x, z, n, f in ((5, 27, "t4_filet_camouflage", "south"), (29, 26, "t4_caisse_bois_longue", "south"), (7, 14, "t4_jerricans", "south"), (28, 5, "t4_futs", "south")):
        coin(v, x, 1, z, n, f)
    v.conteneur(8, 1, 7, "vehicules_pick_up", "west")
    v.entree(19, 42, "south")
    v.entree(19, 1, "north", principale=False)
    v.entree(29, 25, "south", principale=False)
    v.entree(5, 25, "south", principale=False)
    v.entree(6, 12, "south", principale=False)


def mur_t(v, x, z, joint=False, h=4, y=0, axe="x"):
    """Tranche d'un bloc du mur d'enceinte : semelle large, voile de béton de 4 de haut, barbelés dessus. axe : sens du mur."""
    P = BETON
    dx, dz = (0, 1) if axe == "x" else (1, 0)
    v.boite(x, y - 2, z, x, y + h, z, P if not joint else "d:beton_piste")
    for s in (-1, 1):
        f = {("x", -1): "south", ("x", 1): "north", ("z", -1): "east", ("z", 1): "west"}[(axe, s)]
        if v.dedans(x + dx * s, y + 1, z + dz * s) and v.lire(x + dx * s, y + 1, z + dz * s) == 0:
            v.pose(x + dx * s, y + 1, z + dz * s, "d:beton_banche_escalier[facing=%s]" % f)
    v.pose(x, y + h + 1, z, "u:barbeles[facing=%s]" % ("south" if axe == "x" else "east"))


@batiment("sentinelle_mirador_beton", "militaire", (13, 22, 13), niveau=4, zones=("base_sentinelle", "aerodrome", "prison"), cave=3, variantes=2, note="mirador de béton : escalier intérieur, cabine vitrée à 13 de haut, projecteurs, toit débordant")
def sentinelle_mirador_beton(v, alea, o):
    P, (M, MU, _), S = BETON, teinte(o), SOMBRE
    # fût carré de 7, percé de fentes ; escalier tournant d'un bloc de large
    v.boite(3, -3, 3, 9, 0, 9, P)
    v.murs(3, 1, 3, 9, 12, 9, M)
    for x, z in ((3, 3), (3, 9), (9, 3), (9, 9)):
        v.boite(x, 1, z, x, 12, z, P)
    v.vide(4, 1, 4, 8, 12, 8)
    v.boite(5, 1, 5, 7, 12, 7, P)                                    # noyau
    tour = [(4, 7), (4, 6), (4, 5), (4, 4), (5, 4), (6, 4), (7, 4), (8, 4), (8, 5), (8, 6), (8, 7), (8, 8), (7, 8), (6, 8), (5, 8), (4, 8)]
    # montée : quatre côtés, trois marches et un palier d'angle par côté
    sens = ["north", "north", "north", None, "east", "east", "east", None, "south", "south", "south", None, "west", "west", "west", None]
    y, k = 0, 0
    while y < 12:
        x, z = tour[k % 16]
        f = sens[k % 16]
        if f:
            y += 1
            v.pose(x, y, z, "stone_stairs[facing=%s]" % f)
        else:
            v.pose(x, y, z, LINO)
        for q in range(1, 4):
            if y + q <= 12:
                v.pose(x, y + q, z, AIR)
        k += 1
    for x, y, z in ((6, 3, 7), (5, 5, 6), (6, 7, 5), (7, 9, 6), (6, 11, 7)):      # hublots éclairés dans le noyau, un par volée
        v.pose(x, y, z, "sea_lantern")
    v.boite(4, 0, 8, 6, 0, 8, LINO)
    v.vide(5, 1, 9, 5, 2, 9)
    v.porte(5, 1, 9, "d:porte_douane", "south")
    for y0, (x, z, x2, z2) in zip((3, 5, 7, 9), ((6, 3, 6, 3), (9, 6, 9, 6), (6, 9, 6, 9), (3, 6, 3, 6))):
        v.boite(x, y0, z, x2, y0 + 1, z2, AIR)
    # cabine : plancher à 13, débord de 2, vitrée sur les quatre côtés
    v.boite(1, 12, 1, 11, 12, 11, P)
    v.boite(2, 13, 2, 10, 13, 10, LINO)
    v.murs(1, 13, 1, 11, 13, 11, P)
    v.vide(2, 14, 2, 10, 17, 10)
    v.murs(2, 14, 2, 10, 14, 10, M)
    v.murs(2, 15, 2, 10, 16, 10, VITRE)
    v.murs(2, 17, 2, 10, 17, 10, S)
    for x, z in ((2, 2), (2, 10), (10, 2), (10, 10), (6, 2), (6, 10), (2, 6), (10, 6)):
        v.boite(x, 15, z, x, 16, z, S)
    v.pose(4, 15, 2, AIR)
    # arrivée de l'escalier dans la cabine : trémie dégagée au-dessus des dernières marches
    for q in range(max(0, k - 5), k):
        x, z = tour[q % 16]
        for yy in (12, 13):
            if "stairs" not in v.nom_de(x, yy, z):
                v.pose(x, yy, z, AIR)
        v.pose(x, 14, z, AIR)
    x, z = tour[(k - 1) % 16]
    dx, dz = VEC[sens[(k - 1) % 16] or "north"]
    v.pose(x, 13, z, "stone_stairs[facing=%s]" % (sens[(k - 1) % 16] or sens[(k - 2) % 16]))
    v.pose(x, 12, z, P)
    v.boite(0, 18, 0, 12, 18, 12, P)
    v.boite(1, 19, 1, 11, 19, 11, "d:beton_banche_dalle[type=bottom]")
    v.boite(6, 19, 6, 6, 21, 6, "lightning_rod[facing=up]")
    for x, z, f in ((6, 0, "north"), (6, 12, "south"), (0, 6, "west"), (12, 6, "east")):
        v.pose(x, 17, z, "d:projecteur[pose=plafond,facing=%s]" % f)
    for x, z, n, f in ((9, 9, "t4_caisses_munitions", "west"), (9, 3, "t5_poste_observation", "west"), (3, 3, "t4_etagere_militaire_penchee", "south"), (9, 6, "d:chaise_metal", "west")):
        if v.libre(x, 14, z):
            coin(v, x, 14, z, n, f)
    v.pose(7, 17, 7, "d:lampe_urgence")
    v.boite(4, 0, 10, 6, 0, 11, LINO)
    sacs(v, [(3, 11), (3, 12), (7, 11), (7, 12)], 1, 1)
    v.usure(3, 1, 3, 9, 12, 9, M, MU, 0.15)
    v.entree(5, 10, "south")


@batiment("sentinelle_mirador_acier", "militaire", (13, 18, 15), niveau=4, zones=("base_sentinelle", "aerodrome", "prison"), cave=2, variantes=2, note="mirador d'acier : quatre pieds en treillis, escalier métallique en deux volées, plate-forme à 9, sacs de sable, toit de tôle")
def sentinelle_mirador_acier(v, alea, o):
    A, S, Y = "d:treillis_acier", SOMBRE, 9
    pied = [(3, 3), (9, 3), (3, 9), (9, 9)]
    for x, z in pied:
        v.boite(x, -1, z, x, 0, z, BETON)
        v.boite(x, 1, z, x, Y - 1, z, A)
    for q in range(4, 9):                                            # ceinture
        for x, z in ((q, 3), (3, q)):
            v.pose(x, 4, z, "d:tole_larmee_mur")
    v.boite(2, Y, 2, 10, Y, 10, TOLE)
    # escalier extérieur : deux volées de 1 de large au sud et à l'est
    v.boite(10, 0, 11, 12, 0, 14, BETON_P)
    for i in range(5):
        v.pose(11, 1 + i, 11 - i, "d:tole_larmee_escalier[facing=north]")
    v.boite(11, 5, 5, 12, 5, 6, TOLE)
    for i in range(4):
        v.pose(12, 6 + i, 7 + i, "d:tole_larmee_escalier[facing=south]")
    v.boite(11, Y, 11, 12, Y, 12, TOLE)
    v.boite(9, Y, 11, 10, Y, 12, TOLE)
    v.boite(12, 1, 5, 12, 4, 5, "d:tole_larmee_mur")
    v.boite(12, 1, 12, 12, Y - 1, 12, "d:tole_larmee_mur")
    rampe(v, 11, 1, 11, "north", 5, "west")
    rail(v, 11, 5, 12, 5, 6, "north")
    rampe(v, 12, 6, 7, "south", 4, "east")
    rail(v, 12, 11, 12, 12, Y + 1, "east")
    rail(v, 9, 12, 12, 12, Y + 1, "south")
    # parapet de sacs, poteaux, toit de tôle à une pente
    for q in range(2, 11):
        for x, z in ((q, 2), (2, q), (10, q), (q, 10)):
            if (x, z) not in ((10, 10), (9, 10)):
                v.pose(x, Y + 1, z, "c:sacs_sable")
    for x, z in ((2, 2), (10, 2), (2, 10), (10, 10)):
        v.boite(x, Y + 1, z, x, Y + 4, z, "d:tole_larmee_mur")
    v.vide(9, Y + 1, 10, 9, Y + 2, 10)
    for z in range(1, 12):
        yy = Y + 5.5 - (z - 1) * 0.1
        for x in range(1, 12):
            v.pose(x, int(yy), z, "d:tole_grise_dalle[type=%s]" % ("top" if yy % 1 >= .5 else "bottom"))
    if v.lire(6, Y + 5, 1) > 1:
        v.pose(6, Y + 4, 1, "d:projecteur[pose=plafond,facing=north]")
    v.pose(4, Y + 4, 6, "d:lampe_suspendue[taille=petit]")
    for x, z, n, f in ((3, 3, "t5_mitrailleuse_trepied", "north"), (3, 8, "t4_caisse_munitions_bois", "east"), (9, 3, "t5_poste_observation", "north"), (5, 9, "t4_rations", "north"), (3, 5, "t4_sac_a_dos", "east")):
        coin(v, x, Y + 1, z, n, f)
    v.pose(5, 1, 6, "u:filet_camouflage[facing=south]")
    if v.libre(5, 1, 5):
        coin(v, 5, 1, 5, "t4_jerricans", "south")
    v.entree(11, 13, "south")


@batiment("sentinelle_abri_radio", "militaire", (32, 22, 26), niveau=5, zones=("base_sentinelle", "aerodrome"), cave=5, unique=True,
          note="abri radio à demi enterré sous sa butte : tranchée d'accès, salle radio, chiffre, batteries, couchette ; dehors, mât de treillis de 18, paraboles et antennes mobiles")
def sentinelle_abri_radio(v, alea, o):
    v.notes["sol"] = "enterre"
    P, N = BETON, BETON_N
    # ouvrage : plancher à -2, x 4..22, z 5..15
    L = ["###################", "#X..Xq#R,r,.K,.s,.#", "#.....#.n...n.....#", "#C....#...........#", "#c....v..T,..t,..S#", "#.....#...........#", "#+++++#....a.....G#", "#i.i.p#.........g.#", "#,.,..<...........#", "########>>#########"]
    L[9] = "########vv#########"
    leg = {"X": "t5_bloc_batteries s", "q": "armoire_electrique s", "R": "console_radar s", "r": "t5_pupitre_commande s", "K": "t5_bureau_militaire s", "s": "t5_etagere_militaire s", "n": "chaise_bureau n", "C": "t6_armoire_forte e", "c": "t5_classeur_ouvert e",
           "T": "t5_table_tactique s", "t": "table_renversee s", "S": "t5_caisse_transmissions w", "a": "papiers_au_sol s", "G": "t5_sac_radio w", "g": "t4_bobine_cable w", "i": "d:lit_camp_militaire s", "p": "t4_sac_marin w"}
    etage(v, -2, 3, L, leg, 4, 5, mur=N, cloison=P, sol="d:sol_technique", vitre="iron_bars", porte="b:door_bunker", portes={"<": "b:door_office w"}, lum=0.6, plafond=N, sols=[(5, 11, 9, 13, "d:sol_prison")])
    v.boite(4, 2, 5, 22, 2, 14, N)
    v.boite(4, -5, 5, 22, -3, 14, P)
    v.boite(4, 3, 5, 22, 3, 14, SABLE_T)
    # tranchée d'accès : escalier entre deux murs, tête de béton
    v.vide(12, -1, 15, 13, 3, 21)
    v.boite(11, -5, 15, 14, -2, 21, P)
    v.boite(11, -2, 15, 11, 2, 20, P)
    v.boite(14, -2, 15, 14, 2, 20, P)
    v.boite(12, -2, 15, 13, -2, 17, LINO)
    for i in range(3):
        for x in (12, 13):
            v.pose(x, -1 + i, 17 + i, "stone_stairs[facing=south]")
            for y in range(-2, -1 + i):
                v.pose(x, y, 17 + i, P)
    v.boite(12, 1, 20, 13, 1, 21, AIR)
    v.boite(11, 0, 20, 14, 0, 22, LINO)
    v.vide(12, 1, 20, 13, 3, 22)
    v.boite(11, 3, 15, 14, 3, 16, N)
    v.pose(12, 2, 15, "d:projecteur[pose=mur,facing=south]")
    # butte de sable, dégagée devant l'entrée
    butte(v, 3, 4, 23, 15, 3.9, 0.62, garder=lambda x, z: 11 <= x <= 14 and z >= 15 or 25 <= x <= 29 and 6 <= z <= 10)
    v.boite(8, 4, 8, 8, 6, 8, "u:tuyau[axis=y]")
    v.boite(17, 4, 10, 18, 5, 11, N)
    # mât de treillis, socle, clôture basse ; antennes
    v.boite(26, -2, 7, 28, 0, 9, P)
    v.boite(27, 1, 8, 27, 18, 8, "d:treillis_acier")
    v.pose(27, 19, 8, "lightning_rod[facing=up]")
    for y, dx, dz in ((14, 1, 0), (12, -1, 0), (16, 0, 1)):
        v.pose(27 + dx, y, 8 + dz, "d:antenne_parabolique[facing=%s]" % {(1, 0): "east", (-1, 0): "west", (0, 1): "south"}[(dx, dz)])
    for x, z, n, f in ((25, 14, "parabole_sol", "south"), (29, 18, "antenne_mobile", "south"), (20, 21, "antenne_mobile", "west"), (24, 20, "t5_groupe_electrogene", "south"), (29, 13, "t5_caisse_transmissions", "west"), (17, 19, "t4_filet_camouflage", "south")):
        if v.libre(x, 1, z):
            coin(v, x, 1, z, n, f)
    v.entree(12, 22, "south")
    v.entree(27, 20, "south", principale=False)


@batiment("sentinelle_depot_enterre", "militaire", (60, 13, 46), niveau=5, zones=("base_sentinelle",), cave=4, unique=True,
          note="dépôt à demi enterré : deux alvéoles voûtées sous une butte, reliées au fond par un couloir ; la seconde est fermée par une porte à carte BLEUE")
def sentinelle_depot_enterre(v, alea, o):
    v.notes["sol"] = "enterre"
    w = Volume(40, 13, 36, cave=4, nom=v.nom, graine=int(alea.integers(1 << 30)))
    _depot(w)
    loger(v, w, 10, 0, 10)
    butte(v, 15, 13, 42, 38, 8.2, 0.85, garder=lambda x, z: z >= 39 and 9 <= x <= 49 or (x >= 45 and 12 <= z <= 14))


def _depot(v):
    N, P, S = BETON_N, BETON, SOMBRE
    R, H = 6, 6
    for cx in (9, 28):
        v.boite(cx - R, -3, 6, cx + R, 0, 28, P)
        v.boite(cx - R + 1, 0, 7, cx + R - 1, 0, 28, "d:sol_prison")
        arche(v, cx, 0, 7, 28, R, H, N, 2.6)
        pignon(v, cx, 0, 6, R, H, N, 2.6)
        pignon(v, cx, 0, 28, R, H, N, 2.6)
        # tête de béton : mur en ailes devant la butte
        for x in range(cx - 9, cx + 10):
            h = 8 - max(0, abs(x - cx) - 6)
            v.boite(x, -3, 29, x, h, 29, P)
        v.boite(cx - 5, 0, 30, cx + 5, 0, 35, BETON_P)
        hazard(v, cx - 2, 0, 30, cx + 2, 30)
    # alvéole ouest : grande porte ouverte de 5 x 4, stock
    v.vide(7, 1, 28, 11, 4, 29)
    v.boite(6, 1, 30, 6, 4, 30, "d:conteneur_porte_gris[facing=south]")
    v.boite(12, 1, 30, 12, 4, 30, "d:conteneur_porte_gris[facing=south]")
    v.pose(9, 6, 30, "d:projecteur[pose=mur,facing=south]")
    v.pose(28, 5, 23, "d:lampe_rouge_fixe[facing=down]")             # lampe d'alarme (rougit la lumière à 20 blocs) : devant la porte bleue seulement
    for x, z, n, f in ((4, 8, "t4_etagere_militaire", "east"), (4, 11, "etagere_militaire", "east"), (4, 14, "t5_etagere_militaire_penchee", "east"), (4, 17, "t4_etagere_militaire", "east"), (4, 21, "t5_rack_obus", "east"),
                       (14, 9, "munitions5_etagere_militaire", "west"), (14, 12, "t4_etagere_militaire", "west"), (14, 15, "etagere_militaire", "west"), (14, 18, "t5_etagere_militaire", "west"), (13, 22, "t4_etagere_militaire_tombee", "west"),
                       (8, 12, "t5_caisse_munitions_lourdes", "south"), (9, 13, "t4_caisse_obus", "south"), (8, 17, "t5_caisse_mortier", "south"), (7, 24, "t4_caisses_militaires_renversees", "south"), (4, 25, "t3_extincteurs", "east")):
        coin(v, x, 1, z, n, f)
    engin(v, 10, 1, 20, "chariot_elevateur", "south")
    # couloir du fond qui relie les deux alvéoles (z 2..5)
    v.piece(3, 0, 1, 34, 4, 6, mur=N, sol="d:sol_prison", plafond=N)
    v.boite(3, -3, 1, 34, -1, 6, P)
    for x in (9, 28):
        v.vide(x - 1, 1, 6, x, 2, 6)
    v.porte_double(8, 1, 6, "b:door_bunker", "north")
    v.boite(27, 1, 6, 28, 3, 6, N)
    for x, z, n, f in ((4, 2, "t4_futs", "south"), (12, 2, "etagere_militaire", "south"), (15, 2, "t4_etagere_militaire", "south"), (18, 2, "casier_militaire", "south"), (19, 2, "t4_casier_militaire", "south"), (22, 2, "armoire_electrique", "south"),
                       (31, 2, "t5_kit_decontamination", "south"), (25, 5, "t5_caisse_nrbc", "north")):
        coin(v, x, 1, z, n, f)
    lampes(v, 3, [(7, 4), (17, 4), (28, 4)], eteintes=(1,))
    # sortie de secours : escalier au bout est du couloir
    v.vide(34, 1, 3, 34, 2, 3)
    v.porte(34, 1, 3, "b:door_bunker", "east")
    v.boite(35, -1, 2, 38, 0, 4, P)
    v.vide(35, 1, 3, 38, 3, 3)
    v.boite(35, 1, 2, 38, 3, 2, P)
    v.boite(35, 1, 4, 38, 3, 4, P)
    # alvéole est : la soute bleue ; porte secure_access_door dans une cloison à z 22
    v.boite(23, 1, 22, 33, 6, 22, N)
    for x in range(22, 35):
        for y in range(1, 7):
            if v.lire(x, y, 22) == 1:
                v.pose(x, y, 22, N)
    v.vide(26, 1, 28, 30, 4, 29)
    v.boite(25, 1, 30, 25, 4, 30, "d:conteneur_porte_gris[facing=south]")
    v.boite(31, 1, 30, 31, 4, 30, "d:conteneur_porte_gris[facing=south]")
    for x, z, n, f in ((23, 8, "t5_etagere_militaire", "east"), (23, 11, "t6_cage_munitions", "east"), (23, 13, "t5_etagere_militaire_penchee", "east"), (23, 17, "t6_coffre_munitions_blinde", "east"), (33, 8, "t6_ratelier_mural", "west"),
                       (33, 11, "t5_armoire_armes", "west"), (33, 13, "munitions6_etagere_militaire", "west"), (33, 17, "t6_armoire_forte", "west"), (27, 8, "t6_caisse_missiles", "south"), (28, 13, "t6_caisse_prototype", "south"), (28, 17, "t5_caisse_lance_roquettes", "south")):
        coin(v, x, 1, z, n, f)
    porte_salle(v, 28, 0, 22, "secure_access_door", "south", "Soute de Sentinelle", (23, 1, 7, 33, 5, 21))
    lampes(v, 5, [(28, 11), (28, 18), (9, 12), (9, 22), (28, 25)], eteintes=(2,))
    for x in (9, 28):
        v.boite(x, 7, 14, x, 10, 14, "u:tuyau[axis=y]")
    v.boite(18, 0, 30, 19, 0, 33, SABLE_T)
    sacs(v, [(17, 32), (18, 32), (19, 32), (20, 32)], 1, 2)
    v.boite(17, 0, 32, 20, 0, 32, SABLE_T)
    v.entree(9, 34, "south")
    v.entree(28, 34, "south", principale=False)
    v.entree(38, 3, "east", principale=False)


@batiment("sentinelle_generateurs", "militaire", (32, 14, 20), niveau=4, zones=("base_sentinelle", "aerodrome"), cave=3, variantes=2,
          note="groupe électrogène : salle de trois moteurs, tableau électrique, réserve de gazole, cheminées, cour du transformateur grillagée")
def sentinelle_generateurs(v, alea, o):
    (M, MU, _), P, S = teinte(o), BETON, SOMBRE
    L = ["####==###==###==########", "#...............#Aa.Ab.#", "#...............#......#", "#...............#..n...#", "#...............#t,....#", "#...............v......=", "#p.............e#......#"[:24], "#.C.............#E,.c..#",
         "#...............#+++v+##", "#...............#G,g...#", "#..T,......o.r..#.....j#", "###ooo####==#####==#^###"]
    L[5] = "#...............o......="
    L[11] = "###ooo####==#######==###"
    L[6] = "#p.............e#......#"
    leg = {"A": "armoire_electrique s", "a": "t4_armoire_electrique_ouverte s", "b": "t5_bloc_batteries s", "n": "chaise_bureau s", "t": "t4_pupitre_commande_eteint n", "E": "t4_etagere_atelier n", "c": "cables_au_sol s", "p": "pompe_industrielle e",
           "C": "cables_au_sol s", "e": "t3_extincteur_chariot w", "G": "t3_etagere_garage s", "g": "t3_jerricans_essence s", "j": "t4_jerricans w", "T": "t3_etabli_outils n", "r": "t2_servante n"}
    etage(v, 0, 5, L, leg, 3, 4, mur=M, cloison=CREPI, sol=BETON_P, vitre="iron_bars", porte="d:porte_atelier", lum=0.6, plafond=P, passage=4, sols=[(20, 5, 25, 11, "d:sol_technique")])
    # trois groupes sur massifs, conduits d'échappement
    for i, x in enumerate((5, 10, 15)):
        coin(v, x, 1, 6, "moteur_diesel", "south")
        coin(v, x, 1, 7, "pompe_industrielle", "south")
        v.boite(x, 3, 6, x, 9, 6, "d:conduit")
        v.pose(x, 10, 6, "d:conduit")
        v.boite(x - 1, 0, 5, x + 2, 0, 9, "d:marquage_jaune")
        v.boite(x, 0, 6, x + 1, 0, 8, P)
    socle(v, 3, 4, 26, 15, P, 1, de=M)
    for x in range(3, 27, 5):
        for z in (3, 16):
            if not (z == 16 and x in (8,)):
                v.boite(x, -2, z, x, 6, z, P)
    v.boite(2, 6, 3, 27, 6, 16, P)
    v.murs(2, 7, 3, 27, 7, 16, M)
    v.boite(3, 7, 4, 26, 7, 15, "gravel")
    for x in (5, 10, 15):
        v.boite(x, 7, 6, x, 10, 6, "d:conduit")
    ventilation(v, 20, 8, 8)
    # cour du transformateur à l'est
    v.boite(27, 0, 5, 31, 0, 14, "gravel")
    coin(v, 28, 1, 7, "transformateur", "west")
    coin(v, 28, 1, 11, "armoire_electrique", "west")
    for z in range(5, 15):
        v.pose(31, 1, z, "d:grillage_haut")
    for x in range(27, 32):
        v.pose(x, 1, 5, "d:grillage_haut")
        if x != 29:
            v.pose(x, 1, 14, "d:grillage_haut")
    if v.libre(27, 3, 9):
        v.pose(27, 3, 9, "d:panneau_danger[facing=east]")
    # cuve de gazole dehors, à l'ouest
    v.boite(0, 0, 6, 2, 0, 13, P)
    for z in range(7, 13):
        v.pose(1, 1, z, "d:carlingue_grise")
        v.pose(1, 2, z, "d:carlingue_grise")
        v.pose(0, 1, z, "d:carlingue_grise_escalier[facing=east,half=top]")
        v.pose(0, 2, z, "d:carlingue_grise_escalier[facing=east,half=bottom]")
        v.pose(2, 1, z, "d:carlingue_grise_escalier[facing=west,half=top]")
        v.pose(2, 2, z, "d:carlingue_grise_escalier[facing=west,half=bottom]")
    v.boite(4, 0, 16, 10, 0, 18, BETON_P)
    v.usure(2, 1, 3, 27, 7, 16, M, MU, 0.15)
    v.entree(7, 17, "south")
    v.entree(29, 15, "south", principale=False)


@batiment("sentinelle_heliport", "militaire", (38, 9, 34), niveau=4, zones=("base_sentinelle", "aerodrome"), cave=2, unique=False, variantes=2,
          note="héliport : aire octogonale de béton avec son H, feux, manche à air, abri de l'équipe au sol, réservoir souple")
def sentinelle_heliport(v, alea, o):
    from _militaire_piste import manche_a_air
    cx, cz, R = 15, 16, 14
    for z in range(cz - R, cz + R + 1):
        for x in range(cx - R, cx + R + 1):
            a, b = abs(x - cx), abs(z - cz)
            if a + b <= R * 1.42:
                bord = a == R or b == R or a + b >= int(R * 1.42)
                r = math.hypot(x - cx, z - cz)
                e = BETON_P
                if bord:
                    e = SOMBRE
                elif 10.4 <= r < 11.6:
                    e = "d:marquage_jaune"
                elif (3 <= a <= 4 and b <= 5) or (b <= 0.5 and a <= 4):
                    e = "d:marquage_blanc"
                v.pose(x, 0, z, e)
                v.pose(x, -1, z, "gravel")
    for k in range(8):
        x, z = round(cx + 12.4 * math.cos(k * math.pi / 4)), round(cz + 12.4 * math.sin(k * math.pi / 4))
        v.pose(x, 0, z, "sea_lantern")
    manche_a_air(v, 33, 0, 4, "west")
    # abri ouvert de l'équipe au sol
    v.boite(29, 0, 11, 36, 0, 19, LINO)
    v.vide(30, 1, 12, 35, 3, 18)
    v.murs(29, 1, 11, 36, 3, 19, SABLE)
    v.vide(29, 1, 13, 29, 3, 17)
    for z in (13, 17):
        v.boite(29, 1, z, 29, 3, z, BETON)
    v.boite(36, 2, 14, 36, 3, 16, VITRE_G)
    v.boite(28, 4, 10, 37, 4, 20, BETON)
    v.murs(28, 5, 10, 37, 5, 20, SABLE)
    v.boite(29, 5, 11, 36, 5, 19, "gravel")
    v.murs(29, -2, 11, 36, -1, 19, BETON)
    socle(v, 29, 11, 36, 19, BETON, 0, de=SABLE)
    for x, z, n, f in ((31, 12, "t4_etagere_militaire", "south"), (34, 12, "t4_casier_militaire_ouvert", "south"), (35, 14, "t4_bureau_militaire", "west"), (34, 17, "t4_sac_infirmier", "north"), (31, 18, "t3_extincteur_chariot", "north"), (33, 18, "d:banc_parc", "north")):
        coin(v, x, 1, z, n, f)
    lampes(v, 3, [(32, 15)])
    for x, z, n, f in ((31, 24, "t5_reservoir_souple", "north"), (34, 23, "pompe_industrielle", "north"), (31, 28, "t4_futs", "north"), (28, 26, "t5_projecteur_campagne", "west")):
        if v.libre(x, 1, z):
            coin(v, x, 1, z, n, f)
    v.entree(27, 15, "west")
    v.entree(30, 22, "south", principale=False)
