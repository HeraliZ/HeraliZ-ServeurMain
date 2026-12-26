"""Maisons du désert : riad à patio, maison étroite de médina, maison de potier, ferme de l'oasis, maison riche."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import _desert as D  # noqa: E402
from _desert import BLANC, BRIQUE, CREME, GRIS, JARRE, JARRE_M, JARRE_P, LAMPE, LAMPE_SOL, LUSTRE, OCRE, PISE, SABLE, Etage  # noqa: E402
from _degats import incendie, mur_ouvert, plancher_effondre, tas, trou_toit, verdure  # noqa: E402
from _desert import batiment  # noqa: E402

Z = ("mirage",)


# ======================================================================================================================= 1. riad à patio
@batiment("desert_maison_patio", "maison", (24, 19, 26), niveau=2, zones=Z, cave=3, note="riad : patio à fontaine, galeries d'arcades, 3 chambres, terrasse et belvédère")
def desert_maison_patio(v, alea, o):
    m = [SABLE, BLANC][int(o.get("matiere", alea.integers(2)))]
    t = m.arc
    zel = ["d:zellige_bleu", "d:zellige_vert", "d:zellige_ocre"][int(alea.integers(3))]
    porte = ["d:porte_orientale", "d:porte_orientale_bleue", "d:porte_orientale_verte"][int(alea.integers(3))]
    pil = "d:enduit_blanc" if m.arc == "blanc" else "d:pilier_sable"
    v.boite(1, -3, 1, 22, -1, 23, m.bas)                                             # fondations
    leg = {
        "D": ("porte", porte), "d": ("porte", "dark_oak_door"), "G": ("porte", porte), "S": ("porte", "d:porte_cloutee_sombre"),
        "M": ("fen", "moucharabieh", 2, 1), "K": ("fen", "claustra", 1, 2), "B": ("fen", "volets", 2, 0), "W": ("arc", t), "A": ("arc2", t),
        "P": ("bloc_mur", pil, 1, 3), "L": LAMPE, "J": JARRE, "j": JARRE_M, "u": [("b", "d:tapis_berbere"), LUSTRE], "q": ("b", "d:tapis_berbere"),
        # salle de bain
        "a": ("m", "baignoire", "south"), "b": [("m", "lavabo_colonne", "east"), ("mh", "miroir_mural", "east", 2)], "c": ("m", "toilettes", "west"), "e": ("c", "t1_panier_linge", "west"),
        # chambre d'amis
        "f": ("m", "lit_double", "east"), "g": ("m", "table_chevet", "east"), "i": ("c", "t1_table_chevet", "east"), "h": ("c", "t2_armoire", "north"),
        # buanderie
        "k": ("m", "machine_a_laver", "north"), "l": ("c", "t1_lave_linge", "north"), "n": ("m", "corde_linge", "south"),
        # salon
        "o": ("m", "banquette_orientale", "south"), "p": ("m", "table_plateau", "south"), "r": ("c", "t2_buffet", "north"), "s": ("m", "lampadaire_salon", "north"),
        "O": ("m", "banquette_orientale_angle", "south"),
        # bureau
        "v": ("m", "bureau_travail", "south"), "w": ("m", "chaise_bureau", "north"), "x": ("m", "bibliotheque", "west"), "y": ("c", "t1_bibliotheque", "west"), "z": ("m", "cartons_archives", "north"),
        # cuisine
        "1": ("m", "refrigerateur", "south"), "2": [("m", "cuisine_meuble_bas", "south"), ("mh", "cuisine_meuble_haut", "south", 2)], "3": ("m", "cuisine_evier", "south"),
        "4": ("c", "t1_cuisiniere", "south"), "5": ("c", "t2_etagere_conserves", "east"), "6": ("m", "table_cuisine", "south"), "7": ("m", "chaise_bois", "east"),
        "8": ("m", "chaise_bois_renversee", "west"), "9": ("m", "etagere_poteries", "north"),
        # entrée, échoppe
        "0": ("c", "t1_range_chaussures", "north"), "@": ("m", "comptoir_accueil", "south"), "$": ("c", "t2_machine_coudre", "east"), "&": ("m", "portant_vetements", "south"),
        "*": ("m", "rouleaux_tapis", "south"),
    }
    rdc = Etage(v, 1, 1, 0, 4, """
##K####K######K####K##
#a..c%oooooooooo%v..x#
#....%.qqqqqqqq.%.w.y#
#b...%.qqqup.qq.d...x#
#..e.%s........r%Lz..#
##d###MM##GG##MM######
#g...#,,L,,,,L,,#jjjJ#
#....d,,,,,,,,,,W....#
#.f..#PAAPAAPAAP#....#
#i...M~~~~~~~~~~#....#
#....M~~~~~~~~~~#....#
#h..j#~~~~~~~~~~#....#
######~~~~~~~~~~#....#
#n..j#~~~~~~~~~~#....#
#....#PAAPAAPAAP#....#
#....d,,,,,,,,,,W....#
#kl.J#,,L,,,,L,,#jj..#
#######d###W##########
#12234...%J....J%&.**#
#5.......%......%....#
#...76.8.d......d@@..#
#9....J..%0...L.%..$.#
###K##K####K##D###SBB#
""", leg, mur=m.mur, sols=("d:carreaux_terre_cuite", "d:dallage_sable"), dehors="d:dallage_sable", plafond="d:bois_palmier", teinte=t)
    leg2 = dict(leg, **{
        "R": ("b", "d:balustrade_bois"), "O": ("col", "stripped_spruce_log"), "g": ("garde", m.muret), "C": ("fen", "claustra", 2, 1), "E": ("vide", 3),
        "l": ("m", "lit_simple", "south"), "b": ("m", "table_chevet", "south"), "n": ("c", "t2_armoire", "west"), "z": ("c", "t2_valises_anciennes", "north"),
        "a": ("m", "lit_enfant", "south"), "c": ("m", "table_chevet", "south"), "e": ("c", "t1_coffre_jouets", "south"), "f": ("m", "bibliotheque", "south"), "h": ("m", "pupitre_ecole", "west"),
        "k": ("m", "armoire_chambre", "north"), "i": ("m", "banquette_orientale", "east"), "I": ("b", "d:coussin_bleu"), "p": ("m", "table_plateau", "south"), "Q": ("b", "d:tapis_kilim"),
        "s": ("m", "armoire_chambre", "south"), "t": ("m", "table_chevet", "east"), "v": ("m", "lit_defait", "east"), "w": ("c", "t2_commode", "west"), "x": ("c", "t1_table_chevet", "east"),
        "1": ("m", "douche", "south"), "2": ("m", "toilettes", "west"), "3": [("m", "lavabo_colonne", "east"), ("mh", "miroir_mural", "east", 2)],
        "4": ("m", "baignoire", "north"), "5": ("c", "t2_trousse_secours", "west"), "6": ("m", "corde_linge", "north"), "7": ("m", "etagere_poteries", "north"), "8": ("c", "t1_cartons_demenagement", "south"),
        "9": ("m", "plante_pot", "south"), "D": ("porte", "d:porte_orientale", "south"),
    })
    Etage(v, 1, 1, 5, 3, """
