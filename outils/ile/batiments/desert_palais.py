"""Palais de Mirage : jardin intérieur en quatre carrés, galeries d'arcades sur deux niveaux, salle d'audience sous coupole, appartements, cuisines, salle d'armes, garage."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import _desert as D  # noqa: E402
from _desert import JARRE, JARRE_M, LAMPE, LUSTRE, PIERRE, Etage  # noqa: E402
from _degats import mur_ouvert, trou_toit  # noqa: E402
from _desert import batiment  # noqa: E402

Z = ("mirage",)


def _baie_centrale(v, x0, x1, z0, z1, y, h, axe, mur, bord="d:pierre_sable"):
    """Grande baie de 3 de large et h de haut, sommet en arc (escaliers retournés) : axe « x » = le mur court d'est en ouest."""
    if axe == "x":
        v.vide(x0, y, z0, x1, y + h - 1, z1)
        for z in range(z0, z1 + 1):
            for x, f in ((x0, "west"), (x1, "east")):
                v.pose(x, y + h - 1, z, "d:pierre_sable_escalier[facing=%s,half=top]" % f)
    else:
        v.vide(x0, y, z0, x1, y + h - 1, z1)
        for x in range(x0, x1 + 1):
            for z, f in ((z0, "north"), (z1, "south")):
                v.pose(x, y + h - 1, z, "d:pierre_sable_escalier[facing=%s,half=top]" % f)


def _kiosque(v, x, z, y, bloc="d:enduit_blanc"):
    """Kiosque de toit de 6 x 6, ouvert sur ses quatre côtés par deux arcades jumelles, petite coupole. (x, z) : coin nord-ouest, y : là où l'on marche."""
    v.vide(x, y, z, x + 5, y + 4, z + 5)
    for a in (0, 5):
        for b in (0, 5):
            v.boite(x + a, y, z + b, x + a, y + 3, z + b, "d:pierre_sable")
    for k in (0, 5):
        for d in (1, 3):
            D.arcade(v, x + d, y, z + k, "x", "blanc", 2)
            D.arcade(v, x + k, y, z + d, "z", "blanc", 2)
        v.boite(x + 1, y + 3, z + k, x + 4, y + 3, z + k, bloc)
        v.boite(x + k, y + 3, z + 1, x + k, y + 3, z + 4, bloc)
    v.boite(x - 1, y + 4, z - 1, x + 6, y + 4, z + 6, "d:pierre_sable_dalle[type=bottom]")
    v.boite(x, y + 4, z, x + 5, y + 4, z + 5, bloc)
    v.vide(x + 1, y + 4, z + 1, x + 4, y + 4, z + 4)
    D.coupole(v, x + 2.5, z + 2.5, y + 5, 2.9, bloc, h=4)


@batiment("desert_palais", "desert", (47, 28, 47), niveau=4, maxi=48, zones=Z, cave=3, variantes=2, unique=True,
          note="palais : jardin intérieur, galeries d'arcades sur deux niveaux, salle d'audience sous coupole, appartements, salle d'armes, garage")
