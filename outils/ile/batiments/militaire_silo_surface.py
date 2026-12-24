"""Site de missiles, en surface : hall d'assemblage au toit crevé, parc à ergols."""
import math

from _militaire import *  # noqa: F401,F403
from _militaire import batiment, etage, colle, cuve_couchee, cone, coin, lampes, rail, rampe, garde_corps, abimer, socle, hazard, engin, butte, disque, nervures, hors_jeu, alea_choix  # noqa: F401
from _degats import trou_toit

VUES = {"silo_hall_assemblage": [("Par la grande porte", 2.5, 2.62, 12.5, 268, -4), ("Sous l'étage de fusée", 40.5, 2.62, 18.6, 100, -4), ("De la plate-forme", 12.6, 6.62, 6.5, 290, 14), ("Magasin de pièces", 16.4, 2.62, 27.4, 125, 6), ("Bureau d'études", 28.4, 2.62, 27.4, 130, 8), ("Façade", 24.0, 2.8, 41.0, 180, -6)],
        "silo_ergols": [("Les cuves", 27.0, 6.0, 27.5, 220, 14), ("Entre deux cuves", 10.5, 2.62, 22.4, 180, 0), ("Station de pompage", 35.4, 2.62, 15.4, 140, 6)]}
TOLE_G, RAYE_S = "d:tole_grise", "magenta_concrete"


@batiment("silo_hall_assemblage", "militaire", (52, 20, 38), niveau=5, zones=("silo",), cave=3, unique=True,
          note="hall d'assemblage : étage de fusée couché sur son chariot, pont roulant, plates-formes de travail, magasin de pièces, bureau d'études ; toit crevé à l'est")
