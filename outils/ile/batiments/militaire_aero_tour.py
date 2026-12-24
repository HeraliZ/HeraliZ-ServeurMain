"""Aérodrome : tour de contrôle (7 niveaux)."""
from _militaire import *  # noqa: F401,F403
from _militaire import batiment, avec, etage, rampe, retirer, escalier_u, lampes, terrasse, rail, garde_corps, ventilation, engin, coin, VEC  # noqa: F401

VUES = {"aero_tour_controle": [
    ("Hall d'accueil", 17.5, 2.62, 18.3, 145, 8), ("Salle de briefing des équipages", 3.6, 2.62, 18.4, 215, 8), ("Bureau des plans de vol", 8.4, 2.62, 10.4, 110, 10),
    ("Local énergie", 20.5, 2.62, 19.4, 235, 8), ("Garage du groupe électrogène", 32.6, 2.62, 17.3, 215, 8), ("Cage d'escalier", 24.4, 2.62, 13.6, 140, -12),
    ("Étage : couloir", 18.3, 7.62, 12.9, 90, 6), ("Bureau du commandant", 3.5, 7.62, 18.4, 215, 8), ("Salle des cartes", 10.4, 7.62, 11.3, 115, 10),
    ("Coin repas", 12.6, 7.62, 11.3, 235, 10), ("Archives des vols", 24.5, 11.62, 15.6, 215, 8), ("Chambre de repos", 20.5, 15.62, 19.4, 235, 8),
    ("Transmissions et serveurs", 20.5, 19.62, 19.4, 235, 8), ("Salle radar", 29.4, 23.62, 14.6, 45, 10), ("Vigie", 19.8, 28.62, 14.8, 250, 8), ("Vigie, vers le sud", 28.5, 28.62, 9.5, 20, 6)]}


@batiment("aero_tour_controle", "militaire", (43, 46, 27), niveau=4, zones=("aerodrome",), cave=4, unique=True,
          note="tour de contrôle : 7 niveaux, escalier normal, salle radar, vigie vitrée avec balcon")
