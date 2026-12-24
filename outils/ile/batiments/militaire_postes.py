"""Postes isolés, à semer sur l'île : poste de garde au bord d'une route, barrage routier, tour de guet, poste d'observation enterré, camp de secours aux tentes blanches."""
import math

from _militaire import *  # noqa: F401,F403
from _militaire import batiment, etage, coin, semer, rail, rampe, sacs, socle, engin, butte, loger, retirer, teinte, Volume, B  # noqa: F401
import _militaire_tentes as TT
import _militaire_aire as A
from _grands import poser_grand

VUES = {"militaire_poste_garde": [("Sous l'auvent", 6.0, 2.62, 17.5, 175, -2), ("Dans la guérite", 19.4, 2.62, 8.4, 125, 8)],
        "poste_barrage_routier": [("Arrivée par la route", 17.5, 2.62, 36.0, 180, 2), ("Au milieu du barrage", 16.0, 2.62, 25.0, 215, 4), ("De l'autre côté", 17.0, 4.0, 0.5, 0, 8)],
        "poste_tour_guet": [("Au pied", 15.5, 2.62, 16.0, 135, -6), ("Dans la cabine", 9.6, 12.62, 9.6, 135, 10)],
        "poste_observation_enterre": [("La tranchée", 14.6, 2.8, 1.0, 5, 14), ("Salle d'observation", 20.4, 1.62, 15.0, 65, 4), ("Couchettes", 12.6, 1.62, 12.4, 135, 8), ("De devant", 15.0, 2.62, 33.0, 180, -2)],
        "poste_camp_onu": [("L'entrée", 29.0, 2.62, 49.0, 180, 0), ("Allée centrale", 29.0, 2.62, 34.0, 180, 0), ("Tente de soins", 21.4, 2.62, 35.5, 90, 6), ("Distribution", 45.0, 2.62, 36.5, 215, 8), ("D'en haut", 4.0, 16.0, 52.0, 225, 24)]}
RB = ("red_concrete", "white_concrete")


def sous_tente(v, forme, dx, dz, quarts=0, dy=0, garder=99, **o):
    """Loge une tente (« tunnel » 15 x 22 ou « carree » 13 x 13) dans un volume plus grand ; (dx, dz) : coin nord-ouest une fois tournée ; garder : nombre de conteneurs laissés."""
    l, p = (15, 22) if forme == "tunnel" else (13, 13)
    w = Volume(l, 9, p, cave=1, nom=v.nom, graine=int(v.alea.integers(1 << 30)))
    (TT.tente_tunnel if forme == "tunnel" else TT.tente_carree)(w, w.alea, o)
    retirer(w, *[(l[0], l[1], l[2]) for l in list(w.loot)[garder:]])
    avant = list(v.notes.get("entrees", []))
    loger(v, w.tourne(quarts) if quarts else w, dx, dy, dz)
    v.notes["entrees"] = avant


@batiment("militaire_poste_garde", "militaire", (24, 10, 18), niveau=4, zones=("silo", "aerodrome"), cave=3, variantes=2,
          note="poste de garde au bord d'une route nord-sud (x 2 à 10, laissée libre) : guérite vitrée, auvent au-dessus des voies, barrière, sacs de sable ; à poser avec {'route': 1}")
