"""Site de missiles : un grand puits de 23 de large et sa fusée, trois passerelles en anneau, trois niveaux de salles, le fond noyé au niveau de la mer, la chambre des ogives (carte ROUGE).
Quatre accès : le bâtiment d'entrée (sud), l'escalier du puits à ciel ouvert, la sortie de secours (est), la galerie de vidange qui débouche dans la falaise (nord)."""
import math

from _militaire import *  # noqa: F401,F403
from _militaire import batiment, avec, etage, escalier_u, coin, ventilation, lampes, rail, rampe, garde_corps, sacs, hazard, hors_jeu, alea_choix, porte_salle, disque, butte, B, VEC, OPP  # noqa: F401

CX, CZ = 48, 84                                                      # axe du puits
RA, RI, RE = 8.3, 11.5, 13.5                                         # bord des passerelles, paroi, dehors du tube
A1, A2, A3 = -10, -20, -30                                           # planchers des trois passerelles ; A3 est sous un bloc d'eau
SEC = EAU = -29                                                      # plancher des salles sèches du bas ; dernier bloc d'eau (niveau de la mer)
N, P, S = BETON_N, BETON, SOMBRE
DALLE, MARCHE = "d:tole_larmee_dalle[type=top]", "d:tole_larmee_escalier"
VERT, BLEU = "d:beton_peint_vert", "d:beton_peint_bleu"
VUES = {"silo_missile": [("Du bord du puits", 36.0, 2.62, 73.0, 322, 42), ("Passerelle haute", 40.5, -7.4, 91.0, 222, 12), ("Passerelle du milieu", 55.5, -17.4, 76.0, 42, -6), ("Passerelle noyée", 44.0, -27.6, 92.5, 215, -8),
                         ("Galerie du milieu, vers la fusée", 48.5, -17.4, 112.5, 180, 0), ("Salle de tir", 17.0, -17.4, 90.0, 235, 4), ("Les deux clés", 29.0, -17.4, 84.0, 180, 8), ("Serveurs", 43.6, -17.4, 100.5, 65, 6),
                         ("Archives", 52.6, -17.4, 111.0, 215, 8), ("Archives, l'allée", 73.0, -17.4, 100.5, 45, 8), ("Dortoir", 43.6, -7.4, 106.5, 120, 8), ("Réfectoire", 73.0, -7.4, 100.0, 60, 8),
                         ("Salle des machines", 66.0, -26.4, 93.4, 220, -4), ("Porte des ogives", 32.4, -26.4, 88.0, 105, 2), ("Chambre des ogives", 20.5, -26.4, 90.5, 130, 6), ("Atelier", 56.4, -26.4, 111.4, 130, 6),
                         ("Salle des pompes", 55.5, -26.4, 68.0, 140, 6), ("Galerie de vidange", 50.5, -26.4, 48.0, 170, 4), ("Bouche dans la falaise", 47.0, -25.4, -1.0, 15, 4), ("Hall d'entrée", 43.6, 2.62, 126.6, 200, 4),
                         ("Salle de contrôle", 53.4, 2.62, 109.4, 120, 6)]}


def _r(x, z):
    return math.hypot(x - CX, z - CZ)


def _tube(v):
    """Tube de béton nervuré tous les cinq blocs ; au fond, la fosse pleine d'eau, ceinturée par la passerelle basse en béton."""
    for z in range(CZ - 14, CZ + 15):
        for x in range(CX - 14, CX + 15):
            r = _r(x, z)
            if r > RE:
                continue
            if r > RI:
                for y in range(-45, 0):
                    v.pose(x, y, z, P if y % 5 == 0 else N)
                continue
            v.pose(x, -45, z, P)
            if r > RA:
                v.boite(x, -44, z, x, A3, z, N)
                v.pose(x, A3, z, P)
                v.pose(x, EAU, z, "water")
            else:
                v.boite(x, -44, z, x, EAU, z, "water")
            v.boite(x, EAU + 1, z, x, 4, z, AIR)


def _anneau(v, y):
    for x, z in disque(CX, CZ, RI):
        r = _r(x, z)
        if r > RA:
            v.pose(x, y, z, DALLE)
            if r > 10.7:                                             # corbeau de béton contre la paroi
                v.pose(x, y - 1, z, P)


