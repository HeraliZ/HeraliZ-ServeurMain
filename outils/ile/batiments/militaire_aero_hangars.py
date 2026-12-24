"""Aérodrome : trois hangars (arche de tôle avec le chasseur en réparation, charpente et portes coulissantes avec la soute à carte rouge, entretien avec avion démonté)."""
from _militaire import *  # noqa: F401,F403
from _militaire import alea_choix, rampe, hazard, hors_jeu, pose_si_libre, porte_salle, batiment, avec, etage, arche, pignon, nervure, coin, ventilation, lampes, rail, engin, abimer  # noqa: F401
from _degats import trou_toit
from _grands import poser_grand
import _militaire_avions as AV

VUES = {"aero_hangar_arche": [("Entrée", 20.5, 2.62, 41.0, 180, 0), ("Le chasseur", 29.5, 2.62, 34.0, 136, 6), ("Atelier ouest", 7.5, 2.62, 8.5, 335, 8), ("Fond du hangar", 31.0, 2.62, 30.0, 140, 4),
                              ("Bureau des mécaniciens", 34.5, 2.62, 14.3, 145, 8), ("Vu du bureau haut", 29.0, 6.62, 13.5, 50, 14)]}


@batiment("aero_hangar_arche", "militaire", (41, 19, 46), niveau=4, zones=("aerodrome",), cave=3, unique=True, note="hangar en arche de tôle, portes à panneaux, chasseur accidenté en réparation au milieu, ateliers, bureau préfabriqué")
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
    # chasseur accidenté ramené au hangar, nez vers la sortie : couché dans son cadre jaune, plates-formes de travail de chaque côté
    poser_grand(v, cx - 4, 1, 17, "avion_chasse_abime", "south")
    v.boite(cx - 8, 0, 14, cx + 8, 0, 33, "d:marquage_jaune")
    v.boite(cx - 7, 0, 15, cx + 7, 0, 32, BETON_P)
    for x0, e, f in ((cx - 7, "west", "south"), (cx + 6, "east", "north")):
        z = 20 if f == "south" else 23
        v.boite(x0, 2, z, x0 + 1, 2, z + 3, "d:tole_larmee_dalle[type=top]")
        for zz in (z, z + 3):
            v.pose(x0 if e == "west" else x0 + 1, 1, zz, "d:tole_larmee_mur")
        rail(v, x0 if e == "west" else x0 + 1, z, x0 if e == "west" else x0 + 1, z + 3, 3, e)
        dz = 1 if f == "south" else -1
        for i in range(2):
            v.boite(x0, 2 - i, (z + 4 + i) if dz > 0 else (z - 1 - i), x0 + 1, 2 - i, (z + 4 + i) if dz > 0 else (z - 1 - i), "d:tole_larmee_escalier[facing=%s]" % ("north" if dz > 0 else "south"))
    # marquages au sol
    for z in range(8, z1 + 4):
        v.pose(cx, 0, z, "d:marquage_jaune")
    for x in range(cx - 9, cx + 10):
        for z in (11, 36):
            if (x - cx) % 2 == 0:
                v.pose(x, 0, z, "d:marquage_jaune")
    # bureau préfabriqué à l'est, plate-forme au-dessus
    b = ["#=#=#=#", "#B,K.C#", "=.n...#", "=....c#", "<.....#", "#T,.mh#", "#=#=#=#"]
    etage(v, 0, 3, b, {"B": "bureau_travail s", "K": "t4_classeur_ouvert s", "C": "t4_porte_cartes s", "n": "chaise_bureau n", "c": "t4_casier_militaire_ouvert w", "T": "canape_use n", "m": "poubelle_bureau n", "h": "t4_casier_militaire n"},
          29, 10, mur="d:panneau_polaire_blanc", sol=LINO, vitre=VITRE_G, plafond="d:tole_larmee", porte="b:door_office", lum=0.9)
    for i in range(4):                                               # escalier métallique vers le dessus du bureau
        v.pose(29 + i, 1 + i, 17, "d:tole_larmee_escalier[facing=east]")
        if i:
            v.pose(29 + i, i, 17, "u:echaf_croix[facing=south]")
    v.boite(33, 4, 17, 34, 4, 17, "d:tole_larmee")
    rail(v, 29, 16, 32, 16, 5, "south")
    rail(v, 29, 10, 29, 16, 5, "west")
    rampe(v, 29, 1, 17, "east", 4, "south")
    for x, z, n_, f in ((31, 10, "t4_filet_camouflage", "south"), (33, 11, "t4_caisse_genie", "west"), (31, 13, "t4_etagere_militaire_tombee", "south")):
        coin(v, x, 5, z, n_, f)
    # atelier à l'ouest : établis le long de la voûte
    x = cx - R + 2
    for z, n_ in ((6, "t3_etabli_outils"), (8, "t2_servante"), (10, "t3_etagere_atelier"), (12, "t4_etagere_atelier_penchee"), (15, "t2_etabli_outils"), (17, "etagere_atelier"), (20, "t5_caisse_pieces_blinde"),
                  (23, "t3_etagere_garage"), (25, "etagere_garage"), (28, "t4_futs"), (31, "pompe_industrielle")):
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
                         (18, 32, "t2_caisse_outils", "south"), (24, 32, "t5_projecteur_campagne", "north"), (15, 14, "helice_avion", "south"), (14, 27, "cables_au_sol", "south"), (28, 5, "t4_caisses_militaires_renversees", "south")):
        coin(v, x_, 1, z, n_, f)
    # projecteurs suspendus sous les nervures
    for z in (9, 21, 33):
        for d in (-8, 0, 8):
            y = h[abs(d)]
            v.boite(cx + d, y - 2, z, cx + d, y - 1, z, "chain")
            v.pose(cx + d, y - 3, z, "d:lampe_suspendue[taille=grand]")
    v.pose(cx + 9, 4, z0 + 1, "d:projecteur[pose=mur,facing=south]")
    # dehors : feux, ventilation, usure
    v.pose(cx, 13, z1 + 1, "d:projecteur[pose=mur,facing=south]")
    for d in (-9, 9):
        v.pose(cx + d, 12, z1 + 1, "d:projecteur[pose=mur,facing=south]")
    v.boite(cx + 7, 0, z0 - 1, cx + 11, 0, z0 - 1, LINO)
    coin(v, cx + 12, 1, z0 - 1, "t1_benne", "north")
    v.boite(cx - 6, 1, z0 - 1, cx - 5, 1, z0 - 1, "c:palettes")
    v.usure(cx - R - 1, 3, z0, cx + R + 1, H, z1, "d:carlingue_grise", "d:panneau_polaire_gris", 0.08)
    v.entree(cx - 3, z1 + 4, "south")
    v.entree(cx + 9, z0 - 1, "north", principale=False)


