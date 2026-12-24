"""Maisons du désert : riad à patio, maison étroite de médina, maison de potier, ferme de l'oasis, maison riche."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import _desert as D  # noqa: E402
from _desert import BLANC, BRIQUE, CREME, GRIS, JARRE, JARRE_M, JARRE_P, LAMPE, LAMPE_SOL, LUSTRE, OCRE, PISE, SABLE, Etage  # noqa: E402
from registre import batiment  # noqa: E402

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
        "a": ("m", "baignoire", "south"), "b": [("c", "t1_meuble_vasque", "east"), ("mh", "miroir_mural", "east", 2)], "c": ("m", "toilettes", "west"), "e": ("c", "t1_panier_linge", "west"),
        # chambre d'amis
        "f": ("m", "lit_double", "east"), "g": ("m", "table_chevet", "east"), "i": ("c", "t1_table_chevet", "east"), "h": ("c", "t2_armoire", "north"),
        # buanderie
        "k": ("m", "machine_a_laver", "north"), "l": ("c", "t1_lave_linge", "north"), "n": ("m", "corde_linge", "south"),
        # salon
        "o": ("m", "banquette_orientale", "south"), "p": ("m", "table_plateau", "south"), "r": ("c", "t2_buffet", "north"), "s": ("m", "lampadaire_salon", "north"),
        "O": ("m", "banquette_orientale_angle", "south"),
        # bureau
        "v": ("m", "bureau_travail", "south"), "w": ("m", "chaise_bureau", "north"), "x": ("m", "bibliotheque", "west"), "y": ("c", "t1_bibliotheque", "west"), "z": ("c", "t2_malle", "north"),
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
        "a": ("m", "lit_enfant", "south"), "c": ("m", "table_chevet", "south"), "e": ("c", "t1_coffre_jouets", "south"), "f": ("c", "t2_commode", "south"), "h": ("c", "t1_bureau_ecolier", "west"),
        "k": ("m", "armoire_chambre", "north"), "i": ("m", "banquette_orientale", "east"), "I": ("b", "d:coussin_bleu"), "p": ("m", "table_plateau", "south"), "Q": ("b", "d:tapis_kilim"),
        "s": ("m", "armoire_chambre", "south"), "t": ("m", "table_chevet", "east"), "v": ("m", "lit_defait", "east"), "w": ("c", "t2_commode", "west"), "x": ("c", "t1_table_chevet", "east"),
        "1": ("m", "douche", "south"), "2": ("m", "toilettes", "west"), "3": [("m", "lavabo_colonne", "east"), ("mh", "miroir_mural", "east", 2)],
        "4": ("m", "baignoire", "north"), "5": ("c", "t2_trousse_secours", "west"), "6": ("m", "corde_linge", "north"), "7": ("c", "t2_panier", "north"), "8": ("c", "t1_cartons_demenagement", "south"),
        "9": ("m", "plante_pot", "south"), "D": ("porte", "d:porte_orientale", "south"),
    })
    Etage(v, 1, 1, 5, 3, """
##K####M######M####M##
#.b.n#..c...ef..#8..8#
#l...#.a.a......#....#
#....#...qqqq..h#...J#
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
    v.usure(1, 0, 1, 22, 9, 23, m.mur, m.use, 0.07)
    v.entree(15, 25)
    v.entree(19, 24, principale=False)


# ======================================================================================================================= 2. maison étroite de médina
@batiment("desert_maison_medina", "maison", (11, 20, 19), niveau=2, zones=Z, cave=3, note="maison étroite à 3 niveaux, étage en encorbellement et moucharabieh, toit habité")
def desert_maison_medina(v, alea, o):
    m = [BLANC, SABLE, OCRE][int(o.get("matiere", alea.integers(3)))]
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
        "6": ("c", "t1_element_cuisine", "east"), "7": ("m", "chaise_bois", "east"), "8": ("m", "chaise_bois", "west"), "t": ("m", "table_cuisine", "south"),
        "b": ("c", "t2_vaisselier", "south"), "n": ("m", "plante_morte", "south"), "o": ("m", "banquette_orientale", "east"), "O": ("m", "banquette_orientale", "east"), "p": ("m", "table_plateau", "south"),
        "m": ("m", "meuble_tele", "west"), "0": ("c", "t1_range_chaussures", "west"),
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
        "b": ("m", "table_chevet", "south"), "l": ("m", "lit_enfant", "south"), "w": ("c", "t1_bureau_ecolier", "west"), "r": ("c", "t2_buffet", "south"),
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
#..a...f#
#..L....#
#..QQ.b.#
#..QQ..c#
##N#N#N##
""", dict(com, **{
        "s": ("c", "t2_machine_coudre", "south"), "x": ("m", "metier_a_tisser", "south"), "y": ("c", "t2_boites_chaussures", "west"), "u": ("m", "rouleaux_tapis", "east"), "z": ("c", "t2_malle", "north"),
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
    for x in range(1, 10):
        if x % 2:
            v.pose(x, 3, 16, "dark_oak_stairs[facing=north,half=top]")
    v.boite(1, 8, 16, 9, 8, 16, m.mur)
    v.boite(1, 9, 16, 9, 9, 16, m.dalle + "[type=bottom]")
    for x in (3, 5, 7):
        v.pose(x, 9, 16, "air")
        v.meuble(x, 9, 16, "jardiniere", "south")
    D.socle(v, 1, 1, 9, 15, m, 1)
    v.boite(2, 1, 16, 2, 2, 16, "air")
    for x in (2, 4):                                                                  # encadrement de la porte en pierre
        v.boite(x, 0, 15, x, 3, 15, m.cadre)
    v.pose(3, 3, 15, "d:pierre_sable_frise")
    v.pose(5, 2, 16, "d:lanterne_orientale_murale[facing=south]")
    v.pose(8, 1, 16, "d:jarre[taille=grand]")
    v.usure(1, 0, 1, 9, 12, 16, m.mur, m.use, 0.08)
    v.entree(3, 17)
    v.entree(8, 0, "north", principale=False)
