"""Aérodrome, les installations techniques : dépôt de carburant, station météo, station radio écrasée par son pylône."""
import math

from _militaire import *  # noqa: F401,F403
from _militaire import batiment, etage, coin, semer, rail, rampe, socle, hors_jeu, terrasse, disque, OPP, VEC  # noqa: F401
from _degats import trou_toit

VUES = {"aero_carburant": [("Entre les deux cuves", 17.5, 2.62, 27.0, 180, -10), ("De la passerelle", 14.5, 12.62, 12.5, 320, 24), ("Sous l'auvent", 36.5, 2.62, 26.0, 215, 0), ("Bureau du dépôt", 43.6, 2.62, 32.4, 130, 8)],
        "aero_meteo": [("Le jardin", 27.0, 2.62, 22.5, 145, 0), ("Salle d'observation", 13.4, 2.62, 10.4, 60, 8), ("Sur le toit", 13.4, 7.62, 14.4, 140, -8)],
        "aero_radio": [("Le pylône tombé", 27.0, 4.0, 27.0, 140, -8), ("Salle des émetteurs", 10.4, 2.62, 15.4, 130, 4), ("Sous le toit crevé", 6.6, 2.62, 10.4, 250, -14)]}
BLANC, BLANC_E = "d:neige_tassee", "d:neige_escalier"


def cuve_debout(v, cx, cz, r, h, robe, cercle):
    """Grande cuve cylindrique debout : socle de béton, robe rivetée, cerclages, chapeau d'un demi-bloc."""
    for x, z in disque(cx, cz, r + 1):
        v.boite(x, -2, z, x, 0, z, BETON)
    for x, z in disque(cx, cz, r):
        for y in range(1, h + 1):
            v.pose(x, y, z, cercle if y in (1, h) or y % 4 == 0 else robe)
    for x, z in disque(cx, cz, r - 1.5):
        v.pose(x, h + 1, z, "polished_deepslate_slab[type=bottom]")


@batiment("aero_carburant", "militaire", (54, 16, 38), niveau=4, zones=("aerodrome",), cave=3, unique=True,
          note="dépôt de carburant : deux grandes cuves dans leur bassin, passerelle entre leurs toits, conduites, poste de remplissage sous auvent, camion-citerne, bureau")
