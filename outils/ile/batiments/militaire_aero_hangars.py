"""Aérodrome : trois hangars (arche de tôle avec le chasseur, charpente et portes coulissantes avec la soute à carte rouge, entretien avec avion démonté)."""
from _militaire import *  # noqa: F401,F403
from _militaire import batiment, avec, etage, arche, pignon, nervure, profil, coin, ventilation, grande_porte, lampes, rail, garde_corps, engin  # noqa: F401
import _militaire_avions as AV

VUES = {"aero_hangar_arche": [("Entrée", 20.5, 2.62, 41.0, 180, 0), ("Le chasseur", 9.5, 2.62, 33.0, 215, 6), ("Atelier ouest", 7.5, 2.62, 8.5, 335, 8), ("Fond du hangar", 31.0, 2.62, 30.0, 140, 4),
                              ("Bureau des mécaniciens", 34.5, 2.62, 14.3, 145, 8), ("Vu du bureau haut", 29.0, 6.62, 13.5, 50, 14)]}


@batiment("aero_hangar_arche", "militaire", (41, 19, 46), niveau=4, zones=("aerodrome",), cave=3, unique=True, note="hangar en arche de tôle, portes à panneaux, chasseur entier au milieu, ateliers, bureau préfabriqué")
def aero_hangar_arche(v, alea, o):
    cx, R, H, z0, z1, n = 20, 17, 14, 3, 39, 2.2
    T, P, S, W = GRIS, BETON, SOMBRE, "d:conteneur_paroi_gris"
    R_ = "d:panneau_polaire_gris"
    # sol et fondations
    v.boite(cx - R, 0, z0, cx + R, 0, z1, BETON_P)
    v.boite(cx - R, -3, z0, cx - R, 0, z1, P)
    v.boite(cx + R, -3, z0, cx + R, 0, z1, P)
    v.boite(cx - R, -3, z0, cx + R, 0, z0, P)
    v.boite(cx - R, -3, z1, cx + R, 0, z1, P)

    def ajour(d, y, z):                                              # deux verrières par travée, hautes
        a = abs(d)
        if 7 <= a <= 9 and 2 <= (z - z0) % 6 <= 4 and z0 + 3 < z < z1 - 2:
            return "d:verriere"
    h = arche(v, cx, 0, z0, z1, R, H, T, n, ajour=ajour)
    for z in range(z0, z1 + 1, 6):
        nervure(v, cx, 0, z, R, H, R_, n)
    # soubassement de béton
    for z in range(z0, z1 + 1):
        for x in (cx - R, cx + R):
            v.boite(x, 1, z, x, 2, z, P)
    # pignon arrière : tôle, bandeau vitré, porte de service
    pignon(v, cx, 0, z0, R, H, W + "[facing=north]", n, bord=T)
    for d in range(-R, R + 1):
        for y in (1, 2):
            v.pose(cx + d, y, z0, P)
    for x0 in (cx - 11, cx - 5, cx + 1, cx + 7):
        v.boite(x0, 7, z0, x0 + 4, 8, z0, VITRE_G)
        v.pose(x0 + int(alea.integers(5)), 7, z0, AIR)
    v.boite(cx + 8, 3, z0, cx + 10, 4, z0, W + "[facing=north]")
    v.porte(cx + 9, 1, z0, "d:porte_atelier", "north")
    # pignon avant : baie de 25 x 9
    pignon(v, cx, 0, z1, R, H, W + "[facing=south]", n, bord=T)
    v.boite(cx - 12, 1, z1, cx + 12, 9, z1, AIR)
    v.boite(cx - 13, 1, z1, cx - 13, 10, z1, S)
    v.boite(cx + 13, 1, z1, cx + 13, 10, z1, S)
    v.boite(cx - 13, 10, z1, cx + 13, 10, z1, S)
    v.boite(cx - 6, 11, z1, cx + 6, 12, z1, VITRE_G)
    for x in (cx - 3, cx, cx + 3):
        v.boite(x, 11, z1, x, 12, z1, S)
    # rails et panneaux coulissants (trois plans devant la façade)
    v.boite(cx - 19, 0, z1 + 1, cx + 19, 0, z1 + 3, S)
    v.boite(cx - 19, 10, z1 + 1, cx + 19, 10, z1 + 3, S)
    v.boite(cx - 19, 11, z1 + 1, cx + 19, 11, z1 + 3, "polished_deepslate_slab[type=bottom]")
    for x in (cx - 19, cx + 19):
        v.boite(x, 1, z1 + 1, x, 9, z1 + 1, P)
        v.boite(x, 1, z1 + 3, x, 9, z1 + 3, P)

    def panneau(x0, z, l=4):
        v.boite(x0, 1, z, x0 + l - 1, 9, z, "d:tole_blanche")
        v.boite(x0, 1, z, x0 + l - 1, 1, z, "magenta_concrete")
        v.boite(x0 + 1, 6, z, x0 + l - 2, 6, z, VITRE_G)
    panneau(cx - 18, z1 + 1)
    panneau(cx - 17, z1 + 2)
    panneau(cx - 16, z1 + 3)
    panneau(cx + 14, z1 + 1)
    panneau(cx + 10, z1 + 2)
    panneau(cx + 6, z1 + 3)
    # chasseur, nez vers la sortie
    c = AV.chasseur("entier")
    v.coller(c, cx - 7, 0, 13)
    # marquages au sol
    for z in range(8, z1 + 4):
        v.pose(cx, 0, z, "d:marquage_jaune")
    for x in range(cx - 9, cx + 10):
        for z in (11, 36):
            if (x - cx) % 2 == 0:
                v.pose(x, 0, z, "d:marquage_jaune")
    # bureau préfabriqué à l'est, plate-forme au-dessus
    b = ["#######", "#BK..C#", "#,...c#", "#.n...#", "#....m#", "<.....#", "#..T,h#", "#=###=#"]
    b = ["#=#=#=#", "#B,K.C#", "=.n...#", "=....c#", "<.....#", "#T,.mh#", "#=#=#=#"]
    etage(v, 0, 3, b, {"B": "bureau_travail s", "K": "classeur_ouvert s", "C": "t4_porte_cartes s", "n": "chaise_bureau n", "c": "t1_vestiaire w", "T": "canape_use n", "m": "t1_mini_frigo n", "h": "t1_vestiaire n"},
          29, 10, mur="d:panneau_polaire_blanc", sol=LINO, vitre=VITRE_G, plafond="d:tole_larmee", porte="b:door_office", lum=0.9)
    v.volee(28, 1, 17, "north", 4, "d:tole_larmee_escalier", 1, degager=3) if False else None
    v.volee(30, 1, 20, "west", 0, "d:tole_larmee_escalier") if False else None
    for i in range(4):                                               # escalier métallique vers le dessus du bureau
        v.pose(29 + i, 1 + i, 17, "d:tole_larmee_escalier[facing=east]")
        for y in range(1, 1 + i):
            v.pose(29 + i, y, 17, "u:echaf_croix[facing=south]") if y == i else None
    v.boite(33, 4, 17, 34, 4, 17, "d:tole_larmee")
    for x in range(29, 33):
        v.pose(x, 5, 16, "d:balustrade_fer") if x < 33 else None
    v.boite(29, 5, 10, 29, 5, 16, "d:balustrade_fer")
    for x, z, n_, f in ((31, 10, "t4_filet_camouflage", "south"), (33, 11, "t4_caisse_genie", "west"), (31, 14, "t2_cartons", "south")):
        coin(v, x, 5, z, n_, f)
    # atelier à l'ouest : établis le long de la voûte
    x = cx - R + 2
    for z, n_ in ((6, "t2_etabli"), (9, "t2_servante"), (10, "t1_etagere_garage"), (12, "t4_caisse_genie"), (14, "t2_etabli"), (16, "etagere_archives_vide"), (19, "t5_caisse_pieces_blinde"), (22, "t2_caisse_outils"),
                  (24, "t1_etagere_garage"), (25, "t1_etagere_garage"), (28, "t4_futs"), (31, "pompe_industrielle"), (33, "t1_jerricans")):
        coin(v, x, 1, z, n_, "east")
    coin(v, x + 4, 1, 8, "t4_table_armurier", "east")
    coin(v, x + 5, 1, 20, "touret_cable", "east")
    coin(v, x + 3, 1, 27, "t3_extincteur_chariot", "east")
    engin(v, x + 6, 1, 31, "tracteur_portuaire", "south")
    # est : munitions d'avion, réservoirs
    x = cx + R - 2
    for z, n_ in ((21, "t5_rack_obus"), (24, "t6_caisse_missiles"), (28, "t5_caisse_fusees"), (30, "t4_caisse_obus"), (32, "t3_extincteurs"), (34, "t5_bloc_batteries")):
        coin(v, x, 1, z, n_, "west")
    coin(v, x - 3, 1, 26, "u:generateur", "west")
    coin(v, x - 5, 1, 29, "t5_robot_demineur", "west")
    # fond : siège, bâche, caisses
    for x_, z, n_, f in ((13, 5, "t5_sac_parachute", "south"), (15, 5, "d:siege_avion", "south"), (17, 5, "t5_caisse_transmissions", "south"), (22, 5, "t4_caisse_filet", "south"), (25, 5, "t1_palette_cartons", "south"),
                         (15, 14, "t2_servante", "east"), (24, 22, "t2_caisse_outils", "west"), (12, 25, "cables_au_sol", "south")):
        coin(v, x_, 1, z, n_, f)
    # projecteurs suspendus sous les nervures
    for z in (9, 21, 33):
        for d in (-8, 0, 8):
            y = h[abs(d)]
            v.boite(cx + d, y - 2, z, cx + d, y - 1, z, "chain")
            v.pose(cx + d, y - 3, z, "d:lampe_suspendue[taille=grand]")
    v.pose(cx + 9, 4, z0 + 1, "d:lampe_rouge_fixe[facing=south]")
    # dehors : feux, ventilation, usure
    v.pose(cx, 13, z1 + 1, "d:projecteur[pose=mur,facing=south]")
    for d in (-9, 9):
        v.pose(cx + d, 12 if h[9] > 12 else h[9], z1 + 1, "d:projecteur[pose=mur,facing=south]") if v.libre(cx + d, 12, z1 + 1) and h[9] >= 12 else None
    v.boite(cx + 7, 0, z0 - 1, cx + 11, 0, z0 - 1, LINO)
    coin(v, cx + 12, 1, z0 - 1, "t1_benne", "north")
    v.boite(cx - 6, 1, z0 - 1, cx - 5, 1, z0 - 1, "c:palettes")
    v.usure(cx - R - 1, 3, z0, cx + R + 1, H, z1, "d:carlingue_grise", "d:panneau_polaire_gris", 0.08)
    v.entree(cx - 3, z1 + 4, "south")
    v.entree(cx + 9, z0 - 1, "north", principale=False)