##K####M######M####M##
#.b.n#..c...ef..#8..J#
#l...#.a.a......#....#
#....#...qqqq..h#...j#
#z...#.k........#jj..#
###d##MM##d###MM####D#
#i.Ii#,,L,,,,L,,#~~~~g
#iQQ.W,,,,,,,,,,W~~~~g
#iQp.#ORRORRORRO#~~~~g
#iQQ.M^^^^^^^^^^g~~~~g
#i.I.M^^^^^^^^^^g~~~~g
#...i#^^^^^^^^^^g~~~~g
C.QQpM^^^^^^^^^^g~~~~g
C.QQ.M^^^^^^^^^^g~~~~g
#I..j#ORRORRORRO#~~~~g
#....W,,,,,,,,,,W~~~~g
#J..j#,,L,,,,L,,#~~~~g
#######d###d#####~~~~g
#t.s.....%1....2#j~~jg
#........%......#~~~~g
#.v.qqq.w%3.....#~~~~g
#x......y%...4.5#~6~7g
###EEEE#####K####ggggg
""".replace("y%", ".%").replace("C.QQpM", "CiQQ.M").replace("C.QQ.M", "CiQp.M"), leg2, mur=m.mur, sols=("d:bois_palmier", "d:bois_palmier"), dehors="d:carreaux_terre_cuite",
          plafond="d:bois_palmier", teinte=t)
    v.boite(11, 5, 19, 16, 5, 22, "white_wool")                                       # sols carrelés des salles d'eau
    for z in (7, 12):                                                                 # deux banquettes de l'autre côté du salon, face à face
        if "banquette" in v.nom_de(5, 6, z):
            v.pose(5, 6, z, "air"); v.meuble(5, 6, z, "banquette_orientale", "west")
    v.boite(2, 0, 2, 5, 0, 5, "white_wool")
    D.plafonner(v, 18, 2, 21, 5, 4)                                                   # plafond de bois sous la terrasse est
    D.plafonner(v, 18, 7, 21, 22, 4)
    v.volee(20, 1, 15, "north", 5, "d:bois_palmier_escalier", largeur=2, sous=m.mur)    # escalier vers la terrasse, le long du mur est
    v.boite(19, 6, 11, 19, 6, 15, m.muret)                                            # garde-corps autour de la trémie
    v.boite(20, 6, 15, 21, 6, 15, m.muret)
    # patio : bassin, deux massifs, un palmier qui dépasse des toits
    D.bassin(v, 9, 11, 14, 13, 0, fond=zel, bord=zel)
    D.massif(v, 7, 13, 8, 14, 0, alea)
    D.massif(v, 15, 10, 16, 11, 0, alea)
    v.pose(7, 1, 14, "air")
    D.palmier(v, 7, 1, 14, 9, alea)
    v.pose(16, 1, 14, "d:jarre[taille=grand]")
    v.pose(7, 1, 10, "d:jarre[taille=moyen]")
    # toits à deux niveaux, escalier extérieur de la terrasse est
    D.toit(v, 1, 1, 22, 6, 10, m, cotes="nw", bouts="", style="chaperon")
    v.boite(1, 10, 7, 17, 10, 9, m.mur)
    v.boite(1, 10, 10, 6, 10, 14, m.mur)
    D.toit(v, 1, 15, 17, 23, 10, m, cotes="sw", bouts="s", style="chaperon")
    for z in range(7, 15):
        v.pose(1, 11, z, m.mur)
        v.pose(1, 12, z, m.dalle + "[type=bottom]")
    D.parapet(v, 17, 15, 17, 23, 11, m, "chaperon", "e")
    D.parapet(v, 22, 1, 22, 6, 11, m, "chaperon", "e")
    for x in range(6, 18):                                                            # bord du patio : muret bas
        v.pose(x, 11, 9 if x > 6 else 9, m.muret)
        v.pose(x, 11, 15, m.muret)
    for z in range(9, 16):
        v.pose(6, 11, z, m.muret)
    for x in range(18, 23):
        v.pose(x, 11, 6, m.muret if x != 18 else "air")
    v.volee(18, 6, 15, "north", 5, m.esc, sous=m.mur)
    v.boite(18, 6, 7, 18, 10, 10, m.mur)
    v.vide(18, 11, 6, 18, 13, 10)
    # façade : soubassement, frise à l'étage, portail, balcon fermé, auvent de l'échoppe
    D.socle(v, 1, 1, 22, 23, m, 1)
    D.bande(v, 1, 23, 22, 23, 5, m, "d:pierre_sable_frise")
    D.portail(v, 15, 23, m)
    D.oriel(v, 4, 7, 23, 5)
    D.auvent(v, 19, 21, 24, 3, "south", "rouge")
    D.pergola(v, 18, 18, 21, 22, 6, 3, toile_=True)
    v.pose(8, 11, 4, "d:antenne_parabolique[facing=south]")
    v.conteneur(4, 11, 3, "t2_tonneau", "south")
    v.pose(13, 3, 24, "d:lanterne_orientale_murale[facing=south]")
    v.pose(12, 1, 24, "d:jarre[taille=grand]")
    D.user(v, 1, 0, 1, 22, 9, 23, m, 0.07)
    v.entree(15, 25)
    v.entree(19, 24, principale=False)
    D.abimer(v, o.get("degats"), lambda: trou_toit(v, 13, 3, 3), lambda: mur_ouvert(v, 1, 1, 9, "west", 4, 4), lambda: trou_toit(v, 4, 20, 3))


# ======================================================================================================================= 2. maison étroite de médina
@batiment("desert_maison_medina", "maison", (11, 20, 19), niveau=2, zones=Z, cave=3, note="maison étroite à 3 niveaux, étage en encorbellement et moucharabieh, toit habité")
def desert_maison_medina(v, alea, o):
    m = [BLANC, SABLE][int(o.get("matiere", alea.integers(2)))]
    t = m.arc
    porte = ["d:porte_orientale_bleue", "d:porte_orientale", "d:porte_orientale_verte"][int(alea.integers(3))]
    v.boite(1, -3, 1, 9, -1, 15, m.bas)
    com = {"d": ("porte", "dark_oak_door"), "D": ("porte", porte), "K": ("fen", "claustra", 1, 2), "k": ("fen", "claustra", 2, 1), "M": ("fen", "moucharabieh", 2, 1), "N": ("fen", "arc", 2, 1),
           "A": ("arc2", t), "W": ("arc", t), "L": LAMPE, "J": JARRE, "j": JARRE_M, "i": JARRE_P, "Q": ("b", "d:tapis_berbere"), "q": ("b", "d:tapis_kilim")}
    Etage(v, 1, 1, 0, 3, """
