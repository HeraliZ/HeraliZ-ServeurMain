"""Immeubles d'angle pour les carrefours : deux façades sur rue (sud et est), murs mitoyens au nord et à l'ouest. Coin arrondi à rotonde et dôme (café), ou pan coupé (quincaillerie)."""
import sys

sys.path.insert(0, __file__.rsplit("/", 1)[0])
from _ville import *  # noqa: E402,F401,F403

LOGIS = {
    "N": "table_chevet", "L": "lit_double", "E": "lit_simple", "M": "l:t1_matelas", "b": "baignoire", "t": "toilettes", "l": "lavabo_colonne + miroir_mural@1", "m": "machine_a_laver", "A": "armoire_chambre",
    "f": "refrigerateur", "u": "cuisine_meuble_bas + cuisine_meuble_haut@1", "e": "cuisine_evier + cuisine_meuble_haut@1", "q": "cuisine_plaques + cuisine_hotte@1", "7": "cuisine_meuble_casse", "8": "l:t1_element_cuisine",
    "V": "meuble_tele", "C": "canape_use>n", "T": "table_basse", "F": "fauteuil_use", "r": "bibliotheque", "w": "bibliotheque_renversee", "p": "plante_morte", "R": "=d:radiateur_mural", "W": "table_cuisine", "H": "chaise_bois",
    "j": "bureau_chambre", "J": "chaise_bois", "Q": "lampadaire_salon", "S": "l:t2_sac_randonnee", "Z": "cartons_eventres", "z": "cartons_archives", "k": "l:t1_coffre_jouets", "5": "l:t2_commode", "$": "l:t2_machine_coudre",
    "a": "etagere_garage", "g": "l:t2_valises_anciennes", "1": "l:t3_sac_carabine", "2": "l:t2_malle", "K": "l:t1_range_chaussures", "v": "papiers_au_sol",
}
CAFE = {
    "u": "cuisine_meuble_bas + cuisine_meuble_haut@1", "e": "cuisine_evier + cuisine_meuble_haut@1", "q": "cuisine_plaques + cuisine_hotte@1", "f": "l:t2_frigo", "t": "toilettes", "l": "lavabo_colonne + miroir_mural@1",
    "S": "l:t1_caisses_biere", "V": "l:t2_casier_vin", "r": "=d:rayonnage_boutique", "R": "l:t2_caisse_bouteilles", "g": "comptoir_accueil", "C": "=d:comptoir_caisse", "I": "tabouret_bar", "T": "=d:table_bistrot",
    "H": "=d:chaise_bistrot", "p": "plante_morte", "j": "=jukebox", "(": "papiers_au_sol", ")": "boite_lettres_pied", "!": "l:t1_poussette", "k": "=d:jonchee[taille=moyen]", "9": "l:t1_frigo_boissons", "X": "l:t1_distributeur_snacks",
}
REZ_CAFE = """
#####################
#....+quef.S+t.+l...#
#....+......+..d..*.o
#....+VV.S.*+*.+....#
#....+......++++++d+#
#....++++d+++.......#
#....+rrR.rr......9.O
#....+..............O
#....+gggggggC..TH..O
#....+IIII.II..H....#
#....d...*......*...D
#.*..+HT..TH........D
#....+.H...H........#
#....+..j.....HT..HT#
#....+HT..HT...H...H#
#....+.H...H..*.....#
#....+....k.....TH..#
#.(..+HT..HT...H....#
#....+.H...H.......p#
#)..!+............p.#
##DD##OO#DD#OO#######
"""
ETAGE_A = """
#####################
#ssss+bb.+.t+uefq78.#
#ssss+..l+.l+.......o
#ssss+m*.+.*+.HWWH..o
#ssss++d+++d+.HWWH*.#
#....+......d.......#
#....d..*...++++++++#
#....+++__+++NLL.5.A#
#+++++rr..r.+.LL...Ao
#Z..$+......+.......o
#..*.+..*...+...*..k#
#....d......+.......#
#K..m+......+d++++++#
#+++++.........VV.r.#
#jj.r+r.............#
#.J..+w..*.....TT...#
#..*.+w........CC...#
#....d....HWWH......#
#E..A+....HWWH......#
#E..A+p.R....R......#
##oo###oo##oo########
"""
COMBLES_A = """
#####################
#ssss+E.A+M..S+Z..z.#
#ssss+E.A+...*+...Z.#
#ssss+.*.+....+.*...#
#ssss++d+++d+++d++++#
#....+..............#
#....d...*......*...#
#....+..............#
#+++++++++__+++++++++
#Z..z........aa..Z..#
#..*...........z....#
#......*............#
#a..Z............g..#
#a...............*..#
#.......jj..........#
#Z...*...J..........#
#...........CC......#
#..z....r.........1.#
#Z....z.r...M..*2...#
#####################
#####################
"""