def militaire_poste_garde(v, alea, o):
    (M, _, _), P, S = teinte(o), BETON, SOMBRE
    v.notes["passage"] = [{"p": [6, 0, 17], "face": "south"}, {"p": [6, 0, 0], "face": "north"}]
    plan = ["##%%%###",
            "#B,.C.a#",
            "%......#",
            "%.n....=",
            "<......=",
            "%..++v++",
            "%.p+t.l#",
            "%..+...#",
            "###%####"]
    etage(v, 0, 3, plan, {"B": "t4_bureau_militaire s", "C": "t4_casier_militaire_ouvert s", "a": "t4_armoire_fusils_ouverte s", "n": "chaise_bureau n", "p": "poubelle_bureau s", "t": "toilettes s", "l": "lavabo_colonne s"}, 13, 4, mur=M, cloison=CREPI,
          sol=LINO, vitre=VITRE_G, porte="b:door_office", portes={"<": "d:porte_douane w"}, lum=0.9, plafond=P, pas=4)
    socle(v, 13, 4, 20, 12, P, 1, de=M)
    v.murs(13, -3, 4, 20, -1, 12, P)
    v.boite(12, 0, 4, 12, 0, 12, LINO)
    v.vide(12, 1, 4, 12, 3, 12)
    # auvent : deux piles de part et d'autre des voies, dalle fine, rive sombre
    for z in (6, 10):
        v.boite(1, -2, z, 1, 5, z, P)
        v.boite(11, -2, z, 11, 5, z, P)
    v.boite(0, 6, 4, 21, 6, 13, P)
    v.murs(0, 7, 4, 21, 7, 13, S)
    v.boite(13, 4, 4, 20, 5, 12, M)
    for x in (4, 8):
        v.pose(x, 5, 11, "d:projecteur[pose=plafond,facing=south]")
    # barrières : une baissée, une levée
    for x in (1, 11):
        v.boite(x, 1, 14, x, 2, 14, S)
    for x in (3, 5):
        v.pose(x, 1, 14, "d:barrage_routier[facing=south]")
    for k in range(4):
        v.pose(11, 3 + k, 14, RB[k % 2])
    for x, z in ((3, 1), (8, 2)):
        v.pose(x, 1, z, "u:herisson[facing=south]")
    sacs(v, [(13, 15), (14, 15), (15, 15), (15, 14)], 1, 1)
    coin(v, 13, 1, 14, "t4_caisses_munitions", "south")
    coin(v, 21, 1, 14, "t3_extincteurs", "south")
    v.entree(12, 8, "west")
    v.entree(6, 3, "south", principale=False)


def _chicane(v, files):
    """Blocs de béton de quatre, coiffés d'une dalle aux deux bouts : (x, z) de chaque file."""
    for x0, z in files:
        for k in range(4):
            v.pose(x0 + k, 1, z, BETON)
            if k in (0, 3):
                v.pose(x0 + k, 2, z, "d:beton_banche_dalle[type=bottom]")


def _barrage_militaire(v):
    """Nid de sacs sous un toit de tôle, tente de repos, camion bâché, voiture poussée sur le bas-côté."""
    _chicane(v, ((13, 27), (18, 20), (13, 13), (18, 6)))
    semer(v, 1, [(20, 29, "u:herisson", "south"), (14, 31, "u:herisson", "south"), (20, 4, "u:herisson", "north"), (18, 24, "d:barrage_routier", "south"), (20, 24, "d:barrage_routier", "south")])
    sacs(v, [(23, 22), (23, 23), (23, 24), (23, 25), (24, 26), (26, 26), (27, 26), (28, 25), (28, 24), (28, 23), (28, 22)], 1, 1)
    sacs(v, [(23, 23), (23, 25), (24, 26), (27, 26), (28, 25), (28, 23)], 2, 1)
    for x, z in ((23, 22), (28, 22), (23, 26), (28, 26)):
        v.boite(x, 1, z, x, 4, z, "d:tole_larmee_mur")
    v.boite(22, 5, 21, 29, 5, 27, "d:tole_grise_dalle[type=bottom]")
    sous_tente(v, "carree", 22, 3, 1, genre="garde")
    for x in list(range(1, 12, 2)) + list(range(30, 34, 2)):
        v.pose(x, 1, 29, "u:barbeles[facing=south]")
    engin(v, 9, 1, 24, "voiture_accidentee", "south")
    coin(v, 6, 1, 6, "t4_camion_militaire_abime", "south")
    semer(v, 1, [(25, 23, "t5_mitrailleuse_trepied", "south"), (27, 22, "t4_caisse_munitions_bois", "south"), (24, 22, "t4_rations", "south"), (10, 19, "t5_projecteur_campagne", "south"), (4, 19, "t4_table_tactique", "east"), (5, 16, "chaise_bois_renversee", "east"),
                 (2, 15, "t5_groupe_electrogene", "east"), (3, 23, "t4_sac_a_dos", "south"), (11, 33, "t4_loot_militaire_14", "north"), (24, 30, "d:sac_mortuaire", "south"), (26, 31, "d:sac_mortuaire", "south"), (4, 27, "touret_cable", "south"), (30, 19, "t1_fut_brule", "south")])