def _montee(v, xs, z0, vers, y):
    """Escalier droit de dix marches contre la paroi, d'une passerelle à la suivante."""
    dz = VEC[vers][1]
    for i in range(10):
        for x in xs:
            z = z0 + dz * i
            v.pose(x, y + 1 + i, z, "%s[facing=%s%s]" % (MARCHE, vers, ",waterlogged=true" if y + 1 + i <= EAU else ""))
            v.boite(x, y + 2 + i, z, x, y + 5 + i, z, AIR)
    rampe(v, min(xs), y + 1, z0, vers, 10, "west")
    rampe(v, max(xs), y + 1, z0, vers, 10, "east")


def _garde(v, y):
    """Garde-corps tout au bord du vide, sauf devant les marches."""
    for x, z in disque(CX, CZ, RI):
        if v.lire(x, y, z) < 2 or v.lire(x, y + 1, z) != 1 or "escalier" in v.nom_de(x, y, z):
            continue
        c = [f for f, (dx, dz) in VEC.items() if _r(x + dx, z + dz) <= RI and v.lire(x + dx, y, z + dz) == 1 and v.lire(x + dx, y + 1, z + dz) == 1]
        if c:
            garde_corps(v, x, y + 1, z, *c)


def _fusee(v):
    """Fusée de 7 de large et 41 de haut : corps blanc cerclé de sombre, coiffe kaki effilée ; case de guidage ouverte au niveau du milieu."""
    W, K = "d:tole_blanche", "d:carlingue_kaki"
    for y in range(-43, -9):
        e = S if y in (-43, -42, -32, -31, -24, -15, -14) else W
        for x, z in disque(CX, CZ, 3.3):
            v.pose(x, y, z, e)
    rayons = (3.3, 2.9, 2.9, 2.3, 2.3, 1.5, 1.5, 1.0)
    for i, r in enumerate(rayons):
        y, suivant = -9 + i, rayons[i + 1] if i + 1 < len(rayons) else 0
        for x, z in disque(CX, CZ, r):
            bout = [f for f, (a, b) in VEC.items() if math.hypot(x + a - CX, z + b - CZ) > r]
            e = K
            if suivant < r and len(bout) == 1 and i:
                e = "%s_escalier[facing=%s]" % (K, OPP[bout[0]])
            v.pose(x, y, z, e)
    v.pose(CX, -1, CZ, K + "_dalle[type=bottom]")
    # case de guidage : porte au sud, face au bras de service
    for x, z in disque(CX, CZ, 2.3):
        v.pose(x, A2, z, TOLE)
        v.vide(x, A2 + 1, z, x, A2 + 3, z)
        v.pose(x, A2 + 4, z, S)
    v.vide(CX, A2 + 1, CZ + 3, CX, A2 + 2, CZ + 3)
    v.pose(CX, A2, CZ + 3, TOLE)
    v.pose(CX, A2 + 3, CZ, "d:lampe_urgence")


def _couloir(v, x0, z0, x1, z1, y, h=4, sol="d:sol_prison", bas=None, nerv=5):
    """Galerie droite (intérieur donné, coins compris) : murs de béton nervurés, plancher à y."""
    long_x = x1 - x0 > z1 - z0
    for x in range(x0 - 1, x1 + 2):
        for z in range(z0 - 1, z1 + 2):
            k = (x - x0) if long_x else (z - z0)
            e = P if k % nerv == nerv - 1 else N
            dedans = x0 <= x <= x1 and z0 <= z <= z1
            for yy in range(y - 1, y + h + 2):
                if dedans and y < yy <= y + h:
                    continue
                if v.lire(x, yy, z) != 1:
                    v.pose(x, yy, z, sol if dedans and yy == y else (bas or e) if yy == y + 1 and bas else e)
    v.vide(x0, y + 1, z0, x1, y + h, z1)
    for a in range(z0, z1 + 1) if not long_x else range(x0, x1 + 1):   # filets jaunes au sol
        for b in ((x0, x1) if not long_x else (z0, z1)):
            if a % 3:
                v.pose(b if not long_x else a, y, a if not long_x else b, "d:marquage_jaune")


@batiment("silo_missile", "militaire", (104, 18, 138), niveau=5, zones=("silo",), cave=46, unique=True,
          note="site de missiles : puits de 23 de large avec sa fusée, trois passerelles, salle de tir à deux clés, serveurs, archives, dortoir, machines, fond noyé, chambre des ogives (carte ROUGE), quatre accès")