####K##D#
#1234.5.#
#.L.....#
#6.7t.8J#
#.......#
#d#######
#.......#
#......j#
#J......#
####AA###
#b..L..n#
#o.QQQ.m#
#o.QpQ..#
#O.....0#
##D##KK##
""", dict(com, **{
        "1": ("c", "t2_frigo", "south"), "2": [("m", "cuisine_meuble_bas", "south")], "3": ("m", "cuisine_evier", "south"), "4": ("c", "t1_cuisiniere", "south"), "5": ("m", "etagere_poteries", "south"),
        "6": ("m", "cuisine_meuble_casse", "east"), "7": ("m", "chaise_bois", "east"), "8": ("m", "chaise_bois_renversee", "west"), "t": ("m", "table_cuisine", "south"),
        "b": ("c", "t2_vaisselier", "south"), "n": ("m", "plante_morte", "south"), "o": ("m", "banquette_orientale", "east"), "O": ("m", "banquette_orientale", "east"), "p": ("m", "table_plateau", "south"),
        "m": ("m", "meuble_tele", "west"), "0": ("c", "t1_range_chaussures", "north"),
    }), mur=m.mur, sols=("d:carreaux_terre_cuite",), teinte=t)
    Etage(v, 1, 1, 4, 3, """
###K##M##
#a.c%.b.#
#...%l..#
#e..%..w#
#..f%L..#
#d#####d#
#.......#
k.......k
#.......#
#d#######
#.r....J#
#..L....#
#.QQQQQ.#
#.QQpQQ.#
#Ooooo.O#
##MMMMM##
""", dict(com, **{
        "a": ("m", "baignoire", "south"), "c": ("m", "toilettes", "west"), "e": [("c", "t1_meuble_vasque", "east"), ("mh", "miroir_mural", "east", 2)], "f": ("c", "t1_panier_linge", "north"),
        "b": ("m", "table_chevet", "south"), "l": ("m", "lit_enfant", "south"), "w": ("c", "t1_bureau_ecolier", "west"), "r": ("m", "bibliotheque", "south"),
        "o": ("m", "banquette_orientale", "north"), "O": ("m", "banquette_orientale", "north"), "p": ("m", "table_plateau", "north"),
    }), mur=m.mur, sols=("d:bois_palmier",), teinte=t)
    v.boite(2, 4, 2, 4, 4, 5, "white_wool")
    Etage(v, 1, 1, 8, 3, """
###M##M##
#s..x..y#
#...L...#
#u......#
#..z....#
#######d#
#.......#
k.......k
#.......#
#d#######
#.a...cf#
#..L....#
#..QQ.b.#
#..QQ...#
##N#N#N##
""", dict(com, **{
        "s": ("c", "t2_machine_coudre", "south"), "x": ("m", "metier_a_tisser", "south"), "y": ("m", "rouleaux_tapis", "west"), "u": ("m", "rouleaux_tapis", "east"), "z": ("c", "t2_malle", "north"),
        "a": ("m", "armoire_chambre", "south"), "f": ("c", "t2_commode", "west"), "b": ("m", "lit_double", "west"), "c": ("c", "t1_table_chevet", "west"),
    }), mur=m.mur, sols=("d:bois_palmier",), teinte=t)
    # toit : chape, kiosque de l'escalier sur toute la largeur, deux petites terrasses
    v.boite(1, 13, 1, 9, 13, 15, m.mur)
    Etage(v, 1, 6, 13, 2, """
#######D#
#.......#
k.......k
#.......#
#######D#
""", com, mur=m.mur, sols=(m.mur,), teinte=t)
    v.boite(1, 17, 6, 9, 17, 10, m.dalle + "[type=bottom]")
    D.parapet(v, 1, 1, 9, 5, 14, m, "chaperon", "nwe")
    D.parapet(v, 1, 11, 9, 15, 14, m, "chaperon", "swe")
    for c in str(o.get("ouvert", "")):                                                # rangée : on passe d'une terrasse à l'autre
        v.vide(1 if c == "w" else 9, 14, 12, 1 if c == "w" else 9, 16, 14)
    v.volee(3, 1, 7, "east", 4, "d:bois_palmier_escalier", sous=m.mur)
    v.volee(7, 5, 9, "west", 4, "d:bois_palmier_escalier", sous="d:bois_palmier")
    v.volee(3, 9, 7, "east", 5, "d:bois_palmier_escalier", sous="d:bois_palmier")
    D.pergola(v, 2, 12, 5, 14, 14, 3, toile_=True)
    v.meuble(3, 14, 13, "table_plateau", "south")
    v.pose(4, 14, 12, "d:coussin_rouge")
    v.pose(3, 14, 12, "d:coussin_bleu")
    v.meuble(8, 14, 14, "corde_linge", "north")
    v.conteneur(3, 14, 3, "t2_clapier", "south")
    v.pose(6, 14, 2, "d:antenne_parabolique[facing=south]")
    v.conteneur(8, 14, 2, "t2_tonneau", "south")
    # façade : l'étage avance d'un bloc sur la ruelle, posé sur des consoles ; corniche fleurie au-dessus
    v.boite(1, 4, 15, 9, 4, 16, m.mur)
    for x in (5, 9):
        v.pose(x, 3, 16, "dark_oak_stairs[facing=north,half=top]")
    v.boite(1, 8, 16, 9, 8, 16, m.mur)
    v.boite(1, 9, 16, 9, 9, 16, m.dalle + "[type=bottom]")
    for x in (3, 5, 7):
        v.pose(x, 9, 16, "air")
        v.meuble(x, 9, 16, "jardiniere", "south")
    D.socle(v, 1, 1, 9, 15, m, 1)
    for x in (2, 4):                                                                  # portail : deux piliers portent l'étage, arcade entre les deux
        v.boite(x, -2, 16, x, 3, 16, m.cadre)
    v.pose(3, 0, 16, m.cadre)
    D.arcade(v, 3, 1, 16, "x", t)
    v.pose(5, 2, 16, "d:lanterne_orientale_murale[facing=south]")
    v.pose(9, 1, 16, "d:jarre[taille=grand]")
    g = int(o.get("echoppe", alea.integers(4)))                                       # deux maisons sur quatre tiennent boutique sous une toile
    if g < 2:
        D.auvent(v, 6, 9, 17, 4, "south", ("rouge", "bleue", "safran")[(g + int(alea.integers(3))) % 3])
        v.pose(9, 1, 16, "air")
        v.conteneur(6, 1, 16, "nourriture1_etal_bois", "south") if g else v.meuble(6, 1, 16, "etal_bois", "south")
        v.meuble(8, 1, 16, "sacs_epices" if g else "etagere_poteries", "south"); v.meuble(9, 1, 16, "rouleaux_tapis" if g else "sacs_epices", "south")
    D.user(v, 1, 0, 1, 9, 12, 16, m, 0.08)
    v.entree(3, 17)
    v.entree(8, 0, "north", principale=False)
    D.abimer(v, o.get("degats"), lambda: trou_toit(v, 6, 13, 2.6), lambda: mur_ouvert(v, 9, 5, 12, "east", 3, 3), lambda: incendie(v, 1, 8, 1, 9, 12, 5, 0.6))


# ======================================================================================================================= 3. maison de potier
def _mur_cour(v, m, h=3):
    """Mur de cour : h de haut, coiffé d'une dalle."""
    def f(v, x, y, z):
        v.boite(x, y - 3, z, x, y + h, z, m.mur)
        v.pose(x, y + h + 1, z, m.dalle + "[type=bottom]")
    return f