def _barrage_camion(v):
    """Semi-remorque couchée en travers d'une voie, deux camions, écrans de béton : le convoi s'est fait prendre ici."""
    poser_grand(v, 18, 1, 16, "semi_remorque_couche", "east")
    _chicane(v, ((13, 27), (13, 8)))
    A.ecran(v, 10, 1, 12, 9, "z")
    A.ecran(v, 23, 1, 24, 8, "x")
    poser_grand(v, 5, 1, 4, "camion_militaire_abime", "south")
    A.nid(v, 6, 1, 25, "south")
    A.nid(v, 28, 1, 8, "north", caisse="t4_caisse_grenades")
    semer(v, 1, [(19, 29, "u:herisson", "south"), (15, 32, "u:herisson", "east"), (20, 5, "u:herisson", "north"), (15, 22, "d:barrage_routier", "south"), (24, 21, "t1_palette_cartons", "south"), (27, 21, "t4_caisse_bois_longue", "south"), (31, 20, "t4_futs", "south"),
                 (22, 14, "d:gravats[taille=petit]", "south"), (25, 14, "t4_caisse_filet", "south"), (12, 28, "t1_pneus", "south"), (11, 30, "t1_pneus", "south"), (2, 16, "t4_sac_marin", "east"), (3, 18, "t4_loot_militaire_13", "east"), (22, 30, "t4_loot_militaire_14", "south"),
                 (9, 5, "t4_jerricans", "west"), (30, 28, "t5_caisse_transmissions", "south"), (32, 14, "d:sac_mortuaire", "west")])


def _barrage_sanitaire(v):
    """Contrôle sanitaire : tente blanche de tri, ambulance, car arrêté, files de barrières, bagages, fûts et combinaisons."""
    _chicane(v, ((18, 28), (13, 6)))
    sous_tente(v, "tunnel", 22, 3, 0, garder=5, toile="blanche", genre="soins")
    coin(v, 6, 1, 7, "vehicules_ambulance", "south")
    coin(v, 6, 1, 18, "vehicules_bus_vert", "north")
    for z in range(9, 25):
        if z % 5:
            v.pose(12, 1, z, "d:barriere_file_attente")
    semer(v, 1, [(19, 32, "u:herisson", "south"), (14, 33, "u:herisson", "east"), (15, 24, "d:barrage_routier", "south"), (17, 24, "d:barrage_routier", "south"), (11, 12, "d:combinaison_nrbc", "east"), (11, 17, "d:combinaison_nrbc", "east"), (4, 28, "t5_kit_decontamination", "south"),
                 (6, 29, "d:fut_radioactif", "south"), (7, 29, "d:fut_radioactif", "south"), (8, 30, "fut_renverse", "south"), (10, 27, "t2_valise", "south"), (9, 26, "t1_valise_ouverte", "south"), (11, 22, "t1_sac_a_main", "south"), (10, 15, "fauteuil_roulant_renverse", "south"),
                 (24, 28, "t5_aide_humanitaire", "south"), (27, 27, "t5_bidons_eau_onu", "south"), (30, 29, "t5_groupe_electrogene", "south"), (25, 32, "d:sac_mortuaire", "south"), (28, 32, "d:sac_mortuaire", "south"), (31, 32, "d:sac_mortuaire", "south"), (3, 12, "t4_caisse_medicale", "east"),
                 (3, 24, "t3_brancard", "east"), (32, 26, "t5_projecteur_campagne", "west")])


@batiment("poste_barrage_routier", "militaire", (35, 9, 36), niveau=4, zones=(), cave=1, variantes=3,
          note="barrage routier à cheval sur une route nord-sud (x 13 à 21, laissée libre), trois versions selon la graine (ou {'variante': 0 à 2}) : militaire, semi-remorque couchée, contrôle sanitaire ; à poser avec {'route': 1}")