def rotonde(b, N, c, y0, y1, piliers, faces_vitrees, bloc=None):
    """Coin arrondi (centre c du plan) : piliers aux angles donnés (degrés, 0 = est, 90 = sud), vitrages entre deux angles [(a0, a1)], sur les hauteurs y0 à y1."""
    v, P, ox, oz = b.v, b.P, b.ox, b.oz
    cases = [q for q in list(N["coque"]) + N["coins"] if q[0] > c and q[1] > c]
    for x, z in cases:
        a = np.degrees(np.arctan2(z - c, x - c))
        if any(a0 <= a <= a1 for a0, a1 in faces_vitrees) and not any(abs(a - p) < 4 for p in piliers):
            for y in range(y0, y1 + 1):
                v.pose(ox + x, y, oz + z, P["vitre"] if b.alea.random() > 0.08 else "air")
                for i in (-1, 0, 1):
                    for j in (-1, 0, 1):
                        if N["car"](x + i, z + j) == "#" and x + i > c and z + j > c:
                            v.pose(ox + x + i, y, oz + z + j, "air")
    return cases


def balcon_rond(b, N, y, dans, garde=True):
    """Balcon d'un bloc de saillie qui suit la façade, là où dans(x, z) est vrai (plan)."""
    v, ox, oz = b.v, b.ox, b.oz
    an = {(X - ox, Z - oz) for X, Z, n in b.anneau(N) if dans(X - ox, Z - oz)}
    plein = set(N["coque"]) | set(N["coins"]) | {(x, z) for z in range(N["D"]) for x in range(N["W"]) if N["g"][z][x] != " "}
    for x, z in an:
        if not v.dedans(ox + x, y, oz + z):
            continue
        v.pose(ox + x, y, oz + z, b.P["cadre"])
        f = {n: "true" for n, (i, j) in VEC.items() if (x + i, z + j) not in an and (x + i, z + j) not in plein}
        if f and v.libre(ox + x, y + 1, oz + z):
            v.pose(ox + x, y + 1, oz + z, avec("d:garde_corps", **f))


@batiment("ville_angle_cafe", "immeuble", (24, 40, 24), niveau=1, zones=("tcherno", "clairval", "valmont", "belcourt"), cave=3,
          note="immeuble d'ANGLE pour carrefour : rues au sud et à l'est, coin arrondi au sud-est coiffé d'un dôme, café en bas ; mitoyen au nord et à l'ouest (façades alignées sur les immeubles de 22 x 20 par le bord de rue)")