def desert_palais(v, alea, o):
    m = PIERRE
    bl = "d:enduit_blanc"
    v.boite(1, -3, 1, 45, -1, 44, m.bas)
    com = {"d": ("porte", "dark_oak_door"), "D": ("porte", "d:porte_orientale"), "G": ("porte", "d:porte_grille"), "M": ("fen", "moucharabieh", 2, 1), "K": ("fen", "claustra", 2, 2),
           "k": ("fen", "claustra", 1, 2), "v": ("vide", 2), "A": ("arc2", "blanc"), "W": ("arc", "sable"), "P": ("bloc_mur", bl, 1, 4), "L": LAMPE, "u": LUSTRE, "J": JARRE, "j": JARRE_M,
           "Q": ("b", "d:tapis_berbere"), "q": ("b", "d:tapis_kilim"), "V": ("vide", 4), "O": ("col", "d:pilier_sable"), "s": ("m", "plante_pot", "south")}
    # ------------------------------------------------------------------ rez-de-chaussée : aile ouest
    Etage(v, 1, 1, 0, 4, """
###MM#MM##
#b..i...n#
#.l....u.#
K....QQ..#
K....QQ..d
#........#
#g.h....n#
#%%%d%%%%#
#e......c#
K...aL..r#
#f......c#
##########
#1232425.#
#........#
K..t.t...#
K....L...W
#..t.t...#
D........#
#........#
#.x.x..yy#
#%%%%d%%%#
#J.J.J.J.#
#....L...#
#z..z..J.#
#........W
#%%%%%%%%#
#.......j#
#........#
#........W
#........#
#%%%%%%%%#
#........W
K....L...#
#p.p.p.o.#
K........#
K........#
#p.p.p.j.#
#%%%%%%%%#
#8.8..9..#
#....L...#
K........d
#7..77..j#
###M##M###
""", dict(com, **{
        "b": ("m", "table_chevet", "south"), "i": ("c", "t1_table_chevet", "south"), "l": ("m", "lit_double", "south"), "n": ("m", "bibliotheque", "west"), "g": ("c", "t2_commode", "east"),
        "h": ("m", "armoire_chambre", "north"), "e": [("c", "t1_meuble_vasque", "east"), ("mh", "miroir_mural", "east", 2)], "f": ("m", "douche", "east"), "a": ("m", "baignoire", "south"),
        "c": ("m", "toilettes", "west"), "r": ("m", "porte_serviettes", "west"),
        "1": ("c", "t2_frigo", "south"), "2": ("m", "cuisine_meuble_bas", "south"), "3": ("m", "cuisine_evier", "south"), "4": ("c", "t1_cuisiniere", "south"), "5": ("m", "cuisine_plaques", "south"),
        "t": ("m", "table_cuisine", "south"), "x": ("m", "etal_bois", "north"), "y": ("c", "t2_etagere_conserves", "north"), "z": ("c", "t2_sacs_grain", "south"),
        "p": ("m", "lit_simple", "south"), "o": ("c", "t1_vestiaire", "south"), "8": ("m", "classeur_metal", "south"), "9": ("c", "t1_classeur_metal", "south"), "7": ("m", "cartons_archives", "north"),
    }), mur=m.mur, cloison=bl, sols=("d:carreaux_terre_cuite",), plafond="d:bois_palmier")
    # ------------------------------------------------------------------ rez-de-chaussée : aile est
    Etage(v, 36, 1, 0, 4, """
##MM##MM##
#b..c....#
#........#
#..e.L.f.K
d........K
#.......a#
#%%%G%%%%#
#5...A..B#
#..iL...i#
#.C.D..E.#
##########
##########
#l..m..n.#
#.......p#
#..q.....K
W....L...K
#..q....p#
#.......p#
#o..r....#
#%%%%%%%%#
#J.t.t.t.#
#........#
W....L...#
#........#
#s.s.s.J.#
#%%%%%%%%#
#j.......#
#........#
W........#
#........#
#%%%%%%%%#
W.w.x...y#
#........H
#........H
#........H
#........H
#.......z#
#%%%%%%%%#
#1..2...3#
#........#
d....L...K
#4..4..6.#
###M##M###
""", dict(com, **{
        "a": ("m", "bibliotheque", "west"), "b": ("c", "t3_caisse_preuves", "south"), "c": ("c", "t4_cantine_officier", "south"), "e": ("m", "table_renversee", "south"), "f": ("c", "t3_valise_arme", "south"),
        "5": ("c", "t3_etagere_archives", "south"), "A": ("c", "t2_etagere_archives_penchee", "south"), "B": ("m", "cartons_archives", "west"), "C": ("m", "etagere_archives", "north"), "D": ("c", "t3_cartons_eventres", "north"), "E": ("c", "t3_classeur_ouvert", "north"), "i": ("m", "papiers_au_sol", "south"),
        "l": ("c", "t3_armoire_fusils", "south"), "m": ("m", "ratelier_vide", "south"), "n": ("c", "t3_ratelier_chasse", "south"), "p": ("m", "casier_militaire", "west"), "q": ("m", "table_cuisine", "south"),
        "o": ("c", "munitions2_loot_munitions_3", "north"), "r": ("c", "t3_caisse_cartouches", "north"), "t": ("m", "etagere_poteries", "south"), "s": ("b", "barrel[facing=up]"),
        "w": ("c", "t1_etagere_garage", "south"), "x": ("c", "t2_etabli", "south"), "y": ("c", "t1_pneus", "west"), "z": ("c", "t1_jerricans", "west"),
        "H": ("bloc_mur", "d:tole_blanche", 1, 4),
        "1": ("m", "bureau_metal", "south"), "2": ("c", "t3_casier_police", "south"), "3": ("m", "casier_militaire", "west"), "4": ("m", "chaise_bureau", "north"), "6": ("c", "t3_sac_tactique", "north"),
    }), mur=m.mur, cloison=bl, sols=("d:dallage_sable",), plafond="d:bois_palmier")
    # ------------------------------------------------------------------ rez-de-chaussée : salle d'audience, galeries, jardin, vestibule
    g19 = "~" * 19
    L = ["##K#K##K#K##K##K#K##K#K##", "J.......................J", "." * 25, "....O...O.......O...O....", "." * 25, "." * 25, "." * 25, "." * 25, "....O...O.......O...O....", "." * 25, "J.......................J",
         "##MM##MM###VVV###MM##MM##", ",,L,,,,,,,,,L,,,,,,,,,L,,", "," * 25, ",,PAAPAA###,,,###AAPAAP,,"]
    for r in range(15, 30):
        c = "P" if r in (17, 20, 24, 27) else "," if 21 <= r <= 23 else "A"
        L.append(",," + c + g19 + c + ",,")
    L += [",,PAAPAA###,,,###AAPAAP,,", "," * 25, ",,L,,,,,,,,,L,,,,,,,,,L,,", "#%%d%%%##AAMMMAA##%%%d%%#",
          "#a..bc.%B.......B%1..2.3#", "#......%.........%......#", "#.g..+.%.........%.4....#", "#......d....u....d......#", "#b.f...%.........%5....6#", "#..L.+.%B.......B%...L..#", "v.i....%.........%......v",
          "#ee.r.h%.........%7..8..#", "##MM###%###VVV###%###MM##"]
    Etage(v, 11, 1, 0, 4, "\n".join(L), dict(com, **{
        "a": ("m", "bureau_travail", "south"), "b": ("m", "classeur_metal", "east"), "c": ("c", "t1_classeur_metal", "south"), "g": ("m", "bureau_renverse", "south"), "f": ("m", "chaise_bureau_renversee", "south"),
        "e": ("m", "cartons_eventres", "north"), "h": ("c", "t1_cartons_ecrases", "north"), "i": ("m", "plante_morte", "north"), "B": ("m", "banquette_orientale", "south"), "+": ("m", "papiers_au_sol", "south"), "r": ("m", "classeur_ouvert", "north"),
        "1": ("c", "t3_bureau_police", "south"), "2": ("m", "casier_militaire", "south"), "3": ("c", "t3_gilet_caisse", "west"), "4": ("m", "chaise_bois_renversee", "south"), "5": ("m", "ratelier_vide", "east"),
        "6": ("m", "casier_militaire", "west"), "7": ("c", "t3_sac_police", "north"), "8": ("m", "banc_eglise", "north"),
    }), mur=m.mur, cloison=m.mur, sols=("white_wool", "d:carreaux_terre_cuite"), dehors="d:dallage_sable", plafond="d:bois_cedre", teinte="blanc")
    # ------------------------------------------------------------------ étage : ailes ouest et est, pièces du sud
    com2 = dict(com, **{"V": ("vide", 3)})
    Etage(v, 1, 1, 5, 4, """
###M##M###
#aa.aa.aa#
#........#
K.X..Y..=#
K..Z..;.=#
#...+...=#
#....*b..#
K......t.#
K.T.+..!.#
#&&&..&@&#
#####v####
#####d####
#(..e....#
#.l....j.#
K...QQ...#
K...QQ...D
#........#
#.h....n.#
#%%%%%%%%#
#1..2...3#
#........#
K....L...D
K........#
#4..5..6.#
#........#
#%%%%%%%%#
#........#
#........W
#........#
#........#
#%%%%%%%%#
#7.......#
#8.QQQ...D
#8.QpQ...#
K8.QQQL..#
K8.......#
#7.....n.#
#%%%%%%%%#
#(..e....#
#.l......#
K.....L..D
#.h....w.#
###M##M###
""", dict(com2, **{
        "a": ("m", "bibliotheque", "south"), "&": ("m", "bibliotheque", "north"), "@": ("c", "t1_bibliotheque", "north"), "b": ("m", "table_cuisine", "south"), "+": ("m", "papiers_au_sol", "south"), "=": ("m", "bibliotheque", "west"),
        ";": ("m", "etagere_archives", "north"), "X": ("c", "t3_etagere_archives", "south"), "Y": ("c", "t3_etagere_archives_penchee", "south"), "Z": ("c", "t2_etagere_archives", "north"), "T": ("c", "t3_etagere_archives_tombee", "south"), "*": ("m", "cartons_eventres", "south"), "t": ("m", "chaise_bois", "north"), "!": ("m", "chaise_bois_renversee", "south"), "(": ("m", "table_chevet", "south"), "e": ("c", "t1_table_chevet", "south"),
        "l": ("m", "lit_double", "south"), "j": ("m", "fauteuil_use", "west"), "h": ("m", "armoire_chambre", "north"), "n": ("c", "t2_commode", "north"),
        "1": ("m", "baignoire", "south"), "2": ("m", "lavabo_colonne", "south"), "3": ("m", "toilettes", "west"), "4": ("m", "douche", "east"), "5": ("c", "t1_panier_linge", "north"), "6": ("m", "machine_a_laver", "north"),
        "7": ("m", "lampadaire_salon", "east"), "8": ("m", "banquette_orientale", "east"), "p": ("m", "table_plateau", "south"), "w": ("c", "t2_valises_anciennes", "north"),
    }), mur=m.mur, cloison=bl, sols=("d:bois_palmier",), plafond="d:bois_palmier")
    Etage(v, 36, 1, 5, 4, """
###M##M###
#(..e....#
#.l......#
#...QQ...K
#...QQ...K
#.h......#
#%%%%%d%%#
#4......1#
#...L...3K
#.......2#
######v###
######d###
#(..e....#
#.l......#
#....QQ..K
D....QQ..K
#......j.#
#.h....n.#
#%%%%%%%%#
#4......1#
#........#
D....L...K
#.......3#
#5..6....#
#........#
#%%%%%%%%#
#........#
W........#
#........#
#........#
#%%%%%%%%#
#g.g..kk.#
D........#
#..b..b..#
#....L...K
#..b..b..K
#&.....w.#
#%%%%%%%%#
#(..e....#
#.l....t.#
D.....L..K
#.h....w.#
###M##M###
""", dict(com2, **{
        "(": ("m", "table_chevet", "south"), "e": ("c", "t2_armoire", "south"), "l": ("m", "lit_defait", "south"), "h": ("m", "armoire_chambre", "north"),
        "t": ("m", "bureau_chambre", "west"), "1": ("m", "toilettes", "west"), "2": ("m", "toilettes", "west"), "3": ("m", "lavabo_colonne", "west"), "4": ("m", "baignoire", "south"), "5": ("c", "t2_trousse_secours", "north"),
        "6": ("m", "machine_a_laver", "north"), "j": ("m", "fauteuil_use", "west"), "n": ("c", "t2_commode", "north"), "g": ("m", "classeur_metal", "south"), "&": ("m", "classeur_metal", "north"), "k": ("m", "bibliotheque", "south"),
        "b": ("m", "bureau_travail", "south"), "w": ("c", "t2_valise", "north"),
    }), mur=m.mur, cloison=bl, sols=("d:bois_palmier",), plafond="d:bois_palmier")
    R = ("b", "d:balustrade_bois")
    p6 = "R" * 5
    H = ["##K#K##K#K##K##K#K##K#K##"] + ["^" * 25] * 10 + ["##K#K##K###^^^###K##K#K##", "~" * 25, "~" * 25, "gggggggg^^^^^^^^^gggggggg"]
    for r in range(15, 30):
        c = "O" if r in (17, 22, 27) else "R"
        H.append(",," + c + "^" * 19 + c + ",,")
    H += [",,ORRORRO" + "RRRRRRR" + "ORRORRO,,", "," * 25, ",,,L,,,,,,,,L,,,,,,,,L,,,", "#%%d%%%%%%%%d%%%%%%%%d%%#",
          "#a..b..%..QQQQQ..%c....e#", "#......%i.QQQQQ.j%......#", "#......%..tttt...%......#", "#...L..%....u....%..f...#", "#......%.........%......#", "#......%i.......j%...L..#", "v......%.........%......v",
          "#h..h..%.........%g...g.#", "##MM###%#MMMMMMM#%###MM##"]
    Etage(v, 11, 1, 5, 4, "\n".join(H), dict(com2, **{
        "O": ("col", "stripped_spruce_log"), "R": R, "g": ("garde", m.muret), "a": ("c", "t2_malle", "south"), "b": ("m", "portant_vetements", "south"), "h": ("m", "cartons_archives", "north"),
        "t": lambda v, x, y, z: v.meuble(x, y + 1, z, "table_cuisine", "south") if x % 2 else None, "i": ("m", "fauteuil_use", "east"), "j": ("m", "fauteuil_use", "west"),
        "c": ("c", "t4_poste_radio", "south"), "e": ("m", "casier_militaire", "west"), "f": ("m", "table_tactique", "south"),
    }), mur=m.mur, cloison=bl, sols=("d:bois_palmier", "d:bois_palmier"), dehors="d:carreaux_terre_cuite", plafond="d:bois_cedre", teinte="blanc")
    # ------------------------------------------------------------------ salle d'audience : murs hauts, plafond de cèdre, coupole, estrade
    v.vide(11, 5, 2, 35, 9, 11)
    v.boite(11, 10, 2, 35, 10, 11, "d:bois_cedre")
    for x in (15, 19, 27, 31):
        for z in (4, 9):
            v.boite(x, 1, z, x, 9, z, "d:pilier_sable")
            v.pose(x, 0, z, "d:pierre_sable")
    def peau(x, z, mx, mz):                                                           # deuxième peau : zellige, enduit, stuc ; les ouvertures du mur restent ouvertes
        for y in range(1, 10):
            if v.nom_de(mx, y, mz).endswith(("pierre_sable", "enduit_blanc")):
                v.pose(x, y, z, "d:zellige_bleu" if y < 3 else "d:stuc_sculpte" if y in (5, 9) else bl)
            else:
                v.pose(x, y, z, "air")
    for x in range(11, 36):
        peau(x, 2, x, 1)
        peau(x, 11, x, 12)
    for z in range(3, 11):
        peau(11, z, 10, z)
        peau(35, z, 36, z)
    v.boite(20, 1, 3, 26, 1, 5, "white_wool")                                         # estrade, siège, tapis d'honneur
    for x in range(20, 27):
        v.pose(x, 1, 6, "d:pierre_sable_escalier[facing=north,half=bottom]")
    v.meuble(23, 2, 3, "fauteuil_use", "south")
    v.pose(21, 2, 3, "d:lampe_orientale_sol"); v.pose(25, 2, 3, "d:lampe_orientale_sol")
    v.pose(20, 2, 4, "d:jarre[taille=grand]"); v.pose(26, 2, 4, "d:jarre[taille=grand]")
    D.tapis(v, 22, 7, 24, 11, 1, "berbere")
    for x, f in ((12, "east"), (34, "west")):
        for z in (6, 7, 8):
            v.meuble(x, 1, z, "banquette_orientale", f)
    v.conteneur(17, 1, 3, "t2_coffre_bois", "south"); v.conteneur(29, 1, 3, "t3_coffre_chasse", "south")
    v.meuble(29, 1, 7, "table_renversee", "south"); v.pose(17, 1, 8, "d:gravats[taille=petit]")
    v.vide(19, 10, 3, 27, 12, 10)                                                     # tambour et coupole au centre
    v.murs(18, 10, 2, 28, 14, 11, m.mur)
    v.boite(19, 10, 3, 27, 14, 10, "air")
    for x in (20, 22, 24, 26):
        for z, f in ((2, "north"), (11, "south")):
            D.fenetre(v, x, 12, z, f, "claustra", 2)
    for z in (4, 6, 7, 9):
        for x, f in ((18, "west"), (28, "east")):
            D.fenetre(v, x, 12, z, f, "claustra", 2)
    v.boite(18, 15, 2, 28, 15, 11, m.dalle + "[type=bottom]")
    v.boite(19, 15, 3, 27, 15, 10, bl)
    D.coupole(v, 23, 6.5, 15, 4.6, bl, h=6)
    v.vide(20, 15, 4, 26, 15, 9)
    v.boite(23, 21, 6, 23, 21, 7, "d:pierre_sable_dalle[type=bottom]")
    v.boite(23, 11, 6, 23, 20, 6, "chain")
    v.pose(23, 10, 6, "d:lustre_oriental")
    # ------------------------------------------------------------------ iwans du jardin, galerie haute couverte
    for z in (15, 31):                                                                # façades nord et sud du jardin : 3 de large, 6 de haut
        v.boite(19, 0, z, 27, 9 if z == 15 else 4, z, m.mur)
        _baie_centrale(v, 22, 24, z, z, 1, 6 if z == 15 else 4, "x", m.mur)
        if z == 15:
            v.boite(19, 8, z, 27, 8, z, "d:pierre_sable_frise")
            v.boite(19, 10, z, 27, 10, z, m.dalle + "[type=bottom]")
            v.boite(21, 7, z, 25, 7, z, "d:zellige_bleu")
    v.vide(22, 1, 12, 24, 5, 12)
    for x, f in ((22, "west"), (24, "east")):
        v.pose(x, 5, 12, "d:pierre_sable_escalier[facing=%s,half=top]" % f)
    for x in (13, 33):                                                                # passages ouest et est vers le jardin : linteau de bois
        v.vide(x, 1, 22, x, 3, 24)
        v.boite(x, 5, 22, x, 5, 24, "d:bois_palmier")
    v.boite(13, 4, 16, 13, 4, 30, "d:stuc_sculpte"); v.boite(33, 4, 16, 33, 4, 30, "d:stuc_sculpte")
    for x in (13, 33):
        v.boite(x, 4, 21, x, 4, 25, "stripped_dark_oak_log[axis=z]")
    v.boite(14, 4, 15, 18, 4, 15, "d:stuc_sculpte"); v.boite(28, 4, 15, 32, 4, 15, "d:stuc_sculpte")
    v.boite(14, 4, 31, 18, 4, 31, "d:stuc_sculpte"); v.boite(28, 4, 31, 32, 4, 31, "d:stuc_sculpte")
    # ------------------------------------------------------------------ jardin : canaux en croix, bassin central, quatre carrés plantés
    v.boite(14, 0, 16, 32, 0, 30, "d:dallage_sable")
    for x0, x1 in ((15, 20), (26, 31)):
        for z0, z1 in ((17, 20), (26, 29)):
            D.massif(v, x0, z0, x1, z1, 0, alea, plantes=("azalea", "flowering_azalea", "fern", "tall_grass", "poppy"))
    for x in range(15, 32):
        v.pose(x, -1, 23, "d:zellige_bleu"); v.pose(x, 0, 23, "water")
    for z in range(17, 30):
        v.pose(23, -1, z, "d:zellige_bleu"); v.pose(23, 0, z, "water")
    v.boite(20, 0, 20, 26, 0, 26, "d:pierre_sable")
    v.boite(21, -1, 21, 25, -1, 25, "d:zellige_bleu"); v.boite(21, 0, 21, 25, 0, 25, "water")
    v.murs(20, 1, 20, 26, 1, 26, m.dalle + "[type=bottom]")
    for x, z in ((23, 20), (23, 26), (20, 23), (26, 23)):
        v.pose(x, 1, z, "air"); v.pose(x, 0, z, "water")
    v.pose(23, 0, 23, "d:pierre_sable"); v.pose(23, 1, 23, "d:pierre_sable_mur"); v.pose(23, 2, 23, m.dalle + "[type=bottom]")
    for x, z, h in ((16, 18, 9), (30, 18, 8), (16, 28, 8), (30, 28, 10)):
        v.pose(x, 1, z, "air"); v.pose(x, 2, z, "air")
        D.palmier(v, x, 1, z, h, alea)
    for x, z in ((19, 18), (27, 28)):                                                 # deux orangers
        D.arbuste(v, x, 1, z)
    # ------------------------------------------------------------------ escaliers des deux ailes
    for x in (2, 37):
        v.volee(x + 1, 1, 27, "east", 5, m.esc, sous=m.mur)
        v.volee(x + 1, 6, 30, "east", 6, m.esc, sous=m.mur)
    # ------------------------------------------------------------------ toits, garde-corps, kiosques
    D.toit(v, 1, 1, 10, 43, 11, m, "chaperon", bouts="", sol="d:enduit_sable")
    D.toit(v, 36, 1, 45, 43, 11, m, "chaperon", bouts="", sol="d:enduit_sable")
    D.toit(v, 10, 34, 36, 43, 11, m, "plein", cotes="", bouts="", sol="d:enduit_sable")
    v.boite(11, 11, 1, 17, 11, 12, "d:enduit_sable"); v.boite(29, 11, 1, 35, 11, 12, "d:enduit_sable")
    for a, b in ((11, 17), (29, 35)):
        for z in (1, 12):
            v.boite(a, 11, z, b, 12, z, m.mur); v.boite(a, 13, z, b, 13, z, m.dalle + "[type=bottom]")
    for x in range(10, 37):                                                           # garde-corps du corps sud côté jardin et côté rue
        v.pose(x, 12, 34, m.muret)
        v.pose(x, 12, 43, m.mur)
        if x % 3 != 1:
            v.pose(x, 13, 43, m.mur)
    for x in (10, 36):                                                                # passages entre les ailes et les toits du milieu
        for z in list(range(35, 43)) + list(range(2, 12)):
            v.vide(x, 12, z, x, 14, z)
    for x0 in (3, 38):
        v.vide(x0, 11, 30, x0 + 5, 13, 30)
        v.volee(x0, 6, 30, "east", 6, m.esc, sous=m.mur)
        v.boite(x0, 12, 29, x0 + 4, 12, 29, m.muret)
    # toit léger des galeries hautes
    v.boite(11, 10, 16, 13, 10, 33, "d:bois_palmier"); v.boite(33, 10, 16, 35, 10, 33, "d:bois_palmier"); v.boite(11, 10, 31, 35, 10, 33, "d:bois_palmier")
    v.boite(11, 11, 16, 13, 11, 33, m.dalle + "[type=bottom]"); v.boite(33, 11, 16, 35, 11, 33, m.dalle + "[type=bottom]"); v.boite(11, 11, 31, 35, 11, 33, m.dalle + "[type=bottom]")
    for x, z in ((3, 3), (38, 3), (3, 36), (38, 36)):
        _kiosque(v, x, z, 12)
    # ------------------------------------------------------------------ grand portail
    v.boite(17, -3, 44, 29, 15, 45, m.mur)
    v.boite(17, 11, 43, 29, 15, 43, m.mur)
    _baie_centrale(v, 22, 24, 43, 45, 1, 6, "x", m.mur)
    for x in (18, 28):
        v.boite(x, 0, 45, x, 14, 45, "d:pilier_sable")
    v.boite(20, 1, 45, 20, 9, 45, "d:pierre_sable_frise"); v.boite(26, 1, 45, 26, 9, 45, "d:pierre_sable_frise")
    v.boite(20, 9, 45, 26, 9, 45, "d:pierre_sable_frise")
    v.boite(21, 8, 45, 25, 8, 45, "d:zellige_bleu"); v.boite(21, 7, 45, 21, 8, 45, "d:zellige_bleu"); v.boite(25, 7, 45, 25, 8, 45, "d:zellige_bleu")
    for x in (21, 23, 25):
        D.fenetre(v, x, 11, 45, "south", "moucharabieh", 2)
        v.boite(x, 11, 43, x, 12, 44, "air")
    v.vide(18, 11, 43, 28, 13, 43)
    v.boite(17, 14, 43, 29, 14, 44, "d:bois_cedre"); v.vide(18, 12, 44, 28, 13, 44)
    v.boite(17, 16, 43, 29, 16, 45, m.dalle + "[type=bottom]")
    for x in range(17, 30, 2):
        v.pose(x, 16, 45, m.mur); v.pose(x, 17, 45, m.dalle + "[type=bottom]")
    v.boite(21, 1, 43, 21, 5, 44, "d:bois_cedre"); v.boite(25, 1, 43, 25, 5, 44, "d:bois_cedre")   # vantaux ouverts
    for x in (19, 27):
        v.pose(x, 4, 46, "d:lanterne_orientale_murale[facing=south]")
    # garage
    v.vide(45, 1, 33, 45, 4, 36)
    v.boite(45, 4, 33, 45, 4, 36, "d:tole_blanche")
    v.conteneur(41, 1, 35, "vehicules_voiture_civile_5_rouge", "east")
    # façade de la rue : soubassement, bandeau, contreforts, fenêtres
    D.bande(v, 1, 1, 45, 43, 5, m, "d:pierre_sable_frise")
    D.user(v, 1, 1, 1, 45, 10, 43, m, 0.05)
    for x in (3, 9, 13, 33, 37, 43):                                                  # pilastres de la façade
        v.boite(x, -2, 44, x, 9, 44, m.mur)
        v.pose(x, 10, 44, m.dalle + "[type=bottom]")
    for x in range(1, 46, 2):
        if v.libre(x, 10, 44):
            D.bout(v, x, 10, 44, "south")
    v.entree(23, 46); v.entree(1, 18, "west", principale=False); v.entree(45, 34, "east", principale=False)
    D.abimer(v, o.get("degats"), lambda: trou_toit(v, 40, 15, 3), lambda: mur_ouvert(v, 1, 1, 24, "west", 5, 4), lambda: trou_toit(v, 5, 6, 3, percer=2))