def silo_hall_assemblage(v, alea, o):
    P, S, M, C = BETON, SOMBRE, "d:tole_blanche", "d:panneau_carlingue"
    X0, X1, Z0, Z1, H = 4, 46, 4, 21, 13
    # ossature : poteaux tous les sept blocs, soubassement de béton, bardage, bandeau vitré
    v.piece(X0, 0, Z0, X1, H, Z1, mur=M, sol=BETON_P, plafond=TOLE_G)
    v.murs(X0, -3, Z0, X1, 3, Z1, P)
    for x in range(X0, X1 + 1):
        for z in (Z0, Z1):
            if (x - X0) % 7 and 1 < (x - X0) % 7 < 6:
                v.boite(x, 8, z, x, 10, z, VITRE_G)
    for x in range(X0, X1 + 1, 7):
        for z, d in ((Z0, 1), (Z1, -1)):
            v.boite(x, 0, z, x, H, z, P)
            if X0 < x < X1:
                v.boite(x, 1, z + d, x, H - 1, z + d, P)
            v.boite(x, 0, z - d, x, H, z - d, P)
        v.boite(x, H - 1, Z0, x, H - 1, Z1, S if X0 < x < X1 else P)
    # toit : rive, gravier, lanterneau vitré
    v.boite(X0 - 1, H, Z0 - 1, X1 + 1, H, Z1 + 1, P)
    v.boite(X0, H, Z0, X1, H, Z1, TOLE_G)
    v.murs(X0 - 1, H + 1, Z0 - 1, X1 + 1, H + 1, Z1 + 1, P)
    v.vide(9, H, 11, 41, H, 14)
    for x in range(8, 43):
        for z in (10, 15):
            v.boite(x, H + 1, z, x, H + 2, z, P if x in (8, 42) or x % 7 == 4 else VITRE_G)
        v.boite(x, H + 3, 9, x, H + 3, 16, "d:tole_grise_dalle[type=bottom]")
    for x in (8, 42):
        v.boite(x, H + 1, 11, x, H + 2, 14, M)
    v.vide(9, H + 1, 11, 41, H + 2, 14)
    # grandes portes des pignons : ouverte à l'ouest, entrouverte à l'est
    for x, dx in ((X0, -1), (X1, 1)):
        v.vide(x, 1, 8, x, 10, 17)
        v.boite(x, 11, 7, x, 11, 18, S)
        for z in (7, 18):
            v.boite(x, 0, z, x, 11, z, P)
        a, b = ((5, 7), (18, 20)) if x == X0 else ((8, 11), (14, 17))
        for z0, z1 in (a, b):
            v.boite(x + dx, 1, z0, x + dx, 10, z1, "d:conteneur_paroi_gris[facing=%s]" % ("west" if x == X0 else "east"))
        v.boite(x + dx, 11, 4, x + dx, 11, 21, S)
        hazard(v, x, 0, 8, x, 17)
    v.boite(0, 0, 7, 3, 0, 18, BETON_P)
    v.boite(47, 0, 7, 51, 0, 18, BETON_P)
    for z in (10, 14):                                               # rails du chariot
        v.boite(0, 0, z, 51, 0, z, S)
    # étage de fusée couché : cylindre de 5, frettes, tuyère à l'est, coupe ouverte à l'ouest
    cuve_couchee(v, 12, 33, 4, 12, "x", frettes=(12, 19, 20, 27, 33))
    for x in (13, 14, 16, 17, 22, 24, 29, 31):                       # tôle claire entre les frettes
        for dz, dy in ((0, 2), (1, 2), (-1, 2), (2, 0), (2, 1), (2, -1), (-2, 0), (-2, 1), (-2, -1), (0, -2), (1, -2), (-1, -2)):
            v.pose(x, 4 + dy, 12 + dz, C)
    v.boite(12, 3, 11, 12, 5, 13, AIR)                               # bout ouvert
    v.boite(13, 3, 11, 13, 5, 13, "blackstone")
    for x, r in ((34, 1.0), (35, 1.5), (36, 2.3)):                   # tuyère
        for dz in range(-2, 3):
            for dy in range(-2, 3):
                q = math.hypot(dz, dy)
                if q <= r:
                    v.pose(x, 4 + dy, 12 + dz, S if q > r - 1.0 or x < 36 else "blackstone")
    for x in (15, 23, 31):                                           # berceaux sur roues
        v.boite(x, 1, 10, x + 1, 1, 14, S)
        for z in (9, 15):
            v.pose(x, 1, z, "d:pneu[axis=z]")
    cone(v, 9, 1, 17, 6)                                             # coiffe posée debout sur son socle
    # pont roulant
    v.boite(24, 11, 5, 24, 11, 20, "d:treillis_rouge")
    v.boite(5, 11, 5, 45, 11, 5, S)
    v.boite(5, 11, 20, 45, 11, 20, S)
    v.boite(24, 8, 12, 24, 10, 12, "chain")
    v.pose(24, 7, 12, "d:crochet_grue")
    # plates-formes de travail le long du flanc nord
    v.boite(14, 4, 5, 33, 4, 8, TOLE)
    for x in (14, 20, 26, 33):
        v.boite(x, 1, 6, x, 3, 6, "d:tole_larmee_mur")
        v.boite(x, 1, 8, x, 3, 8, "d:tole_larmee_mur")
    for i in range(4):
        for z in (6, 7):
            v.pose(10 + i, 1 + i, z, "d:tole_larmee_escalier[facing=east]")
            v.pose(37 - i, 1 + i, z, "d:tole_larmee_escalier[facing=west]")
    rampe(v, 10, 1, 7, "east", 4, "south")
    rampe(v, 37, 1, 7, "west", 4, "south")
    rail(v, 14, 8, 33, 8, 5, "south")
    for x, z, n, f in ((17, 6, "t5_caisse_transmissions", "south"), (28, 6, "t4_caisse_genie", "south"), (23, 6, "armoire_electrique_ouverte", "south")):
        coin(v, x, 5, z, n, f)
    for x, z, n, f in ((6, 5, "t4_etagere_atelier", "south"), (20, 5, "t5_rack_obus", "south"), (30, 5, "t4_futs", "south"), (40, 5, "t4_etabli_outils", "south"), (43, 5, "etabli_outils", "south"), (12, 19, "t2_servante", "north"), (18, 19, "t5_caisse_fusees", "north"),
                       (27, 19, "touret_cable", "north"), (35, 19, "t4_bobine_cable", "north"), (38, 18, "t5_caisse_pieces_blinde", "north")):
        coin(v, x, 1, z, n, f)
    engin(v, 42, 1, 17, "chariot_elevateur", "south")
    # annexe au sud : magasin de pièces, bureau d'études, vestiaire, entrée du personnel
    plan = colle(["#+++++++++++oo", "#A,.a,.A,.a,..", "#.............", "#.............", "#a,.L,.a,..B..", "#.............", "#..c....T,....", "#.......,,...p", "####==##==####"],
                 ["+++v++++++++", "+D,.d,..b,.C", "+.n..n......", "+...........", "+..G,..G,.H.", "+..n..q.n...", "+...........", "+.t,.....R,.", "+.n........P", "+##==##==###"],
                 ["+++o+++++", "+V.V.W.V.", "+........", "+..Q.Q...", "+++o+++o+", "+l..+...+", "+l..+...+", "+..w+w..+", "+##==####"],
                 ["++oo+++#", ".......#", ".......#", ".......#", ".......#", ".......#", "G......#", "......x#", "###11###"])
    etage(v, 0, 4, plan, {"A": "t4_etagere_atelier s", "a": "etagere_atelier s", "L": "t4_etagere_atelier_penchee s", "B": "t5_caisse_optiques s", "c": "cartons_eventres s", "T": "etagere_atelier_tombee s", "p": "t4_bobine_cable w",
                           "D": "t5_bureau_travail s", "d": "bureau_travail s", "b": "tableau_blanc s 2", "C": "classeur_ouvert s", "G": "table_navigation s", "H": "bibliotheque s", "n": "chaise_bureau n", "q": "papiers_au_sol s", "t": "bureau_metal s", "R": "bureau_renverse s", "P": "t5_classeur_metal w",
                           "V": "casier_militaire s", "W": "t4_casier_militaire_ouvert s", "Q": "d:banc_parc s", "l": "lavabo_colonne e", "w": "toilettes n", "G": "t4_bureau_militaire e", "x": "t4_sac_a_dos w"},
          X0, Z1, mur=P, cloison=CREPI, sol=LINO, vitre=VITRE_G, porte="b:door_office", portes={"1": "d:porte_douane s"}, bas="d:beton_peint_bleu", hbas=2, lum=0.6, plafond=P,
          sols=[(31, 26, 33, 28, "d:carrelage_blanc"), (35, 26, 37, 28, "d:carrelage_blanc")])
    v.murs(X0, -3, Z1, X1, -1, 29, P)
    for x in range(X0, X1 + 1, 7):                                   # contreforts de l'annexe
        v.boite(x, -2, 30, x, 4, 30, P)
    v.boite(X0 - 1, 5, Z1 + 1, X1 + 1, 5, 31, P)
    v.murs(X0 - 1, 6, Z1 + 1, X1 + 1, 6, 31, P)
    v.boite(X0, 6, Z1 + 2, X1, 6, 30, "gravel")
    for x in range(X0 - 1, X1 + 2):
        if x < X0 or x > X1:
            v.pose(x, 6, Z1 + 1, P)
        else:
            v.pose(x, 6, Z1 + 1, "gravel")
    for x in range(X0, X1 + 1, 7):                                   # la reprise des poteaux passe devant le toit de l'annexe
        v.boite(x, 6, Z1 + 1, x, H, Z1 + 1, P)
    v.boite(42, 0, 30, 45, 0, 37, LINO)
    v.boite(41, 4, 30, 46, 4, 33, "d:beton_banche_dalle[type=top]")
    socle(v, X0, Z0, X1, 29, P, 0, de=M)
    lampes(v, 10, [(12, 12), (19, 12), (33, 12), (40, 12)], eteintes=(2,))
    # obus tombé sur l'angle nord-est : toit crevé, gravats par terre, ferraille
    trou_toit(v, 40, 8, 4, TOLE_G)
    for x, z in ((38, 9), (41, 10), (42, 7), (39, 12)):
        if v.libre(x, 1, z):
            v.pose(x, 1, z, "d:gravats[taille=%s]" % ("moyen" if x % 2 else "petit"))
    hors_jeu(v, X0 + 1, 5, 9, X1 - 1, H + 3, Z1 - 1)
    hors_jeu(v, X0 + 1, 9, Z0 + 1, X1 - 1, H + 3, 8)
    v.usure(X0 - 1, 0, Z0 - 1, X1 + 1, 5, 31, P, BETON_P, 0.06)
    v.entree(1, 12, "west")
    v.entree(43, 35, "south", principale=False)
    v.entree(50, 13, "east", principale=False)