def angle_cafe(v, alea, o):
    b = Ville(v, o.get("palette", ("creme_pierre", "creme_blanc", "sable_blanc", "brique_blanc", "pierre_beige")[int(alea.integers(5))]), 1, 1)
    P, ox, oz = b.P, b.ox, b.oz
    P.update(o.get("toit") or (ARDOISE, ARDOISE, TUILE_GRISE)[int(alea.integers(3))])
    P.update(porte_int="d:porte_motel", cloison="d:enduit_blanc")
    c, r = 14, 6.35
    rond = lambda x, z: not (x > c and z > c and np.hypot(x - c, z - c) > r)  # noqa: E731
    N = [b.etage(plan_forme(REZ_CAFE, rond), 0, 4, CAFE, sol="d:carreaux_terre_cuite", bas=1, bande=P["bas"], lampe="d:lampe_suspendue")]
    v.boite(ox + 1, 0, oz + 1, ox + 4, 0, oz + 19, "smooth_stone")
    b.sol(6, 1, 11, 4, 0, "d:carrelage_blanc")
    b.sol(13, 1, 19, 3, 0, "d:carrelage_blanc")
    et = 3
    for i in range(et):
        y = 5 + 4 * i
        t = ETAGE_A
        if i:
            l = t.strip("\n").split("\n")
            l[5] = "#ssss" + l[5][5:]
            t = "\n".join(l)
        q = b.etage(plan_forme(t, rond), y, 3, butin(LOGIS, alea, 0.35), sol=PARQUETS[int(alea.integers(4))], bande=P["cadre"] if i == 0 else None, allege=P["cadre"], dedans=PAPIERS[int(alea.integers(5))], cloison=PAPIERS[int(alea.integers(5))])
        N.append(q)
        b.sol(6, 1, 8, 3, y, "d:carrelage_blanc")
        b.sol(10, 1, 11, 3, y, "d:carrelage_blanc")
        b.sol(13, 1, 19, 5, y, "d:linoleum_gris" if alea.random() < 0.5 else "d:carrelage_blanc")
        b.sol(1, 1, 4, 7, y, "smooth_stone")
        rotonde(b, q, c, y + (1 if i in (0, 2) else 2), y + 3, (0, 45, 90), ((10, 36), (54, 80)))
    ya = 5 + 4 * et
    # rez-de-chaussée : devanture de bois, vitrine courbe, stores rayés
    dev = ("dark_oak_planks", "spruce_planks", "d:carlingue_kaki")[int(alea.integers(3))]
    rotonde(b, N[0], c, 1, 3, (0, 45, 90), ((3, 87),))
    for X, Z, n, k in b.coque(N[0]):
        x, z = X - ox, Z - oz
        if x >= 5 and z >= 5:
            v.pose(X, 4, Z, dev)
            if n in ("south", "east") and k == "#" and (x in (5, 8, 11, 14) or z in (5, 9, 12, 14)):
                for y in (1, 2, 3):
                    v.pose(X, y, Z, dev)
    for x, z in N[0]["coque"]:
        if x > c and z > c and any(abs(np.degrees(np.arctan2(z - c, x - c)) - p) < 4 for p in (0, 45, 90)):
            for y in (1, 2, 3):
                v.pose(ox + x, y, oz + z, dev)
    for X, Z, n in b.anneau(N[0]):
        x, z = X - ox, Z - oz
        if n in ("south", "east") and x >= 6 and z >= 6 and v.libre(X, 3, Z) and not (n == "south" and x in (9, 10)) and not (n == "east" and z in (10, 11)):
            v.pose(X, 3, Z, "d:auvent_toile_rouge[facing=%s]" % n)
    # combles, rotonde haute et dôme
    haut = lambda x, z: x <= 19 and z <= 19 or np.hypot(x - c, z - c) <= r  # noqa: E731
    K = b.etage(plan_forme(COMBLES_A, haut), ya, 3, butin(LOGIS, alea, 0.4), sol="spruce_planks", mur=P["toit_plein"], dedans="d:enduit_blanc", bande=P["cadre"], casse=0.12, plafond="spruce_planks")
    N.append(K)
    v.boite(ox + 1, ya, oz + 6, ox + 4, ya, oz + 7, "smooth_stone")
    for X, Z, n, k in b.coque(N[-2]):
        v.pose(X, ya, Z, P["cadre"])
    b.corniche(N[-2], ya, faces=("south", "east"))
    m = b.masque(N[-2])
    b.croupes(m, ya + 1, 1, vider=False, mitoyen=True)
    b.croupes(b.masque(K), ya + 4, 4, dessus=P["toit_plein"], mitoyen=True)
    for X, Z, n, k in b.coque(K):                                    # tambour de pierre au-dessus du coin
        if X - ox > c - 1 and Z - oz > c - 1 and np.hypot(X - ox - c, Z - oz - c) > 5:
            for y in range(ya + 1, ya + 5):
                v.pose(X, y, Z, P["cadre"])
    rotonde(b, K, c, ya + 2, ya + 3, (0, 45, 90), ((12, 34), (56, 78)))
    for k, (R, ep) in enumerate(((7.6, 9), (6.6, 9), (6.5, 1.5), (6.2, 1.6), (5.6, 1.7), (4.7, 1.8), (3.6, 1.9), (2.2, 9))):
        y = ya + 5 + k
        for x in range(c - 8, c + 9):
            for z in range(c - 8, c + 9):
                d = np.hypot(x - c, z - c)
                if d <= R and v.dedans(ox + x, y, oz + z):
                    if d > R - ep:
                        v.pose(ox + x, y, oz + z, P["cadre"] if k == 0 else P["toit_plein"])
                    else:
                        v.pose(ox + x, y, oz + z, "air")
    y = ya + 13
    v.pose(ox + c, y, oz + c, P["cadre"])
    v.pose(ox + c, y + 1, oz + c, "stone_brick_wall")
    v.pose(ox + c, y + 2, oz + c, "lightning_rod[facing=up]")
    # murs coupe-feu mitoyens : pleins jusqu'au toit
    for i in range(23):
        for X, Z in ((0, i), (i, 0)):
            h = [y for y in range(ya, ya + 12) if v.lire(X, y, Z) > 1]
            if h:
                for y in range(ya, max(h) + 1):
                    v.pose(X, y, Z, P["mur"])
    for (x, z, f) in ((3, 19, "south"), (8, 19, "south"), (19, 3, "east"), (19, 8, "east")):
        lucarne_simple(b, x, z, ya, f)
    # escalier commun
    niv = [0] + [5 + 4 * i for i in range(et + 1)]
    for i in range(len(niv) - 1):
        H = niv[i + 1] - niv[i]
        b.escalier(1, 7, niv[i], H, "north", 2, premier=i == 0, fond=0 if H == 5 else (1 if i < len(niv) - 2 else 0))
    b.garde({"y": ya, (3, 6): "n", (4, 6): "n", (2, 5): "e"})
    # balcons filants du premier et du troisième, pilastres de la rotonde
    coin = lambda x, z: x >= c - 2 and z >= c - 2  # noqa: E731
    balcon_rond(b, N[1], 5, lambda x, z: coin(x, z) or z == 22 and 6 <= x <= 13)
    balcon_rond(b, N[3], 13, coin)
    b.fondations(N[0])
    b.user(2, ya - 1, 0.04)
    v.entree(ox + 9, oz + 22, "south", 1)
    v.entree(ox + 22, oz + 10, "east", 1, principale=False)
    b.finir(total=32, niveau=1)