@batiment("desert_maison_potier", "maison", (21, 16, 23), niveau=2, zones=Z, cave=3, note="atelier de potier ouvert sur la rue, boutique, cour avec four en coupole, logement à l'étage")
def desert_maison_potier(v, alea, o):
    m = [BRIQUE, SABLE][int(o.get("matiere", alea.integers(2)))]
    t = "sable"
    v.boite(1, -3, 1, 19, -1, 19, m.bas)
    jar = [JARRE, JARRE_M, JARRE_P]
    com = {"d": ("porte", "dark_oak_door"), "D": ("porte", "d:porte_cloutee_sombre"), "K": ("fen", "claustra", 1, 2), "M": ("fen", "moucharabieh", 2, 1), "B": ("fen", "volets", 2, 0),
           "A": ("arc2", t), "W": ("arc", t), "L": LAMPE, "J": JARRE, "j": JARRE_M, "i": JARRE_P, "Q": ("b", "d:tapis_kilim"), "X": _mur_cour(v, m)}

    def porte_cour(v, x, y, z):
        v.boite(x, y - 3, z, x, y + 3, z, m.mur)
        v.pose(x, y + 4, z, m.dalle + "[type=bottom]")
        v.porte(x, y + 1, z, "d:porte_cloutee_sombre", "north")

    def argile(v, x, y, z):
        v.pose(x, y + 1, z, "d:enduit_ocre")
    Etage(v, 1, 1, 0, 4, """
###K####XXXXXXXXYXX
#1234..#~~~~~~~~~~X
#......#~~~~~~~~~~X
#5.7t.8#~~~~~~~~~~X
#..L...W~~~~~~~~~~X
###W####~~~~~~~~~~X
#o.QQ..#~~~~~~~~~~X
#o.pQ.m#~~~~~~~~~~X
#o.QQL.#~~~~~~~~~~X
#b.....#~~~~~~~~~~X
#.....J#~~~~~~~~~~X
##d######AA########
#e..eeee...%eeeee.#
#.L......L.%...L..#
#T...T..cc.%......#
#.......cc.d.$CCC.#
#....x.....%.....e#
#J.......f.%j....z#
##AA###AA###D##BBB#
""", dict(com, **{
        "1": ("m", "refrigerateur_ouvert", "south"), "2": ("m", "cuisine_meuble_bas", "south"), "3": ("m", "cuisine_evier", "south"), "4": ("c", "t2_cuisiniere_bois", "south"),
        "5": ("c", "t2_etagere_conserves", "east"), "7": ("m", "chaise_bois", "east"), "8": ("m", "chaise_bois", "west"), "t": ("m", "table_cuisine", "south"),
        "o": ("m", "banquette_orientale", "east"), "p": ("m", "table_plateau", "south"), "m": ("m", "lampadaire_salon", "west"), "b": ("c", "t2_malle", "east"),
        "e": ("m", "etagere_poteries", "south"), "T": ("m", "tour_potier", "east"), "c": argile, "x": ("c", "t2_etabli", "north"), "f": ("c", "t2_caisse_outils", "north"),
        "C": ("m", "comptoir_accueil", "south"), "$": ("b", "d:comptoir_caisse[facing=south]"), "z": ("c", "t1_cartons_demenagement", "north"), "Y": porte_cour,
    }), mur=m.mur, sols=("d:carreaux_terre_cuite",), dehors="d:sable_tasse", plafond="d:bois_palmier", teinte=t)
    for x, z in ((18, 13), (18, 17)):                                                 # étagères de la boutique tournées vers l'intérieur
        v.vide(x, 1, z, x, 2, z)
        v.meuble(x, 1, z, "etagere_poteries", "west")
    Etage(v, 1, 1, 5, 3, """
##K###M#
#a.c%..#
#...%.l#
#e..%w.#
##d###d#
#......#
#.s..f.#
#.QQ...M
#.QQb..M
#......#
#x....j#
###D####
""", dict(com, **{
        "a": ("m", "baignoire", "south"), "c": ("m", "toilettes", "west"), "e": [("m", "lavabo_colonne", "east"), ("mh", "miroir_mural", "east", 2)], "l": ("m", "lit_enfant", "south"),
        "w": ("c", "t1_coffre_jouets", "east"), "s": ("m", "armoire_chambre", "south"), "f": ("c", "t2_commode", "south"), "b": ("m", "lit_defait", "west"), "x": ("c", "t1_table_chevet", "east"),
    }), mur=m.mur, sols=("d:bois_palmier",), dehors="d:carreaux_terre_cuite", teinte=t)
    v.boite(2, 5, 2, 4, 5, 4, "white_wool")
    D.toit(v, 1, 1, 8, 12, 9, m, style="gradins", bouts="se")
    v.vide(2, 9, 2, 7, 9, 11)
    v.boite(2, 9, 2, 7, 9, 11, "d:bois_palmier")
    # terrasse au-dessus de l'atelier : pots qui sèchent au soleil
    v.boite(1, 5, 13, 19, 5, 19, m.mur)
    v.boite(9, 5, 12, 19, 5, 12, m.mur)
    v.boite(2, 5, 13, 18, 5, 18, "d:carreaux_terre_cuite")
    D.plafonner(v, 2, 13, 18, 18, 4)
    D.parapet(v, 1, 12, 19, 19, 6, m, "chaperon", "sew")
    for x in range(10, 20):
        v.pose(x, 6, 12, m.mur)
        v.pose(x, 7, 12, m.dalle + "[type=bottom]")
    for i, x in enumerate(range(11, 18, 2)):
        for k, z in enumerate((14, 16)):
            v.pose(x, 6, z, "d:jarre[taille=%s]" % ("grand", "moyen", "petit")[(i + k) % 3])
    v.meuble(17, 6, 17, "corde_linge", "north")
    # escalier extérieur contre la maison, de la cour à la terrasse
    v.volee(9, 1, 7, "south", 5, m.esc, sous=m.mur)
    v.vide(9, 6, 12, 9, 8, 12)
    # four en coupole : foyer fermé, gueule au sud, cheminée, suie autour de la gueule
    four = "d:pise" if m is BRIQUE else "d:brique_crue_usee"
    cx, cz = 14, 5
    for dx in range(-3, 4):
        for dz in range(-3, 4):
            r = (dx * dx + dz * dz) ** 0.5
            if r <= 3.3:
                v.pose(cx + dx, 0, cz + dz, "d:brique_crue")
                for y in (1, 2):
                    v.pose(cx + dx, y, cz + dz, four if r > 2.3 else "air")
    D.coupole(v, cx, cz, 3, 3.3, four)
    v.vide(cx, 5, cz, cx, 7, cz)
    for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        v.pose(cx + dx, 6, cz + dz, four)
        v.pose(cx + dx, 7, cz + dz, "d:pise_dalle[type=bottom]")
    v.vide(cx, 1, cz + 2, cx, 2, cz + 3)
    v.pose(cx, 3, cz + 3, "blackstone")
    v.pose(cx, 1, cz, "campfire[lit=false]")
    for x, z, k in ((cx - 1, cz - 1, "moyen"), (cx + 1, cz - 1, "petit"), (cx - 2, cz, "grand"), (cx + 2, cz, "moyen")):
        v.pose(x, 1, z, "d:jarre[taille=%s]" % k)
    # bois du four, séchoir couvert de palmes
    v.boite(18, 1, 2, 18, 2, 4, "oak_log[axis=x]")
    v.pose(18, 3, 3, "oak_log[axis=x]")
    for x in (14, 18):
        v.boite(x, 1, 11, x, 3, 11, "stripped_oak_log")
    v.boite(13, 4, 9, 18, 4, 11, "d:palmes_sechees")
    v.boite(15, 1, 11, 16, 1, 11, "d:bois_palmier_dalle[type=top]")
    v.pose(15, 2, 11, "d:jarre[taille=moyen]")
    v.pose(16, 2, 11, "d:jarre[taille=petit]")
    v.conteneur(17, 1, 11, "t2_sacs_grain", "north")
    # rue : jarres à vendre, auvents
    for x, k in ((1, "grand"), (2, "moyen"), (6, "grand"), (7, "petit"), (11, "grand"), (12, "moyen")):
        v.pose(x, 1, 20, "d:jarre[taille=%s]" % k)
    D.auvent(v, 15, 19, 20, 3, "south", ["rouge", "safran", "bleue"][int(alea.integers(3))])
    v.pose(14, 3, 20, "d:lanterne_orientale_murale[facing=south]")
    D.socle(v, 1, 1, 19, 19, m, 0)
    for x in range(2, 19, 2):
        if v.libre(x, 4, 20):
            D.bout(v, x, 4, 20, "south")
    D.user(v, 1, 1, 1, 19, 9, 19, m, 0.08)
    v.entree(13, 20)
    v.entree(3, 20, principale=False)
    v.entree(17, 0, "north", principale=False)
    D.abimer(v, o.get("degats"), lambda: trou_toit(v, 15, 16, 2.6), lambda: mur_ouvert(v, 1, 1, 9, "west", 3, 4), lambda: incendie(v, 1, 5, 1, 8, 9, 12, 0.6))