def silo_missile(v, alea, o):
    v.notes["sol"] = "enterre"
    v.notes["puits"] = {"p": [CX, 0, CZ], "rayon": RI}
    _tube(v)
    _niveau_haut(v)
    _niveau_tir(v)
    _niveau_bas(v)
    _galerie(v)
    _secours(v)
    _escalier_entree(v)
    # ------------------------------------------------------------ passerelles, escaliers, fusée
    _anneau(v, A1)
    _anneau(v, A2)
    _fusee(v)
    v.boite(CX - 1, A2, CZ + 4, CX + 1, A2, CZ + 8, DALLE)           # bras de service jusqu'à la case de guidage
    _montee(v, (39, 40), 88, "north", A3)
    _montee(v, (56, 57), 80, "south", A2)
    _montee(v, (39, 40), 88, "north", A1)
    for x, z in disque(CX, CZ, RI):                                  # palier de surface, au nord-ouest
        if _r(x, z) > RA and x <= 43 and 73 <= z <= 78:
            v.pose(x, 0, z, DALLE)
    for y in (A1, A2):
        _garde(v, y)
    _garde(v, 0)
    v.boite(CX - 1, A1, CZ - 8, CX + 1, A1, CZ - 7, DALLE)           # bras du haut, rompu
    v.boite(CX, A1, CZ - 6, CX, A1, CZ - 6, DALLE)
    for z in (CZ - 8, CZ - 7):
        garde_corps(v, CX - 1, A1 + 1, z, "west")
        garde_corps(v, CX + 1, A1 + 1, z, "east")
    for x, z in ((CX - 8, CZ + 8), (CX - 7, CZ + 9), (CX + 8, CZ - 8), (CX + 7, CZ - 9), (CX + 9, CZ - 7)):       # grosses conduites verticales
        v.boite(x, EAU + 1, z, x, -2, z, "d:gros_tuyau_gris")
    for x, z in ((CX + 8, CZ + 8), (CX + 9, CZ + 7)):
        v.boite(x, EAU + 1, z, x, -2, z, "d:gros_tuyau_jaune")
    for y in (A1, A2):                                               # lampes et armoires contre la paroi
        for x, z, f in ((CX, CZ - 11, "south"), (CX - 11, CZ - 2, "east"), (CX + 11, CZ + 3, "west"), (CX - 5, CZ + 10, "north"), (CX + 5, CZ + 10, "north")):
            if v.libre(x, y + 3, z) and v.lire(x - VEC[f][0], y + 3, z - VEC[f][1]) > 1:
                v.pose(x, y + 3, z, "d:projecteur[pose=mur,facing=%s]" % f)
    for x, z, f in ((CX - 7, CZ - 8, "south"), (CX + 11, CZ - 1, "west"), (CX, CZ + 11, "north"), (CX - 11, CZ + 3, "east")):
        if v.libre(x, EAU + 3, z):
            v.pose(x, EAU + 3, z, "d:lampe_rouge_fixe[facing=%s]" % f)
    for x, y, z, n, f in ((CX, A2 + 1, CZ - 2, "t6_boite_noire", "south"), (CX - 2, A2 + 1, CZ, "t5_caisse_fusees", "east"), (CX + 3, A1 + 1, CZ - 10, "t4_caisses_munitions", "south"), (CX - 4, A2 + 1, CZ - 10, "t5_caisse_optiques", "south"),
                          (CX - 3, A1 + 1, CZ - 10, "armoire_electrique", "south"), (CX + 2, A2 + 1, CZ - 11, "armoire_electrique", "south"), (CX + 4, A2 + 1, CZ - 10, "d:pompe_hydraulique", "south")):
        if v.libre(x, y, z):
            coin(v, x, y, z, n, f)
    _surface(v)
    _entree(v)