def aero_carburant(v, alea, o):
    P, S, H = BETON, SOMBRE, 10
    # bassin de rétention : radier de gravier, mur de deux, deux passages
    v.boite(1, -1, 2, 33, -1, 23, P)
    v.boite(2, 0, 3, 32, 0, 22, "gravel")
    v.vide(2, 1, 3, 32, 14, 22)
    v.murs(1, -3, 2, 33, 2, 23, P)
    v.vide(17, 1, 23, 18, 3, 23)
    v.vide(33, 1, 5, 33, 3, 6)
    v.boite(17, 0, 23, 18, 0, 24, P)
    v.boite(33, 0, 5, 34, 0, 6, P)
    for cx in (8, 27):
        cuve_debout(v, cx, 11, 5.4, H, "d:panneau_carlingue", S)
    # passerelle d'un toit à l'autre ; escalier de métal en deux volées, au sud de la passerelle
    v.boite(11, H + 1, 10, 24, H + 1, 12, TOLE)
    for z in (10, 12):
        v.boite(15, 1, z, 15, H, z, "d:treillis_acier")
        v.boite(20, 1, z, 20, H, z, "d:treillis_acier")
    for i in range(6):
        for z in (19, 20):
            v.pose(11 + i, 1 + i, z, "d:tole_larmee_escalier[facing=east]")
    v.boite(17, 6, 18, 18, 6, 20, TOLE)
    for i in range(5):
        for x in (17, 18):
            v.pose(x, 7 + i, 17 - i, "d:tole_larmee_escalier[facing=north]")
    v.boite(18, 1, 20, 18, 5, 20, "d:tole_larmee_mur")
    v.boite(17, 1, 18, 17, 5, 18, "d:tole_larmee_mur")
    rampe(v, 11, 1, 20, "east", 6, "south")
    rail(v, 17, 20, 18, 20, 7, "south")
    rail(v, 18, 18, 18, 20, 7, "east")
    rampe(v, 18, 7, 17, "north", 5, "east")
    rampe(v, 17, 7, 17, "north", 5, "west")
    rail(v, 11, 10, 24, 10, H + 2, "north")
    rail(v, 11, 12, 16, 12, H + 2, "south")
    rail(v, 19, 12, 24, 12, H + 2, "south")
    semer(v, H + 2, [(12, 11, "t4_caisses_munitions", "east"), (23, 11, "t5_mitrailleuse_trepied", "south")])
    hors_jeu(v, 2, H + 1, 5, 10, H + 3, 18)
    hors_jeu(v, 25, H + 1, 5, 32, H + 3, 18)
    # conduites jaunes : des cuves au poste de remplissage, avec leurs vannes
    for cx in (8, 27):
        v.boite(cx, 1, 18, cx, 1, 22, "d:gros_tuyau_jaune")
    v.boite(8, 1, 22, 10, 1, 22, "d:gros_tuyau_jaune")
    v.boite(20, 1, 22, 38, 1, 22, "d:gros_tuyau_jaune")
    semer(v, 1, [(9, 21, "d:vanne_volant", "south"), (26, 21, "d:vanne_volant", "south"), (31, 21, "d:vanne_volant", "south")])
    # poste de remplissage : deux îlots sous une dalle à quatre piles
    v.boite(35, 0, 7, 51, 0, 27, BETON_P)
    for x in (36, 50):
        for z in (11, 22):
            v.boite(x, -2, z, x, 5, z, P)
    v.boite(35, 6, 9, 51, 6, 24, P)
    v.murs(35, 7, 9, 51, 7, 24, S)
    v.boite(36, 7, 10, 50, 7, 23, "gravel")
    for x, f in ((39, "east"), (47, "west")):
        v.boite(x, 0, 13, x, 0, 20, "d:marquage_jaune")
        v.pose(x, 1, 13, S)
        v.pose(x, 1, 20, S)
        for z in (15, 18):
            v.pose(x, 1, z, "d:pompe_essence[facing=%s]" % f)
    for z in (13, 20):
        v.pose(43, 5, z, "d:neon_plafonnier[facing=south]")
    coin(v, 41, 1, 12, "vehicules_camion_citerne_vert", "south")
    semer(v, 1, [(49, 25, "t4_futs", "south"), (36, 25, "t3_extincteur_chariot", "south"), (51, 13, "t4_jerricans", "west"), (51, 16, "t3_extincteurs", "west"), (37, 8, "t3_jerricans_essence", "south"), (4, 21, "t4_futs", "north"), (30, 4, "touret_cable", "south"), (3, 4, "d:fut_renverse", "south")])
    # bureau du dépôt
    plan = ["####==####",
            "#B,.K.+l.#",
            "=.n...o..#",
            "=.....+t.#",
            "#g,.a.+++#",
            "###%11%###"]
    etage(v, 0, 3, plan, {"B": "t4_bureau_militaire s", "K": "t4_classeur_ouvert s", "n": "chaise_bureau n", "g": "t3_etagere_garage n", "a": "t4_casier_militaire n", "l": "lavabo_colonne s", "t": "toilettes n"}, 39, 29, mur=BRIQUE_B, cloison=CREPI, sol=LINO, vitre=VITRE_G,
          porte="b:door_office", portes={"1": "d:porte_douane s"}, lum=0.8, plafond=P)
    v.boite(38, 4, 28, 49, 4, 35, "d:beton_banche_dalle[type=bottom]")
    v.murs(39, -3, 29, 48, -1, 34, P)
    socle(v, 39, 29, 48, 34, P, 0, de=BRIQUE_B)
    v.boite(42, 0, 35, 45, 0, 37, LINO)
    v.entree(43, 36, "south")
    v.entree(43, 8, "north", principale=False)
    v.entree(17, 24, "south", principale=False)


@batiment("aero_meteo", "militaire", (30, 18, 26), niveau=3, zones=("aerodrome",), cave=3, unique=True,
          note="station météo : salle d'observation, chambre de garde, toit-terrasse et son radôme blanc, jardin aux instruments, abri où l'on gonflait les ballons")