def lucarne_simple(b, x, z, ya, face):
    """Lucarne de pierre d'un bloc de large, dans le mur des combles (x, z du plan = mur)."""
    v, P = b.v, b.P
    dx, dz = VEC[face]
    lx, lz = VEC[DROITE[face]]
    for k in (1, 2, 3):
        for i in (-1, 0, 1):
            for d in (0, 1):
                X, Z = b.ox + x + lx * i + dx * d, b.oz + z + lz * i + dz * d
                if not v.dedans(X, ya + k, Z):
                    continue
                if i:
                    v.pose(X, ya + k, Z, P["cadre"]) if d else None
                else:
                    v.pose(X, ya + k, Z, "air" if k < 3 and k > 0 else P["cadre"])
        X, Z = b.ox + x, b.oz + z
        if k in (1, 2):
            v.pose(X, ya + k, Z, P["cadre"] if k == 1 else P["vitre"])
            v.pose(X + dx, ya + k, Z + dz, P["cadre"] if k == 1 else "air")
    for i in (-1, 0, 1):
        for d in (0, 1):
            X, Z = b.ox + x + lx * i + dx * d, b.oz + z + lz * i + dz * d
            if v.dedans(X, ya + 4, Z):
                v.pose(X, ya + 4, Z, avec(P["toit_dalle"], type="bottom") if i else P["toit_plein"])