# ------------------------------------------------------------------------------------------------ niveau 1 : la vie
def _niveau_haut(v):
    D = dict(mur=N, cloison=N, porte="b:door_office", lum=0.45, plafond=N, pas=6, bas=VERT, hbas=2)
    _couloir(v, 46, 98, 50, 114, A1, bas=VERT)
    dortoir = ["++++++++++++++++++++++++",
               "+B.B.B.B.B..C.c.C..H,..+",
               "+,.,.,.,.,.............+",
               "+......................+",
               "+......................+",
               "+..T,..T,..T,..........>",
               "+..x....x..x...........+",
               "+......................+",
               "+D.D.D.D.D...V.V.W.V.p.+",
               "+,.,.,.,.,.............+",
               "+++o++++++++++++++++++++",
               "+L.L.L.L.+S,.E.M,.A..a.+",
               "+........+.............+",
               "+........+.............>",
               "+........+.............+",
               "+d.d..t.t+R...R...P..k.+",
               "+........+,...,........+",
               "++++++++++++++++++++++++"]
    etage(v, A1, 4, dortoir, {"B": "lit_superpose s", "D": "lit_superpose n", "C": "casier_militaire s", "c": "t4_casier_militaire_ouvert s", "H": "etagere_vetements s", "T": "table_cuisine s", "x": "chaise_bois n", "V": "casier_militaire n", "W": "t4_casier_militaire n",
                               "p": "t4_sac_marin n", "L": "lavabo_colonne s; miroir_mural s 2", "d": "douche n", "t": "toilettes n", "S": "soins4_etagere_medicale s", "E": "t3_armoire_pharmacie s" if False else "soins3_armoire_pharmacie s", "M": "bureau_metal s",
                               "A": "pied_perfusion s", "a": "moniteur_medical s", "R": "lit_hopital n", "P": "t4_sac_infirmier n", "k": "soins3_cartons_medicaux_eventres n"}, 22, 98, sol="d:linoleum_vert",
          sols=[(23, 109, 30, 114, "d:carrelage_blanc"), (32, 109, 44, 114, "d:carrelage_blanc")], **D)
    mess = ["++++++++++++++++++++++++",
            "+F.f..b..O,......S,..Y.+",
            "+......................+",
            "+..T,..T,..T,..T,......+",
            "+..x....x..x....x......+",
            "<......................+",
            "+..T,..Z,..T,..T,......+",
            "+..x...,,...x...x......+",
            "+......................+",
            "+kkkkkkk...............+",
            "++ooooo+++o+++++++++++++",
            "+E.Q.U.u...+G,.g,.K,.J.+",
            "+..........+...........+",
            "+..........o...........+",
            "+..........+.N,........+",
            "+R.r.c..C..+.,,..j,..w.+",
            "++++++++++++++++++++++++"]
    etage(v, A1, 4, mess, {"F": "distributeur_snacks s" if False else "t1_distributeur_snacks s", "f": "fontaine_eau s", "b": "bibliotheque s", "O": "tableau_blanc s 2", "S": "canape_use s", "Y": "plante_morte s", "T": "table_cuisine s", "Z": "table_renversee s", "x": "chaise_bois n",
                            "k": "comptoir_accueil n", "E": "cuisine_evier s", "Q": "cuisine_plaques s; cuisine_hotte s 2", "U": "nourriture3_cuisine_meuble_bas s", "u": "cuisine_meuble_casse s", "R": "refrigerateur_ouvert n", "r": "nourriture4_refrigerateur n",
                            "c": "cuisine_meuble_bas n", "C": "t4_norvegiens_cuisine n", "G": "nourriture4_etagere_conserves s", "g": "etagere_conserves s", "K": "nourriture4_etagere_conserves_penchee s", "J": "t4_rations s", "N": "etagere_conserves_tombee s",
                            "j": "etagere_conserves n", "w": "t4_caisse_conserves n"}, 51, 98, sol="d:carrelage_vert", sols=[(52, 99, 73, 107, "d:linoleum_vert")], **D)


