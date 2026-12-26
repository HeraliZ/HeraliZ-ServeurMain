"""Base Sentinelle : armurerie, garage à blindés avec fosse, stand de tir."""
import math

from _militaire import *  # noqa: F401,F403
from _militaire import batiment, avec, etage, parement, coin, ventilation, lampes, sacs, abimer, socle, bandeau, hazard, hors_jeu  # noqa: F401

VUES = {"sentinelle_armurerie": [("Comptoir de distribution", 12.4, 2.62, 16.4, 150, 6), ("Réserve d'armes", 3.6, 2.62, 10.4, 235, 6), ("Munitions", 25.4, 2.62, 10.4, 125, 8), ("Atelier de l'armurier", 25.4, 2.62, 16.4, 125, 8)],
        "sentinelle_garage_blindes": [("La nef", 4.6, 2.62, 29.4, 222, 2), ("La fosse", 19.5, 2.62, 28.5, 195, 16), ("Le char", 34.5, 2.62, 27.5, 150, 6), ("Magasin de pièces", 5.5, 2.62, 9.4, 230, 6), ("Atelier", 43.4, 2.62, 9.4, 125, 8)],
        "sentinelle_stand_tir": [("Pas de tir", 5.6, 2.62, 54.0, 225, 4), ("Une ligne", 13.5, 2.62, 50.5, 180, 0), ("Les cibles", 6.5, 1.62, 14.0, 200, 0), ("Local du moniteur", 24.4, 2.62, 55.4, 145, 8)]}


@batiment("sentinelle_armurerie", "militaire", (30, 12, 24), niveau=5, zones=("base_sentinelle", "aerodrome"), cave=3, unique=True,
          note="armurerie en béton : comptoir grillagé, réserve d'armes (étagères militaires, une tombée), soute à munitions, atelier de l'armurier")