# ======================================================================================================================= 4. ferme de l'oasis
@batiment("desert_ferme_oasis", "ferme", (34, 18, 30), niveau=2, zones=Z, cave=4, note="ferme en pisé : véranda en palmier, pigeonnier, étable, puits, jardin irrigué, cour close")
def desert_ferme_oasis(v, alea, o):
    m = BRIQUE
    blanc = "d:enduit_blanc"
    v.boite(1, -3, 1, 32, -1, 28, "sandstone")
    X = _mur_cour(v, m)
    com = {"d": ("porte", "dark_oak_door"), "D": ("porte", "d:porte_cloutee_sombre"), "M": ("fen", "moucharabieh", 2, 1), "K": ("fen", "claustra", 1, 2), "T": ("trou", 2, 1), "t": ("trou", 1, 2),
           "V": ("vide", 2), "W": ("arc", "sable"), "L": LAMPE, "J": JARRE, "j": JARRE_M, "i": JARRE_P, "Q": ("b", "d:tapis_berbere"), "X": X,
           "P": lambda v, x, y, z: v.boite(x, 1, z, x, 3, z, "stripped_oak_log"), "H": ("c", "t2_bottes_paille", "west"), "B": ("b", "hay_block"), "F": ("b", "oak_fence"), "G": ("b", "oak_fence_gate[facing=west]")}
    # maison (murs doubles : pisé dehors, enduit dedans), pigeonnier, étable, cour
    Etage(v, 1, 1, 0, 3, """
###T#####T#####T###t#############
#%%M%%%%%M%%%%%M%%%K%%#..n..#~~~X
#%b..i%1234..5...%a..%#.....#~~~X
#%.l..%..........%...%#...i.#~~~X
MM....%..xwzy..L.d..c%#.....#~~~X
#%.QQ.d..........%e..%#j...J#~~~X
#%.QQ.%.........j%..f%##VV###~~~X
#%n..j%ooo....g.h%...%#~~~~~~~~~X
#%%M%%%%M%%V%%%M%%%%%%#~~~~~~~~~X
###T####T##D###T#######~~~~~~~~~X
X,,,,,,,,,,,,,,,,,,,,,,~#########
X,,,,,,,,,,,,,,,,,,,,,,~;;;;;;;H#
XP,,,,,P,,,,P,,,,,P,,,,~P;;B;;;;#
X~~~~~~~~~~~~~~~~~~~~~~~;;;BB;;;#
X~~~~~~~~~~~~~~~~~~~~~~~GFFFFFFF#
X~~~~~~~~~~~~~~~~~~~~~~~;;;;;;;;#
X~~~~~~~~~~~~~~~~~~~~~~~P;;;;;;s#
X~~~~~~~~~~~~~~~~~~~~~~~;;;;;;;;#
X~~~~~~~~~~~~~~~~~~~~~~~GFFFFFFF#
X~~~~~~~~~~~~~~~~~~~~~~~;;;;;;;;#
X~~~~~~~~~~~~~~~~~~~~~~~P;;q;;;r#
X~~~~~~~~~~~~~~~~~~~~~~~#########
X~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~X
X~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~X
X~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~X
X~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~X
X~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~X
XXXXXXXXXXXXXXX######XXXXXXXXXXXX
""", dict(com, **{
        "b": ("m", "table_chevet", "south"), "i": ("c", "t1_table_chevet", "south"), "l": ("m", "lit_double", "south"), "n": ("c", "t2_armoire", "north"),
        "1": ("c", "t2_frigo", "south"), "2": ("m", "cuisine_meuble_bas", "south"), "3": ("m", "cuisine_evier", "south"), "4": ("c", "t2_cuisiniere_bois", "south"), "5": ("m", "etagere_poteries", "south"),
        "w": ("m", "table_cuisine", "south"), "x": ("m", "chaise_bois", "east"), "y": ("m", "chaise_bois_renversee", "west"), "z": ("sol", "d:carreaux_terre_cuite"),
        "o": ("m", "banquette_orientale", "north"), "g": ("m", "meuble_tele", "north"), "h": ("c", "t2_buffet", "north"),
        "a": ("m", "baignoire", "south"), "c": ("m", "toilettes", "west"), "e": [("m", "lavabo_colonne", "east"), ("mh", "miroir_mural", "east", 2)], "f": ("c", "t1_panier_linge", "west"),
        "s": ("c", "t2_outils_jardin", "west"), "q": ("c", "t2_brouette", "north"), "r": ("c", "t2_sacs_grain", "west"),
    }), mur=m.mur, cloison=blanc, sols=("d:carreaux_terre_cuite", "d:dallage_sable", "white_wool", "d:sable_tasse"), dehors="d:sable_tasse", plafond="d:bois_palmier")
    v.boite(19, 0, 3, 21, 0, 8, "white_wool")
    # véranda en palmier
    v.boite(1, 4, 11, 23, 4, 13, "d:palmes_sechees")
    # toit-terrasse de la maison et de l'étable
    D.toit(v, 1, 1, 22, 10, 5, m, "chaperon", bouts="s", pas=3)
    D.toit(v, 25, 11, 33, 22, 5, m, "chaperon", bouts="")
    for z in range(12, 22):                                                           # poutre au-dessus des ouvertures de l'étable
        v.pose(25, 4, z, "stripped_oak_log[axis=z]")
    # pigeonnier : trois niveaux, trous d'envol, escaliers dedans
    for y in (4, 8):
        Etage(v, 23, 1, y, 3, """
#######
#.....#
#.....#
#.....#
#.....#
#.....#
#######
""", {}, mur=m.mur, sols=("d:bois_palmier",))
    v.volee(24, 1, 6, "north", 4, "d:bois_palmier_escalier", sous="d:bois_palmier")
    v.volee(28, 5, 2, "south", 4, "d:bois_palmier_escalier", sous="d:bois_palmier")
    v.boite(24, 12, 2, 28, 12, 6, "d:bois_palmier")
    D.toit(v, 23, 1, 29, 7, 13, m, "gradins", bouts="", sol=m.mur)
    for y, l in ((9, (-2, 0, 2)), (10, (-1, 1)), (11, (0,))):                          # trous d'envol en pyramide sur les quatre faces
        for k in l:
            for x, z in ((26 + k, 1), (26 + k, 7), (23, 4 + k), (29, 4 + k)):
                v.pose(x, y, z, "air")
    for x, z, f in ((26, 1, "north"), (26, 7, "south")):
        D.fenetre(v, x, 6, z, f, "claustra", 1)
    for x in range(23, 30, 2):                                                        # perchoirs
        for z in (8,):
            D.bout(v, x, 8, z, "south")
    v.conteneur(26, 9, 3, "t2_ruche", "south")
    v.conteneur(25, 5, 3, "t2_sacs_grain", "south")
    v.pose(26, 5, 3, "d:jarre[taille=grand]")
    v.pose(24, 9, 5, "hay_block")
    # escalier du toit, contre le pignon est de la maison
    v.volee(24, 1, 9, "west", 1, m.esc)
    v.pose(24, 1, 9, "air")
    # puits, bassin et rigoles du jardin
    D.puits(v, 15, 0, 18, m)
    D.bassin(v, 10, 15, 13, 18, 0, bord="d:brique_crue", fond="sandstone", margelle=None)
    for x in range(3, 10):
        v.pose(x, 0, 16, "water")
    for z in range(17, 27):
        v.pose(6, 0, z, "water")
    for x in range(3, 13):
        v.pose(x, 0, 22, "water")
    for x0, x1, z0, z1, c in ((2, 5, 17, 21, "wheat[age=7]"), (7, 9, 17, 21, "carrots[age=7]"), (2, 5, 23, 26, "potatoes[age=7]"), (7, 12, 23, 26, "wheat[age=6]")):
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                v.pose(x, 0, z, "farmland[moisture=7]")
                if alea.random() < 0.8:
                    v.pose(x, 1, z, c)
    D.palmier(v, 3, 1, 15, 8, alea)
    D.palmier(v, 13, 1, 21, 6, alea)
    D.palmier(v, 22, 1, 24, 9, alea)
    # porche d'entrée : grande arcade, vantaux ouverts
    for x in (16, 19):
        v.boite(x, 0, 28, x, 5, 28, m.mur)
    v.vide(17, 1, 28, 18, 5, 28)
    D.arcade(v, 17, 1, 28, "x", "sable", 2)
    v.boite(15, 4, 28, 20, 5, 28, m.mur)
    v.boite(15, 6, 28, 20, 6, 28, m.dalle + "[type=bottom]")
    for x in (15, 20):
        v.boite(x, 1, 28, x, 6, 28, m.mur)
        v.pose(x, 7, 28, m.dalle + "[type=bottom]")
    v.porte(16, 1, 27, "d:porte_cloutee_sombre", "west", "left")
    v.conteneur(9, 1, 12, "t2_caisses_pommes", "south")
    v.pose(8, 1, 12, "d:jarre[taille=moyen]")
    v.meuble(5, 1, 12, "table_cuisine", "south")
    v.meuble(4, 1, 12, "chaise_bois", "east")
    v.conteneur(21, 1, 26, "t2_clapier", "west")
    for x in (4, 9, 13, 23, 28):                                                      # contreforts du mur de rue
        v.boite(x, -3, 29, x, 2, 29, m.mur)
        v.pose(x, 3, 29, m.dalle + "[type=bottom]")
    D.user(v, 1, 1, 1, 33, 12, 28, m, 0.10)
    v.entree(17, 29)
    v.entree(18, 29)
    D.abimer(v, o.get("degats"), lambda: trou_toit(v, 13, 6, 3), lambda: mur_ouvert(v, 33, 1, 25, "east", 5, 4), lambda: trou_toit(v, 29, 16, 3))


