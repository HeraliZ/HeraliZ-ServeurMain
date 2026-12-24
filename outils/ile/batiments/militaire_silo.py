"""Site de missiles : un grand puits de 23 de large et sa fusée, trois passerelles en anneau, trois niveaux de salles, le fond noyé au niveau de la mer, la chambre des ogives (carte ROUGE).
Quatre accès : le bâtiment d'entrée (sud), l'escalier du puits à ciel ouvert, la sortie de secours (est), la galerie de vidange qui débouche dans la falaise (nord)."""
import math

from _militaire import *  # noqa: F401,F403
from _militaire import batiment, avec, etage, escalier_u, coin, ventilation, lampes, rail, rampe, garde_corps, sacs, hazard, porte_salle, disque, butte, nervures, B, VEC, OPP  # noqa: F401

CX, CZ = 48, 84                                                      # axe du puits
RA, RI, RE = 8.3, 11.5, 13.5                                         # bord des passerelles, paroi, dehors du tube
A1, A2, A3 = -10, -20, -30                                           # planchers des trois passerelles ; A3 est sous un bloc d'eau
SEC = EAU = -29                                                      # plancher des salles sèches du bas ; dernier bloc d'eau (niveau de la mer)
N, P, S = BETON_N, BETON, SOMBRE
DALLE, MARCHE, PALIER = "d:tole_larmee_dalle[type=top]", "d:tole_larmee_escalier", LINO
VERT, BLEU, RAYE = "d:beton_peint_vert", "d:beton_peint_bleu", "magenta_concrete"
VUES = {"silo_missile": [("Du bord du puits", 36.0, 2.62, 73.0, 322, 42), ("Passerelle haute", 40.5, -7.4, 91.0, 222, 12), ("Passerelle du milieu", 55.5, -17.4, 76.0, 42, -6), ("Passerelle noyée", 44.0, -27.6, 92.5, 215, -8),
                         ("Galerie du milieu, vers la fusée", 48.5, -17.4, 112.5, 180, 0), ("Salle de tir", 22.6, -17.4, 90.4, 222, 4), ("Le grand tableau", 30.6, -17.4, 80.6, 60, 2), ("Serveurs", 43.6, -17.4, 100.5, 65, 6),
                         ("Archives", 52.6, -17.4, 111.0, 215, 8), ("Archives, l'allée", 73.0, -17.4, 100.5, 45, 8), ("Dortoir", 42.5, -7.4, 105.5, 100, 6), ("Réfectoire", 73.0, -7.4, 100.0, 60, 8),
                         ("Salle des machines", 85.6, -26.4, 75.4, 55, 0), ("Porte des ogives", 32.4, -26.4, 88.0, 105, 2), ("Chambre des ogives", 20.4, -26.4, 88.4, 115, 6), ("Atelier", 56.4, -26.4, 111.4, 130, 6),
                         ("Salle des pompes", 55.5, -26.4, 68.0, 140, 6), ("Galerie de vidange", 50.5, -26.4, 48.0, 170, 4), ("Bouche dans la falaise", 49.0, -25.4, -1.0, 25, 4), ("Hall d'entrée", 43.6, 2.62, 126.6, 200, 4),
                         ("Salle de contrôle", 53.4, 2.62, 109.4, 120, 6)]}


def _r(x, z):
    return math.hypot(x - CX, z - CZ)


# ------------------------------------------------------------------------------------------------ le puits
def _tube(v):
    """Tube de béton nervuré tous les cinq blocs ; au fond, la fosse pleine d'eau, ceinturée par la passerelle basse en béton."""
    for x, z in disque(CX, CZ, RE):
        r = _r(x, z)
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
            v.boite(x, y + 2 + i, z, x, y + 5 + i, z, AIR)
            v.pose(x, y + 1 + i, z, "%s[facing=%s,waterlogged=%s]" % (MARCHE, vers, "true" if y + 1 + i <= EAU else "false"))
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
    """Fusée de 7 de large et 43 de haut : corps de tôle claire cerclé de sombre, coiffe grise effilée ; case de guidage ouverte au niveau du milieu."""
    W, K = "d:panneau_carlingue", "d:carlingue_grise"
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


def _passerelles(v):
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
    for y in (A1, A2, 0):
        _garde(v, y)
    v.boite(CX - 1, A1, CZ - 8, CX + 1, A1, CZ - 7, DALLE)           # bras du haut, rompu
    v.pose(CX, A1, CZ - 6, DALLE)
    for z in (CZ - 8, CZ - 7):
        garde_corps(v, CX - 1, A1 + 1, z, "west")
        garde_corps(v, CX + 1, A1 + 1, z, "east")
    for x in (CX - 1, CX, CX + 1):
        v.pose(x, A1 + 1, CZ - 9, AIR)
    for x, z, e in ((CX - 8, CZ + 8, "gris"), (CX - 7, CZ + 9, "gris"), (CX + 8, CZ - 8, "gris"), (CX + 7, CZ - 9, "gris"), (CX + 8, CZ + 8, "jaune"), (CX + 7, CZ + 9, "jaune")):       # conduites verticales
        v.boite(x, EAU + 1, z, x, -2, z, "d:gros_tuyau_" + e)
    for y in (A1, A2):                                               # projecteurs contre la paroi
        for x, z, f in ((CX, CZ - 11, "south"), (CX - 11, CZ - 1, "east"), (CX + 11, CZ + 3, "west"), (CX - 4, CZ + 10, "north"), (CX + 4, CZ + 10, "north")):
            if v.libre(x, y + 4, z) and v.lire(x - VEC[f][0], y + 4, z - VEC[f][1]) > 1:
                v.pose(x, y + 4, z, "d:projecteur[pose=mur,facing=%s]" % f)
    for x, z, f in ((CX - 6, CZ - 9, "south"), (CX + 11, CZ - 2, "west"), (CX + 2, CZ + 11, "north"), (CX - 11, CZ + 3, "east")):
        if v.libre(x, EAU + 4, z) and v.lire(x - VEC[f][0], EAU + 4, z - VEC[f][1]) > 1:
            v.pose(x, EAU + 4, z, "d:projecteur[pose=mur,facing=%s]" % f)
    for x, y, z, n, f in ((CX, A2 + 1, CZ - 2, "t6_boite_noire", "south"), (CX - 2, A2 + 1, CZ, "t5_caisse_fusees", "east"), (CX + 3, A1 + 1, CZ - 10, "t4_caisses_munitions", "south"), (CX - 4, A2 + 1, CZ - 10, "t5_caisse_optiques", "south"),
                          (CX - 3, A1 + 1, CZ - 10, "armoire_electrique", "south"), (CX + 2, A2 + 1, CZ - 11, "armoire_electrique", "south"), (CX + 4, A2 + 1, CZ - 10, "d:pompe_hydraulique", "south")):
        if v.libre(x, y, z):
            coin(v, x, y, z, n, f)