# ------------------------------------------------------------------------------------------------ niveau 2 : le tir
def _niveau_tir(v):
    D = dict(mur=N, cloison=N, porte="b:door_office", lum=0.45, plafond=N, pas=6, bas=BLEU, hbas=2)
    _couloir(v, 46, 98, 50, 114, A2, bas=BLEU)
    serveurs = ["+++oo+++++++++++++++++++",
                "+......................+",
                "+..mBmmem.....mBmmmb...+",
                "+..mmBmmm.....memmBm...+",
                "+......................+",
                "+......................>",
                "+..mexmBm.....mmBmmm...+",
                "+..Bmmmmb...t.mmemxm...+",
                "+..........p.,.........+",
                "+......................+",
                "+++o++++++++++++++o+++++",
                "+A.a.X.X..+K,.k..Q,..q.+",
                "+.........+............+",
                "+.........+.n..........+",
                "+X.X.X....+............>",
                "+.........+Z.z..T,.I...+",
                "++++++++++++++++++++++++"]
    etage(v, A2, 4, serveurs, {"m": "d:mur_serveurs s; d:mur_serveurs s 2", "B": "baie_serveurs s", "e": "baie_serveurs_eteinte s", "b": "t5_baie_serveurs_ouverte s", "x": "t6_baie_serveurs s", "t": "t5_baie_serveurs_tombee s", "p": "cables_au_sol s",
                                "A": "armoire_electrique s", "a": "t4_armoire_electrique_ouverte s", "X": "t5_bloc_batteries s" if False else "groupe_electrogene_polaire s" if False else "armoire_electrique s", "K": "console_radar s", "k": "t5_sac_radio s", "Q": "t5_bureau_militaire s",
                                "q": "classeur_metal s", "n": "chaise_bureau n", "Z": "t6_station_satellite n", "z": "t5_caisse_transmissions n", "T": "table_tactique n", "I": "t5_bloc_batteries n"}, 22, 98, sol="d:sol_technique", **D)
    archives = ["+++++++++++++++++oo+++++",
                "+A,a,a,A,a,.........a,.+",
                "+......................+",
                "+......................+",
                "+..a,A,a,L,....b,B,b,..+",
                "+..b,b,B,b,....a,a,l,..+",
                "<......................+",
                "+.....p................+",
                "+..A,a,a,a,....a,L,a,..+",
                "+..b,B,b,b,....b,b,B,..+",
                "+......................+",
                "+.T,........p..........+",
                "+.,,...q..T,...........+",
                "+.........,,....n......+",
                "+M,.k.K......d..D,..w..+",
                "+............,.........+",
                "++++++++++++++++++++++++"]
    etage(v, A2, 4, archives, {"A": "t5_etagere_archives s", "a": "etagere_archives s", "b": "etagere_archives n", "B": "t5_etagere_archives n", "L": "etagere_archives_penchee s", "l": "t6_etagere_archives_penchee s", "p": "papiers_au_sol s", "T": "t5_etagere_archives_tombee s",
                                "q": "t5_cartons_eventres s", "M": "t5_bureau_metal n", "k": "classeur_metal n", "K": "classeur_ouvert n", "d": "classeur_tombe s", "D": "bureau_renverse n", "n": "chaise_bureau_renversee n", "w": "t4_cartons_archives n"}, 51, 98, sol="d:sol_prison", **D)
    # salle de tir, à l'ouest : cinq pupitres face à la grande vitre du puits, les deux postes à clé séparés de huit blocs
    tir = ["++++++++++++++++++",
           "+R,.R,.S,..A.a.C.+",
           "+..............nL+",
           "+...............,+",
           "+................+",
           "+..............nc+",
           "+...............,=",
           "+....T,.T,.....nd=",
           "+...............,=",
           "+..............nc=",
           "+...............,=",
           "+..............nL+",
           "+...............,+",
           "+.O.o....q.......+",
           "+................>",
           "+K.kG,.g.........+",
           "+++++++++++v++++++"]
    tir[0], tir[16] = "+" * 18, "+" * 11 + "v" + "+" * 6
    etage(v, A2, 4, tir, {"R": "console_radar s", "S": "baie_serveurs s" if False else "t5_etagere_militaire s", "A": "armoire_electrique s", "a": "t4_armoire_electrique_ouverte s", "C": "t6_coffre_code s", "L": "t6_pupitre_lancement w", "c": "pupitre_commande w",
                           "d": "t6_pupitre_commande_eteint w", "n": "chaise_bureau e", "T": "t6_table_tactique s", "O": "plante_morte n", "o": "tableau_blanc n 2" if False else "chaise_bureau_renversee n", "q": "papiers_au_sol s", "K": "t6_armoire_cles n", "k": "classeur_metal n",
                           "G": "t5_bureau_militaire n", "g": "t5_classeur_ouvert n"}, 15, 76, sol="d:sol_technique", vitre="d:verriere", **{**D, "porte": "b:door_bunker"})
    v.boite(15, A2 + 2, 80, 15, A2 + 3, 88, "d:panneau_synoptique")
    for z in (80, 84, 88):
        v.pose(15, A2 + 2, z, "d:panneau_cadrans")
    for z in (78, 87):                                               # cases rayées devant les deux clés
        v.boite(30, A2, z, 30, A2, z + 1, "magenta_concrete")
    v.boite(33, A2, 82, 38, A2 + 4, 86, N)                           # embrasure de la vitre, dans l'épaisseur du béton
    for z in range(82, 87):
        for x in range(33, 39):
            if _r(x, z) > RI:
                v.boite(x, A2 + 2, z, x, A2 + 3, z, AIR)
            else:
                v.boite(x, A2, z, x, A2 + 4, z, AIR)
    # porte blindée vers la passerelle
    for x in range(32, 40):
        for z in (89, 90, 91, 92):
            for y in range(A2 - 1, A2 + 5):
                if _r(x, z) > RI:
                    v.pose(x, y, z, N)
    v.boite(32, A2, 90, 38, A2, 91, "magenta_concrete")
    for x in range(32, 40):
        for z in (90, 91):
            v.vide(x, A2 + 1, z, x, A2 + 3, z)
    # sas entre la salle de tir et les serveurs
    _couloir(v, 25, 93, 27, 97, A2, h=3, bas=BLEU, nerv=3)
    # couloir est, au-dessus de la salle des machines (posé après elle : voir _niveau_bas)