QUIN = {
    "a": "etagere_archives", "u": "etagere_garage", "t": "toilettes", "l": "lavabo_colonne", "j": "bureau_travail", "c": "chaise_bureau", "K": "classeur_ouvert", "Z": "cartons_eventres", "e": "l:t2_etagere_atelier",
    "f": "l:t2_etagere_garage_penchee", "g": "comptoir_accueil", "C": "=d:comptoir_caisse", "r": "rayon_magasin", "R": "rayon_magasin_vide", "w": "rayon_magasin_tombe", "T": "l:t2_tondeuse", "m": "l:t2_brouette", "p": "l:t1_pots_peinture",
    "E": "etabli_outils", "(": "papiers_au_sol", ")": "boite_lettres_pied", "!": "l:t1_poussette", "k": "=d:jonchee[taille=grand]", "y": "l:t2_outils_jardin", "n": "etagere_atelier_tombee",
}
REZ_Q = """
###################
#....+aa.uu+t.+jj.#
#....+.....+.l+.cKo
#....+Z.*Z.+.*+..*#
#....+.....++d++d+#
#....+++d++.......#
#....+ee.ff.......O
#....+............O
#....+.gggC..r.r..#
#....+.......r.r..#
#....d...*...R.r..O
#.*..+.......r.w..O
#....+T.T....r.w..#
#....+......*.....#
#....+m.m.........#
#.(..+............#
#....+EE.nn....D###
#)..!+p..nn.y.#####
##DD##OOO#OO#######
"""
ETAGE_Q = """
###################
#ssss+bb.+uefq78..#
#ssss+..l+........o
#ssss+t*.+.*.HWWH.o
#ssss++d++...HWWH.#
#....+............#
#....d.*.....*....#
#....+++__++++++++#
#+++++......+NLL.5#
#E..A+......+.LL..o
#E..A+..*...+.*...o
#..*.d......d.....#
#k.jj+......++++++#
#+++++r.....VV....#
#jj..+r..*........#
#.J..+....TT......#
#..*.d....CC......#
#r.Q.+p.R.........#
##oo###oo#oo#######
"""
COMBLES_Q = """
###################
#ssss+E.A+Z..Z.z..#
#ssss+E.A+...*....#
#ssss+.*.+........#
#ssss++d+++d++++++#
#....+............#
#....d..*.....*...#
#....+............#
#+++++++__++++++++#
#Z.z......aa...Z..#
#..*.........*....#
#a................#
#a.....M...S......#
#......M..........#
#...jj......*.....#
#Z..J......g......#
#....*..2.........#
###################
###################
"""


@batiment("ville_angle_quincaillerie", "immeuble", (22, 32, 22), niveau=2, zones=("tcherno", "clairval", "valmont", "belcourt"), cave=3,
          note="immeuble d'ANGLE à pan coupé pour carrefour : rues au sud et à l'est, porte de la quincaillerie dans le pan coupé ; mitoyen au nord et à l'ouest (façades alignées sur les immeubles de 22 x 20 par le bord de rue)")