def aero_meteo(v, alea, o):
    M, P, S = CREPI, BETON, SOMBRE
    plan = ["###==##==###",
            "#T,.K+B..V.#",
            "#....+,....#",
            "=....o.....=",
            "#....+..t,.#",
            "#++o++++o+++",
            "#..........#",
            "=C,.c,..R,.=",
            "=..........=",
            "#.n..n...n.#",
            "#A,.a....p.#",
            "###%%%%11###"]
    etage(v, 0, 4, plan, {"T": "t3_table_navigation s", "K": "t3_classeur_metal s", "B": "lit_simple s", "V": "t3_casier_militaire_ouvert s", "t": "table_cuisine s", "C": "console_radar s", "c": "t3_pupitre_commande s", "R": "t3_bureau_travail s", "n": "chaise_bureau n",
                           "A": "t3_etagere_archives n", "a": "etagere_archives_penchee n", "p": "plante_morte n"}, 4, 4, mur=M, cloison=CREPI_U, sol="d:linoleum_gris", vitre=VITRE_G, porte="b:door_office", portes={"1": "birch_door s"}, lum=0.7, plafond=P)
    v.pose(5, 3, 13, "d:carte_murale_tactique[facing=east]")
    v.murs(4, -3, 4, 15, -1, 15, P)
    socle(v, 4, 4, 15, 15, P, 0, de=M)
    v.boite(10, 0, 16, 13, 0, 19, LINO)
    v.boite(9, 4, 16, 14, 4, 17, "d:beton_banche_dalle[type=top]")
    # toit-terrasse, escalier de métal contre le mur ouest
    terrasse(v, 4, 4, 15, 15, 5, dalle=P, acrotere=P, saillie=1)
    for i in range(5):
        for x in (1, 2):
            v.pose(x, 1 + i, 13 - i, "d:tole_larmee_escalier[facing=north]")
    v.boite(1, 5, 6, 2, 5, 8, TOLE)
    v.vide(3, 6, 7, 3, 7, 8)
    v.boite(1, 1, 6, 1, 4, 6, "d:tole_larmee_mur")
    rampe(v, 1, 1, 13, "north", 5, "west")
    rail(v, 1, 6, 1, 8, 6, "west")
    rail(v, 1, 6, 2, 6, 6, "north")
    # radôme : tambour sombre et sphère blanche de sept de large
    for x, z in disque(8, 8, 2.3):
        v.boite(x, 6, z, x, 7, z, S)
    for i, r in enumerate((2.4, 3.1, 3.4, 3.4, 3.1, 2.4)):
        for x, z in disque(8, 8, r):
            v.pose(x, 8 + i, z, BLANC)
    for x, z in disque(8, 8, 1.5):                                   # calotte adoucie
        bout = [f for f, (a, b) in VEC.items() if math.hypot(x + a - 8, z + b - 8) > 1.5]
        v.pose(x, 14, z, BLANC if len(bout) != 1 else "%s[facing=%s,half=bottom]" % (BLANC_E, OPP[bout[0]]))
    semer(v, 6, [(13, 6, "d:antenne_parabolique", "south"), (13, 13, "antenne_mobile", "south"), (6, 13, "t3_mallette_radar", "south"), (12, 10, "d:chaise_metal", "west")])
    # jardin aux instruments : pelouse close, abri blanc à persiennes, mât à anémomètre, pluviomètre
    for x in range(18, 29):
        for z in range(6, 22):
            if x in (18, 28) or z in (6, 21):
                if not (z == 21 and 22 <= x <= 23) and not (x == 28 and z in (11, 12)):
                    v.pose(x, 1, z, "d:grillage_haut")
    for x, z in ((21, 10), (25, 15)):
        v.pose(x, 1, z, "spruce_fence")
        v.pose(x, 2, z, "d:lambris_blanc")
        v.pose(x, 3, z, "d:neige_dalle[type=bottom]")
    v.pose(25, 0, 9, P)
    v.boite(25, 1, 9, 25, 9, 9, "u:lampadaire_mat")
    v.pose(25, 10, 9, "lightning_rod[facing=up]")
    v.pose(21, 1, 15, "cauldron")
    semer(v, 1, [(21, 18, "parabole_sol", "south"), (26, 19, "t3_valise_scientifique", "west"), (23, 12, "d:table_metal", "south")])
    # abri de gonflage au nord : tôle blanche, grande porte ouverte, un ballon dégonflé par terre
    v.piece(18, 0, 0, 25, 5, 4, mur="d:tole_blanche", sol=BETON_P, plafond="d:tole_grise")
    v.vide(20, 1, 4, 23, 3, 4)
    v.murs(18, -2, 0, 25, 0, 4, P)
    v.boite(17, 5, 0, 26, 5, 5, "d:tole_grise_dalle[type=top]")
    for x, z in ((20, 3), (21, 3), (22, 3), (21, 2), (22, 5), (21, 5), (21, 4), (22, 4)):
        v.pose(x, 1, z, "d:neige_dalle[type=bottom]")
    semer(v, 1, [(19, 1, "t3_malle_balisage", "south"), (24, 1, "t3_extincteurs", "south"), (24, 3, "d:fut_gele", "west"), (23, 1, "d:fut_gele", "south")])
    v.usure(4, 1, 4, 15, 4, 15, M, CREPI_U, 0.14)
    v.entree(11, 18, "south")
    v.entree(22, 23, "south", principale=False)