def sentinelle_armurerie(v, alea, o):
    P, N, S = BETON, BETON_N, SOMBRE
    L = ["##########################",
         "#M,m,M,m,M,m,.#g.A,a,.A,.#",
         "#.............#..........#",
         "#.R,r,L,R,r,..#.C.c..C.q.#",
         "#.f.F.f.f.F...#..........#",
         "#.............#B.b.B.D,..#",
         "#..T,....W.w..#......,,..#",
         "#.............#e.E.e....h#",
         "##oo######oo##+++o++++++##",
         "#..n....n...#k...........#",
         "#CCCCCCCC...#x,..........#",
         "#...........#...........u#",
         "=...........<......t,....=",
         "#p........ss#i.K,z...y...#",
         "####==#1#==####==#==#=####"]
    leg = {"M": "t4_etagere_militaire s", "m": "etagere_militaire s", "R": "t5_etagere_militaire s", "r": "etagere_militaire s", "L": "t5_etagere_militaire_penchee s", "f": "ratelier_vide n", "F": "t4_armoire_fusils_ouverte n",
           "T": "t5_etagere_militaire_tombee s", "W": "t5_armoire_armes s", "w": "t5_loot_militaire_30 s", "g": "t4_caisse_grenades e", "A": "munitions5_etagere_militaire s", "a": "etagere_militaire s", "C": "comptoir_accueil n", "c": "t4_caisses_munitions s",
           "q": "t4_caisse_explosifs w", "B": "munitions4_casier_militaire s", "b": "casier_militaire s", "D": "t4_caisses_militaires_renversees s", "e": "t4_caisse_claymore n", "E": "t5_caisse_munitions_lourdes n", "h": "t3_extincteurs w",
           "n": "chaise_bureau n", "k": "t4_table_armurier e", "x": "t4_etabli_outils s", "t": "table_tactique s", "u": "armoire_fusils_ouverte w", "p": "d:banc_parc e", "s": "t4_gilets_pare_balles n", "i": "t5_caisse_optiques n",
           "K": "t4_bureau_militaire n", "z": "classeur_metal n", "y": "poubelle_bureau n"}
    legb = dict(leg, C="t4_caisse_munitions_bois s")
    # deux légendes : le comptoir au sud, les caisses au nord-est
    etage(v, 0, 4, L[:8], legb, 2, 3, mur=P, cloison=P, sol="d:sol_prison", vitre="iron_bars", porte="b:door_bunker", lum=0.6, plafond=P)
    etage(v, 0, 4, L[8:], leg, 2, 11, mur=P, cloison=P, sol="d:sol_prison", vitre="iron_bars", porte="d:porte_douane", portes={"1": "b:door_bunker s"}, lum=0.7, plafond=P, sols=[(3, 12, 13, 16, LINO)])
    v.boite(3, 4, 13, 13, 4, 13, "d:conteneur_paroi_gris[facing=south]")   # rideau relevé au-dessus du comptoir
    v.vide(11, 1, 13, 12, 3, 13)
    v.porte(13, 1, 15, "d:porte_douane", "west")
    v.vide(12, 1, 11, 13, 3, 11)
    # murs épais : peau de béton, base en glacis, dalle débordante
    parement(v, 1, 2, 28, 18, 0, 5, N, base=P, hbase=2)
    v.murs(1, -3, 2, 28, -1, 18, P)
    v.murs(2, -3, 3, 27, -1, 17, P)
    for x in range(0, 30):
        for z, f in ((1, "south"), (19, "north")):
            if not (z == 19 and 6 <= x <= 12):
                if 1 <= x <= 28:
                    v.pose(x, 1, z, "d:beton_banche_escalier[facing=%s]" % f)
                if 1 <= x <= 28:
                    v.pose(x, 0, z, P)
    for z in range(2, 19):
        for x, f in ((0, "east"), (29, "west")):
            v.pose(x, 1, z, "d:beton_banche_escalier[facing=%s]" % f)
            v.pose(x, 0, z, P)
    v.boite(0, 6, 1, 29, 6, 19, P)
    v.murs(1, 7, 2, 28, 7, 18, N)
    v.boite(2, 7, 3, 27, 7, 17, "gravel")
    v.boite(18, 7, 6, 22, 9, 10, N)
    v.boite(19, 8, 11, 21, 8, 11, "iron_bars")
    ventilation(v, 6, 8, 7)
    v.boite(5, 8, 14, 5, 11, 14, "lightning_rod[facing=up]")
    # entrée protégée
    v.boite(6, 0, 19, 12, 0, 22, LINO)
    hazard(v, 8, 0, 19, 10, 19)
    sacs(v, [(5, 21), (5, 22), (6, 22), (12, 22), (13, 22), (13, 21)], 1, 2)
    v.boite(6, 5, 19, 12, 5, 21, P)
    v.pose(9, 4, 19, "d:projecteur[pose=mur,facing=south]")
    coin(v, 6, 1, 20, "t4_caisse_filet", "east")
    v.entree(9, 21, "south")


@batiment("sentinelle_garage_blindes", "militaire", (50, 17, 36), niveau=5, zones=("base_sentinelle",), cave=5, unique=True,
          note="garage à blindés : quatre travées sous voûtes de tôle, fosse de réparation, char détruit, pont roulant, magasin de pièces, atelier, vestiaire")