VUES["aero_hangar_charpente"] = [("Nef", 29, 3.6, 37.0, 180, 0), ("Soute blindée", 38.5, 2.62, 22.5, 195, 2), ("Dans la soute", 44.6, 2.62, 11.6, 130, 8), ("Rayonnages", 27.5, 2.62, 19.5, 130, 0),
                                 ("Dessus de la soute", 45.5, 10.62, 5.5, 50, 16), ("Vestiaires", 3.6, 2.62, 28.4, 205, 8), ("Bureau du chef d'équipe", 3.6, 2.62, 20.4, 215, 8), ("Repos", 9.4, 2.62, 30.5, 55, 8)]


@batiment("aero_hangar_charpente", "militaire", (52, 25, 46), niveau=5, zones=("aerodrome",), cave=3, unique=True,
          note="hangar à charpente métallique et portes coulissantes, atelier et vestiaires sur le côté, soute blindée (salle à carte rouge)")
def aero_hangar_charpente(v, alea, o):
    P, S, W, Q = BETON, SOMBRE, "d:conteneur_paroi_gris", BRIQUE_B
    x0, x1, z0, z1 = 10, 47, 3, 38
    # coque
    v.piece(x0, 0, z0, x1, 10, z1, sol=BETON_P)
    for a, b, c, d in ((x0, z0, x0, z1), (x1, z0, x1, z1), (x0, z0, x1, z0), (x0, z1, x1, z1)):
        f = ("north" if b == z0 else "south") if c != a else ("west" if a == x0 else "east")
        v.boite(a, -3, b, c, 0, d, P)
        v.boite(a, 1, b, c, 4, d, Q)
        v.boite(a, 5, b, c, 9, d, W + "[facing=%s]" % f)
    # poteaux en saillie, bandeaux vitrés entre eux
    for z in range(z0, z1 + 1, 7):
        for x, e, f in ((x0, -1, "east"), (x1, 1, "west")):
            v.boite(x, 1, z, x, 9, z, P)
            v.boite(x + e, -3, z, x + e, 7, z, P)
            v.pose(x + e, 8, z, "d:beton_banche_escalier[facing=%s]" % f)
        if z < z1:
            for x in (x0, x1):
                v.boite(x, 6, z + 1, x, 7, z + 6, VITRE_G)
                v.pose(x, 6 + int(alea.integers(2)), z + 1 + int(alea.integers(6)), AIR)
    # pignon arrière
    for x in range(x0 + 6, x1 - 4, 8):
        v.boite(x, 6, z0, x + 3, 7, z0, VITRE_G)
    v.boite(15, 5, z0, 17, 5, z0, Q)
    v.porte(16, 1, z0, "d:porte_atelier", "north")
    # toit à deux pentes douces, pignons en tôle
    haut = v.toit_pentes(x0, z0, x1, z1, 10, "d:panneau_polaire_gris_escalier", axe="z", pignon=None, debord=2, pente=0.5)
    for i in range(0, 21):                                           # triangles des pignons
        for x in (x0 - 1 + i, x1 + 1 - i):
            for z, f in ((z0, "north"), (z1, "south")):
                for y in range(10, 10 + (i + 1) // 2):
                    if x0 <= x <= x1 and v.lire(x, y, z) < 2:
                        v.pose(x, y, z, W + "[facing=%s]" % f)
    # lanterneau vitré sur le faîte
    for z in range(z0 + 1, z1):
        for x in range(25, 33):
            for y in range(16, 22):
                v.pose(x, y, z, AIR)
        for x in (25, 32):
            m = (z - z0) % 7 == 0
            v.pose(x, 17, z, S)
            v.pose(x, 18, z, S if m else VITRE_G)
            v.pose(x, 19, z, S if m else VITRE_G)
        for x in range(24, 34):
            v.pose(x, 20, z, "d:panneau_polaire_gris_dalle[type=bottom]")
    for z in (z0 + 1, z1 - 1):
        for x in range(25, 33):
            v.boite(x, 17, z, x, 19, z, W + "[facing=north]")
    # fermes : membrure basse et montants
    for z in range(z0 + 7, z1, 7):
        for x in range(x0 + 1, x1):
            v.pose(x, 10, z, "d:tole_larmee_mur")
        for x in range(x0 + 5, x1 - 2, 5):
            y = 11
            while v.dedans(x, y, z) and v.lire(x, y, z) < 2 and y < 18:
                v.pose(x, y, z, "d:tole_larmee_mur")
                y += 1
    # façade : baie de 30 x 8, portes coulissantes sur deux plans
    v.boite(14, 1, z1, 43, 8, z1, AIR)
    v.boite(13, 1, z1, 13, 9, z1, S)
    v.boite(44, 1, z1, 44, 9, z1, S)
    v.boite(x0 - 1, 9, z1, x1 + 1, 9, z1, S)
    v.boite(x0 - 2, 9, z1 + 1, x1 + 2, 9, z1 + 2, S)
    v.boite(x0 - 2, 10, z1 + 1, x1 + 2, 10, z1 + 2, "polished_deepslate_slab[type=bottom]")
    v.boite(x0 - 2, 0, z1 + 1, x1 + 2, 0, z1 + 2, S)
    for x in (24, 33):
        v.boite(x, 12, z1, x, 14, z1, S)
    v.boite(25, 12, z1, 32, 14, z1, VITRE_G)
    v.pose(27, 13, z1, AIR)
    for x, z in ((9, z1 + 2), (15, z1 + 1), (44, z1 + 1), (38, z1 + 2), (32, z1 + 1)):
        l = 6 if x != 44 else 5
        v.boite(x, 1, z, x + l - 1, 8, z, "d:tole_blanche")
        v.boite(x, 1, z, x + l - 1, 1, z, "magenta_concrete")
        v.boite(x + 1, 5, z, x + l - 2, 6, z, VITRE_G)
    v.porte(34, 1, z1 + 1, "d:porte_atelier", "south")
    # ------------------------------------------------------------ soute blindée (carte rouge)
    N = BETON_N
    v.piece(33, 0, z0 + 1, 46, 8, 13, mur=N, sol="d:sol_prison", plafond=N)
    v.boite(33, 8, z0 + 1, 46, 8, 13, N)
    v.murs(33, 7, z0 + 1, 46, 7, 13, S)
    hazard(v, 37, 0, 14, 43, 15)
    for x, z, n, f in ((34, 5, "t6_coffre_munitions_blinde", "south"), (37, 5, "t6_cage_munitions", "south"), (38, 5, "t6_cage_munitions", "south"), (40, 5, "t6_caisse_missiles", "south"), (44, 5, "t6_armoire_forte", "south"),
                       (45, 7, "t6_ratelier_mural", "west"), (45, 10, "t5_armoire_armes", "west"), (34, 8, "t5_caisse_lance_roquettes", "east"), (34, 11, "t6_caisse_scellee", "east"), (39, 8, "t6_caisse_prototype", "south"),
                       (42, 8, "t6_valise_drone", "south")):
        coin(v, x, 1, z, n, f)
    # vault_door et non large_vehicle_door : dans le vrai jeu (photo du 24/12), celle-ci se dessine tournée d'un quart de tour, l'ouverture paraît béante
    porte_salle(v, 40, 0, 13, "vault_door", "south", "Soute de l'aérodrome", (34, 1, 5, 45, 7, 12))
    for x in (37, 42):
        v.pose(x, 7, 9, "d:neon_plafonnier[facing=south]")
    v.pose(40, 7, 14, "d:lampe_rouge_fixe[facing=south]")
    v.pose(35, 2, 14, "d:extincteur_mural[facing=south]")
    # dessus de la soute : réserve, escalier de 2 de large
    v.volee(31, 1, 13, "north", 8, "d:tole_larmee_escalier", 2, degager=4)
    for i in range(1, 8):
        v.boite(31, max(1, i - 1), 13 - i, 32, i, 13 - i, S)
    v.boite(31, 8, 4, 32, 8, 5, TOLE)
    rampe(v, 31, 1, 13, "north", 8, "west")
    rail(v, 31, 4, 31, 5, 9, "west")
    rail(v, 33, 13, 46, 13, 9, "south")
    rail(v, 33, 6, 33, 13, 9, "west")
    for x, z, n, f in ((35, 4, "t5_sac_parachute", "south"), (37, 4, "t4_etagere_militaire", "south"), (39, 4, "t5_etagere_militaire", "south"), (41, 4, "etagere_militaire", "south"), (43, 4, "munitions5_etagere_militaire_penchee", "south"), (37, 8, "t4_etagere_militaire", "south"),
                       (39, 8, "t4_etagere_militaire_tombee", "south"), (42, 8, "etagere_militaire", "south"), (44, 8, "t5_etagere_militaire", "south"), (36, 11, "t4_caisses_militaires_renversees", "south"), (41, 11, "t4_filet_camouflage", "south")):
        coin(v, x, 9, z, n, f)
    # ------------------------------------------------------------ rayonnages au fond à gauche
    for z in (6, 11):
        for x in range(13, 30, 4):
            v.boite(x, 1, z, x, 5, z, "polished_deepslate_wall")
            v.boite(x, 1, z + 1, x, 5, z + 1, "polished_deepslate_wall")
        for y in (2, 4):
            for x in range(14, 29):
                if (x - 13) % 4:
                    for q in (z, z + 1):
                        v.pose(x, y, q, "d:tole_larmee_dalle[type=top]")
        for x in range(14, 29):
            if (x - 13) % 4 == 0:
                continue
            for y in (3, 5):
                r = alea.random()
                if r < 0.62:
                    v.pose(x, y, z + int(alea.integers(2)), alea_choix(v, ["orange_wool", "terracotta", "iron_block", "orange_wool", "terracotta"]))
    for x, z, n, f in ((14, 7, "t4_caisses_munitions", "south"), (23, 7, "t4_rations", "south"), (24, 12, "t5_caisse_munitions_lourdes", "south"), (13, 14, "t4_etagere_militaire", "east"), (13, 16, "t5_etagere_militaire_penchee", "east")):
        coin(v, x, 1, z, n, f)
    # ------------------------------------------------------------ milieu : camion-citerne, chariot, palettes, groupe
    v.conteneur(21, 1, 27, "vehicules_camion_citerne_vert", "south")
    v.conteneur(40, 1, 29, "vehicules_camionnette_verte", "south")
    engin(v, 29, 1, 17, "chariot_elevateur", "west")
    engin(v, 31, 1, 33, "tracteur_portuaire", "south")
    coin(v, 13, 1, 20, "u:generateur", "east")
    for x, z, n, f in ((27, 21, "t5_palette_largage", "south"), (31, 22, "t1_palette_cartons", "west"), (12, 22, "t5_groupe_electrogene", "east"), (45, 18, "t5_caisse_pieces_blinde", "west"), (45, 21, "t3_etabli_outils", "west"),
                       (45, 24, "t3_etagere_atelier", "west"), (45, 26, "etagere_garage_penchee", "west"), (45, 33, "t4_futs", "west"), (12, 35, "t3_extincteurs", "east"), (29, 27, "t2_caisse_outils", "south")):
        coin(v, x, 1, z, n, f)
    for x, y, z in ((30, 1, 22), (30, 2, 22), (30, 1, 23), (32, 1, 24), (35, 1, 18), (35, 2, 18), (36, 1, 18)):
        pose_si_libre(v, x, y, z, "orange_wool" if (x + z) % 2 else "iron_block")
    for z in range(17, z1 + 3):
        v.pose(28, 0, z, "d:marquage_jaune")
    for x in range(16, 42, 2):
        v.pose(x, 0, 16, "d:marquage_jaune")
    for z in (10, 17, 24, 31):
        for x in (18, 29, 39):
            if v.libre(x, 9, z) and z > 13 or x < 30:
                v.pose(x, 9, z, "d:lampe_suspendue[taille=grand]")
    # ------------------------------------------------------------ annexe ouest
    a = ["#########", "#G,A,.H.#", "=.......#", "=E.T,...#", "=.......#", "#..K,...>", "#c..p,..#", "#+++++++#",
         "=B,.C.D.#", "=..n....#", "=.......>", "#R......#", "#Q..S,.F#", "#+++++++#",
         "#d..+L.t#", "#d..+l.t#", "#d..o...#", "#++++o+++", "=V......>", "=V.b....#", "#V.,...W#", "#+++++++#",
         "#fkq...j#", "=......J#", "=.x,....>", "#.i.i..M#", "#########"]
    leg = {"G": "t3_etagere_atelier s", "A": "etagere_atelier s", "H": "t4_caisse_genie s", "E": "etagere_garage e", "T": "etabli_outils s", "K": "t4_armoire_fusils_ouverte s", "c": "t2_bac_rangement e", "p": "t2_etabli_outils n",
           "B": "t4_bureau_travail s", "n": "chaise_bureau n", "C": "classeur_metal s", "D": "t4_classeur_ouvert s", "R": "t4_porte_cartes e", "Q": "bibliotheque e", "S": "canape_use n",
           "F": "fontaine_eau n", "d": "douche e", "L": "lavabo_colonne s; miroir_mural s 2", "l": "lavabo_colonne s", "t": "toilettes w", "V": "casier_militaire e", "b": "table_basse e", "W": "t4_casier_militaire_ouvert w",
           "f": "nourriture3_refrigerateur s", "k": "cuisine_meuble_bas s; cuisine_meuble_haut s 2", "q": "cuisine_evier s", "j": "cuisine_meuble_casse s", "J": "d:radiateur_mural w", "M": "plante_morte w", "x": "table_cuisine s", "i": "chaise_bois n"}
    etage(v, 0, 4, a, leg, 2, 8, mur=Q, cloison=CREPI, sol="light_gray_concrete", vitre=VITRE_G, plafond=P, porte="b:door_office", lum=0.6,
          sols=[(3, 22, 9, 24, "white_wool"), (3, 16, 9, 20, "d:sol_prison"), (3, 30, 9, 33, "spruce_planks")])
    for z in range(8, 35):
        v.pose(2, 0, z, S)
        v.pose(1, 5, z, P)
    v.murs(2, -3, 8, 10, -1, 34, P)
    for x in range(1, x0 - 1):
        v.pose(x, 5, 7, P)
        v.pose(x, 5, 35, P)
    v.murs(2, 6, 8, 9, 6, 34, S)
    v.boite(3, 6, 9, 9, 6, 33, "gravel")
    ventilation(v, 4, 7, 12)
    ventilation(v, 4, 7, 25)
    v.boite(1, 0, z1 + 3, x1 + 2, 0, z1 + 4, BETON_P)
    v.pose(20, 11, z1 + 1, "d:projecteur[pose=mur,facing=south]")
    v.pose(37, 11, z1 + 1, "d:projecteur[pose=mur,facing=south]")
    v.usure(x0, 1, z0, x1, 4, z1, "white_terracotta", "lime_concrete", 0.06)
    abimer(v, o, lambda: trou_toit(v, 24, 27, rayon=3, matiere="d:panneau_polaire_gris"))      # obus dans la toiture, à l'ouest de la nef
    v.entree(22, z1 + 4, "south")
    v.entree(16, z0 - 1, "north", principale=False)


VUES["aero_hangar_entretien"] = [("Entrée de l'atelier", 12.5, 2.62, 36.5, 205, 0), ("Avion démonté", 38.5, 2.62, 30.5, 130, 0), ("Depuis la galerie", 40.5, 7.62, 12.5, 45, 20), ("Magasin de pièces", 22.4, 2.62, 9.4, 115, 6),
                                 ("Atelier moteurs", 28.6, 2.62, 9.4, 230, 8), ("Bureau d'études", 5.6, 7.62, 9.4, 215, 8), ("Archives techniques", 26.4, 7.62, 9.4, 130, 8), ("Salle de repos", 46.4, 7.62, 9.4, 140, 8)]


@batiment("aero_hangar_entretien", "militaire", (52, 21, 47), niveau=4, zones=("aerodrome",), cave=3, unique=True,
          note="hangar d'entretien à toits en dents de scie : avion de liaison démonté sur vérins, pont roulant, galerie et bureaux, magasin de pièces")
def aero_hangar_entretien(v, alea, o):
    P, S, W = BETON, SOMBRE, "prismarine_bricks"
    x0, x1, z0, z1 = 4, 47, 10, 38
    v.piece(x0, 0, z0, x1, 12, z1, mur=W, sol=BETON_P)
    for a, b, c, d in ((x0, z0, x0, z1), (x1, z0, x1, z1), (x0, z0, x1, z0), (x0, z1, x1, z1)):
        v.boite(a, -3, b, c, 2, d, P)
        v.boite(a, 12, b, c, 12, d, S)
    # poteaux sombres en saillie et bandeaux vitrés sur les côtés
    for z in range(z0, z1 + 1, 7):
        for x, e in ((x0, -1), (x1, 1)):
            v.boite(x + e, -3, z, x + e, 12, z, S)
            if z < z1:
                v.boite(x, 5, z + 2, x, 7, z + 5, VITRE_G)
                v.pose(x, 5 + int(alea.integers(3)), z + 2 + int(alea.integers(4)), AIR)
    # toits en dents de scie : vitrage au nord, pente douce vers le sud
    for i in range(4):
        a = z0 + 7 * i
        for x in range(x0 - 1, x1 + 2):
            m = (x - x0) % 6 == 0 or x in (x0 - 1, x1 + 1)
            for y in (13, 14, 15):
                v.pose(x, y, a, S if m or y == 15 else VITRE_G)
            for k in range(1, 8):
                y = 15.5 - k * 0.45
                e = "d:panneau_polaire_gris_dalle[type=%s]" % ("top" if y % 1 >= 0.5 else "bottom")
                if a + k <= z1 + 1:
                    v.pose(x, int(y), a + k, e)
        for x in (x0, x1):
            for k in range(1, 7):
                for y in range(13, int(15.5 - k * 0.45)):
                    v.pose(x, y, a + k, W)
        for z in range(a + 1, min(a + 7, z1 + 1)):
            for y in (12, 13, 14):
                for x in range(x0 + 1, x1):
                    if v.lire(x, y, z) == 0:
                        v.pose(x, y, z, AIR)
        if i:                                                        # poutre sous chaque vitrage
            v.boite(x0 + 1, 12, a, x1 - 1, 12, a, S)
    v.boite(x0 - 1, 12, z1 + 1, x1 + 1, 13, z1 + 1, S)
    v.boite(x0 - 1, 12, z1, x1 + 1, 13, z1, S)
    # façade : grand rideau métallique à demi levé, porte de service, fenêtres
    v.boite(11, 1, z1, 36, 9, z1, AIR)
    v.boite(11, 6, z1, 36, 9, z1, "pink_wool")
    v.boite(10, 10, z1 + 1, 37, 11, z1 + 1, S)
    for x in (10, 37):
        v.boite(x, -1, z1, x, 11, z1 + 1, S)
    v.boite(11, 5, z1, 36, 5, z1, "magenta_concrete")
    v.boite(40, 5, z1, 45, 7, z1, VITRE_G)
    v.boite(6, 5, z1, 8, 7, z1, VITRE_G)
    v.boite(41, 1, z1, 41, 2, z1, AIR)
    v.porte(41, 1, z1, "d:porte_atelier", "south")
    v.boite(40, 4, z1 + 1, 42, 4, z1 + 2, "d:tole_larmee_dalle[type=top]")
    # ------------------------------------------------------------ avion démonté, aile sur tréteaux, moteur sur berceau
    c = AV.liaison(True)
    v.coller(c, 11, 0, 16)
    AV.aile_deposee(v, 13, 1, 19)
    for z, n in ((22, "d:pneu[axis=z]"), (23, "d:barreaux"), (24, "d:pneu[axis=z]")):
        v.pose(37, 2, z, n)
        v.pose(37, 1, z, "u:echaf_croix[facing=south]" if z != 23 else "d:tole_larmee_mur")
    # échafaudage et escalier d'accès autour de la dérive
    for x, z in ((21, 15), (21, 17), (27, 15), (27, 17)):
        for y in range(1, 6):
            v.pose(x, y, z, "scaffolding[distance=0,bottom=false]")
    for x in (21, 22, 23, 25, 26, 27):
        v.boite(x, 6, 15, x, 6, 17, "d:tole_larmee_dalle[type=bottom]")
    v.boite(21, 6, 15, 27, 6, 15, "d:tole_larmee_dalle[type=bottom]")
    for i in range(6):
        v.pose(33 - i, 1 + i, 15, "d:tole_larmee_escalier[facing=west]")
        v.pose(33 - i, 1 + i, 16, "d:tole_larmee_escalier[facing=west]")
        if i in (2, 5):
            v.boite(33 - i, 1, 16, 33 - i, i, 16, "d:tole_larmee_mur")
    rampe(v, 33, 1, 15, "west", 6, "north")
    rampe(v, 33, 1, 16, "west", 6, "south")
    rail(v, 21, 15, 27, 15, 7, "north")
    # pont roulant jaune
    for z in range(z0 + 1, z1):
        v.pose(x0 + 1, 10, z, S)
        v.pose(x1 - 1, 10, z, S)
    v.boite(x0 + 2, 10, 28, x1 - 2, 10, 28, "yellow_terracotta")
    v.boite(x0 + 1, 11, 27, x0 + 1, 11, 29, "yellow_terracotta")
    v.boite(x1 - 1, 11, 27, x1 - 1, 11, 29, "yellow_terracotta")
    v.boite(30, 9, 28, 31, 9, 28, "yellow_terracotta")
    v.boite(30, 7, 28, 30, 8, 28, "chain")
    v.pose(30, 6, 28, "d:crochet_grue")
    hors_jeu(v, x0 + 1, 11, z0 + 1, x1 - 1, 12, z1 - 1)
    # sol
    for x in range(12, 37):
        if x % 2:
            v.pose(x, 0, 36, "d:marquage_jaune")
    for z in range(15, 36):
        for x in (12, 39):
            v.pose(x, 0, z, "d:marquage_jaune")
    # postes de travail
    for x, z, n, f in ((5, 20, "t3_etabli_outils", "east"), (5, 22, "t2_servante", "east"), (5, 23, "t2_etagere_garage", "east"), (5, 25, "etabli_outils", "east"), (5, 27, "t4_caisse_genie", "east"), (5, 29, "pompe_industrielle", "east"),
                       (5, 33, "t4_futs", "east"), (46, 15, "t5_caisse_pieces_blinde", "west"), (46, 18, "etagere_atelier", "west"),
                       (46, 22, "t3_etabli_outils", "west"), (46, 25, "t5_bloc_batteries", "west"), (46, 27, "t3_extincteur_chariot", "west"), (46, 30, "t2_etagere_garage_penchee", "west"),
                       (34, 22, "t2_caisse_outils", "south"), (20, 33, "t2_servante", "south"), (30, 35, "t4_table_armurier", "south"), (41, 24, "t5_caisse_fusees", "west"), (28, 21, "cables_au_sol", "south"),
                       (10, 17, "touret_cable", "south")):
        coin(v, x, 1, z, n, f)
    engin(v, 42, 1, 34, "chariot_elevateur", "west")
    # ------------------------------------------------------------ bloc nord : services en bas, bureaux et galerie en haut
    a = ["#===######==###==##^#####==###==###=##==####",
         "#Aa.B#G.g.k.g.Q#....#T,..T,..M.#t.t#L.l...V#",
         "=....#.........#....#..........#...#......V=",
         "=....#g.G.q...R#....#p.........#...#..D...W=",
         "#....#.........#....#..E,..E,..#..L#..D...W#",
         "#c..e#rrr...r..#....#J,.....m,.#..L#d.....V#",
         "#....#.........#....#..........#...#d......#",
         "##v###v########oooo###v#########v####v######"]
    leg = {"A": "armoire_electrique s", "a": "armoire_electrique_ouverte s", "B": "t5_bloc_batteries s", "c": "touret_cable e", "e": "t4_bobine_cable w", "G": "etagere_atelier s", "g": "t3_etagere_atelier s", "k": "t4_etagere_atelier_penchee s", "q": "t3_etagere_atelier_tombee s", "Q": "t4_caisse_genie w", "r": "comptoir_accueil n",
           "R": "t4_caisse_radio n", "T": "t3_etabli_outils s", "M": "t2_servante s", "p": "pompe_industrielle e", "E": "t5_caisse_pieces_blinde s", "J": "etagere_garage n", "m": "etabli_outils n",
           "t": "toilettes s", "L": "lavabo_colonne s; miroir_mural s 2", "l": "lavabo_colonne s", "V": "casier_militaire w", "W": "t3_casier_militaire w", "D": "d:banc_parc w", "d": "douche e"}
    etage(v, 0, 4, a, leg, 4, 3, mur=W, cloison="d:panneau_polaire_blanc", sol="light_gray_concrete", vitre=VITRE_G, porte="d:porte_atelier", lum=0.6, sols=[(36, 4, 38, 9, "white_wool"), (40, 4, 46, 9, "white_wool")])
    u = ["#===##===##==##==#==##==##==##==##==##==####",
         "#P,.P,.b.#D.tt.#F,o,F,C#K..B,k#S,....#R.qE.#",
         "=........#.....#.......#......#......#....f=",
         "=..n..x..#..Y,.#o,F,...#...n..#..X,..#.Z,..=",
         "#B,...G,.#..y..#......c#Q.....#..x...#.i.i.#",
         "#.n......#.....#p......#.....h#......#s....#",
         "#O.......#m....#.....g,#......#w.....#....a#",
         "##v#########v####v#######v######v######v####"]
    leg = {"P": "table_cuisine s", "b": "t4_porte_cartes s", "n": "chaise_bureau n", "x": "chaise_bureau n", "B": "bureau_travail s", "G": "etagere_archives s", "O": "plante_morte e", "o": "etagere_archives s",
           "D": "t3_classeur_metal s", "t": "classeur_metal s", "Y": "t3_bureau_travail s", "y": "chaise_bureau n", "m": "poubelle_bureau n", "F": "t3_etagere_archives s", "f": "etagere_archives s", "C": "cartons_archives s", "c": "cartons_eventres w",
           "p": "papiers_au_sol s", "g": "t4_etagere_archives_penchee n", "K": "classeur_metal s", "k": "classeur_ouvert s", "Q": "bibliotheque e", "h": "poubelle_bureau w", "S": "tableau_blanc s 2",
           "X": "table_cuisine s", "w": "t2_materiel_camping n", "R": "nourriture3_refrigerateur s", "q": "cuisine_evier s; cuisine_meuble_haut s 2", "E": "cuisine_plaques s; cuisine_hotte s 2", "f": "cuisine_meuble_bas w", "Z": "table_cuisine s",
           "i": "chaise_bois n", "s": "fauteuil_use e", "a": "t1_distributeur_snacks w"}
    etage(v, 5, 3, u, leg, 4, 3, mur=W, cloison="d:panneau_polaire_blanc", sol="d:sol_prison", vitre=VITRE_G, porte="b:door_office", lum=0.55, plafond=P)
    # galerie au-dessus de l'atelier
    v.boite(x0 + 1, 5, z0 + 1, x1 - 1, 5, z0 + 3, TOLE)
    rail(v, x0 + 3, z0 + 3, x1 - 1, z0 + 3, 6, "south")
    for x in range(x0 + 7, x1 - 2, 8):
        v.boite(x, 1, z0 + 3, x, 4, z0 + 3, S)
    v.volee(5, 1, 18, "north", 5, "d:tole_larmee_escalier", 2, degager=4)
    for i in range(1, 5):
        v.boite(5, i, 18 - i, 6, i, 18 - i, S)
    rampe(v, 6, 1, 18, "north", 5, "east")
    # toit du bloc nord
    v.boite(x0 - 1, 9, 2, x1 + 1, 9, 2, S)
    for x in (x0 - 1, x1 + 1):
        v.boite(x, 9, 2, x, 9, z0, S)
    v.murs(x0, 10, 3, x1, 10, z0, S)
    v.boite(x0 + 1, 10, 4, x1 - 1, 10, z0 - 1, "gravel")
    v.boite(x0, 10, z0, x1, 12, z0, W)
    for x in (9, 20, 33):
        ventilation(v, x, 11, 6)
    for x in range(x0, x1 + 1):
        for y in (0, 1):
            if v.nom_de(x, y, 3).endswith("prismarine_bricks"):
                v.pose(x, y, 3, P)
    for z in range(3, z0):
        for x in (x0, x1):
            for y in (0, 1):
                if v.nom_de(x, y, z).endswith("prismarine_bricks"):
                    v.pose(x, y, z, P)
    v.murs(x0, -3, 3, x1, -1, z0, P)
    # lampes de l'atelier
    for z in (20, 34):
        for x in (12, 25, 38):
            v.boite(x, 10, z, x, 11, z, "chain")
            v.pose(x, 9, z, "d:lampe_suspendue[taille=grand]")
    lampes(v, 4, [(12, 12), (24, 12), (36, 12)], eteintes=(1,))
    v.boite(9, 0, z1 + 1, 43, 0, z1 + 4, BETON_P)
    for x, z, n, f in ((44, z1 + 2, "t1_benne", "south"), (8, z1 + 2, "t4_futs", "south")):
        v.boite(x - 1, 0, z1 + 1, x + 2, 0, z1 + 4, BETON_P)
        coin(v, x, 1, z, n, f)
    v.usure(x0 - 1, 3, 3, x1 + 1, 12, z1, "prismarine_bricks", "d:panneau_polaire_gris", 0.04)
    v.entree(20, z1 + 5, "south")
    v.entree(41, z1 + 3, "south", principale=False)
    v.entree(23, 2, "north", principale=False)
