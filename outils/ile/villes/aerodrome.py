"""Aérodrome : piste de 520 blocs est-ouest au bord de la mer, voie de circulation, aire de stationnement, bâtiments au sud, route publique qui longe le tout.
  python villes/aerodrome.py       dessine le plan : planches/militaire/plan_aerodrome.jpg"""
import sys
from pathlib import Path

ILE = Path(__file__).resolve().parent.parent
for _p in (str(ILE), str(ILE / "batiments"), str(ILE / "villes")):
    if _p not in sys.path:
        sys.path.insert(0, _p)
import numpy as np  # noqa: E402

Y = 75                                                               # dernier bloc plein du plat
XA, XB, ZC, LARGE = -205, 315, -1012, 30                             # piste : seuils, axe, largeur
AX0, AX1, AZ0, AZ1 = -122, 292, -958, -899                           # aire de stationnement
# route publique : de la porte de la N11 (ouest) à celle de la N5 (est)
ROUTE = [(-258.2, -963.9), (-238, -945), (-216, -916), (-188, -886), (-148, -861), (-102, -845), (-52, -838), (-4, -839), (44, -842), (92, -837), (136, -829), (180, -826), (224, -830), (268, -838), (310, -846), (346, -853),
         (377.3, -858.2)]
ACCES_TOUR = [(-47, -838), (-48.5, -848), (-48, -858), (-47.5, -866)]
PORTAIL = [(107, -834), (107, -844), (107, -856), (106.5, -868), (104, -882), (101, -898)]
ALLEE_MESS = [(185, -827), (184.5, -823), (184, -819)]
ALLEE_BARAQUEMENT = [(249, -835), (250, -826), (250, -816)]
RUE_GARE = [(57, -841), (56, -833), (59, -822), (60, -812)]              # jusqu'à la place devant la gare (routes/cours_gares.entree)


def _courbe(p):
    from _militaire_piste import catmull
    return catmull(p, 6.0)


VOIES = [{"classe": "avenue", "points": _courbe(ROUTE)}, {"classe": "rue", "points": _courbe(ACCES_TOUR)}, {"classe": "rue", "points": _courbe(PORTAIL)},
         {"classe": "rue", "points": _courbe(RUE_GARE)},
         {"classe": "chemin", "points": _courbe(ALLEE_MESS)}, {"classe": "chemin", "points": _courbe(ALLEE_BARAQUEMENT)}]
POSES = [["aero_tour_controle", 0, -62, -901, 0, {"y": Y}],
         ["aero_terminal", 0, 6, -903, 0, {"y": Y, "degats": 1}],
         ["aero_hangar_arche", 0, 118, -902, 2, {"y": Y}],
         ["aero_hangar_charpente", 0, 172, -902, 2, {"y": Y, "degats": 1}],
         ["aero_hangar_entretien", 0, 237, -903, 2, {"y": Y}],
         ["avion_transport", 0, 168, -948, 1, {"y": Y, "route": 1}],
         ["avion_chasse_abime", 0, 62, -1016, 1, {"y": Y, "route": 1}],
         ["aero_pompiers", 0, -118, -903, 2, {"y": Y}],
         ["aero_meteo", 0, -178, -953, 0, {"y": Y}],
         ["aero_radio", 0, -163, -923, 0, {"y": Y}],
         ["aero_carburant", 0, 298, -951, 1, {"y": Y}],
         ["aero_mess", 0, 152, -816, 2, {"y": Y}],
         ["aero_baraquement", 0, 206, -813, 2, {"y": Y}],
         ["militaire_poste_garde", 0, 90, -866, 2, {"y": Y, "route": 1, "teinte": "gris"}],
         ["militaire_helicoptere", 0, -98, -953, 0, {"y": Y, "route": 1}],
         ["militaire_tente_tunnel", 0, -26, -933, 1, {"y": Y, "route": 1, "genre": "soins", "toile": "blanche"}],
         ["militaire_tente_tunnel", 1, -26, -917, 1, {"y": Y, "route": 1, "genre": "pc"}]]
AVIONS = ("avion_transport", "avion_chasse_abime", "militaire_helicoptere")      # posés sur le revêtement : le sol se peint aussi dessous