# ------------------------------------------------------------------------------------------------ niveau 3 : les machines, l'eau, les ogives
def _niveau_bas(v):
    D = dict(mur=N, cloison=N, porte="b:door_bunker", lum=0.4, plafond=N, pas=6)
    # salle des machines : 8 de haut, mezzanine au sud
    v.piece(64, SEC, 73, 87, A2, 95, mur=N, sol="d:sol_prison", plafond=N)
    v.boite(64, SEC - 1, 73, 87, SEC - 1, 95, P)
    for x in (70, 76, 82):                                           # poteaux engagés et poutres
        for z in (73, 95):
            v.boite(x, SEC, z, x, A2, z, P)
        v.boite(x, A2 - 1, 74, x, A2 - 1, 94, P)
    for x in (68, 78):                                               # deux groupes : massif, moteur au bout, alternateur cylindrique, échappement
        v.boite(x - 1, SEC, 76, x + 4, SEC, 86, "d:marquage_jaune")
        v.boite(x, SEC, 77, x + 3, SEC, 85, P)
        v.boite(x, SEC + 1, 78, x + 3, SEC + 1, 84, S)
        v.boite(x, SEC + 2, 78, x + 3, SEC + 3, 84, "d:carlingue_grise")
        for z in range(78, 85):
            v.pose(x, SEC + 3, z, "d:carlingue_grise_escalier[facing=east]")
            v.pose(x + 3, SEC + 3, z, "d:carlingue_grise_escalier[facing=west]")
        for z in (78, 81, 84):
            v.boite(x + 1, SEC + 3, z, x + 2, SEC + 3, z, S)
        v.boite(x + 1, SEC + 4, 79, x + 1, A2 - 2, 79, "d:gros_tuyau_gris")
        coin(v, x + 1, SEC + 1, 85, "moteur_diesel", "south")
        coin(v, x + 1, SEC + 1, 77, "pompe_industrielle", "north")
    v.boite(65, A2 - 2, 79, 86, A2 - 2, 79, "d:gros_tuyau_gris")
    v.boite(65, A2 - 3, 74, 86, A2 - 3, 74, "d:gros_tuyau_jaune")
    y = SEC + 4                                                      # mezzanine
    v.boite(67, y, 91, 86, y, 94, TOLE)
    rail(v, 67, 91, 84, 91, y + 1, "north")
    for i in range(4):
        v.boite(66 + 0, SEC + 1, 90, 66, SEC + 1, 90, AIR)
        v.pose(86, SEC + 1 + i, 87 + i, "%s[facing=south]" % MARCHE)
        v.pose(85, SEC + 1 + i, 87 + i, "%s[facing=south]" % MARCHE)
    rampe(v, 85, SEC + 1, 87, "south", 4, "west")
    for i in range(3):
        v.pose(66, SEC + 1 + i, 92, AIR)
    for i in range(4):                                               # échelle de meunier à l'ouest : marches le long du mur
        for z in (93, 94):
            v.pose(70 - 0 if False else 64 + 1 + i if False else 65, SEC + 1, z, AIR) if False else None
    for x in (72, 79):
        v.boite(x, SEC + 1, 91, x, y - 1, 91, "d:tole_larmee_mur")
    for x, z, n, f in ((68, 94, "armoire_electrique", "north"), (69, 94, "t4_armoire_electrique_ouverte", "north"), (70, 94, "armoire_electrique", "north"), (72, 94, "t4_pupitre_commande_eteint", "north"), (76, 94, "t5_bloc_batteries", "north"), (78, 94, "armoire_electrique", "north"),
                       (80, 94, "t4_bobine_cable", "north")):
        coin(v, x, y + 1, z, n, f)
    for x, z, n, f in ((65, 74, "cuve_inox", "south"), (73, 74, "t4_etagere_atelier", "south"), (83, 74, "t4_futs", "south"), (74, 94, "t4_etabli_outils", "north"), (77, 94, "t4_etagere_atelier_penchee", "north"), (80, 94, "etagere_atelier", "north"), (67, 94, "t5_groupe_electrogene", "north"),
                       (75, 81, "t2_servante", "west"), (86, 77, "d:vanne_volant", "west"), (65, 78, "d:extincteur_mural", "east"), (86, 79, "touret_cable", "west")):
        coin(v, x, SEC + 1, z, n, f)
    lampes(v, A2 - 1, [(73, 77), (73, 83), (79, 88), (67, 88), (85, 83)], eteintes=(1,))
    # passage du puits : seuil au sec, une marche dans l'eau
    v.boite(60, SEC - 1, 82, 63, SEC + 4, 86, N)
    v.boite(59, SEC, 83, 64, SEC, 85, "magenta_concrete")
    for x in range(59, 65):
        v.vide(x, SEC + 1, 83, x, SEC + 3, 85)
    v.boite(59, A3, 83, 59, A3, 85, P)
    v.boite(59, EAU, 83, 59, EAU, 85, "d:beton_banche_escalier[facing=east,waterlogged=true]")
    # niveau 2, au-dessus des machines : couloir vers l'escalier de secours, transformateurs au nord, repos des mécaniciens au sud
    haut = ["++++++++++++++++++++++++",
            "+U,..U,..#A.a.A.#R,..r.+".replace("#", "+"),
            "+,,..,,..+......+......+",
            "+........+......+......+",
            "+........+......+......+",
            "+........o......o......+",
            "+........+......+......+",
            "+...j....+....e.+.n....+",
            "+++o+++++++v++++++++v+++",
            "o......................+",
            "o......................>",
            "o......................+",
            "+++++v++++++++++++oo++++",
            "+B..B..T,...V.v.+......+",
            "+,..,.......... +......+".replace(" ", "."),
            "+..........x....+......+",
            "+..............S+......+",
            "+...............+......+",
            "+C.c.G,......p..+M,.k.K+",
            "++++oo++++++++++++++++++"]
    haut[12] = "+++++v+++++++++++oo+++++"
    haut[8] = "+++o+++++++v+++++++v++++"
    haut[19] = "++++oo++++++++++++++++++"
    etage(v, A2, 4, haut, {"U": "transformateur s", "A": "armoire_electrique s", "a": "t4_armoire_electrique_ouverte s", "R": "t5_etagere_militaire s", "r": "t5_armoire_fusils_ouverte s", "j": "t4_jerricans n", "e": "t3_extincteur_chariot n", "n": "chaise_bureau_renversee n",
                            "B": "lit_superpose s", "T": "table_cuisine s", "x": "chaise_bois n", "V": "casier_militaire s", "v": "t4_casier_militaire_ouvert s" if False else None, "S": "t4_sac_a_dos w", "C": "canape_use n" if False else "casier_militaire n", "c": "t4_casier_militaire n",
                            "G": "canape_use n", "p": "poubelle_bureau n", "M": "t5_bureau_militaire n", "k": "classeur_metal n", "K": "t5_caisse_transmissions n"} if False else
          {"U": "transformateur s", "A": "armoire_electrique s", "a": "t4_armoire_electrique_ouverte s", "R": "t5_etagere_militaire s", "r": "t5_armoire_fusils_ouverte s", "j": "t4_jerricans n", "e": "t3_extincteur_chariot n", "n": "chaise_bureau_renversee n",
           "B": "lit_superpose s", "T": "table_cuisine s", "x": "chaise_bois n", "V": "casier_militaire s", "S": "t4_sac_a_dos w", "C": "casier_militaire n", "c": "t4_casier_militaire n", "G": "canape_use n", "p": "poubelle_bureau n", "M": "t5_bureau_militaire n", "k": "classeur_metal n",
           "K": "t5_caisse_transmissions n"}, 64, 74, mur=N, cloison=N, bas=BLEU, hbas=2, porte="b:door_office", portes={">": "b:door_bunker e"}, lum=0.45, plafond=N, sol="d:sol_prison", pas=6)