@batiment("silo_ergols", "militaire", (40, 13, 32), niveau=5, zones=("silo",), cave=3, unique=True,
          note="parc à ergols : trois cuves couchées dans un bassin de béton, merlon de terre, station de pompage, une cuve éventrée et sa fuite")
def silo_ergols(v, alea, o):
    v.notes["sol"] = "enterre"
    P, S = BETON, SOMBRE
    # bassin : radier, murs de 2, trois marches pour entrer
    v.boite(4, -1, 5, 26, 0, 24, P)
    v.boite(5, 0, 6, 25, 0, 23, BETON_P)
    v.vide(5, 1, 6, 25, 9, 23)
    v.murs(4, 1, 5, 26, 2, 24, P)
    v.murs(4, -3, 5, 26, -1, 24, P)
    v.vide(26, 1, 21, 26, 2, 22)
    v.vide(9, 1, 24, 10, 2, 24)
    # trois cuves couchées nord-sud sur berceaux ; celle du milieu est ouverte au flanc
    for k, cx in enumerate((7, 15, 23)):
        cuve_couchee(v, 8, 19, 4, cx, "z", frettes=(8, 12, 15, 19), creux=range(9, 19) if k == 1 else ())
        for z in (9, 14, 18):
            v.boite(cx - 1, 1, z, cx + 1, 1, z, P)
        v.pose(cx, 7, 13, S)
        v.boite(cx, 1, 20, cx, 4, 20, "d:gros_tuyau_jaune")
        v.pose(cx, 1, 21, "d:vanne_volant[facing=south]")
    for x, y, z in ((17, 4, 16), (17, 4, 17), (17, 3, 17), (17, 5, 17), (17, 4, 18), (17, 3, 16), (17, 5, 16), (17, 6, 17), (16, 6, 17)):
        v.pose(x, y, z, AIR)
    for x, z in ((18, 16), (18, 17), (19, 17), (18, 18), (19, 18), (19, 16), (20, 17)):
        v.pose(x, 1, z, "d:flaque_toxique")
    for x in range(6, 26):
        if v.lire(x, 1, 23) == 1 and x not in (9, 10):
            v.pose(x, 1, 23, "d:gros_tuyau_jaune")
    # station de pompage à l'est
    plan = ["####==####", "#A.a..E,.#", "#........=", "#........=", "#..p..p..#", "<........#", "#..p..p..#", "#........=", "#N..c.k,.#", "####11####"]
    etage(v, 0, 4, plan, {"A": "armoire_electrique s", "a": "t4_armoire_electrique_ouverte s", "E": "t4_etagere_atelier s", "p": "pompe_industrielle s", "N": "d:armoire_combinaisons n", "c": "t5_kit_decontamination n", "k": "t5_caisse_nrbc n"}, 29, 9, mur=P, sol=BETON_P, vitre="iron_bars",
          porte="d:porte_atelier", portes={"1": "d:porte_atelier s"}, lum=0.6, plafond=P)
    v.boite(28, 5, 8, 39, 5, 19, "d:beton_banche_dalle[type=bottom]")
    v.murs(29, -3, 9, 38, -1, 18, P)
    v.boite(27, 0, 13, 28, 0, 23, LINO)
    v.boite(27, 0, 20, 38, 0, 24, LINO)
    v.boite(26, 0, 21, 26, 0, 22, RAYE_S)
    for x, z, n, f in ((37, 21, "t4_futs", "west"), (35, 23, "t5_reservoir_souple", "north"), (12, 22, "d:combinaison_nrbc", "south"), (20, 21, "t5_caisse_nrbc", "west"), (12, 7, "t4_jerricans", "south"), (30, 21, "d:fut_radioactif", "south")):
        if v.libre(x, 1, z):
            coin(v, x, 1, z, n, f)
    v.boite(33, 5, 13, 33, 8, 13, "d:conduit")
    hors_jeu(v, 4, 3, 5, 26, 9, 24)
    v.entree(28, 22, "south")
    v.entree(9, 25, "south", principale=False)