def angle_quincaillerie(v, alea, o):
    b = Ville(v, o.get("palette", ("brique_gris", "beige_blanc", "claire_gris", "gris_vert", "terre_blanc")[int(alea.integers(5))]), 1, 1)
    P, ox, oz = b.P, b.ox, b.oz
    P.update(o.get("toit") or (TUILE, TUILE_GRISE, ARDOISE)[int(alea.integers(3))])
    P.update(porte_int="d:porte_motel", cloison="d:enduit_blanc")
    c = 12
    coupe = lambda x, z: x + z <= 31  # noqa: E731
    N = [b.etage(plan_forme(REZ_Q, coupe), 0, 4, QUIN, sol="smooth_stone", bas=1, bande=P["bas"], lampe="c:neon_plafond")]
    b.sol(12, 1, 13, 3, 0, "d:carrelage_blanc")
    et = 2
    for i in range(et):
        y = 5 + 4 * i
        t = ETAGE_Q
        if i:
            l = t.strip("\n").split("\n")
            l[5] = "#ssss" + l[5][5:]
            t = "\n".join(l)
        q = b.etage(plan_forme(t, coupe), y, 3, butin(LOGIS, alea, 0.35), sol=PARQUETS[int(alea.integers(4))], bande=P["cadre"] if i == 0 else None, allege=P["cadre"], dedans=PAPIERS[int(alea.integers(5))], cloison=PAPIERS[int(alea.integers(5))])
        N.append(q)
        b.sol(6, 1, 8, 3, y, "d:carrelage_blanc")
        b.sol(10, 1, 17, 6, y, "d:linoleum_gris" if alea.random() < 0.5 else "d:carrelage_blanc")
        b.sol(1, 1, 4, 7, y, "smooth_stone")
        rotonde(b, q, c, y + 2, y + 3, (0, 45, 90), ((20, 40), (50, 70)))
    ya = 5 + 4 * et
    dev = ("d:carlingue_kaki", "dark_oak_planks", "d:mur_prison_bas")[int(alea.integers(3))]
    rotonde(b, N[0], c, 1, 3, (0, 90), ((12, 36), (62, 78)))
    for X, Z, n, k in b.coque(N[0]):
        x, z = X - ox, Z - oz
        if x >= 5 and z >= 5:
            v.pose(X, 4, Z, dev)
            if n in ("south", "east") and (x in (5, 9, 12) or z in (5, 8, 9, 12)):
                for y in (1, 2, 3):
                    v.pose(X, y, Z, dev)
    for X, Z, n in b.anneau(N[0]):                                   # corniche de la devanture
        if n in ("south", "east") and X - ox >= 5 and Z - oz >= 5 and v.libre(X, 5, Z):
            v.pose(X, 5, Z, avec(P["dalle"], type="bottom"))
    for x, z in ((15, 17), (16, 16), (14, 18), (15, 18)):            # porte dans le pan coupé, marquise
        for y in (1, 2, 3):
            if (x, z) in ((15, 17),):
                v.pose(ox + x, y, oz + z, "air")
    for x, z in ((15, 18), (16, 17), (17, 16), (16, 18), (17, 17)):
        if v.libre(ox + x, 4, oz + z):
            v.pose(ox + x, 4, oz + z, avec(P["dalle"], type="top"))
    v.pose(ox + 15, 0, oz + 17, "smooth_stone")
    K = b.etage(plan_forme(COMBLES_Q, lambda x, z: x <= 17 and z <= 17 and x + z <= 30), ya, 3, butin(LOGIS, alea, 0.4), sol="spruce_planks", mur=P["toit_plein"], dedans="d:enduit_blanc", bande=P["cadre"], casse=0.12, plafond="spruce_planks")
    N.append(K)
    v.boite(ox + 1, ya, oz + 6, ox + 4, ya, oz + 7, "smooth_stone")
    for X, Z, n, k in b.coque(N[-2]):
        v.pose(X, ya, Z, P["cadre"])
    b.corniche(N[-2], ya, faces=("south", "east"))
    b.croupes(b.masque(N[-2]), ya + 1, 1, vider=False, mitoyen=True)
    y, reste = b.croupes(b.masque(K), ya + 4, 6, dessus=P["toit_plein"], mitoyen=True)
    for i in range(21):                                              # coupe-feu
        for X, Z in ((0, i), (i, 0)):
            h = [k for k in range(ya, ya + 14) if v.lire(X, k, Z) > 1]
            if h:
                for k in range(ya, max(h) + 1):
                    v.pose(X, k, Z, P["mur"])
    for (x, z, f) in ((3, 17, "south"), (8, 17, "south"), (17, 3, "east"), (17, 9, "east")):
        lucarne_simple(b, x, z, ya, f)
    for X, Z in ((1, 4), (1, 5), (4, 1), (5, 1)):                    # souches de cheminée sur les murs mitoyens
        for k in range(ya + 6, ya + 15):
            v.pose(X, k, Z, "bricks" if k < ya + 14 else P["cadre"])
    niv = [0] + [5 + 4 * i for i in range(et + 1)]
    for i in range(len(niv) - 1):
        H = niv[i + 1] - niv[i]
        b.escalier(1, 7, niv[i], H, "north", 2, premier=i == 0, fond=0 if H == 5 else (1 if i < len(niv) - 2 else 0))
    b.garde({"y": ya, (3, 6): "n", (4, 6): "n", (2, 5): "e"})
    b.fondations(N[0])
    b.user(2, ya - 1, 0.04)
    v.entree(ox + 15, oz + 19, "south", 1)
    b.finir(total=30, niveau=2)