@batiment("aero_radio", "militaire", (31, 17, 28), niveau=4, zones=("aerodrome",), cave=3, unique=True,
          note="station radio : salle des émetteurs, studio de veille, batteries, groupe électrogène ; le grand pylône s'est cassé et couché en travers du toit, qu'il a crevé")
def aero_radio(v, alea, o):
    M, P, S, T = BRIQUE_B, BETON, SOMBRE, "d:treillis_rouge"
    plan = ["####==###==####",
            "#A.b,B.B+T,.k.#",
            "#.......+.n...=",
            "#..B.B..+.....=",
            "#.......o.....#",
            "#.......+C,.c,#",
            "#+++o++++++o+++",
            "=.............#",
            "=.............=",
            "#.....+++o+++++",
            "#V.W..+X.X..e.#",
            "###11##########"]
    etage(v, 0, 4, plan, {"A": "armoire_electrique s", "b": "t5_baie_serveurs_ouverte s", "B": "baie_serveurs s", "T": "t4_poste_timonerie s", "k": "t4_classeur_ouvert s", "n": "chaise_bureau_renversee n", "C": "console_radar n", "c": "t4_pupitre_commande n",
                           "V": "casier_militaire n", "W": "t4_casier_militaire_ouvert n", "X": "t5_bloc_batteries n", "e": "t4_armoire_electrique_ouverte n"}, 5, 5, mur=M, cloison=CREPI, sol="d:sol_technique", vitre=VITRE_G, porte="b:door_office",
          portes={"1": "d:porte_douane s"}, lum=0.6, plafond=P)
    v.murs(5, -3, 5, 19, -1, 16, P)
    terrasse(v, 5, 5, 19, 16, 5, dalle=P, acrotere=P)
    socle(v, 5, 5, 19, 16, P, 1, de=M)
    v.boite(7, 0, 17, 11, 0, 20, LINO)
    v.boite(7, 4, 17, 11, 4, 18, "d:beton_banche_dalle[type=bottom]")
    # groupe électrogène sous un appentis à l'ouest
    v.boite(1, 0, 7, 4, 0, 13, BETON_P)
    v.boite(1, 4, 7, 4, 4, 13, "d:tole_grise_dalle[type=bottom]")
    for z in (7, 13):
        v.boite(1, 1, z, 1, 3, z, "d:tole_larmee_mur")
    semer(v, 1, [(2, 9, "t5_groupe_electrogene", "east"), (2, 12, "t4_jerricans", "east")])
    # pylône : le pied est resté debout, cassé à sept blocs ; le reste barre le toit et finit dans l'herbe
    v.boite(24, -2, 5, 26, 0, 7, P)
    v.boite(25, 1, 6, 25, 7, 6, T)
    for x, z in ((24, 6), (26, 6), (25, 5), (25, 7)):
        v.boite(x, 1, z, x, 3, z, T)
    trou_toit(v, 11, 10, 3, P)
    # le fût couché : deux de large, posé sur l'acrotère, affaissé au milieu, la pointe piquée dans l'herbe à l'ouest
    axe = [(24, 7, 6), (19, 7, 7), (13, 6, 9), (8, 6, 11), (4, 7, 12), (2, 4, 14), (1, 1, 16)]
    for k, ((x0, y0, z0), (x1, y1, z1)) in enumerate(zip(axe[:-1], axe[1:])):
        n = 4 * max(abs(x1 - x0), abs(y1 - y0), abs(z1 - z0))
        for i in range(n + 1):
            q = (round(x0 + (x1 - x0) * i / n), round(y0 + (y1 - y0) * i / n), round(z0 + (z1 - z0) * i / n))
            for dz in ((0, 1) if k < 4 else (0,)):
                v.pose(q[0], q[1], q[2] + dz, T)
    for x, y, z, f in ((21, 8, 7, "south"), (15, 8, 9, "north"), (6, 7, 14, "south")):
        if v.libre(x, y, z):
            v.pose(x, y, z, "d:antenne_parabolique[facing=%s]" % f)
    semer(v, 1, [(2, 21, "d:gravats[taille=petit]", "south"), (5, 20, "d:gravats[taille=petit]", "south"), (22, 11, "parabole_sol", "south"), (23, 17, "parabole_sol", "west"), (27, 14, "antenne_mobile", "south"), (21, 21, "t4_bobine_cable", "south"), (28, 9, "t4_caisse_radio", "west"),
                 (22, 6, "touret_cable", "south")])
    hors_jeu(v, 1, 5, 1, 29, 12, 26)
    v.usure(5, 1, 5, 19, 4, 16, M, "lime_concrete", 0.10)
    v.entree(9, 19, "south")
    v.entree(3, 14, "south", principale=False)