def sentinelle_garage_blindes(v, alea, o):
    M, P, S, T = SABLE, BETON, SOMBRE, "d:tole_grise"
    X0, X1 = 3, 47                                                   # quatre travées de 11 (murs partagés)
    v.piece(X0, 0, 11, X1, 8, 31, mur=M, sol=BETON_P)
    for i in range(5):
        x = X0 + 11 * i
        for z in (11, 21, 31):
            v.boite(x, 0, z, x, 8, z, P)
        v.boite(x, -4, 32, x, 9, 32, P)
        if 0 < i < 4:
            v.boite(x, 8, 12, x, 8, 30, P)                           # poutre entre deux voûtes
    for i in range(4):
        cx = X0 + 11 * i + 5
        # voûte sur 10 : deux demi-arcs autour de l'axe entre cx et cx+1
        for z in range(10, 33):
            for d, hh in ((0, 3), (1, 3), (2, 3), (3, 2), (4, 1)):
                for sx in (cx - d, cx + 1 + d):
                    if d in (3, 4) or d == 2:
                        f = "east" if sx <= cx else "west"
                        v.pose(sx, 8 + hh, z, "d:tole_grise_escalier[facing=%s]" % f)
                    else:
                        v.pose(sx, 8 + hh, z, T)
                    if 11 < z < 31:
                        for y in range(8, 8 + hh):
                            v.pose(sx, y, z, AIR)
                    elif z in (11, 31):
                        for y in range(8, 8 + hh):
                            v.pose(sx, y, z, M)
        for z in (12, 16, 20, 24, 28):                               # verrière sur le faîte, une travée sur deux
            if i % 2 == 0:
                v.boite(cx, 11, z, cx + 1, 11, z + 1, "d:verriere")
        # portes : baies de 8 x 6 ; rideaux à hauteurs différentes
        a, b = X0 + 11 * i + 2, X0 + 11 * i + 9
        v.boite(a, 1, 31, b, 6, 31, AIR)
        v.boite(a, 7, 31, b, 7, 31, S)
        bas = (5, 7, 6, 1)[i]
        if bas < 7:
            v.boite(a, bas, 31, b, 6, 31, "pink_wool")
            v.boite(a, bas, 31, b, bas, 31, "magenta_concrete")
        v.boite(cx, 9, 31, cx + 1, 9, 31, "iron_bars")
        for q in (a - 1, b + 1):
            v.boite(q, 1, 31, q, 6, 31, P)
    v.boite(X0 + 35, 1, 31, X0 + 36, 2, 31, AIR)                     # travée fermée : porte découpée dans le rideau
    v.porte(X0 + 35, 1, 31, "d:porte_douane", "south")
    v.pose(X0 + 36, 1, 31, "magenta_concrete")
    v.pose(X0 + 36, 2, 31, "pink_wool")
    # fosse de la deuxième travée : 2 de large, 3 de fond, escalier au nord
    v.boite(17, -3, 16, 22, 0, 29, P)
    v.boite(18, -2, 17, 21, 0, 28, AIR)
    v.boite(18, -3, 17, 21, -3, 28, TOLE)
    v.boite(18, -2, 17, 18, 0, 28, P)
    v.boite(21, -2, 17, 21, 0, 28, P)
    for i in range(3):
        for x in (19, 20):
            v.pose(x, -i, 17 + i, "d:tole_larmee_escalier[facing=north]")
            for y in range(-2, -i):
                v.pose(x, y, 17 + i, P)
    for x in (17, 22):
        v.boite(x, 0, 16, x, 0, 29, "d:marquage_jaune")
    v.boite(17, 0, 16, 22, 0, 16, "d:marquage_jaune")
    v.boite(17, 0, 29, 22, 0, 29, "d:marquage_jaune")
    for z in (21, 25):
        v.pose(19, 0, z, "d:lampe_mineur[pose=mur,facing=east]")
    for x, z, n, f in ((19, 27, "t4_caisse_genie", "north"), (20, 22, "t2_caisse_outils", "west")):
        coin(v, x, -2, z, n, f)
    # véhicules : un char détruit, un camion bâché, une camionnette
    v.conteneur(30, 1, 21, "vehicules_char_t_34_detruit", "south")
    v.conteneur(8, 1, 24, "vehicules_camionnette_verte", "south")
    v.conteneur(42, 1, 24, "vehicules_pick_up", "south")
    # pont roulant de la troisième travée
    v.boite(26, 7, 26, 35, 7, 26, "yellow_terracotta")
    v.boite(30, 5, 26, 30, 6, 26, "chain")
    v.pose(30, 4, 26, "d:crochet_grue")
    hors_jeu(v, 24, 7, 20, 37, 9, 30)
    # postes de travail contre le mur du fond et les murs latéraux
    for x, z, n, f in ((4, 14, "t3_etabli_outils", "east"), (4, 17, "t4_etagere_atelier", "east"), (4, 20, "etagere_garage", "east"), (12, 12, "t4_futs", "south"), (24, 12, "t5_caisse_pieces_blinde", "south"), (29, 12, "t3_etabli_outils", "south"),
                       (31, 12, "t4_etagere_atelier_penchee", "south"), (35, 13, "t5_caisse_pieces_blinde", "west"), (46, 14, "t2_etagere_garage", "west"), (46, 17, "etabli_outils", "west"), (46, 20, "t5_bloc_batteries", "west"),
                       (46, 26, "t4_jerricans", "west"), (15, 24, "t2_servante", "west"), (24, 26, "touret_cable", "south"), (35, 28, "t5_robot_demineur", "west"), (15, 13, "t3_extincteur_chariot", "south"), (37, 14, "t1_pneus", "south")):
        coin(v, x, 1, z, n, f)
    lampes(v, 7, [(9, 16), (9, 26), (19, 14), (31, 15), (42, 16), (42, 26)], eteintes=(3,))
    # ------------------------------------------------------------ bandeau nord : magasin, bureau, vestiaire, atelier (z 3 à 11)
    L = ["##==###==###==##==##==##=##==##==##==##==###",
         "#A,a,A,a,A,.#H.B,k#d.d.V.V.V.V#x,.x,.E,e,m.#",
         "#...........#.....#...........#............#",
         "#.a,L,A,....#..n..=...........#............#",
         "#...........#.....#...P.P.P...#..T,.t,.....#",
         "#.T,...p....#S,...#...........#..,,.......w#",
         "#.,,........#.....#l.L.....C.W#q...........#",
         "#...........#....b#...........#............#",
         "#######oo########v######v##########oo#######"]
    L = [l.ljust(45, "#")[:45] for l in L]
    L[0] = "###==##==###==##=#==##=##==####==##==##==####"
    L[3] = "#.a,L,A,....#..n..#...........#.............#"
    L[1] = "#A,a,A,a,A,.#H.B,k#d.d.V.v.V.V#x,.x,.E,e,m..#"
    L[2] = "#...........#.....#...........#.............#"
    L[4] = "#...........#.....#...P.P.P...#..T,..t,.....#"
    L[5] = "#.T,...p....#S,...#...........#..,,........w#"
    L[6] = "#.,,........#.....#l.y.....C.W#q............#"
    L[7] = "#...........#....b#...........#.............#"
    L[8] = "#######oo#####v#########v########oo##########"
    leg = {"A": "t4_etagere_atelier s", "a": "etagere_atelier s", "L": "t4_etagere_atelier_penchee s", "T": "t4_etagere_atelier_tombee s", "p": "papiers_au_sol s", "H": "t4_classeur_metal s",
           "B": "t4_bureau_militaire s; tableau_liege s 3", "k": "classeur_ouvert s", "n": "chaise_bureau n", "S": "canape_use s", "b": "poubelle_bureau w", "d": "douche s", "V": "casier_militaire s", "v": "t4_casier_militaire s",
           "P": "d:banc_parc s", "l": "lavabo_colonne n; miroir_mural n 2", "y": "lavabo_colonne n", "C": "t4_casier_militaire_ouvert n", "W": "toilettes w", "x": "t3_etabli_outils s", "E": "etabli_outils s", "e": "t3_etagere_garage s",
           "m": "t2_servante s", "t": "d:table_metal s", "w": "t4_caisse_genie w", "q": "pompe_industrielle e"}
    portes = {"^": "b:door_office s"}
    L[1] = L[1].replace("V.v.V.V", "V.U.V.V")
    leg["U"] = leg.pop("v")
    etage(v, 0, 4, L, leg, 3, 3, mur=M, cloison=CREPI, sol="light_gray_concrete", vitre=VITRE_G, porte="b:door_office", lum=0.6, plafond=P, sols=[(22, 4, 32, 10, "d:carrelage_blanc"), (16, 4, 20, 10, "d:linoleum_gris")])
    v.boite(X0, 5, 11, X1, 8, 11, M)
    for i in range(5):
        v.boite(X0 + 11 * i, 0, 11, X0 + 11 * i, 8, 11, P)
    # soubassement, toit du bandeau, gouttières de béton
    socle(v, X0, 3, X1, 11, P, 1, de=M)
    socle(v, X0, 11, X1, 31, P, 2, de=M)
    v.boite(X0 - 1, 5, 2, X1 + 1, 5, 10, P)
    v.murs(X0 - 1, 6, 2, X1 + 1, 6, 10, M)
    v.boite(X0, 6, 3, X1, 6, 10, "gravel")
    for i in range(5):
        v.boite(X0 + 11 * i, 9, 10, X0 + 11 * i, 9, 32, P)
    for z in range(14, 30, 5):
        for x in (X0, X1):
            v.boite(x, 4, z, x, 6, z + 2, VITRE_G)
    ventilation(v, 10, 7, 5)
    ventilation(v, 38, 7, 5)
    v.boite(X0, 0, 32, X1, 0, 35, BETON_P)
    hazard(v, X0 + 1, 0, 32, X1 - 1, 32)
    sacs(v, [(1, 33), (1, 34), (2, 34)], 1, 1)
    v.boite(0, 0, 33, 2, 0, 35, BETON_P)
    v.usure(X0 - 1, 1, 2, X1 + 1, 11, 32, "d:enduit_sable", "d:enduit_sable_use", 0.14)
    v.entree(20, 34, "south")
    v.entree(38, 34, "south", principale=False)

    def d1():
        from _degats import trou_toit
        trou_toit(v, 41, 17, rayon=3, matiere=T)
    abimer(v, o, d1)