# ======================================================================================================================= 5. maison riche
@batiment("desert_maison_riche", "maison", (30, 25, 36), niveau=3, zones=Z, cave=3, note="grande demeure blanche : portique, hall sous coupole, salons, bureau, tour à vent, jardin au long bassin")
def desert_maison_riche(v, alea, o):
    m = BLANC
    t = "blanc"
    v.boite(1, -3, 1, 28, -1, 20, m.bas)
    v.boite(1, -1, 21, 28, -1, 33, "sandstone")
    com = {"d": ("porte", "dark_oak_door"), "D": ("porte", "d:porte_orientale"), "M": ("fen", "moucharabieh", 2, 1), "K": ("fen", "claustra", 1, 2), "k": ("fen", "arc", 3, 0),
           "A": ("arc2", t), "W": ("arc", t), "L": LAMPE, "J": JARRE, "j": JARRE_M, "P": ("bloc_mur", "d:enduit_blanc", 1, 3), "Q": ("b", "d:tapis_berbere"), "q": ("b", "d:tapis_kilim"),
           "X": _mur_cour(v, m), "s": ("m", "plante_pot", "south"), "u": LUSTRE}
    Etage(v, 1, 1, 0, 4, """
##MM##MM###K#DD#K###MM##MM##
#s..v...s%........%1.232425#
#..7777..%........%........#
#..t.t...%........%..x.y...#
#..8888..%........%........#
#....u...%........d......z.#
#s......s%.......J%..6.....#
#%%%AA%%%%........%%%%%%%%%#
#Oooo.T..%........%abab.cab#
#e......bW........%........#
#e.QQQQ..A........%.i......#
#e.QpQQ..A........%..g.....#
#e.QpQQ..%........d......h.#
#e.QQQQ..%........%..QQQ...#
#e...u..j%s......s%......s.#
#.nnnnn..%........%...L....#
##MM##MM#####DD#####MM##MM##
X~~~~~~~~#,,,,,,,,#~~~~~~~~X
X~~~~~~~~W,,,,,,,,W~~~~~~~~X
X~~~~~~~~PAAPAAPAAP~~~~~~~~X
X~~~~~~~~~~~~~~~~~~~~~~~~~~X
X~~~~~~~~~~~~~~~~~~~~~~~~~~X
X~~~~~~~~~~~~~~~~~~~~~~~~~~X
X~~~~~~~~~~~~~~~~~~~~~~~~~~X
X~~~~~~~~~~~~~~~~~~~~~~~~~~X
X~~~~~~~~~~~~~~~~~~~~~~~~~~X
X~~~~~~~~~~~~~~~~~~~~~~~~~~X
X~~~~~~~~~~~~~~~~~~~~~~~~~~X
X~~~~~~~~~~~~~~~~~~~~~~~~~~X
X~~~~~~~~~~~~~~~~~~~~~~~~~~X
X~~~~~~~~~~~~~~~~~~~~~~~~~~X
X~~~~~~~~~~~~~~~~~~~~~~~~~~X
XXXXXXXXXXXX#~~#XXXXXXXXXXXX
""", dict(com, **{
        "v": ("c", "t2_vaisselier", "south"), "7": ("m", "chaise_bois", "south"), "8": ("m", "chaise_bois", "north"), "t": ("m", "table_cuisine", "south"),
        "O": ("m", "banquette_orientale_angle", "south"), "o": ("m", "banquette_orientale", "south"), "e": ("m", "banquette_orientale", "east"), "n": ("m", "banquette_orientale", "north"),
        "T": ("c", "t1_meuble_tv", "south"), "b": ("m", "lampadaire_salon", "west"), "p": ("m", "table_plateau", "south"),
        "1": ("c", "t2_frigo", "south"), "2": [("m", "cuisine_meuble_bas", "south"), ("mh", "cuisine_meuble_haut", "south", 3)], "3": ("m", "cuisine_evier", "south"), "4": ("c", "t1_cuisiniere", "south"),
        "5": ("c", "t2_etagere_conserves", "west"), "6": ("m", "vitrine_refrigeree", "north"), "x": ("m", "table_cuisine", "south"), "y": ("m", "tabouret_bar", "south"), "z": ("m", "cuisine_meuble_casse", "west"),
        "a": ("m", "bibliotheque", "south"), "c": ("c", "t3_armoire_fusils", "south"), "i": ("m", "chaise_bureau_renversee", "south"), "g": ("m", "bureau_travail", "north"), "h": ("c", "t3_valise_arme", "west"),
    }), mur=m.mur, sols=("d:carreaux_terre_cuite", "white_wool"), dehors="d:dallage_sable", plafond="d:bois_cedre", teinte=t)
    v.boite(11, 0, 2, 18, 0, 16, "white_wool")                                        # hall en grands carreaux, tapis de zellige au centre
    v.boite(13, 0, 11, 16, 0, 14, "d:zellige_bleu")
    v.boite(20, 0, 9, 27, 0, 16, "d:bois_palmier")
    Etage(v, 1, 1, 5, 4, """
##MM##MM###K#MM#K###MM##MM##
#a.c.%1.3%........%.f....G.#
#....%...%........%........#
#e...%..4%........%.i.i....#
#....%..4%.RR..RR.%........#
#b...%...%.R^^^^R.%..QQQ...#
#....%j..%.R^^^^R.d.......J#
#%d%%%%d%%.R^^^^R.%%%%%%%%%#
#7..T....%.R^^^^R.%....2..5#
#........d.R^^^^R.%........#
#..QQQQ..%.R^^^^R.%........#
#...QQQ..%.R^^^^R.d...QQ.h.#
#.y.QQQ..%.R^^^^R.%...QQ...#
#........%.RRRRRR.%........#
#x......z%........%.L......#
#s......s%s..u...s%8.....9.#
##MM##MM####kDDk####MM##MM##
`````````g~~~~~~~~g`````````
`````````g~~~~~~~~g`````````
`````````gggggggggg`````````
""", dict(com, **{
        "a": ("m", "baignoire", "south"), "c": ("m", "toilettes", "south"), "e": [("c", "t1_meuble_vasque", "east"), ("mh", "miroir_mural", "east", 2)], "b": ("m", "douche", "east"),
        "1": ("m", "portant_vetements", "south"), "3": ("c", "t2_valises_anciennes", "west"), "4": ("c", "t2_armoire", "west"), "R": ("b", "d:balustrade_bois"), "g": ("garde", m.muret),
        "7": ("m", "table_chevet", "east"), "T": ("m", "armoire_chambre", "south"), "y": ("m", "lit_double", "east"), "x": ("c", "t1_table_chevet", "east"), "z": ("c", "t2_commode", "west"),
        "f": ("m", "bureau_chambre", "south"), "i": ("m", "lit_enfant", "south"), "2": ("m", "armoire_chambre", "south"), "5": ("m", "bibliotheque", "west"), "h": ("m", "lit_defait", "west"),
        "8": ("c", "t2_malle", "north"), "9": ("m", "fauteuil_use", "north"), "G": ("c", "t1_coffre_jouets", "south"),
    }), mur=m.mur, sols=("d:bois_palmier",), dehors="d:carreaux_terre_cuite", plafond="d:bois_cedre", teinte=t)
    v.boite(2, 5, 2, 5, 5, 7, "white_wool")
    v.volee(13, 1, 9, "north", 5, "d:pierre_sable_escalier", largeur=4, sous=m.mur)    # grand escalier du hall
    # toit : chape, garde-corps, coupole ajourée au-dessus du hall, tour à vent, kiosque d'escalier
    D.toit(v, 1, 1, 28, 17, 11, m, "chaperon", bouts="", sol=m.mur)
    cx, cz = 14.5, 9.5
    v.vide(12, 10, 7, 17, 11, 12)
    v.murs(11, 10, 6, 18, 14, 13, m.mur)
    v.vide(12, 10, 7, 17, 14, 12)
    for a in range(7, 13):
        for x in (11, 18):
            if a % 2:
                D.fenetre(v, x, 12, a, "west" if x == 11 else "east", "claustra", 2)
    for a in range(12, 18):
        for z in (6, 13):
            if a % 2:
                D.fenetre(v, a, 12, z, "north" if z == 6 else "south", "claustra", 2)
    v.boite(11, 15, 6, 18, 15, 13, m.dalle + "[type=bottom]")
    D.coupole(v, cx, cz, 15, 3.6, m.mur)
    for x in (14, 15):                                                                # lustre suspendu dans le vide du hall
        v.pose(x, 17, 9, "chain")
        v.pose(x, 16, 9, "chain")
        v.pose(x, 15, 9, "d:lustre_oriental")
    # tour à vent au sud-est
    v.murs(23, 12, 12, 27, 19, 16, m.mur)
    v.boite(24, 12, 13, 26, 19, 15, m.mur)
    for x in (24, 26):
        for z in (12, 16):
            v.boite(x, 14, z, x, 18, z, "d:claustra")
    for z in (13, 15):
        for x in (23, 27):
            v.boite(x, 14, z, x, 18, z, "d:claustra")
    v.boite(23, 20, 12, 27, 20, 16, m.dalle + "[type=bottom]")
    # escalier du toit : du palier nord au kiosque
    v.volee(12, 6, 2, "east", 6, "d:bois_palmier_escalier", sous="d:bois_palmier")
    v.murs(10, 11, 1, 20, 14, 4, m.mur)
    v.vide(11, 12, 2, 19, 14, 3)
    v.boite(18, 11, 2, 19, 11, 3, m.mur)
    v.boite(11, 11, 3, 17, 11, 3, m.mur)
    v.boite(10, 15, 1, 20, 15, 4, m.dalle + "[type=bottom]")
    v.porte(19, 12, 4, "d:porte_orientale", "south")
    D.fenetre(v, 14, 13, 1, "north", "claustra", 1)
    # jardin : long bassin dans l'axe, palmiers, massifs, allées
    v.boite(2, 0, 21, 27, 0, 32, "grass_block")
    v.boite(11, 0, 21, 18, 0, 32, "d:dallage_sable")
    v.boite(2, 0, 21, 27, 0, 22, "d:dallage_sable")
    v.boite(2, 0, 27, 27, 0, 28, "d:dallage_sable")
    D.bassin(v, 13, 23, 16, 31, 0, bord="d:pierre_sable", fond="d:zellige_bleu")
    for x in (6, 9, 20, 23):
        for z in (25, 31):
            v.pose(x, 0, z, "grass_block")
    D.palmier(v, 8, 1, 25, 8, alea)
    D.palmier(v, 21, 1, 25, 9, alea)
    D.palmier(v, 7, 1, 31, 7, alea)
    D.palmier(v, 22, 1, 31, 7, alea)
    for x in list(range(2, 10)) + list(range(20, 28)):
        for z in (24, 26, 29, 32):
            if v.libre(x, 1, z) and alea.random() < 0.45:
                v.plante(x, 1, z, ["azalea", "flowering_azalea", "fern", "dead_bush", "tall_grass"][int(alea.integers(5))])
    for z in (22, 28):
        for x in (3, 26):
            v.pose(x, 1, z, "d:banc_parc[facing=%s]" % ("east" if x == 3 else "west"))
    # portail de la rue, jours en claustra dans le mur du jardin, façade
    for x in (3, 4, 7, 8, 21, 22, 25, 26):
        v.pose(x, 2, 33, "d:claustra")
    for x in (5, 10, 19, 24):
        v.boite(x, -2, 34, x, 3, 34, m.mur)
        v.pose(x, 4, 34, m.dalle + "[type=bottom]")
    for x in (13, 16):
        v.boite(x, -2, 33, x, 5, 33, m.cadre)
    D.arcade(v, 14, 1, 33, "x", t, 2)
    v.boite(13, 4, 33, 16, 5, 33, m.mur)
    v.boite(12, 6, 33, 17, 6, 33, m.dalle + "[type=bottom]")
    v.boite(14, 4, 33, 15, 4, 33, "d:pierre_sable_frise")
    D.socle(v, 1, 1, 28, 17, m, 1)
    D.bande(v, 1, 1, 28, 17, 5, m, "d:pierre_sable_frise")
    v.boite(10, 4, 20, 19, 4, 20, m.mur)
    v.boite(11, 4, 20, 18, 4, 20, "d:pierre_sable_frise")
    D.pergola(v, 11, 18, 18, 19, 6, 3, toile_=True)
    for x in (12, 17):
        v.pose(x, 3, 20, "d:lanterne_orientale_murale[facing=south]") if v.libre(x, 3, 20) else None
    v.pose(4, 12, 4, "d:antenne_parabolique[facing=south]")
    v.meuble(8, 12, 14, "transat", "south")
    v.conteneur(5, 12, 14, "t2_glaciere", "south")
    D.user(v, 1, 1, 1, 28, 9, 17, m, 0.05)
    v.entree(14, 35)
    v.entree(14, 0, "north", principale=False)
    D.abimer(v, o.get("degats"), lambda: trou_toit(v, 24, 5, 3), lambda: mur_ouvert(v, 1, 1, 13, "west", 5, 4), lambda: incendie(v, 20, 5, 9, 28, 10, 17, 0.6))