VUES = [["piste_barree", 94, "+2.2", -1014, 268, 2], ["chasseur", 92, "+1.7", -1000, 120, 4], ["soute_rouge", 185.5, 77.62, -878.5, 15, 2], ["evacuation", 37, "+1.7", -930, 0, 0],
        ["fret", 98, "+2.6", -929, 278, 4], ["char_et_ecrans", 232, "+1.7", -925, 235, 2], ["pompiers", -98, "+1.7", -917, 0, -2], ["carburant", 290, "+3", -932, 285, -4],
        ["chasseur_au_hangar", 129.5, 77.62, -890.0, 316, 6], ["bimoteur", 258.0, 77.62, -888.5, 308, 2], ["mess", 176, "+1.7", -823, 350, 0], ["baraquement", 200, "+3", -823, 300, -4],
        ["remise_pompiers", -98.4, 77.62, -881.0, 230, 0], ["bar_du_mess", 187.2, 77.62, -794.2, 148, 3]]


def sol():
    """(toile, masque revêtu) : tout ce qui est peint au sol."""
    import _militaire_piste as P
    al = np.random.default_rng(7)
    t = P.Terrain(-290, -1085, 405, -770)
    voie = t.ruban([(-198, -967), (308, -967)], 14)                  # circulation parallèle
    for x in (-198, 308):
        voie |= t.ruban([(x, -967), (x, ZC)], 14)
    voie |= t.ruban([(-86, -967), (-62, ZC)], 13) | t.ruban([(176, -967), (150, ZC)], 13)
    for x in (-70, 60, 200):
        voie |= t.ruban([(x, -967), (x, AZ0 + 4)], 14)
    r = LARGE // 2
    corps = t.rect(XA, ZC - r, XB, ZC + r - 1)
    revetu = t.conges(voie | corps, 9)
    aire = t.rect(AX0, AZ0, AX1, AZ1) & ~(t.xx - AX0 + (AZ1 - t.zz) < 16) & ~((AX1 - t.xx) + (AZ1 - t.zz) < 22) & ~((AX1 - t.xx) + (t.zz - AZ0) < 12) & ~((t.xx - AX0) + (t.zz - AZ0) < 12)
    # accotements de gravier
    import scipy.ndimage as nd
    bord = nd.binary_dilation(revetu | aire, iterations=2) & ~(revetu | aire)
    t.peindre(bord, "gravel")
    t.peindre(bord, "coarse_dirt", 0.35, al, 2.0)
    t.peindre(revetu, P.ASPHALTE)
    t.peindre(revetu, "d:bitume_fissure", 0.05, al, 2.2)
    t.peindre(aire, P.DALLE)
    t.peindre(aire, "gravel", 0.025, al, 2.4)                        # dalles éclatées, puis traces d'huile et de pneus aux postes de stationnement
    for x, z, k in ((-40, -924, 3), (-6, -936, 4), (28, -926, 3), (62, -940, 4), (96, -924, 3), (138, -912, 4), (160, -944, 3), (197, -910, 4), (228, -928, 3), (262, -912, 4), (-86, -912, 3)):
        t.peindre(aire & (np.hypot(t.xx - x, (t.zz - z) * 1.5) < k), "d:bitume_fissure", 0.6, al, 1.4)
    tout = P.piste(t, XA, XB, ZC, LARGE, "09", "27", al) | revetu | aire
    # axes jaunes des voies de circulation et de l'aire
    hors = ~corps
    ax = t.rect(-198, -967, 308, -967)
    for x in (-198, 308):
        ax |= t.rect(x, ZC + r, x, -967)
    ax |= t.ruban([(-86, -967), (-62, ZC)], 1.1) | t.ruban([(176, -967), (150, ZC)], 1.1)
    for x in (-70, 60, 200):
        ax |= t.rect(x, -967, x, -930)
    ax |= t.rect(-96, -930, 262, -930)
    for x in (36, 138, 197, 262):
        ax |= t.rect(x, -930, x, -904)
    t.peindre(ax & hors & tout, P.JAUNE)
    for x in (-198, 308):                                            # points d'arrêt avant la piste
        t.peindre(t.rect(x - 6, ZC + r + 6, x + 6, ZC + r + 6) & ((t.xx + t.zz) % 2 == 0), P.JAUNE)
        t.peindre(t.rect(x - 6, ZC + r + 4, x + 6, ZC + r + 4), P.JAUNE)
    # postes de stationnement : T jaunes
    for x in range(-40, 100, 34):
        t.peindre(t.rect(x - 7, -918, x + 7, -918), P.JAUNE)
        t.peindre(t.rect(x, -930, x, -918), P.JAUNE)
    # parking public devant l'aérogare
    park = t.rect(4, -868, 72, -851)
    t.peindre(park, P.ASPHALTE)
    t.peindre(park & (((t.zz <= -863) | (t.zz >= -856)) & (t.xx % 5 == 4)), P.BLANC)
    acc = t.rect(34, -851, 41, -846)
    t.peindre(acc, P.ASPHALTE)
    t.peindre(t.rect(18, -874, 58, -869), "smooth_stone")
    # l'herbe reprend les bords du revêtement, par touffes, jamais au milieu
    rive = tout & nd.binary_dilation(~(tout | bord), iterations=5)
    dessous = t.m.copy()
    t.peindre(rive & ~nd.binary_dilation(park | acc, iterations=3), "grass_block", 0.16, al, 1.7)
    t.touffes = t.m == P.B.ID("grass_block")
    n, _ = nd.label(t.touffes)
    seule = t.touffes & (np.bincount(n.ravel())[n] < 7)              # une case d'herbe isolée dans une ligne peinte a l'air d'un trou (vu en jeu, 24/12)
    t.m[seule] = dessous[seule]
    return t, tout | bord | park | acc