@batiment("sentinelle_stand_tir", "militaire", (28, 10, 62), niveau=4, zones=("base_sentinelle",), cave=3, unique=True, garnir=False,
          note="stand de tir : pas de tir couvert à cinq lignes, cibles à 25 et 45, merlons de terre, butte d'arrêt, local du moniteur")
def sentinelle_stand_tir(v, alea, o):
    P, S, B1 = BETON, SOMBRE, "spruce_planks"
    sable = "d:sable_tasse"
    # sol des lignes : sable tassé, allées de gravier
    v.boite(3, 0, 6, 24, 0, 46, sable)
    for z in range(6, 47):
        for x in range(3, 25):
            if (x - 3) % 4 == 0 and 3 < x < 24:
                v.pose(x, 0, z, "gravel")
    # merlons latéraux et butte du fond, en pente des deux côtés
    for z in range(0, 48):
        fond = {0: 3, 1: 5, 2: 6, 3: 6, 4: 5, 5: 4, 6: 3, 7: 2, 8: 1}.get(z, 0)
        for x in range(0, 28):
            d = min(x, 27 - x)
            h = max(fond - (2 - d if d < 2 else 0), {0: 1, 1: 3, 2: 4, 3: 2, 4: 1}.get(d, 0) - (z > 44) * 1)
            if h > 0:
                v.boite(x, 0, z, x, h, z, sable)
    v.usure(0, 0, 0, 27, 6, 47, sable, "d:sable_dune", 0.14)
    # cibles à silhouette sur piquet ; la quatrième est tombée, il reste son pied
    for i in range(5):
        x = 6 + 4 * i
        for z, k in ((12, 0), (31, 1)):
            if k and i % 2:
                continue
            if i == 3:
                v.pose(x, 1, z, "spruce_fence")
            else:
                coin(v, x, 1, z, "cible_tir", "south")
        if i in (1, 4):
            sacs(v, [(x - 1, 22), (x, 22), (x + 1, 22)], 1, 1)
    # pas de tir : dalle, tables de tir, cloisons basses, toit de tôle sur poteaux
    v.boite(2, 0, 47, 25, 0, 57, LINO)
    v.vide(3, 1, 47, 24, 3, 56)
    for x in range(3, 25):
        if (x - 3) % 4 == 0 or x == 24:
            v.boite(x, 1, 47, x, 2, 48, P if x in (3, 11, 19, 24) else B1)
    for i in range(5):
        x = 4 + 4 * i
        for q in range(3):
            v.pose(x + q, 1, 47, "c:sacs_sable" if q != 1 else "d:beton_banche_dalle[type=top]")
        v.pose(x + 1, 0, 48, "d:marquage_jaune")
        v.pose(x, 0, 48, "d:marquage_jaune")
        v.pose(x + 2, 0, 48, "d:marquage_jaune")
    for x in (2, 11, 19, 25):                                        # poteaux du toit au bout des cloisons : jamais au milieu d'une ligne de tir
        for z in (47, 57):
            v.boite(x, 1, z, x, 4, z, S)
    for x in range(1, 27):
        for k, z in enumerate(range(46, 59)):
            y = 5.5 - k * 0.12
            v.pose(x, int(y), z, "d:tole_grise_dalle[type=%s]" % ("top" if y % 1 >= .5 else "bottom"))
    v.boite(2, 4, 47, 25, 4, 47, S)
    # mur du fond et local du moniteur
    v.boite(2, 1, 57, 25, 3, 57, SABLE)
    v.boite(9, 1, 57, 11, 3, 57, AIR)
    L = ["+=%=+=+", "+.....#", "+B,..H#", "<..n..#", "+....C#", "+R,..C#", "#######"]
    etage(v, 0, 3, L, {"B": "t4_bureau_militaire s", "H": "t4_classeur_ouvert s", "n": "chaise_bureau n", "C": "t4_casier_militaire w", "R": "t4_etagere_militaire n"}, 19, 51, mur=SABLE, cloison=SABLE, sol="d:linoleum_gris", vitre=VITRE,
          porte="d:porte_douane", lum=0.9)
    for x, z, n, f in ((3, 55, "t4_ratelier_campagne", "north"), (6, 55, "t4_caisses_munitions", "north"), (3, 51, "d:banc_parc", "east"), (3, 53, "t4_etagere_militaire_penchee", "east"), (14, 55, "t4_caisse_munitions_bois", "north"),
                       (16, 54, "d:table_metal", "north"), (12, 50, "munitions4_loot_munitions_6", "south"), (17, 52, "t4_caisses_militaires_renversees", "south")):
        coin(v, x, 1, z, n, f)
    lampes(v, 4, [(7, 52), (15, 52)], eteintes=(1,))
    # façade : soubassement, contreforts, meurtrières grillagées, cible peinte de chaque côté de l'entrée, auvent
    v.boite(8, 0, 58, 12, 0, 60, LINO)
    v.murs(2, -3, 57, 25, -1, 57, P)
    for x in range(2, 26):
        if not 9 <= x <= 11:
            v.pose(x, 1, 57, P)
            v.pose(x, 0, 57, P)
    for x in (2, 6, 8, 12, 14, 18, 22, 25):
        v.boite(x, -2, 58, x, 3, 58, P)
    for x0, x1 in ((4, 4), (16, 16), (20, 20), (24, 24)):
        v.boite(x0, 2, 57, x1, 3, 57, "iron_bars")
    for x in (7, 13):
        v.pose(x, 2, 58, "d:tag_mur[motif=cible,facing=south]")
    v.boite(7, 4, 59, 13, 4, 61, "d:tole_grise_dalle[type=top]")
    for x in (8, 12):
        v.boite(x, 1, 60, x, 3, 60, S)
    v.entree(10, 59, "south")