def poste_barrage_routier(v, alea, o):
    v.notes["passage"] = [{"p": [17, 0, 35], "face": "south"}, {"p": [17, 0, 0], "face": "north"}]
    (_barrage_militaire, _barrage_camion, _barrage_sanitaire)[int(o.get("variante", alea.integers(3))) % 3](v)
    v.entree(11, 21, "west")
    v.entree(22, 33, "east", principale=False)


@batiment("poste_tour_guet", "militaire", (19, 21, 19), niveau=4, zones=(), cave=2, variantes=3,
          note="tour de guet en bois à flanc de colline : trois hauteurs et deux toits selon la graine, deux volées d'escalier, cabine couverte ; bivouac au pied")
def poste_tour_guet(v, alea, o):
    J, PL = "spruce_log[axis=y]", "spruce_planks"
    haut = int(o.get("haut", (11, 9, 7)[int(alea.integers(3))]))     # trois hauteurs, deux couvertures
    toit, faite = (("d:tole_grise_escalier", "d:tole_grise"), ("d:bardeau_escalier", "d:bardeau"))[int(alea.integers(2))]
    a, b, Y = (haut + 1) // 2, haut // 2, haut
    pied = [(5, 5), (11, 5), (5, 11), (11, 11)]
    for x, z in pied:
        v.boite(x, -2, z, x, 0, z, BETON)
        v.boite(x, 1, z, x, Y + 4, z, J)
    for q in range(6, 11):                                           # ceinture sous le plancher, croisillons à mi-hauteur
        for x, z, axe in ((q, 5, "x"), (q, 11, "x"), (5, q, "z"), (11, q, "z")):
            v.pose(x, Y - 2, z, "spruce_log[axis=%s]" % axe)
            v.pose(x, max(3, Y // 2 - 1), z, "spruce_fence")
    # escalier extérieur : au sud vers l'est, palier, puis à l'est vers le nord
    x0 = 11 - a
    v.boite(x0 - 2, 0, 13, x0, 0, 14, "gravel")
    for i in range(a):
        for z in (13, 14):
            v.pose(x0 + i, 1 + i, z, "spruce_stairs[facing=east]")
    v.boite(11, a, 13, 14, a, 14, PL)
    v.boite(13, a, 11, 14, a, 12, PL)
    for i in range(b):
        for x in (13, 14):
            v.pose(x, a + 1 + i, 10 - i, "spruce_stairs[facing=north]")
    v.boite(12, Y, 4, 14, Y, 10 - b, PL)
    for x, z, h in ((14, 14, a), (14, 4, Y), (11, 14, a), (14, 11, a)):
        v.boite(x, 1, z, x, h - 1, z, "spruce_fence")
        v.pose(x, 0, z, BETON)
    rampe(v, x0, 1, 14, "east", a, "south")
    rail(v, 11, 14, 14, 14, a + 1, "south")
    rail(v, 14, 11, 14, 14, a + 1, "east")
    rampe(v, 14, a + 1, 10, "north", b, "east")
    rail(v, 12, 4, 14, 4, Y + 1, "north")
    rail(v, 14, 4, 14, 10 - b, Y + 1, "east")
    # cabine 7 x 7 : garde-fou plein, ouverte aux quatre vents, toit débordant
    v.boite(4, Y, 4, 12, Y, 12, PL)
    v.vide(5, Y + 1, 5, 11, Y + 4, 11)
    for q in range(5, 12):
        for x, z in ((q, 5), (q, 11), (5, q), (11, q)):
            if (x, z) not in pied:
                v.pose(x, Y + 1, z, PL)
    for x, z in pied:
        v.boite(x, Y + 1, z, x, Y + 4, z, J)
    v.vide(11, Y + 1, 6, 11, Y + 2, 6)
    v.vide(12, Y + 1, 4, 12, Y + 3, 6)
    for x, z in ((8, 5), (8, 11), (5, 8)):
        v.boite(x, Y + 2, z, x, Y + 3, z, "spruce_fence")
    v.toit_pentes(4, 4, 12, 12, Y + 5, toit, axe="xz"[int(alea.integers(2))], pignon=PL, debord=1, faitage=faite, pente=0.5)
    v.a[v.cave + Y + 5:][v.a[v.cave + Y + 5:] == 1] = 0
    v.pose(8, Y + 4, 8, "d:lampe_suspendue[taille=petit]")
    semer(v, Y + 1, [(6, 6, "t5_poste_observation", "south"), (9, 6, ("t4_caisse_munitions_bois", "t4_caisse_fusils")[int(alea.integers(2))], "south"), (6, 9, ("t4_etagere_militaire_penchee", "t4_etagere_militaire")[int(alea.integers(2))], "north"),
                     (10, 9, "t4_poste_radio", "west"), (6, 8, "chaise_bois", "east")])
    # bivouac au pied : trois façons de s'installer
    camp = ([(1, 6, "t4_tente_igloo", "east"), (2, 11, "campfire", "south"), (3, 9, "t4_rations", "east"), (8, 7, "t4_filet_camouflage", "south"), (7, 9, "t3_jerricans_essence", "south")],
            [(1, 3, "t3_tente_igloo", "south"), (4, 2, "t1_fut_brule", "south"), (6, 2, "t2_materiel_camping", "south"), (1, 8, "t4_sac_a_dos", "east"), (7, 8, "t4_caisse_conserves", "south")],
            [(7, 7, "t4_tente_igloo", "south"), (9, 9, "campfire", "south"), (2, 5, "t4_paquetage", "east"), (3, 8, "table_renversee", "east"), (1, 10, "t4_loot_militaire_13", "east")])[int(alea.integers(3))]
    semer(v, 1, camp)
    v.entree(x0 - 2, 14, "west")


@batiment("poste_observation_enterre", "militaire", (30, 10, 34), niveau=5, zones=(), cave=5, variantes=2,
          note="poste d'observation enterré sur une crête : tranchée en chicane, salle à trois embrasures vers le sud, couchettes, niche à munitions, antenne ; la butte fait partie du volume")
def poste_observation_enterre(v, alea, o):
    v.notes["sol"] = "enterre"
    N, P = BETON_N, BETON
    plan = ["##############",
            "#B..VW#E,.G,.#",
            "#,....#......#",
            "#.....o......#",
            "#T,...#c....m#",
            "###o#####o####",
            "#R...........#",
            "#,....K,.....#",
            "#...........r#",
            "#..n.........#",
            "##############"]
    pris = lambda *q: q[int(alea.integers(len(q)))]  # noqa: E731
    leg = {"B": "d:lit_camp_militaire s", "V": "casier_militaire s", "W": "t4_casier_militaire_ouvert s", "E": pris("t5_etagere_militaire s", "munitions5_etagere_militaire s"), "G": pris("t4_etagere_militaire_penchee s", "t4_etagere_militaire_tombee s", "etagere_militaire s"), "c": pris("t4_caisses_munitions n", "t4_caisse_grenades n"),
           "m": pris("t5_caisse_munitions_lourdes n", "t5_caisse_optiques n"), "T": pris("t4_lit_picot n", "d:lit_camp_militaire n"),
           "R": pris("t5_pupitre_commande e", "console_radar e"), "K": "t5_table_tactique s", "r": pris("t5_sac_radio w", "t5_poste_observation w"), "n": "chaise_bureau_renversee n"}
    etage(v, -1, 3, plan, leg, 8, 9, mur=N, sol="d:sol_prison", plafond=N, lum=0.5, pas=5)
    v.boite(8, -2, 9, 21, -2, 19, P)
    v.boite(8, 4, 9, 21, 4, 19, P)
    # façade d'observation : trois embrasures évasées, casquette
    v.boite(7, -4, 20, 22, 4, 20, P)
    v.boite(6, 4, 19, 23, 4, 22, P)
    for x in (10, 14, 18):
        v.vide(x, 1, 19, x + 2, 1, 19)
        v.vide(x, 1, 20, x + 2, 1, 20)
        v.boite(x - 1, 0, 21, x + 3, 0, 21, P)
    v.boite(6, -4, 19, 6, 3, 21, P)
    v.boite(23, -4, 19, 23, 3, 21, P)
    # entrée par la tranchée au nord, en chicane, murs de planches et de sacs
    v.boite(17, -1, 9, 18, 2, 9, N)
    chemin = [(17, z) for z in range(5, 10)] + [(x, 5) for x in range(13, 18)] + [(13, z) for z in range(1, 6)]
    larges = set()
    for x, z in chemin:
        for a in (0, 1):
            for b in (0, 1):
                larges.add((x + a, z + b if z < 9 else z))
    for x, z in sorted(larges):
        v.pose(x, -1, z, "d:sol_prison" if z >= 8 else "spruce_planks")
        v.vide(x, 0, z, x, 2 if z >= 8 else 5, z)
    for x, z in sorted({(x + a, z + b) for x, z in larges for a in (-1, 0, 1) for b in (-1, 0, 1)} - larges):
        if z < 9 and z >= 1:
            v.boite(x, -2, z, x, 0, z, "spruce_planks")
            v.pose(x, 1, z, "c:sacs_sable")
    for i, z in enumerate((2, 1)):                                   # deux marches pour descendre
        for x in (13, 14):
            v.pose(x, 0 if i else -1, z, "spruce_planks")
            v.vide(x, 1, z, x, 5, z)
    for x in (13, 14):
        v.pose(x, 0, 1, "spruce_stairs[facing=north]")
        v.pose(x, 0, 0, "gravel")
        v.vide(x, 1, 0, x, 4, 0)
    v.pose(18, 0, 9, AIR)
    v.porte(17, 0, 9, "d:porte_douane", "north")
    v.boite(18, 0, 9, 18, 2, 9, N)
    v.pose(17, 2, 9, N)
    butte(v, 9, 10, 20, 18, 5.0, 0.62, mat="dirt", dessus="grass_block", couche="d:couche_herbe", bosses=0.6, garder=lambda x, z: z >= 20 and 6 <= x <= 23 or (x, z) in larges or 13 <= x <= 14 and z <= 1)
    for x, z in ((11, 14), (19, 12)):
        v.boite(x, 4, z, x, 7, z, "u:tuyau[axis=y]")
    semer(v, 1, [(24, 24, "antenne_mobile", "south"), (5, 25, "u:herisson", "south"), (15, 27, "u:barbeles", "south"), (13, 27, "u:barbeles", "south"), (17, 27, "u:barbeles", "south"), (10, 2, "t4_jerricans", "south"), (21, 3, "t4_filet_camouflage", "south")])
    v.entree(13, 0, "north")


@batiment("poste_camp_onu", "militaire", (58, 12, 52), niveau=5, zones=(), cave=2, unique=True,
          note="camp de secours aux tentes blanches, sans aucun symbole : tri et soins, dortoirs, distribution d'eau et de vivres, commandement, clôture, conteneurs, groupe électrogène ; abandonné en hâte")
def poste_camp_onu(v, alea, o):
    # allée centrale de caillebotis et de gravier
    al = v.alea
    for z in range(2, 51):
        c = 28.5 + 1.4 * math.sin(z * 0.21)
        for x in range(24, 34):
            d = abs(x - c)
            if d < 2.6:
                v.pose(x, 0, z, "gravel" if d > 1.2 or al.random() < 0.15 else "spruce_planks")
    # tentes : soins et tri à l'ouest, dortoirs et commandement à l'est
    genres = [("soins", 10), ("dortoir", 3), ("pc", 9)]              # l'ordre des tentes change d'un camp à l'autre
    k = int(o.get("ordre", alea.integers(3)))
    for (dx, dz, q), (g, n) in zip(((3, 28, 3), (3, 11, 3), (34, 11, 1)), genres[k:] + genres[:k]):
        sous_tente(v, "tunnel", dx, dz, q, toile="blanche", genre=g, garder=n)
    sous_tente(v, "carree", 11, 0, 2, toile="blanche", genre="lits")
    sous_tente(v, "carree", 35, 0, 2, toile="blanche", genre="lits", garder=1)
    # distribution : auvent de toile sur poteaux, comptoirs, palettes d'eau et de vivres
    v.boite(36, 0, 30, 48, 0, 38, "spruce_planks")
    for x in (36, 42, 48):
        for z in (30, 38):
            v.boite(x, 1, z, x, 3, z, "spruce_fence")
    for z in range(29, 40):
        y, t = (4, "bottom") if z in (29, 30, 38, 39) else (4, "top") if z in (31, 32, 36, 37) else (5, "bottom")
        for x in range(35, 50):
            v.pose(x, y, z, "d:neige_dalle[type=%s]" % t)
    for x in range(37, 43):
        v.meuble(x, 1, 37, "comptoir_accueil", "south")
    semer(v, 1, [(37, 31, "t5_aide_humanitaire", "south"), (40, 31, "t5_bidons_eau_onu", "south"), (43, 31, "t5_cantine_onu", "south"), (45, 31, "t5_caisse_tentes_onu", "south"), (47, 34, "nourriture4_etagere_conserves", "west"), (47, 32, "etagere_conserves_penchee", "west"),
                 (44, 36, "cartons_eventres", "south"), (38, 34, "t5_palette_largage", "south")])
    # deux conteneurs blancs près de l'entrée, réservoir souple, groupe, antenne
    for x0, z0 in ((40, 43), (48, 43)):
        v.boite(x0, 0, z0, x0 + 5, 0, z0 + 3, BETON_P)
        for x in range(x0, x0 + 6):
            for z, f in ((z0, "north"), (z0 + 3, "south")):
                v.boite(x, 1, z, x, 3, z, "d:conteneur_paroi_blanc[facing=%s]" % f)
        for z in (z0 + 1, z0 + 2):
            v.boite(x0, 1, z, x0, 3, z, "d:conteneur_paroi_blanc[facing=west]")
            v.boite(x0 + 5, 1, z, x0 + 5, 3, z, "d:conteneur_paroi_blanc[facing=east]")
        v.vide(x0 + 1, 1, z0 + 1, x0 + 4, 2, z0 + 2)
        v.boite(x0, 3, z0, x0 + 5, 3, z0 + 3, "d:panneau_polaire_blanc")
    v.vide(40, 1, 44, 40, 2, 45)
    v.vide(53, 1, 44, 53, 2, 45)
    semer(v, 1, [(43, 44, "t5_caisse_armes_onu", "west"), (42, 45, "t5_caisse_casques_bleus", "west"), (50, 44, "t5_caisse_medicale_onu", "east"), (51, 45, "soins5_etagere_medicale", "north"), (14, 45, "t5_reservoir_souple", "south"), (9, 45, "t5_groupe_electrogene", "east"),
                 (5, 46, "antenne_mobile", "south"), (18, 46, "t5_robot_demineur", "north"), (22, 44, "lit_hopital_renverse", "south"), (20, 40, "brancard_renverse", "east"), (34, 41, "fauteuil_roulant_renverse", "south"), (12, 48, "touret_cable", "south"),
                 (23, 33, "d:sac_mortuaire", "west"), (22, 31, "d:sac_mortuaire", "west"), (50, 8, "t5_projecteur_campagne", "west")])
    # clôture basse, ouverte au sud, éventrée au nord-est
    bord = [(x, 51) for x in range(0, 24)] + [(x, 51) for x in range(34, 58)] + [(0, z) for z in range(1, 51)] + [(57, z) for z in range(1, 51) if not 14 <= z <= 19] + [(x, 0) for x in range(24, 35)]
    for x, z in bord:
        if v.libre(x, 1, z) and not (z == 0 and 27 <= x <= 30):
            v.pose(x, 1, z, "d:grillage_haut")
    for x, z in ((24, 48), (24, 49), (25, 49), (33, 48), (33, 49), (32, 49)):
        v.pose(x, 1, z, "c:sacs_sable")
    v.pose(30, 1, 46, "d:barrage_routier[facing=south]")
    v.entree(28, 50, "south")
    v.entree(29, 1, "north", principale=False)
    v.entree(56, 16, "east", principale=False)