def amenager(T, poses):
    import _militaire_piste as P
    import _urbain as U
    from _militaire import Volume, B, coin
    t, m = sol()
    al = np.random.default_rng(11)
    O = 2048
    c = (slice(t.z0 + O, t.z1 + O + 1), slice(t.x0 + O, t.x1 + O + 1))
    occ = T["occupe"][c]
    libre = ~np.isin(occ, (1, 2, 4))                                 # chaussées et trottoirs du réseau : on n'y touche pas
    v = Volume(t.forme[1], 16, t.forme[0], cave=4, nom="sol_aerodrome")
    bati = np.zeros(t.forme, bool)
    for p in poses:
        if p.get("ville") != "aerodrome":
            continue
        o = {k: q for k, q in p["opts"].items() if k not in ("chevauche", "route", "y")}
        a, b = p["z"] - t.z0, p["x"] - t.x0
        if p["nom"] in AVIONS:
            w = U._volume(p["nom"], p["graine"], o)
            w = w.tourne(p["quarts"]) if p["quarts"] else w
            masque = w.a[w.cave] > 1
        else:
            masque = U.fiche(p["nom"], p["graine"], p["quarts"], o).bati
        bati[a:a + masque.shape[0], b:b + masque.shape[1]] |= masque
    k = m & libre
    T["h"][c][k], T["n"][c][k], T["eau"][c][k] = Y, 0, -99
    occ[k | (m & (occ == 3))] = 7
    import scipy.ndimage as nd
    large = nd.binary_dilation(m, iterations=6) & (occ == 0)         # bande dégagée autour du revêtement
    occ[large] = 7
    pk = k & ~bati
    v.a[v.cave][pk] = t.m[pk]
    X, Z = -t.x0, -t.z0
    P.balises(v, t, XA, XB, ZC, LARGE)
    # clôture, avec brèches ; portails laissés aux routes
    P.cloture(v, [(q[0] + X, q[1] + Z) for q in ((-262, -1040), (-240, -992), (-220, -950), (-186, -908), (-140, -878), (-96, -862), (-58, -860))], trous=((70, 76), (150, 153)))
    P.cloture(v, [(q[0] + X, q[1] + Z) for q in ((-39, -860), (-8, -864), (6, -880))])
    P.cloture(v, [(q[0] + X, q[1] + Z) for q in ((74, -880), (82, -860), (92, -857))])
    P.cloture(v, [(q[0] + X, q[1] + Z) for q in ((112, -857), (114, -849), (150, -846), (206, -844), (262, -848), (300, -858), (338, -878), (368, -908), (388, -950), (396, -1000))], trous=((62, 66), (190, 197)))
    P.manche_a_air(v, -150 + X, 0, -985 + Z, "east")
    P.manche_a_air(v, 268 + X, 0, -986 + Z, "east")
    herbe = np.argwhere(pk & t.touffes)
    for k in al.permutation(len(herbe))[:len(herbe) * 2 // 5]:       # quelques brins dans l'herbe revenue
        b, a = herbe[k]
        if t.m[b, a] == B.ID("grass_block"):
            v.pose(int(a), 1, int(b), "grass")
    _vie(v, X, Z)
    # cratères de mortier sur la piste
    for cx, cz, ry in ((196, -1014, 4), (-24, -1004, 3), (270, -1006, 3), (-134, -1018, 3), (232, -936, 3), (84, -944, 2), (-52, -910, 2)):
        for z in range(cz - ry - 1, cz + ry + 2):
            for x in range(cx - ry - 1, cx + ry + 2):
                d = np.hypot(x - cx, z - cz) + al.normal() * 0.25
                if d <= ry + 0.6:
                    p = int(round((1 - (d / (ry + 0.6)) ** 2) * 2.2))
                    if p:
                        T["h"][z + O, x + O] = Y - p
                        for q in range(p):
                            v.pose(x + X, -q, z + Z, "air")
                        v.pose(x + X, -p, z + Z, "coarse_dirt" if al.random() < 0.7 else "gravel")
                    else:
                        v.pose(x + X, 0, z + Z, "gravel" if al.random() < 0.6 else "coarse_dirt")
    pts, loot = P.vers_points(v, t.x0, Y, t.z0)
    return pts, loot


def _vie(v, X, Z):
    """L'évacuation a tourné court : cars et bagages devant l'aérogare, conteneurs, camions et chars sur l'aire, piste barrée par des cars, nids de sacs dans l'herbe."""
    import _militaire_aire as A
    from _grands import poser_grand
    from _militaire import coin, engin

    def semer(liste):
        for x, z, n, f in liste:
            if v.libre(x + X, 1, z + Z):
                coin(v, x + X, 1, z + Z, n, f)

    def grand(x, z, nom, face):
        poser_grand(v, x + X, 1, z + Z, nom, face)
    # mâts de projecteurs le long de l'aire
    for x in range(-108, 290, 44):
        A.mat(v, x + X, 1, -957 + Z, 12, ("south", "east"))
    for x in (-66, 76, 114, 168, 288):
        A.mat(v, x + X, 1, -900 + Z, 12, ("north", "west"))
    # devant l'aérogare : cars en attente, files de barrières, bagages abandonnés
    for x, n in ((10, "vehicules_bus_vert"), (18, "vehicules_bus_bleu"), (50, "vehicules_bus_jaune")):
        semer([(x, -921, n, "north")])
    for x in range(26, 46):
        for z in (-917, -913):
            if x % 7 != 3:
                semer([(x, z, "d:barriere_file_attente", "south")])
    semer([(27, -915, "t2_valise", "south"), (29, -915, "t1_valise_ouverte", "east"), (30, -914, "t1_sac_a_main", "south"), (33, -915, "t2_valises_anciennes", "south"), (36, -916, "t2_sac_sport", "west"), (38, -914, "t1_tas_vetements", "south"), (41, -915, "t1_poussette", "south"),
           (43, -916, "t1_grand_cabas", "south"), (24, -919, "t1_caddie_renverse", "south"), (46, -912, "t2_glaciere", "south"), (34, -920, "t1_cadavre_zombie_4", "south"), (22, -912, "t1_cadavre_zombie_11", "east"), (47, -925, "d:sac_mortuaire", "south"), (45, -925, "d:sac_mortuaire", "south"),
           (43, -925, "d:sac_mortuaire", "south"), (56, -912, "t5_aide_humanitaire", "south"), (59, -914, "t5_bidons_eau_onu", "south"), (62, -911, "t1_palette_cartons", "south"), (8, -910, "t5_groupe_electrogene", "west"), (4, -915, "fauteuil_roulant_renverse", "south")])
    # aviation légère à l'ouest, hélicoptère, bac de sable
    grand(-56, -944, "avion_leger_epave", "west")
    grand(-44, -952, "avion_leger_epave", "south")
    semer([(-70, -930, "t4_caisse_medicale", "west"), (-73, -944, "t4_jerricans", "west"), (-101, -936, "t3_extincteur_chariot", "east"), (-60, -932, "t2_servante", "south"), (-32, -940, "vehicules_camion_citerne_vert", "west")])
    A.ecran(v, -70 + X, 1, -916 + Z, 9)
    A.ecran(v, -34 + X, 1, -951 + Z, 8, "z")
    # fret : conteneurs, palettes, chariot élévateur, camions
    for x, z, l, ax, c, p in ((78, -914, 6, "x", "gris", "west"), (78, -910, 6, "x", "vert", None), (78, -906, 6, "x", "bleu", None), (88, -914, 12, "x", "gris", None), (88, -910, 6, "x", "rouge", "east"), (104, -934, 12, "x", "vert", None), (104, -930, 6, "x", "gris", "east"),
                              (222, -915, 6, "z", "gris", "north"), (226, -915, 6, "z", "vert", None), (282, -930, 12, "z", "gris", None), (286, -924, 6, "z", "bleu", "south")):
        A.conteneur(v, x + X, 1, z + Z, l, ax, c, p)
    A.conteneur(v, 79 + X, 4, -910 + Z, 6, "x", "gris")
    A.conteneur(v, 90 + X, 4, -914 + Z, 6, "x", "vert")
    semer([(80, -913, "t4_etagere_militaire", "south"), (82, -913, "t4_caisse_filet", "west"), (91, -909, "t5_caisse_transmissions", "south"), (107, -929, "t4_caisses_munitions", "south"), (223, -912, "t5_caisse_munitions_lourdes", "north"), (287, -921, "t4_futs", "north"),
           (96, -906, "t1_palette_cartons", "south"), (100, -907, "t5_palette_largage", "south"), (112, -915, "t4_futs", "north"), (156, -918, "t4_caisse_bois_longue", "south"), (161, -921, "t4_caisse_fusils", "east"), (162, -931, "escabeau_piste", "west"), (228, -906, "t5_caisse_pieces_blinde", "north"), (118, -929, "t1_pneus", "south"),
           (119, -930, "t1_pneus", "south"), (209, -941, "t4_caisses_militaires_renversees", "west"), (212, -934, "t4_camion_militaire_abime", "west"), (128, -946, "vehicules_pick_up", "east"), (250, -944, "vehicules_char_t_34_detruit", "west"), (268, -916, "vehicules_camionnette_verte", "south")])
    engin(v, 102 + X, 1, -911 + Z, "chariot_elevateur", "west")
    engin(v, 70 + X, 1, -932 + Z, "tracteur_portuaire", "east")
    engin(v, 258 + X, 1, -924 + Z, "voiture_accidentee", "east")
    grand(130, -926, "camion_militaire_abime", "north")
    grand(214, -952, "camion_militaire_abime", "west")
    for x, z, n, ax in ((120, -938, 9, "x"), (146, -926, 7, "z"), (208, -924, 8, "x"), (240, -930, 7, "z"), (262, -948, 9, "x"), (20, -944, 9, "x"), (52, -936, 7, "z")):
        A.ecran(v, x + X, 1, z + Z, n, ax)
    for x, z in ((148, -905), (152, -905), (156, -905), (60, -1000), (64, -1000), (92, -1002)):
        v.pose(x + X, 1, z + Z, "d:barrage_routier[facing=north]")
    # piste barrée deux fois : cars en travers, blocs de béton, hérissons ; véhicules abandonnés
    for x, n, z in ((116, "vehicules_bus_rouge", -1025), (117, "vehicules_bus_vert", -1007), (-86, "vehicules_camionnette_jaune", -1024)):
        semer([(x, z, n, "north" if z < -1012 else "south")])
    A.barrage(v, 118 + X, 1, -1016 + Z, -1010 + Z)
    A.barrage(v, -84 + X, 1, -1015 + Z, -999 + Z, trous=(-1008 + Z, -1007 + Z))
    grand(-90, -1006, "camion_militaire_abime", "south")
    for x, z in ((-196, -1020), (-192, -1012), (-196, -1004), (306, -1020), (302, -1012), (306, -1004), (-80, -1018), (122, -1019), (123, -1003)):
        if v.libre(x + X, 1, z + Z):
            v.pose(x + X, 1, z + Z, "u:herisson[facing=%s]" % ("south" if x % 2 else "east"))
    semer([(10, -1018, "t1_vehicule_civil_4", "west"), (30, -1004, "t4_loot_militaire_13", "south"), (40, -1002, "t4_caisse_medicale", "south"), (160, -1008, "t1_vehicule_civil_7", "east"), (-150, -1016, "t5_sac_parachute", "south"), (246, -1020, "t4_loot_militaire_14", "west"), (112, -1012, "t3_herse_cloutee", "south")])
    grand(226, -1042, "avion_leger_epave", "north")
    # nids de sacs dans l'herbe, des deux côtés de la piste
    for x, z, f in ((-140, -984, "north"), (8, -986, "north"), (118, -984, "north"), (244, -986, "north"), (-60, -1040, "south"), (150, -1041, "south")):
        A.nid(v, x + X, 1, z + Z, f)
    semer([(-134, -981, "t4_rations", "south"), (124, -981, "t5_projecteur_campagne", "north"), (-54, -1037, "t4_sac_a_dos", "south"), (244, -980, "t4_filet_camouflage", "south"), (30, -985, "parabole_sol", "south"), (34, -983, "armoire_electrique", "south")])
    # parking public : voitures en épi, un car, chariots, bancs
    for x, z, n, f in ((5, -868, "vehicules_voiture_civile_1_verte", "south"), (15, -868, "vehicules_voiture_civile_5_bleue", "south"), (20, -868, "vehicules_voiture_civile_1_rouge", "north"), (45, -868, "t1_vehicule_civil_2", "south"), (60, -868, "vehicules_voiture_civile_1_jaune", "south"),
                       (10, -856, "vehicules_voiture_civile_1_orange", "north"), (25, -857, "t1_vehicule_civil_5", "north"), (50, -856, "vehicules_voiture_civile_1_verte", "south"), (55, -857, "vehicules_voiture_civile_5_rouge", "north"), (65, -856, "vehicules_voiture_civile_1_rouge", "north"), (30, -863, "vehicules_bus_bleu", "east")):
        semer([(x, z, n, f)])
    engin(v, 40 + X, 1, -855 + Z, "voiture_accidentee", "south")
    semer([(20, -872, "chariot_courses", "south"), (21, -872, "chariot_courses", "south"), (22, -872, "chariot_courses", "south"), (46, -871, "t1_chariot_courses", "east"), (52, -872, "d:banc_parc", "south"), (55, -872, "d:banc_parc_casse", "south"), (26, -872, "jardiniere", "south"), (49, -872, "jardiniere", "south"),
           (57, -871, "t2_valise", "south"), (43, -860, "t1_valise_ouverte", "south"), (37, -858, "t1_cadavre_zombie_2", "south"), (24, -870, "poubelle_ville", "south")])
    for x in (14, 38, 64):
        A.mat(v, x + X, 1, -860 + Z, 7, ("north", "south"))


def dessiner():
    """Plan de contrôle vu d'en haut."""
    from PIL import Image, ImageDraw
    import registre as R
    t, m = sol()
    R.charger(sorted((ILE / "batiments").glob("militaire_*.py")))
    z = np.load(ILE / "terrain/terrain.npz")
    c = (slice(t.z0 + 2048, t.z1 + 2049), slice(t.x0 + 2048, t.x1 + 2049))
    h, e = z["h"][c].astype(float), z["eau"][c]
    im = np.stack([100 + (h - 60), 128 + (h - 60), 82 + (h - 60)], -1)
    im[e > h] = (62, 110, 168)
    import _militaire as MI
    coul = {"black_wool": (70, 70, 74), "d:marquage_blanc": (235, 235, 235), "d:marquage_jaune": (225, 175, 50), "d:beton_piste": (170, 166, 158), "gravel": (128, 122, 112), "coarse_dirt": (112, 92, 70),
            "d:bitume_fissure": (84, 86, 80), "polished_blackstone": (48, 48, 52), "smooth_stone": (176, 172, 164)}
    for k, q in coul.items():
        im[t.m == MI.B.ID(k)] = q
    f = 3
    im = Image.fromarray(np.clip(im, 0, 255).astype(np.uint8)).resize((t.forme[1] * f, t.forme[0] * f), Image.NEAREST)
    d = ImageDraw.Draw(im)
    for q in VOIES:
        d.line([((a - t.x0) * f, (b - t.z0) * f) for a, b in q["points"]], fill=(52, 52, 56), width=9 * f)
    for nom, g, x, zz, q, *o in POSES:
        l, _, p = R.TOUS[nom]["taille"]
        if q % 2:
            l, p = p, l
        d.rectangle(((x - t.x0) * f, (zz - t.z0) * f, (x + l - t.x0) * f, (zz + p - t.z0) * f), outline=(200, 40, 30), width=3)
        d.text(((x - t.x0) * f + 4, (zz - t.z0) * f + 4), nom, fill=(0, 0, 0))
    s = ILE / "planches/militaire/plan_aerodrome.jpg"
    im.save(s, quality=88)
    print(s, im.size)


if __name__ == "__main__":
    dessiner()