def aero_tour_controle(v, alea, o):
    M, P, S = CREPI, BETON, SOMBRE                                   # panneaux clairs, structure en béton, soubassement et menuiseries sombres
    D = dict(mur=M, cloison=M, porte="b:door_office", vitre=VITRE_G)
    A = 17 * " "

    def coller(*seg):
        return ["".join(l) for l in zip(*seg)]
    # ---------------------------------------------------------------- rez-de-chaussée (y = 0, plafond à 5)
    a = ["##==#####=###==##",
         "#KB,.H.+L.W+E,R,Q",
         "#..c...+...+.....",
         "#D.....+L.w+J...G",
         "#+++++v++v++++v++",
         "#.T,m...+........",
         "=...p...>........",
         "=.s.s.s.+N.C.....",
         "#.s.s.s.+.nC....U",
         "=.......+M.C....U",
         "=.s.s.S.+.......U",
         "#F.....f+Y......V",
         "##==#==####%11%##",
         A]
    t = [13 * " ",
         "########===##",
         "#.....+A,Z.b#",
         "#.....+....b#",
         "#.....+.....#",
         "#.....+.....>",
         "<.....+....a#",
         "#++v+++....a#",
         "#x.........a#",
         "#x..........#",
         "#...........#",
         "#...........#",
         "#g,.h.i,.j.k#",
         "####=====####"]
    c = [8 * " ", 8 * " ", "########", "q......#", "......l#", ".......#", "..X....#", "......O#", ".......#", "e.....d#", "e......#", "##ooooo#", 8 * " ", 8 * " "]
    c[11] = "#ooooo##"
    leg = {"K": "classeur_metal s", "B": "t3_bureau_travail s; tableau_liege s 3", "H": "classeur_ouvert s", "c": "chaise_bureau n", "D": "classeur_metal e",
           "L": "lavabo_colonne e; miroir_mural e 2", "W": "toilettes w", "w": "toilettes w", "E": "etagere_archives s", "R": "t3_etagere_archives_penchee s", "Q": "t2_trousse_secours s",
           "J": "cartons_archives e", "G": "t1_chariot_menage w", "T": "tableau_blanc s 2", "m": "d:carte_murale_tactique s 2", "p": "pupitre_ecole n",
           "s": "d:chaise_metal n", "S": "t3_sac_tactique n", "F": "plante_morte n", "f": "poubelle_bureau n", "N": "t4_porte_cartes e", "C": "comptoir_accueil e",
           "n": "chaise_bureau e", "M": "t6_armoire_cles e", "U": "d:siege_gare w", "Y": "plante_pot n", "V": "t1_distributeur_snacks n",
           "A": "armoire_electrique s", "Z": "armoire_electrique_ouverte s", "b": "t5_bloc_batteries w", "a": "armoire_electrique w", "x": "t1_pots_peinture e",
           "g": "t3_etagere_atelier n", "h": "t2_caisse_outils n", "i": "touret_cable n", "j": "t4_bobine_cable n", "k": "t3_cartons_archives n",
           "q": "t4_jerricans e", "l": "t3_etagere_atelier w", "X": "moteur_diesel s", "O": "t2_servante w", "e": "t1_pneus e", "d": "t4_futs w"}
    etage(v, 0, 4, coller(a, t, c), leg, 2, 7, sol=LINO, sols=[(10, 8, 12, 10, "white_wool"), (20, 9, 30, 19, "light_gray_concrete"), (32, 10, 38, 17, "light_gray_wool"),
                                                              (3, 8, 8, 10, "d:sol_prison"), (3, 12, 9, 18, "d:sol_prison")],
          portes={"1": "birch_door s"}, linteau=S, bas=S, **D)
    # ---------------------------------------------------------------- étage (y = 5, plafond à 9)
    a = ["##==#==##==#==###",
         "#I,.O,.G+FQZ.H,.U",
         "#..N,..g+.......u",
         "#K.....k+S.t,..b.",
         "#+++++v+++v++++++",
         "#................",
         "=................",
         "#+++v+++++v++++v+",
         "#.J.....+E.R,.P+M",
         "=.B,...C+..c...+m",
         "=..n...C+......+.",
         "#Y....eC+A,...V+W",
         "##==#==##==#==#=#",
         A]
    t = [13 * " ",
         "########===##",
         "#.....+K..J.#",
         "#.....+K....#",
         "#.....+K...S#",
         "#.....+k...s#",
         "<.....+K...S#",
         "#++v+++.....#",
         "#x.....A,A,.#",
         "#...........#",
         "#..B,..B,...#",
         "#...c...n..P#",
         "#H,.H,H,.L.j#",
         "####=====####"]
    leg = {"I": "etagere_archives s", "O": "tableau_blanc s 2", "G": "t4_porte_cartes s", "N": "t5_table_operations s", "g": "fontaine_eau w", "K": "t3_classeur_metal e", "k": "t3_valise_scientifique w",
           "F": "refrigerateur s", "Q": "cuisine_evier s; cuisine_meuble_haut s 2", "Z": "cuisine_plaques s; cuisine_hotte s 2", "H": "table_cuisine s", "U": "t1_frigo_boissons w", "u": "poubelle_bureau w",
           "S": "t2_etagere_conserves e", "t": "table_cuisine n", "b": "chaise_bois w", "J": "d:carte_murale_tactique s 2", "C": "bibliotheque w", "n": "chaise_bureau n",
           "Y": "drapeau n", "e": "t2_sacoche n", "E": "photocopieur s", "R": "tableau_liege s 2", "P": "classeur_ouvert w", "c": "chaise_bureau_renversee n",
           "A": "canape_use n", "V": "plante_renversee n", "M": "lavabo_colonne s; miroir_mural s 2", "m": "porte_serviettes w 2", "W": "toilettes n"}
    leg["B"] = "bureau_travail s"
    leg["Y"] = "plante_pot e"
    leg2 = {"K": "casier_militaire e", "k": "t4_casier_militaire e", "J": "t4_cantine s", "S": "casier_militaire w", "s": "t4_casier_militaire_ouvert w", "x": "t4_sac_marin e", "A": "lit_simple s", "B": "table_cuisine s", "c": "chaise_bois n", "n": "chaise_bois_renversee n",
            "P": "d:radiateur_mural w 2", "H": "etagere_archives n", "L": "t2_sac_sport n", "j": "t4_paquetage n"}
    etage(v, 5, 3, a[:-1], leg, 2, 7, sol="d:sol_prison", sols=[(11, 8, 18, 10, "white_wool"), (17, 15, 18, 18, "white_wool")], **D)
    etage(v, 5, 3, t[1:], leg2, 19, 8, sol=LINO, **D)
    # ---------------------------------------------------------------- fût de la tour : archives (9), repos (13), transmissions (17)
    vide = ["########===##"] + ["#.....+.....#"] * 5 + ["#++v+++.....#"] + ["#...........#"] * 5 + ["####=====####"]

    def garnir(*l):
        r = list(vide)
        for z, s_ in l:
            r[z - 8] = s_
        return r
    arch = garnir((9, "#.....+E,e,C#"), (11, "#.....+F,f,.#"), (13, "#.....+T,.q.#"), (14, "#++v+++,,.p.#"), (15, "#..........c#"), (16, "#....B,.....#"),
                  (17, "<....u......#"), (18, "#p.........K#"), (19, "#H,I,.J.k.KK#"))
    etage(v, 9, 3, arch, {"E": "t4_etagere_archives s", "e": "etagere_archives s", "C": "cartons_archives s", "F": "t4_etagere_archives_penchee n", "f": "etagere_archives n", "T": "t5_etagere_archives_tombee s", "p": "papiers_au_sol s",
                          "q": "t3_cartons_eventres s", "c": "t4_classeur_ouvert w", "B": "t3_bureau_metal s", "u": "chaise_bureau n", "K": "classeur_metal n", "H": "etagere_archives n", "I": "t3_etagere_archives n",
                          "J": "t3_cartons_archives n", "k": "cartons_eventres n"}, 19, 8, sol="d:sol_prison", **D)
    repos = garnir((9, "#.....+A.A.N#"), (10, "#.....+,.,..#"), (12, "#.....+....L#"), (13, "#.....+....L#"), (15, "#C.........T#"), (16, "#C......b,..#"), (17, "#...R.......#"), (18, "#.....a.....#"),
                   (19, "#FQZ.D,..r.S#"))
    etage(v, 13, 3, repos, {"A": "lit_simple s", "N": "table_chevet s", "L": "t4_casier_militaire_ouvert w", "C": "t4_casier_militaire e", "T": "poubelle_bureau w", "b": "table_basse s", "R": "fauteuil_use e", "a": "chaise_bois n",
                            "F": "nourriture3_refrigerateur n", "Q": "cuisine_evier n; cuisine_meuble_haut n 2", "Z": "cuisine_plaques n", "D": "canape_use n", "r": "d:radiateur_mural n", "S": "t2_sac_sport n"},
          19, 8, sol="light_gray_concrete", **D)
    trans = garnir((9, "#.....+S.S.S#"), (11, "#.....+S.s.O#"), (13, "#.....+S.x.S#"), (15, "#R.......,..#"), (16, "#r..........#"), (17, "#....M,..N..#"), (18, "#...........#"), (19, "#P,.W,W,.q.Q#"))
    etage(v, 17, 3, trans, {"S": "baie_serveurs s", "s": "baie_serveurs_eteinte s", "O": "t5_baie_serveurs_ouverte s", "x": "cables_au_sol s", "R": "t5_sac_radio e", "r": "t4_caisse_radio e", "M": "t4_poste_radio s", "N": "chaise_bureau w",
                            "P": "t4_bureau_militaire n; tableau_liege n 3", "W": "t4_table_tactique n", "q": "t5_caisse_transmissions n", "Q": "armoire_electrique n"},
          19, 8, sol="d:sol_prison", **D)
    # ---------------------------------------------------------------- salle radar (y = 21, plafond à 26), en encorbellement d'un bloc
    radar = ["###############", "", "", "", "", "", "", "#+++v+++......#", "#...........T,#", "#E............#", "#e.R,.R,.R,...#", "#...n..n..x..D#", "#............D#",
             "#K,Q,.G.H.I,..#", "###############"]
    radar[1:7] = ["########C,C,..#", "##.....+......#", "##.....+.n..n.#", "##.....+A,A,.J#", "##.....+.....J#", "##.....+......#"]
    etage(v, 21, 4, radar, {"C": "console_radar s", "A": "t5_table_tactique n", "n": "chaise_bureau n", "x": "chaise_bureau_renversee n", "T": "ecran_mural_casse s 2", "E": "t5_sac_radio e", "e": "t4_porte_cartes e",
                            "R": "console_radar s", "D": "d:console_sonar w", "K": "t4_etagere_archives n", "Q": "t5_bureau_militaire n", "G": "t5_caisse_optiques n", "H": "armoire_electrique n", "I": "ecran_mural n 2",
                            "J": "d:console_navigation w"}, 18, 7, sol="d:sol_prison", mur=M, cloison="cyan_terracotta", porte="b:metal_door", lum=0.3, pas=6)
    # ---------------------------------------------------------------- vigie (y = 26, toit à 31)
    for x in range(16, 35):
        for z in range(5, 24):
            bx, bz = min(x - 16, 34 - x), min(z - 5, 23 - z)
            if bx + bz >= 2:
                v.pose(x, 26, z, P)
                if bx >= 2 and bz >= 2 and bx + bz >= 6:
                    v.pose(x, 26, z, LINO)
                    v.vide(x, 27, z, x, 30, z)
    for x in range(18, 33):
        for z in range(7, 22):
            bx, bz = min(x - 18, 32 - x), min(z - 7, 21 - z)
            if bx + bz < 2:
                continue
            if bx == 0 or bz == 0 or bx + bz == 2:
                coin_ = bx + bz == 2
                m = coin_ or (bz == 0 and (x - 18) % 4 == 3) or (bx == 0 and (z - 7) % 4 == 3)
                v.boite(x, 27, z, x, 30, z, S if m else VITRE)
                if not m:
                    v.pose(x, 27, z, M)
    # toit de la vigie : bandeau sombre, dalle, garde au vent
    for x in range(17, 34):
        for z in range(6, 23):
            bx, bz = min(x - 17, 33 - x), min(z - 6, 22 - z)
            if bx + bz >= 2:
                bord = bx == 0 or bz == 0 or bx + bz == 2
                v.pose(x, 31, z, S if bord else P)
                v.pose(x, 32, z, S if bord else "gravel")
    # escaliers
    esc = dict(bloc="stone_stairs", dalle="smooth_stone", noyau=M, garde=None)
    esc["bloc"] = "polished_deepslate_stairs"
    escalier_u(v, 20, 0, 12, 5, paliers=1, **esc)
    for y in (5, 9, 13, 17):
        escalier_u(v, 20, y, 12, 4, **esc)
    escalier_u(v, 20, 21, 12, 5, paliers=1, **esc)
    rail(v, 20, 13, 21, 13, 27, "north")                             # garde-corps fin autour de la trémie
    rail(v, 25, 9, 25, 12, 27, "west")
    rail(v, 20, 8, 24, 8, 27, "south")
    rail(v, 19, 9, 19, 12, 27, "east")
    rail(v, 22, 10, 22, 12, 27, "west")
    v.boite(19, 26, 9, 19, 26, 13, LINO)
    v.boite(20, 26, 8, 25, 26, 8, LINO)
    v.boite(21, 4, 8, 23, 5, 8, VITRE_G)                             # fenêtres d'escalier, à hauteur des paliers
    for y in (5, 9, 13, 17):
        v.boite(21, y + 3, 8, 23, y + 4 - (y == 17), 8, VITRE_G)
    # mobilier de la vigie : pupitres face aux vitres
    for x in (22, 25, 28):
        coin(v, x, 27, 20, "pupitre_commande" if x != 25 else "t5_pupitre_commande_eteint", "north")
    for x, k in ((23, "chaise_bureau"), (26, "chaise_bureau_renversee"), (29, "chaise_bureau")):
        coin(v, x, 27, 18, k, "south")
    for z in (11, 14, 17):
        coin(v, 31, 27, z, "d:console_navigation" if z != 14 else "d:console_sonar", "west")
    coin(v, 29, 27, 14, "chaise_bureau", "east")
    coin(v, 19, 27, 15, "t5_poste_observation", "east")
    coin(v, 27, 27, 8, "t6_poste_securite", "south")
    coin(v, 30, 27, 9, "t5_caisse_transmissions", "south")
    coin(v, 24, 27, 15, "t5_table_tactique", "south")
    coin(v, 27, 27, 16, "papiers_au_sol", "south")
    coin(v, 20, 27, 19, "t4_sac_a_dos", "north")
    lampes(v, 30, [(22, 16), (28, 11), (28, 17)], eteintes=(1,))
    v.porte(18, 27, 13, "d:porte_douane", "west")
    v.pose(18, 29, 13, S)
    v.pose(18, 30, 13, S)
    v.boite(18, 27, 12, 18, 30, 12, S)
    v.boite(18, 27, 14, 18, 30, 14, S)
    # balcon : garde-corps au bord
    for x in range(18, 33):
        garde_corps(v, x, 27, 5, "north")
        garde_corps(v, x, 27, 23, "south")
    for z in range(7, 22):
        garde_corps(v, 16, 27, z, "west")
        garde_corps(v, 34, 27, z, "east")
    for x, z, k in ((17, 6, ("north", "west")), (33, 6, ("north", "east")), (17, 22, ("south", "west")), (33, 22, ("south", "east"))):
        garde_corps(v, x, 27, z, *k)
    # ---------------------------------------------------------------- façades
    # soubassement sombre, poteaux d'angle du fût, bandeaux
    for (x0, z0, x1, z1) in ((2, 7, 19, 19), (19, 8, 31, 20), (31, 9, 39, 18)):
        v.murs(x0, -4, z0, x1, -1, z1, S)
    for x0, z0, x1, z1 in ((2, 7, 18, 7), (2, 7, 2, 19), (2, 19, 18, 19), (19, 20, 31, 20), (31, 19, 31, 20), (31, 8, 31, 8), (19, 8, 31, 8), (32, 9, 39, 9), (39, 9, 39, 18), (32, 18, 39, 18)):
        for y in (0, 1):
            for x in range(x0, x1 + 1):
                for z in range(z0, z1 + 1):
                    if v.nom_de(x, y, z).endswith("enduit_blanc"):
                        v.pose(x, y, z, S)
    # poteaux d'angle en saillie, jusqu'à la salle radar
    for x, zs in ((18, (18, 19, 20)), (32, (8, 9, 19, 20)), (18, (8, 9))):
        for z in zs:
            bas = 9 if x == 18 and z <= 19 else -4 if not (x == 32 and 9 <= z <= 18) else 5
            v.boite(x, bas, z, x, 20, z, P)
    for z, xs in ((7, (19, 20, 30, 31)), (21, (19, 20, 30, 31))):
        for x in xs:
            v.boite(x, 9 if z == 7 and x < 20 else -4, z, x, 20, z, P)
    for y in (4, 8, 12, 16, 20):                                     # nez de dalle entre les poteaux
        for x in range(21, 30):
            if y > 4:
                v.pose(x, y + 1 if y < 20 else 20, 20, P)
    # encorbellement de la salle radar
    for x in range(18, 33):
        for z in range(7, 22):
            if x in (18, 32) or z in (7, 21):
                v.pose(x, 21, z, P)
                v.pose(x, 25, z, P)
    for z in (7, 21):
        for x in (21, 22, 23, 27, 28, 29):
            v.boite(x, 23, z, x, 24, z, VITRE_N)
    for x in (18, 32):
        for z in (10, 11, 12, 16, 17, 18):
            if not (x == 18 and z < 14):
                v.boite(x, 23, z, x, 24, z, VITRE_N)
    # bloc bas : bandeaux de béton en saillie, toit-terrasse
    for x in range(1, 19):
        v.pose(x, 5, 20, P) if x < 18 else None
        v.pose(x, 9, 20, P) if x < 18 else None
        v.pose(x, 9, 6, P)
        v.pose(x, 5, 6, P)
    for z in range(6, 21):
        v.pose(1, 9, z, P)
        v.pose(1, 5, z, P)
    v.murs(2, 10, 7, 18, 10, 19, P)
    v.boite(18, 10, 8, 18, 10, 18, "air")
    v.boite(3, 9, 8, 18, 9, 18, "d:beton_piste")
    # auvent de l'entrée
    v.boite(12, 5, 20, 17, 5, 23, P)
    v.boite(12, 6, 20, 17, 6, 23, S)
    v.boite(13, 6, 20, 16, 6, 22, "gravel")
    for x in (12, 17):
        v.boite(x, 0, 23, x, 4, 23, P)
    v.boite(11, 0, 20, 18, 0, 23, "smooth_stone")
    v.meuble(14, 4, 21, "neon_plafonnier", "south")
    # annexe : toit, porte de garage à demi baissée
    v.boite(31, 5, 9, 39, 5, 18, P)
    v.murs(31, 6, 9, 39, 7, 18, S)
    v.boite(32, 6, 10, 38, 6, 17, "gravel")
    v.boite(33, 1, 18, 37, 2, 18, "air")
    v.boite(33, 3, 18, 37, 4, 18, "d:conteneur_paroi_gris[facing=south]")
    ventilation(v, 35, 7, 12)
    v.boite(33, 7, 15, 33, 9, 15, "u:tuyau[axis=y]")
    # toit du bloc bas
    ventilation(v, 6, 10, 10)
    ventilation(v, 9, 10, 10)
    v.pose(14, 10, 9, "d:antenne_parabolique[facing=south]")
    v.pose(5, 10, 15, "d:antenne_parabolique[facing=south]")
    coin(v, 12, 10, 14, "t5_mitrailleuse_trepied", "south")
    for x in (11, 12, 13, 14):
        v.pose(x, 10, 16, "c:sacs_sable")
    v.pose(11, 10, 15, "c:sacs_sable")
    v.pose(14, 10, 15, "c:sacs_sable")
    coin(v, 13, 10, 13, "t4_caisses_munitions", "south")
    # antennes de la tour
    v.boite(23, 32, 12, 27, 33, 16, M)
    v.boite(23, 34, 12, 27, 34, 16, S)
    v.boite(25, 35, 14, 25, 40, 14, "d:pylone_montagnes_russes")
    v.pose(25, 41, 14, "d:lampe_rouge_fixe[facing=up]")
    v.pose(24, 35, 13, "d:radar_bord[facing=south]")
    for x, z in ((20, 9), (30, 9), (20, 19)):
        v.boite(x, 33, z, x, 36, z, "lightning_rod[facing=up]")
    v.pose(30, 33, 19, "d:antenne_parabolique[facing=south]")
    v.pose(29, 33, 18, "d:antenne_parabolique[facing=east]")
    # butin : ni trop, ni des meubles vides partout
    retirer(v, (20, 1, 16), (18, 1, 8), (18, 1, 10), (23, 1, 19), (28, 1, 19), (30, 1, 10), (32, 1, 17), (38, 1, 14), (8, 6, 18), (9, 6, 10), (28, 6, 19), (30, 6, 19), (30, 14, 19), (20, 18, 16), (20, 27, 19), (30, 27, 9), (19, 22, 16), (8, 1, 17))
    # usure du béton
    v.usure(16, -1, 5, 34, 26, 23, "d:beton_banche", "d:beton_piste", 0.06)
    v.usure(2, 1, 7, 39, 25, 21, "d:enduit_blanc", "d:enduit_blanc_use", 0.12)
    v.entree(14, 20, "south")
    v.entree(35, 19, "south", principale=False)