# ------------------------------------------------------------------------------------------------ circulations
def _couloir(v, x0, z0, x1, z1, y, h=4, sol="d:sol_prison", bas=None, nerv=5, filets=True, eteintes=()):
    """Galerie droite (intérieur donné, coins compris) : murs de béton nervurés, plancher à y, une réglette tous les six blocs. Ce qui est déjà ouvert le reste."""
    est_ouest = x1 - x0 > z1 - z0
    for x in range(x0 - 1, x1 + 2):
        for z in range(z0 - 1, z1 + 2):
            dedans = x0 <= x <= x1 and z0 <= z <= z1
            e = P if ((x - x0) if est_ouest else (z - z0)) % nerv == nerv - 1 else N
            for yy in range(y - 1, y + h + 2):
                if v.lire(x, yy, z) != 1:
                    v.pose(x, yy, z, sol if dedans and yy == y else bas if bas and y < yy <= y + 2 else e)
    v.vide(x0, y + 1, z0, x1, y + h, z1)
    a0, a1 = (x0, x1) if est_ouest else (z0, z1)
    for i, a in enumerate(range(a0 + min(3, (a1 - a0) // 2), a1 + 1, 6)):
        x, z = (a, (z0 + z1) // 2) if est_ouest else ((x0 + x1) // 2, a)
        v.pose(x, y + h, z, "d:neon_plafonnier%s[facing=%s]" % ("_eteint" if i in eteintes else "", "south" if est_ouest else "east"))
    if filets:
        bords = [(x, z) for x in range(x0, x1 + 1) for z in (z0, z1)] if est_ouest else [(x, z) for z in range(z0, z1 + 1) for x in (x0, x1)]
        for x, z in bords:
            if (x + z) % 4:
                v.pose(x, y, z, "d:marquage_jaune")


def _percer(v, x0, z0, x1, z1, y, h=3, sol=RAYE):
    """Passage dans l'épaisseur du béton, seuil rayé."""
    v.boite(x0, y, z0, x1, y, z1, sol)
    v.vide(x0, y + 1, z0, x1, y + h, z1)


def _escaliers(v, x, z, vers, ys, haut):
    """Cage d'escalier en U sur plusieurs niveaux : (x, z) première marche à gauche de celui qui monte ; ys : planchers, haut : dernier plancher."""
    from volume import DROITE
    dx, dz = VEC[vers]
    rx, rz = VEC[DROITE[vers]]
    for y, y1 in zip(ys, list(ys[1:]) + [haut]):
        escalier_u(v, x, y, z, y1 - y, vers=vers, l=2, bloc="stone_stairs", dalle=PALIER, noyau=P, garde=None)
        for i in range(5):                                           # plancher sous la volée suivante
            for j in (0, 1):
                v.pose(x + dx * i + rx * j, y1, z + dz * i + rz * j, PALIER)
        for h in (4, 9):                                             # un projecteur au mur du palier de retour, un autre en haut de la volée
            v.pose(x + dx * 6 + rx * 2, y + h + 1, z + dz * 6 + rz * 2, "d:projecteur[pose=mur,facing=%s]" % OPP[vers])


def _escalier_entree(v):
    """Grand escalier du bâtiment d'entrée : de la surface aux niveaux 1 et 2, dans l'axe du puits."""
    v.boite(45, A2 - 1, 115, 51, -1, 122, N)
    v.vide(46, A2 + 1, 115, 50, -1, 121)
    v.boite(46, A2, 115, 50, A2, 121, PALIER)
    _escaliers(v, 50, 115, "south", (A2, A1), 0)
    for y in (A1, A2):
        v.boite(46, y, 112, 50, y, 114, PALIER)
        _percer(v, 47, 95, 49, 97, y)
        for x in range(47, 50):
            v.pose(x, y, 95, DALLE)
        v.boite(45, y + 1, 97, 46, y + 4, 97, P)
        v.boite(50, y + 1, 97, 51, y + 4, 97, P)


def _secours(v):
    """Escalier de secours, à l'est : du bas (machines) à la surface ; palier au niveau 2, abri au niveau 1."""
    v.boite(88, SEC - 1, 81, 99, -1, 87, N)
    v.vide(89, SEC + 1, 82, 98, -1, 86)
    v.boite(89, SEC, 82, 98, SEC, 86, PALIER)
    _escaliers(v, 92, 82, "east", (SEC, A2, A1), 0)
    for y in (A2, A1):
        v.boite(89, y, 82, 91, y, 86, PALIER)
        rail(v, 91, 84, 91, 84, y + 1, "east")
    for y in (SEC, A2, A1):                                          # un projecteur au mur de chaque palier
        v.pose(89, y + 5, 82, "d:projecteur[pose=mur,facing=east]")
    v.porte(88, SEC + 1, 84, "b:door_bunker", "west")
    v.pose(88, SEC, 84, RAYE)
    v.vide(87, SEC + 1, 84, 87, SEC + 2, 84)
    v.pose(87, SEC, 84, RAYE)
    v.vide(88, A2 + 1, 84, 88, A2 + 2, 84)
    v.pose(88, A2, 84, RAYE)
    # abri de survie, au niveau 1
    abri = ["++++++++++++",
            "+B.B...G,.g+",
            "+,.,.......+",
            "+..........+",
            "+...T,.....+",
            "+...x......+",
            "+.........r+",
            "+c.........+",
            "++++v+++++++"]
    etage(v, A1, 3, abri, {"B": "lit_superpose s", "G": "nourriture4_etagere_conserves s", "g": "sac_frappe s", "T": "table_cuisine s", "x": "chaise_bois_renversee n", "r": "t4_poste_radio w", "c": "t4_cantine_ouverte e"},
          88, 73, mur=N, cloison=N, bas=VERT, hbas=2, porte="b:door_bunker", portes={"v": "b:door_bunker n"}, sol="d:sol_prison", plafond=N, lum=0.3, pas=5)
    v.vide(92, A1 + 1, 81, 92, A1 + 2, 81)


# ------------------------------------------------------------------------------------------------ niveau 1 : la vie
def _niveau_haut(v):
    D = dict(mur=N, cloison=N, porte="b:door_office", lum=0.45, plafond=N, pas=6, bas=VERT, hbas=2)
    _couloir(v, 46, 98, 50, 114, A1, bas=VERT)
    dortoir = ["++++++++++++++++++++++++",
               "+B.CB+B.cB+B.CB+B.CB+H,+",
               "+,..,+,..,+,..,+,..,+..+",
               "+....+....+....+....+..+",
               "+......................+",
               "+..T,.....T,......T,...>",
               "+..x.......x......x....+",
               "+......................+",
               "+D..D+D..D+D..D+.......+",
               "+,.V,+,.W,+,V.,+..p....+",
               "+++++++o++++++++++++++++",
               "+L.L.L...+S,.E.M,.A..a.+",
               "+........+.............+",
               "+........+.............>",
               "+........+.............+",
               "+d.d..t.t+R...R...P..k.+",
               "+........+,...,........+",
               "++++++++++++++++++++++++"]
    etage(v, A1, 4, dortoir, {"B": "lit_superpose s", "D": "lit_superpose n", "C": "casier_militaire s", "c": "t4_casier_militaire_ouvert s", "H": "etagere_vetements s", "T": "table_cuisine s", "x": "chaise_bois n", "V": "casier_militaire n", "W": "t4_casier_militaire n",
                               "p": "t4_sac_marin n", "L": "lavabo_colonne s; miroir_mural s 2", "d": "douche n", "t": "toilettes n", "S": "soins4_etagere_medicale s", "E": "armoire_pharmacie s", "M": "bureau_metal s",
                               "A": "pied_perfusion s", "a": "moniteur_medical s", "R": "lit_hopital n", "P": "t4_sac_infirmier n", "k": "soins3_cartons_medicaux_eventres n"}, 22, 98, sol="d:linoleum_vert",
          sols=[(23, 109, 30, 114, "d:carrelage_blanc"), (32, 109, 44, 114, "d:carrelage_blanc")], **D)
    mess = ["++++++++++++++++++++++++",
            "+F.f..b..O,......S,..Y.+",
            "+......................+",
            "+..T..T....T..T........+",
            "+......................+",
            "<.........p............+",
            "+......................+",
            "+..T...Z,..T..T........+",
            "+.....p..x.............+",
            "+kkkkkkk...............+",
            "++ooooo+++o+++++++++++++",
            "+E.Q.U.u...+G,.g,.K,.J.+",
            "+..........+...........+",
            "+..........o...........+",
            "+..........+.N,........+",
            "+R.r.c..C..+.,,..j,..w.+",
            "++++++++++++++++++++++++"]
    etage(v, A1, 4, mess, {"F": "t1_distributeur_snacks s", "f": "fontaine_eau s", "b": "bibliotheque s", "O": "tableau_blanc s 2", "S": "canape_use s", "Y": "plante_morte s", "T": "banc_cantine_fixe s", "Z": "table_renversee s", "x": "chaise_bois_renversee n", "p": "plateau_repas_renverse e",
                            "k": "comptoir_accueil n", "E": "cuisine_evier s", "Q": "cuisine_plaques s; cuisine_hotte s 2", "U": "nourriture3_cuisine_meuble_bas s", "u": "cuisine_meuble_casse s", "R": "refrigerateur_ouvert n", "r": "nourriture4_refrigerateur n",
                            "c": "cuisine_meuble_bas n", "C": "cuisine_meuble_bas n", "G": "nourriture4_etagere_conserves s", "g": "etagere_conserves s", "K": "nourriture4_etagere_conserves_penchee s", "J": "t4_rations s", "N": "etagere_conserves_tombee s",
                            "j": "etagere_conserves n", "w": "cartons_archives n"}, 51, 98, sol="d:carrelage_vert", sols=[(52, 99, 73, 107, "d:linoleum_vert")], **D)
    nervures(v, 23, 99, 44, 107, A1, 4, 5)
    nervures(v, 52, 99, 73, 106, A1, 4, 6)
    lampes(v, A1 + 4, [(33, 112), (40, 112), (54, 101)])
    for x in (57, 65):                                               # deux poteaux au milieu du réfectoire
        v.boite(x, A1 + 1, 103, x, A1 + 4, 103, P)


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
                "+..memmBm.....mmBmmm...+",
                "+..Bmmmmb...t.mmemxm...+",
                "+..........p.,.........+",
                "+......................+",
                "+++++++++o+++++o++++++++",
                "+A.a.A.A..+K,.k..Q,..q.+",
                "+.........+............+",
                "+.........+.n..........+",
                "+X.A.A....+............>",
                "+.........+Z.z..T,.I...+",
                "++++++++++++++++++++++++"]
    etage(v, A2, 4, serveurs, {"m": "d:mur_serveurs s; d:mur_serveurs s 2; chemin_cables e 3", "B": "baie_serveurs s", "e": "baie_serveurs_eteinte s", "b": "t5_baie_serveurs_ouverte s", "x": "t6_baie_serveurs s", "t": "t5_baie_serveurs_tombee s", "p": "cables_au_sol s",
                                "A": "armoire_electrique s", "a": "armoire_electrique_ouverte s", "X": "t5_bloc_batteries s", "K": "console_radar s", "k": "d:radio_militaire s", "Q": "t5_bureau_militaire s",
                                "q": "classeur_metal s", "n": "chaise_bureau n", "Z": "t6_station_satellite n", "z": "t5_caisse_transmissions n", "T": "table_tactique n", "I": "plante_morte n"}, 22, 98, sol="d:sol_technique", **D)
    archives = ["+++++++++++++++++oo+++++",
                "+a,a,a,A,a,.........a,.+",
                "+......................+",
                "+......................+",
                "+..a,A,a,L,....b,B,b,..+",
                "+..b,b,b,b,....a,a,l,..+",
                "<......................+",
                "+.....p................+",
                "+..a,a,a,a,....a,L,a,..+",
                "+..b,B,b,b,....b,b,b,..+",
                "+......................+",
                "+.T,........p..........+",
                "+.,,...q..T,...........+",
                "+.........,,....n......+",
                "+M,.k.K......d..D,..w..+",
                "+............,.........+",
                "++++++++++++++++++++++++"]
    etage(v, A2, 4, archives, {"A": "t5_etagere_archives s", "a": "etagere_archives s", "b": "etagere_archives n", "B": "t5_etagere_archives n", "L": "etagere_archives_penchee s", "l": "t6_etagere_archives_penchee s", "p": "papiers_au_sol s", "T": "t5_etagere_archives_tombee s",
                                "q": "t5_cartons_eventres s", "M": "t5_bureau_metal n", "k": "classeur_metal n", "K": "classeur_ouvert n", "d": "classeur_tombe s", "D": "bureau_renverse n", "n": "chaise_bureau_renversee n", "w": "cartons_archives n"}, 51, 98, sol="d:sol_prison", **D)
    nervures(v, 23, 99, 44, 107, A2, 4, 6)
    nervures(v, 52, 99, 73, 113, A2, 4, 6)
    # salle de tir, à l'ouest : cinq pupitres face à la grande vitre du puits, les deux postes à clé séparés de huit blocs
    tir = ["++++++++++++++++++",
           "+A.a.X+R,.R,..S,.+",
           "+.....+........nL+",
           "+.....+.........,+",
           "+.....o..........+",
           "+.....+..nM....nc+",
           "+.....+...,.....,=",
           "+++++++........nd=",
           "+K.C..+...T,....,=",
           "+.....+........nc=",
           "+.....+..nN.....,=",
           "+..n..+...,....nL+",
           "+.G,..o.........,+",
           "+.....+..........+",
           "+g....+.q........>",
           "+Pp...+.....r,.e.+",
           "+++++++++++v++++++"]
    etage(v, A2, 4, tir, {"R": "console_radar s", "S": "t5_etagere_militaire s", "A": "armoire_electrique s", "a": "armoire_electrique_ouverte s", "X": "t5_bloc_batteries s", "C": "t6_coffre_code s", "L": "t6_pupitre_lancement w", "c": "pupitre_commande w",
                           "d": "t6_pupitre_commande_eteint w", "M": "t5_pupitre_commande w", "N": "pupitre_commande_eteint w", "n": "chaise_bureau e", "T": "t6_table_tactique s", "e": "chaise_bureau_renversee n", "q": "papiers_au_sol s", "K": "t6_armoire_cles s",
                           "g": "classeur_metal e", "G": "t5_bureau_militaire s", "P": "classeur_ouvert n", "p": "cartons_archives n", "r": "bureau_militaire_renverse n"}, 15, 76, sol="d:sol_technique", vitre="d:verriere", **{**D, "porte": "b:door_bunker"})
    nervures(v, 22, 77, 31, 91, A2, 4, 5, "x")
    v.boite(21, A2 + 2, 81, 21, A2 + 3, 87, "d:panneau_synoptique")  # grand tableau mural, face à la vitre
    for z in (81, 84, 87):
        v.pose(21, A2 + 2, z, "d:panneau_cadrans")
    for z in (78, 87):                                               # cases rayées devant les deux clés
        v.boite(30, A2, z, 30, A2, z + 1, RAYE)
    for x in range(33, 40):                                          # massif de béton entre la salle et le puits : embrasure de la vitre, porte blindée
        for z in range(76, 93):
            if _r(x, z) > RI:
                for y in range(A2 - 1, A2 + 6):
                    v.pose(x, y, z, N)
                if 82 <= z <= 86:
                    v.vide(x, A2 + 2, z, x, A2 + 3, z)
    for x in range(32, 40):
        for z in (90, 91):
            if _r(x, z) > RI:
                _percer(v, x, z, x, z, A2)
    v.porte(33, A2 + 1, 90, "b:door_bunker", "east")
    v.boite(33, A2 + 1, 91, 33, A2 + 3, 91, N)
    v.pose(33, A2 + 3, 90, N)
    v.boite(32, A2 + 1, 91, 32, A2 + 3, 91, N)
    _couloir(v, 25, 93, 27, 97, A2, h=3, bas=BLEU, nerv=3)           # sas entre la salle de tir et les serveurs


# ------------------------------------------------------------------------------------------------ niveau 3 : les machines, l'eau, les ogives
def _machines(v):
    """Salle des machines de 8 de haut, mezzanine au sud avec deux escaliers ; par-dessus, au niveau 2, le couloir de l'escalier de secours et ses trois pièces."""
    v.piece(64, SEC, 73, 87, A2, 95, mur=N, sol="d:sol_prison", plafond=N)
    v.boite(64, SEC - 1, 73, 87, SEC - 1, 95, P)
    for x in (70, 76, 82):                                           # poteaux engagés et poutres
        for z in (73, 95):
            v.boite(x, SEC, z, x, A2, z, P)
        v.boite(x, A2 - 1, 74, x, A2 - 1, 94, P)
    for x in (68, 78):                                               # deux groupes : massif, moteur au bout, alternateur, échappement
        v.boite(x - 1, SEC, 76, x + 4, SEC, 86, "d:marquage_jaune")
        v.boite(x, SEC, 77, x + 3, SEC, 85, P)
        v.boite(x, SEC + 1, 78, x + 3, SEC + 1, 84, S)
        v.boite(x, SEC + 2, 78, x + 3, SEC + 2, 84, "d:carlingue_grise")
        for z in range(78, 85):
            e = S if z in (78, 81, 84) else "d:carlingue_grise"
            v.boite(x + 1, SEC + 3, z, x + 2, SEC + 3, z, e)
            v.pose(x, SEC + 3, z, "d:carlingue_grise_escalier[facing=east]")
            v.pose(x + 3, SEC + 3, z, "d:carlingue_grise_escalier[facing=west]")
            if e == S:                                               # frettes
                for q in (x, x + 3):
                    v.pose(q, SEC + 2, z, S)
        for q in (x, x + 3):                                         # ouïes et cadrans sur les flancs
            for z in (80, 82):
                v.pose(q, SEC + 2, z, "d:panneau_cadrans" if z == 82 else S)
        v.boite(x + 1, SEC + 4, 80, x + 1, A2 - 3, 80, "d:gros_tuyau_gris")
        coin(v, x + 1, SEC + 1, 85, "moteur_diesel", "south")
        coin(v, x + 1, SEC + 1, 77, "pompe_industrielle", "north")
    v.boite(65, A2 - 2, 80, 86, A2 - 2, 80, "d:gros_tuyau_gris")
    v.boite(65, A2 - 3, 74, 86, A2 - 3, 74, "d:gros_tuyau_jaune")
    y = SEC + 4                                                      # mezzanine et ses deux escaliers
    v.boite(65, y, 91, 86, y, 94, TOLE)
    for a, b in ((67, 68), (71, 78), (81, 84)):
        rail(v, a, 91, b, 91, y + 1, "north")
    for x in (69, 79):                                               # passerelles d'entretien : de la mezzanine au dos des groupes
        v.boite(x, SEC + 3, 85, x + 1, SEC + 3, 90, DALLE)
        rail(v, x, 85, x, 90, y, "west")
        rail(v, x + 1, 85, x + 1, 90, y, "east")
    for xs, a, b in (((65, 66), 66, "east"), ((85, 86), 85, "west")):
        for i in range(4):
            for x in xs:
                v.pose(x, SEC + 1 + i, 87 + i, "%s[facing=south]" % MARCHE)
        rampe(v, a, SEC + 1, 87, "south", 4, b)
    for x in (72, 79):
        v.boite(x, SEC + 1, 91, x, y - 1, 91, "d:tole_larmee_mur")
    for x, z, n in ((68, 94, "armoire_electrique"), (69, 94, "armoire_electrique_ouverte"), (70, 94, "armoire_electrique"), (72, 94, "pupitre_commande_eteint"), (76, 94, "t5_bloc_batteries"), (78, 94, "armoire_electrique"), (81, 94, "touret_cable")):
        coin(v, x, y + 1, z, n, "north")
    for x, z, n, f in ((65, 74, "cuve_inox", "south"), (73, 74, "t4_etagere_atelier", "south"), (83, 74, "t4_futs", "south"), (74, 94, "t4_etabli_outils", "north"), (77, 94, "t4_etagere_atelier_penchee", "north"), (80, 94, "etagere_atelier", "north"), (67, 94, "t5_groupe_electrogene", "north"),
                       (75, 81, "t2_servante", "west"), (86, 77, "d:vanne_volant", "west"), (65, 78, "d:extincteur_mural", "east"), (86, 79, "touret_cable", "west")):
        coin(v, x, SEC + 1, z, n, f)
    lampes(v, A2 - 1, [(73, 77), (73, 84), (79, 88), (67, 88), (85, 84), (84, 77)], eteintes=(1,))
    lampes(v, SEC + 3, [(70, 93), (76, 93), (83, 93)], eteintes=(1,))  # sous la mezzanine
    v.boite(60, SEC - 1, 82, 63, SEC + 4, 86, N)                     # passage du puits
    _percer(v, 60, 83, 64, 85, SEC)
    # niveau 2, par-dessus
    haut = ["++++++++++++++++++++++++",
            "+U,..U,..+A.a.A.+R,..r.+",
            "+,,..,,..+......+......+",
            "+........+......+.w,...+",
            "+........+......+......+",
            "+........o......+......+",
            "+........+......+......+",
            "+...j....+....e.+.n....+",
            "+++o+++++++o+++++++v++++",
            "o......................+",
            "o......................o",
            "o......................+",
            "+++++v+++++++++++oo+++++",
            "+B..B..T,...C.C.+......+",
            "+,..,...........+......+",
            "+..........x....+......+",
            "+..............S+......+",
            "+...............+......+",
            "+C.c.....G,.p...+M,.k.K+",
            "++++oo++++++++++++++++++"]
    etage(v, A2, 4, haut, {"U": "transformateur s", "A": "armoire_electrique s", "a": "armoire_electrique_ouverte s", "R": "t5_etagere_militaire s", "r": "t5_armoire_fusils_ouverte s", "j": "t4_jerricans n", "e": "touret_cable n", "n": "chaise_bureau_renversee n",
                            "B": "lit_superpose s", "T": "table_cuisine s", "x": "chaise_bois n", "S": "t4_sac_a_dos w", "C": "casier_militaire s", "c": "casier_militaire_ouvert n", "G": "canape_use n", "p": "poubelle_bureau n", "M": "t5_bureau_militaire n", "k": "classeur_metal n",
                            "K": "t5_caisse_transmissions n", "w": "table_tactique s"}, 64, 74, mur=N, cloison=N, bas=BLEU, hbas=2, porte="b:door_office", lum=0.45, plafond=N, sol="d:sol_prison", pas=6)
    v.boite(60, A2 - 1, 82, 63, A2 + 5, 86, N)
    _percer(v, 60, 83, 63, 85, A2)
    _couloir(v, 68, 94, 69, 97, A2, h=3, bas=BLEU, filets=False)     # des mécaniciens aux archives


def _atelier(v):
    plan = ["+++++++++ooo+++++++++",
            "+E,.e,...........r,.+",
            "+...................+",
            "+...................+",
            "+W..................+",
            "+,..................o",
            "+...................o",
            "+w..................+",
            "+,..................+",
            "+...................+",
            "+s..................+",
            "+................T,.+",
            "+................,,.+",
            "+C,.c,..f..k.K......+",
            "+++++++++++++++++++++"]
    etage(v, SEC, 5, plan, {"E": "t4_etagere_atelier s", "e": "etagere_atelier s", "r": "t5_rack_obus s", "W": "t4_etabli_outils e", "w": "etabli_outils e", "s": "t2_servante e", "T": "t4_etagere_atelier_tombee n", "C": "etagere_atelier n", "c": "etagere_atelier_penchee n",
                             "f": "t4_caisse_genie n", "k": "casier_militaire n", "K": "casier_militaire_ouvert n"}, 38, 99, mur=N, cloison=N, sol="d:sol_prison", plafond=N, lum=0.5, pas=5)
    # moteur de fusée sur son berceau, tuyère vers l'ouest
    v.boite(42, SEC, 103, 53, SEC, 107, "d:marquage_jaune")
    v.boite(44, SEC, 104, 52, SEC, 106, P)
    for x in (47, 51):
        v.boite(x, SEC + 1, 104, x, SEC + 1, 106, S)
    G = "d:carlingue_grise"
    for x in range(46, 53):                                          # corps cylindrique, fretté
        for z in (104, 105, 106):
            for yy in (SEC + 2, SEC + 3, SEC + 4):
                e = S if x in (46, 49, 52) else G
                if z != 105 and yy != SEC + 3 and e == G:
                    e = "%s_escalier[facing=%s,half=%s]" % (G, "south" if z == 104 else "north", "bottom" if yy > SEC + 3 else "top")
                elif z != 105 and yy != SEC + 3:
                    e = "polished_deepslate_stairs[facing=%s,half=%s]" % ("south" if z == 104 else "north", "bottom" if yy > SEC + 3 else "top")
                v.pose(x, yy, z, e)
    for x, r in ((45, 1), (44, 2), (43, 2)):                         # tuyère qui s'évase
        for z in range(105 - r, 106 + r):
            for yy in range(SEC + 3 - r, SEC + 4 + r):
                a, b = abs(z - 105), abs(yy - SEC - 3)
                if yy <= SEC or r == 2 and a + b > 3:
                    continue
                if r == 2 and max(a, b) < 2:
                    v.pose(x, yy, z, "blackstone" if x == 44 else AIR)
                else:
                    v.pose(x, yy, z, S)
    v.boite(40, SEC + 5, 105, 56, SEC + 5, 105, "d:treillis_rouge")  # pont roulant
    _couloir(v, 59, 104, 71, 105, SEC, h=3)
    _couloir(v, 70, 96, 71, 103, SEC, h=3)
    v.vide(70, SEC + 1, 95, 71, SEC + 3, 95)
    v.boite(70, SEC, 95, 71, SEC, 95, RAYE)
    v.boite(47, SEC - 1, 96, 49, SEC - 1, 98, P)
    _percer(v, 47, 96, 49, 98, SEC)


def _ogives(v):
    """Antichambre gardée, puis la chambre des ogives derrière la porte blindée à carte rouge."""
    garde_ = ["+++++oo++++++",
              "+C,...... c.+".replace(" ", "."),
              "+...........+",
              "+...........+",
              "+...........+",
              "+...........o",
              "+...........o",
              "+...........o",
              "+...........+",
              "+...........+",
              "+...........+",
              "+K.k.....B,.+",
              "+++++++++++++"]
    etage(v, SEC, 4, garde_, {"C": "t5_etagere_militaire s", "c": "t5_casier_militaire_ouvert s", "K": "casier_militaire n", "k": "chaise_bureau_renversee n", "B": "bureau_militaire n"}, 22, 78, mur=N, cloison=N, sol="d:sol_prison", plafond=N, lum=0.5, pas=5)
    chambre = ["+++++++++++++++",
               "+....M,,.B,.F.+",
               "+.............+",
               "+.............+",
               "+.............+",
               "+.............+",
               "+.............+",
               "+.............+",
               "+.............+",
               "+.............+",
               "+.............+",
               "+....E,.e,.T,.+",
               "+++++++++++++++"]
    etage(v, SEC, 5, chambre, {"M": "t6_caisse_missiles s", "B": "t6_coffre_munitions_blinde s", "F": "t6_armoire_forte s", "E": "munitions6_etagere_militaire n", "e": "t6_etagere_labo n", "T": "t6_bureau_militaire n"}, 8, 78, mur=N, cloison=N, sol="d:sol_technique", plafond=N, lum=0.5, pas=5)
    nervures(v, 9, 79, 21, 89, SEC, 5, 5)
    for x, z, n, f in ((16, 83, "t6_ratelier_mural", "north"), (16, 84, "t6_conteneur_securise", "south"), (17, 84, "t6_caisson_plomb", "south"), (21, 80, "t6_classeur_ouvert", "west")):
        coin(v, x, SEC + 1, z, n, f)
    for z, la in ((80, True), (83, True), (86, False)):              # trois places au sol ; la dernière ogive est restée en route, tirée vers la porte
        v.boite(10, SEC, z, 11, SEC, z + 1, S)
        v.boite(12, SEC, z, 12, SEC, z + 1, RAYE)
        if la:
            coin(v, 10, SEC + 1, z, "ogive_berceau", "east")
    coin(v, 15, SEC + 1, 86, "ogive_berceau", "south")
    v.boite(22, SEC, 80, 22, SEC + 6, 88, N)
    v.boite(22, SEC, 81, 22, SEC + 5, 81, P)
    v.boite(22, SEC, 87, 22, SEC + 5, 87, P)
    v.boite(23, SEC, 82, 24, SEC, 86, RAYE)
    porte_salle(v, 22, SEC, 84, "vault_door", "east", "Chambre des ogives", (9, SEC + 1, 79, 21, SEC + 5, 89))
    v.pose(27, SEC + 4, 84, "d:lampe_rouge_fixe[facing=down]")       # lampe d'alarme (rougit la lumière à 20 blocs) : devant la porte rouge seulement
    sacs(v, [(29, 81), (29, 82), (30, 82), (29, 87), (29, 86), (30, 86)], SEC + 1, 1)
    for x, z, n, f in ((25, 79, "etagere_militaire", "south"), (24, 89, "casier_militaire", "north"), (26, 89, "cartons_archives", "north"), (33, 89, "casier_militaire_ouvert", "north"), (33, 81, "cartons_archives", "west"),
                       (33, 88, "table_metal", "west"), (31, 88, "papiers_au_sol", "south"), (31, 80, "jonchee", "west")):
        if v.libre(x, SEC + 1, z):
            coin(v, x, SEC + 1, z, n, f)
    v.notes["pas_garnir"] = v.notes.get("pas_garnir", []) + [[23, SEC + 1, 79, 33, SEC + 4, 89]]      # le poste de garde reste dégagé devant la porte rouge
    for x in range(34, 38):                                          # passage du puits
        for z in range(82, 87):
            if _r(x, z) > RI:
                v.boite(x, SEC - 1, z, x, SEC + 4, z, N)
                if 83 <= z <= 85:
                    _percer(v, x, z, x, z, SEC)
    _couloir(v, 27, 67, 28, 77, SEC, h=3)
    _couloir(v, 27, 65, 37, 66, SEC, h=3)


def _pompes(v):
    """Salle des pompes noyée jusqu'aux genoux ; quai de tôle au sec le long du mur est, puis du mur nord."""
    v.boite(38, A3 - 4, 52, 58, A3, 70, N)
    v.piece(38, A3, 52, 58, -23, 70, mur=N, sol=P, plafond=N)
    v.boite(39, EAU, 53, 57, EAU, 69, "water")
    for x in (43, 49, 54):
        v.boite(x, -24, 53, x, -24, 69, P)
    v.boite(46, A3, 70, 50, A3, 72, P)                               # grande ouverture vers le puits
    v.boite(46, EAU, 70, 50, EAU, 72, "water")
    v.vide(46, EAU + 1, 70, 50, EAU + 4, 72)
    for x in range(46, 51):
        v.pose(x, EAU + 5, 70, RAYE)
    v.boite(45, -32, 52, 48, EAU, 59, "water")                       # tête du canal
    v.boite(49, -33, 52, 51, EAU, 52, P)
    v.vide(46, EAU + 1, 52, 50, -24, 52)
    v.vide(45, EAU + 1, 52, 51, -25, 52)
    v.boite(54, EAU, 53, 56, EAU, 69, TOLE)
    v.boite(49, EAU, 53, 56, EAU, 54, TOLE)
    rail(v, 54, 55, 54, 65, EAU + 1, "west")
    rail(v, 49, 54, 53, 54, EAU + 1, "south")
    v.boite(57, EAU, 53, 57, EAU, 69, P)
    for z in (57, 63):                                               # deux pompes sur massif, conduites au mur
        v.boite(40, EAU, z - 1, 43, EAU, z + 1, P)
        coin(v, 41, EAU + 1, z, "pompe_industrielle", "east")
        coin(v, 42, EAU + 1, z, "moteur_diesel", "south")
        v.pose(40, EAU + 1, z, "d:vanne_volant[facing=east]")
        v.boite(39, EAU + 1, z - 1, 39, -24, z - 1, "d:gros_tuyau_gris")
    v.boite(39, -25, 53, 39, -25, 69, "d:gros_tuyau_gris")
    v.vide(38, SEC + 1, 65, 38, SEC + 3, 66)
    v.boite(38, SEC, 65, 38, SEC, 66, RAYE)
    v.boite(39, EAU, 65, 39, EAU, 66, "d:beton_banche_escalier[facing=west,waterlogged=true]")
    v.vide(39, SEC + 1, 65, 39, SEC + 3, 66)
    for x, z, n, f in ((57, 56, "t4_etagere_atelier", "west"), (57, 60, "armoire_electrique", "west"), (57, 61, "armoire_electrique_ouverte", "west"), (57, 65, "etagere_atelier_penchee", "west")):
        coin(v, x, EAU + 1, z, n, f)
    lampes(v, -24, [(46, 57), (46, 65), (52, 60), (52, 68)], eteintes=(1,))


def _axe(z):
    """Axe de la galerie de vidange : un coude de six blocs."""
    return 48 - (0 if z >= 40 else 6 if z <= 30 else int(round((40 - z) * 0.6)))


def _galerie(v):
    """Galerie de vidange : canal de quatre blocs, quai de trois ; effondrée au coude ; elle sort dans la falaise, au ras de la mer."""
    def dedans(z, x):
        d = x - _axe(z)
        return -3 <= d <= 3
    for z in range(8, 52):
        c = _axe(z)
        for x in range(c - 5, c + 6):
            for y in range(-34, -21):
                v.pose(x, y, z, P if z % 6 == 0 else N)
    for z in range(8, 53):
        c = _axe(z)
        for d in range(-3, 4):
            x = c + d
            if d <= 0:
                v.boite(x, -32, z, x, EAU, z, "water")
            else:
                v.boite(x, -33, z, x, EAU, z, P)
                v.pose(x, EAU, z, "d:marquage_jaune" if d == 1 and z % 4 else "d:sol_prison")
            v.vide(x, EAU + 1, z, x, -24 if abs(d) < 3 else -25, z)
    al = v.alea
    for z in range(31, 35):                                          # quai rompu : quatre blocs à sauter ou à nager, gravats de la voûte
        c = _axe(z)
        for d in (1, 2, 3):
            h = -31 + (1 if d == 3 else 0) + int(al.integers(0, 2)) * (z in (31, 34))
            v.boite(c + d, -33, z, c + d, h, z, "cobblestone")
            if h < EAU:                                              # l'eau s'arrête au niveau de la mer
                v.boite(c + d, h + 1, z, c + d, EAU, z, "water")
            v.pose(c + d, -23, z, AIR if d != 1 or z in (32, 33) else N)
            v.pose(c + d, -22, z, "stone")
    for z in (48, 38, 26, 17):
        v.pose(_axe(z), -24, z, "d:lampe_urgence")
    for z in range(11, 52):
        x = _axe(z) - 3
        if v.lire(x, -25, z) == 1:
            v.pose(x, -25, z, "d:gros_tuyau_gris")
    for z, n, f in ((44, "t4_caisse_genie", "west"), (27, "t5_robot_demineur", "west"), (21, "touret_cable", "west"), (14, "t4_sac_a_dos", "west")):
        coin(v, _axe(z) + 3, EAU + 1, z, n, f)
    # bouche : portique de béton dans la falaise, grille arrachée, quai d'accostage
    c = _axe(9)
    for z in (7, 8, 9, 10):
        for x in range(c - 6, c + 7):
            for y in range(-37, -19):
                d = x - c
                if abs(d) <= 3 and -32 <= y <= (-24 if abs(d) < 3 else -25):
                    continue
                if z == 7 and (abs(d) == 6 or y > -21):
                    continue
                v.pose(x, y, z, P)
    for x in range(c - 5, c + 6):
        v.pose(x, -21, 7, "d:beton_banche_escalier[facing=south]")
        v.pose(x, -23, 7, RAYE if abs(x - c) <= 3 else P)
    for d in range(-3, 4):                                           # la voûte et le sol au droit de la bouche
        for z in (7, 8, 9, 10):
            if d <= 0:
                v.boite(c + d, -32, z, c + d, EAU, z, "water")
            else:
                v.boite(c + d, -33, z, c + d, EAU, z, P)
            v.vide(c + d, EAU + 1, z, c + d, -24 if abs(d) < 3 else -25, z)
        for y in range(-32, -23):
            if d > 0 and y <= EAU or (d in (1, 2) and EAU < y <= EAU + 3) or (d == 0 and y <= -31) or (abs(d) == 3 and y == -24):
                continue
            v.pose(c + d, y, 9, "iron_bars[waterlogged=%s]" % ("true" if y <= EAU else "false"))
    v.boite(c + 1, EAU - 1, 1, c + 8, EAU, 6, P)
    v.boite(c + 1, EAU, 2, c + 8, EAU, 6, "d:sol_prison")
    v.vide(c, EAU + 1, 1, c + 9, EAU + 4, 6)
    for x, z in ((c + 1, 2), (c + 8, 2), (c + 8, 6)):
        v.boite(x, -38, z, x, EAU - 2, z, P)
    v.boite(c + 3, EAU, 1, c + 5, EAU, 1, "d:beton_banche_escalier[facing=south,waterlogged=true]")
    for x, z in ((c + 1, 2), (c + 8, 2)):
        v.pose(x, EAU + 1, z, "d:bitte_amarrage")
    for x, z, n, f in ((c + 6, 5, "t4_jerricans", "north"), (c + 7, 4, "touret_cable", "north")):
        coin(v, x, EAU + 1, z, n, f)
    v.entree(c + 4, 3, "north", y=EAU + 1, principale=False)


# ------------------------------------------------------------------------------------------------ la surface
def _surface(v):
    """Aire de béton, margelle, couvercle de 28 de large tiré à moitié sur ses rails, sortie de secours, cheminées."""
    for z in range(CZ - 18, CZ + 19):
        for x in range(CX - 18, CX + 40):
            a, b = abs(x - CX), abs(z - CZ)
            if _r(x, z) <= RI:
                continue
            aire = max(a, b) <= 18 and a + b <= 27
            voie = x > CX and 7 <= b <= 11 and x <= CX + 38
            if aire or voie:
                bord = aire and not voie and (max(a, b) == 18 or a + b >= 26)
                v.boite(x, -2, z, x, -1, z, P)
                v.pose(x, 0, z, S if bord else BETON_P)
                v.vide(x, 1, z, x, 3, z)
    for x, z in disque(CX, CZ, RE):                                  # margelle, ouverte au nord-ouest devant l'escalier
        if _r(x, z) > RI:
            v.pose(x, 0, z, P)
            if not (x <= 42 and 72 <= z <= 78):
                v.pose(x, 1, z, RAYE if _r(x, z) > 12.5 else P)
    for x in range(CX - 14, CX + 39):                                # rails
        for z in (CZ - 9, CZ + 9):
            if _r(x, z) > RE:
                v.pose(x, 0, z, S)
    ox = CX + 17                                                     # couvercle : octogone à trois couches, tiré vers l'est
    for z in range(CZ - 14, CZ + 15):
        for x in range(ox - 14, ox + 15):
            a, b = abs(x - ox), abs(z - CZ)
            for y, c in ((2, 13), (3, 14), (4, 13)):
                if max(a, b) <= c and a + b <= round(c * 1.42):
                    bord = max(a, b) == c or a + b >= round(c * 1.42) - 1
                    v.pose(x, y, z, S if bord else N if y < 4 else P)
            if max(a, b) <= 13 and a + b <= 18 and v.lire(x, 1, z) == 1 and _r(x, z) > RE:
                v.pose(x, 1, z, 0)
    for x in (ox - 9, ox - 3, ox + 3, ox + 9):
        for z in (CZ - 9, CZ + 9):
            if v.lire(x, 1, z) < 2:
                v.pose(x, 1, z, S)
    for z in range(CZ - 5, CZ + 6):                                  # bande rayée au bord du couvercle
        v.pose(ox - 13, 4, z, RAYE)
    for z in (CZ - 4, CZ + 4):                                       # vérins et leur massif
        v.boite(ox + 14, 2, z, CX + 36, 2, z, "d:gros_tuyau_gris")
        v.boite(CX + 36, -2, z - 1, CX + 38, 3, z + 1, P)
        v.boite(CX + 36, 0, z - 1, CX + 38, 0, z + 1, P)
    for x, z, f in ((CX - 15, CZ - 8, "east"), (CX - 15, CZ + 8, "east"), (CX - 2, CZ + 17, "north"), (CX - 2, CZ - 17, "south")):
        v.pose(x, 1, z, "d:projecteur[pose=sol,facing=%s]" % f)
    # sortie de secours : édicule de béton à demi enterré
    v.boite(88, 0, 81, 99, 4, 87, N)
    v.vide(89, 1, 82, 98, 3, 86)
    v.boite(89, 0, 82, 91, 0, 86, PALIER)
    for x in range(92, 99):
        for z in range(82, 87):
            if v.nom_de(x, 0, z).startswith("c:") or v.nom_de(x, 0, z) == "heralizcasino:beton_bunker":
                v.pose(x, 0, z, AIR)
    rail(v, 91, 84, 91, 84, 1, "east")
    v.boite(87, 4, 80, 100, 4, 88, P)
    v.boite(88, 5, 81, 99, 5, 87, "d:beton_banche_dalle[type=bottom]")
    v.porte(88, 1, 84, "b:door_bunker", "west")
    v.boite(86, 0, 82, 87, 0, 86, PALIER)
    v.vide(86, 1, 82, 87, 3, 86)
    v.boite(87, 1, 81, 87, 3, 81, P)
    v.boite(87, 1, 87, 87, 3, 87, P)
    v.pose(87, 3, 84, "d:projecteur[pose=mur,facing=west]")
    # cheminées d'aération
    for x, z in ((30, 64), (18, 100)):
        v.boite(x - 1, -3, z - 1, x + 1, 2, z + 1, N)
        for a, b in ((x, z - 1), (x, z + 1), (x - 1, z), (x + 1, z)):
            v.pose(a, 2, b, "iron_bars")
        v.boite(x - 1, 3, z - 1, x + 1, 3, z + 1, "d:beton_banche_dalle[type=bottom]")
    for x, z, n, f in ((CX - 14, CZ + 12, "t4_caisse_filet", "east"), (CX - 6, CZ + 16, "touret_cable", "north")):
        if v.libre(x, 1, z):
            coin(v, x, 1, z, n, f)
    v.entree(CX - 16, CZ - 10, "west", principale=False)
    v.entree(86, 84, "west", principale=False)


def _entree(v):
    """Bâtiment d'entrée : casemate basse à murs épais, à demi couverte de terre ; contrôle, armurerie, vestiaire, et la tête du grand escalier."""
    M = P
    plan = ["#####==#####+####===####+#####==#####",
            "#G,.R,.r,.a.+C,.m,.m,.E.+V.V.V.K.H,.#",
            "#...........+...........+...........#",
            "#...........+..n....n...+...........#",
            "#...........+...........+..Q.Q.Q....#",
            "#...........+T,...F.....+...........#",
            "#++++o++++++++++%%%%%o++++++++o+++++#",
            "=...........+...........+...........#",
            "=....S,.....o...........o...........#",
            "#...........+...........+L.L.L..d.d.#",
            "#..t,.......+...........++++++o++++++",
            "#..b........+..#     #..+U,..A.a.A.J#",
            "=...........+..#     #..+,,.........#",
            "=...........+..#     #..+...........#",
            "#D.D.D.w.w..+..#     #..+...........#",
            "#,.,.,......+..#     #..+....e......#",
            "+++++o+++++++..#     #..++++o++++++++",
            "#c..........o..#     #..o..........P#",
            "=...........+..#######..+...........=",
            "=...B,......+...........+....I,.I,..=",
            "#...n.......+...........+...........#",
            "#.....s....k+.f.......p.+q..........#",
            "######==###########ooo####===########"]
    plan[-1] = "#####==##########ooo##########==#####"
    etage(v, 0, 4, plan, {"G": "t4_etagere_militaire s", "R": "t4_ratelier_campagne s", "r": "t4_armoire_fusils_ouverte s", "a": "caisses_militaires_renversees s", "C": "console_radar s", "m": "bureau_militaire s", "E": "classeur_ouvert s", "n": "chaise_bureau n",
                           "T": "bureau_militaire n", "F": "plante_morte n", "V": "casier_militaire s", "K": "t4_casier_militaire_ouvert s", "H": "t4_portant_brelages s", "Q": "d:banc_parc s", "S": "canape_use n", "t": "table_basse s", "b": "tabouret_bar s",
                           "L": "lavabo_colonne s", "d": "douche s", "U": "transformateur s", "A": "armoire_electrique s", "J": "classeur_metal s", "D": "lit_superpose s", "w": "casier_militaire s", "e": "touret_cable s", "c": "classeur_metal s", "P": "t4_sac_a_dos s",
                           "B": "bureau_militaire s", "s": "papiers_au_sol s", "k": "t4_poste_radio n", "f": "plante_renversee n", "p": "poubelle_bureau n", "I": "d:armoire_combinaisons s", "q": "t5_kit_decontamination n"}, 30, 104, mur=M, cloison=CREPI, sol="d:linoleum_gris",
          vitre=VITRE_G, porte="d:porte_douane", bas=VERT, hbas=2, lum=0.55, plafond=P, sols=[(55, 105, 65, 108, "d:carrelage_blanc"), (55, 111, 65, 113, "d:carrelage_blanc")])
    # tête de l'escalier : garde-corps autour de la trémie
    v.boite(45, 0, 115, 45, 4, 122, N)
    v.boite(51, 0, 115, 51, 4, 122, N)
    v.boite(46, 0, 122, 50, 4, 122, N)
    v.boite(46, 5, 115, 50, 5, 122, P)
    for x in range(46, 51):
        for z in range(115, 122):
            v.vide(x, 1, z, x, 4, z)
            if v.lire(x, 0, z) < 1:
                v.pose(x, 0, z, AIR)
    v.boite(48, 1, 115, 50, 4, 121, N)                               # l'autre moitié de la cage est fermée : la volée du bas passe dessous
    v.pose(48, 4, 118, "d:neon_plafonnier[facing=south]")
    for x, y, n in ((46, 2, "d:carte_murale_tactique"), (48, 2, "tableau_liege"), (50, 1, "d:extincteur_mural")):
        if v.libre(x, y, 123):
            coin(v, x, y, 123, n, "south")
    # dehors : contreforts en talus, corniche, toit de gravier, auvent sur deux piles
    for z in range(103, 128):
        for x, f in ((29, "east"), (67, "west")):
            if z % 6 == 1 or z in (103, 127):
                v.boite(x, -3, z, x, 3, z, P)
                v.pose(x, 4, z, "d:beton_banche_escalier[facing=%s]" % f)
    for x in range(29, 68):
        for z, f in ((103, "south"), (127, "north")):
            if x % 6 == 5 or x in (29, 67):
                if z == 127 and 44 <= x <= 52:
                    continue
                v.boite(x, -3, z, x, 3, z, P)
                v.pose(x, 4, z, "d:beton_banche_escalier[facing=%s]" % f)
    v.murs(30, -3, 104, 66, -1, 126, P)
    v.boite(28, 5, 102, 68, 5, 128, P)
    v.murs(29, 6, 103, 67, 6, 127, N)
    v.boite(30, 6, 104, 66, 6, 126, "gravel")
    ventilation(v, 34, 7, 108)
    ventilation(v, 60, 7, 116)
    v.boite(46, 6, 114, 50, 7, 122, N)
    v.boite(47, 7, 113, 49, 7, 113, "iron_bars")
    v.boite(62, 7, 107, 62, 12, 107, "d:treillis_acier")
    v.pose(62, 13, 107, "lightning_rod[facing=up]")
    v.pose(58, 7, 106, "d:antenne_parabolique[facing=south]")
    v.boite(43, 5, 129, 53, 5, 132, P)
    for x in (43, 53):
        v.boite(x, -2, 127, x, 4, 132, P)
    v.boite(44, 0, 127, 52, 0, 137, PALIER)
    v.vide(44, 1, 127, 52, 4, 132)
    hazard(v, 47, 0, 126, 49, 127)
    v.boite(45, 1, 127, 46, 4, 127, "d:conteneur_porte_gris[facing=south]")
    v.boite(50, 1, 127, 51, 4, 127, "d:conteneur_porte_gris[facing=south]")
    v.pose(48, 4, 130, "d:neon_plafonnier[facing=south]")
    sacs(v, [(42, 134), (42, 135), (43, 135), (44, 135), (54, 134), (54, 135), (53, 135), (52, 135)], 1, 2)
    for x, z in ((42, 134), (42, 135), (43, 135), (54, 134), (54, 135), (53, 135)):
        v.pose(x, 0, z, PALIER)
    coin(v, 43, 1, 134, "t5_mitrailleuse_trepied", "south")
    v.entree(48, 136, "south")
    # terre remontée contre les murs, herbe dessus
    butte(v, 27, 102, 69, 124, 2.2, 0.7, mat="dirt", dessus="grass_block", couche="d:couche_herbe", bosses=0.5,
          garder=lambda x, z: 30 <= x <= 66 or z < 105)
    v.usure(28, 1, 102, 68, 6, 128, P, BETON_P, 0.05)


@batiment("silo_missile", "militaire", (104, 18, 138), niveau=5, zones=("silo",), cave=46, unique=True,
          note="site de missiles : puits de 23 de large avec sa fusée, trois passerelles, salle de tir à deux clés, serveurs, archives, dortoir, machines, fond noyé, chambre des ogives (carte ROUGE), quatre accès")
def silo_missile(v, alea, o):
    v.notes["sol"] = "enterre"
    v.notes["puits"] = {"p": [CX, 0, CZ], "rayon": RI}
    _tube(v)
    _niveau_haut(v)
    _niveau_tir(v)
    _machines(v)
    _atelier(v)
    _ogives(v)
    _galerie(v)
    _pompes(v)
    _secours(v)
    _escalier_entree(v)
    _passerelles(v)
    for x, z, f in ((59, 83, "east"), (59, 84, "east"), (59, 85, "east"), (37, 83, "west"), (37, 84, "west"), (37, 85, "west"), (47, 95, "south"), (48, 95, "south"), (49, 95, "south")):      # une marche sous l'eau devant chaque seuil sec
        v.pose(x, EAU, z, "d:beton_banche_escalier[facing=%s,waterlogged=true]" % f)
    _surface(v)
    _entree(v)
