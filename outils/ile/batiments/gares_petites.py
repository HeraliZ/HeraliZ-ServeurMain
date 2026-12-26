"""Gares de l'île, toutes différentes : gare de bourg à étage, gare du lac et sa terrasse, chalet-gare de montagne, haltes en bois ou en béton, gare du désert à arcades, gares de marchandises."""
import sys

sys.path.insert(0, __file__.rsplit("/", 1)[0])
from _gares import *  # noqa: E402,F401,F403

LEG = {
    "q": "=d:siege_gare", "T": "table_basse", "p": "plante_morte", "X": "l:t1_distributeur_snacks", "n": "tableau_liege@1", "t": "toilettes", "l": "lavabo_colonne + miroir_mural@1", "b": "baignoire",
    "a": "etagere_archives", "u": "etagere_archives_tombee", "k": "l:t1_classeur_metal", "K": "classeur_metal", "w": "cartons_archives", "g": "comptoir_accueil", "j": "bureau_travail",
    "c": "chaise_bureau", "z": "chaise_bureau_renversee", "e": "chaise_bois", "J": "chaise_bois_renversee", "N": "table_cuisine", "f": "refrigerateur", "U": "cuisine_meuble_bas + cuisine_meuble_haut@1",
    "y": "cuisine_evier + cuisine_meuble_haut@1", "R": "cuisine_plaques", "Q": "canape_use", "v": "papiers_au_sol", "S": "l:t2_valises_anciennes", "V": "l:t1_vestiaire", "r": "bibliotheque",
    "m": "bureau_chambre", "W": "meuble_tele", "L": "lit_double", "A": "armoire_chambre", "C": "l:t1_chariot_menage", "I": "armoire_electrique", "E": "table_chevet", "1": "l:t2_sac_randonnee",
    "2": "l:t1_valise_ouverte", "3": "l:t2_malle", "Y": "cartons_eventres", "H": "l:nourriture2_loot_nourriture_4", "O_": "", "G_": "", "M": "l:t1_etagere_garage", "F": "=campfire[lit=false]",
    "4": "etabli_outils", "5": "l:t2_caisse_bois" if "t2_caisse_bois" in CONT else "cartons_archives", "6": "touret_cable", "7": "l:t2_servante", "8": "etagere_atelier", "9": "etagere_atelier_tombee", "0": "caisses_militaires_renversees",
}
LEG = {k: e for k, e in LEG.items() if e}

BOURG = """
#hh##PP##DD##PP##DD##oo##oo#
#t+qqqq...qqqq...+..jj.kK..#
#d+..............ig..c....e#
#.d...TT.....*...ig...*...n#
#l+..............d...QQ.aa.#
##+..............++++++d+++#
#X...qqqq..qqqq..+.uu..w.Y.#
#................d.........#
#....*.......*...+.......+C#
#p..........S...p+.......+V#
#oo##oo##DDDD##oo##oo##oo#h#
"""
BOURG_HAUT = """
#oo##oo##oo##oo##oo##oo##oo#
#LL.A..+.QQ...mm...+yUUfR..#
#LLEA..+......c....+.......#
#......d...TT..*...d...*...#
#..*...+...........+..NN...#
#r...v.+r......WW..+..eJ..p#
#+++d+++++++d++++++++d+++++#
#..................*.......#
#+++d+++.......+..ssss.....#
#t.l.bb+aa..aa.+..ssss...w.#
#oo##oo##oo##oo##oo##oo##oo#
"""


def etage_et_toit(b, e, y, raide=True, rangs=6, dessus=None):
    b.corniche(e, y)
    m = b.masque(e)
    return b.croupes(m, y + (0 if False else 1), rangs, dessus=dessus or b.P["toit_plein"])


def bourg(v, alea, o, pal, lac=False):
    v.bord = 0
    v.notes["sol"] = "pilotis"
    c = v.l // 2
    ox, oz = c - 14, QUAI + 1
    quai(v, 0, c, 32, bati=(ox - 2, ox + 29))
    b = Ville(v, o.get("palette", pal), ox, oz)
    P = b.P
    P.update(sol="spruce_planks", porte="birch_door", porte_int="d:porte_motel")
    parvis(v, ox - 5, ox + 32, oz + 11, oz + 15)
    r = b.etage(BOURG, 0, 4, LEG, dessous=3, bas=1, bande=P["bas"], planches=0.1)
    e = b.etage(BOURG_HAUT, 5, 4, LEG, bande=P["cadre"], allege=P["cadre"], sol="d:parquet_sombre", dedans="d:papier_peint_rayures")
    b.sol(3, 1, 16, 9, 0, "d:carrelage_blanc")
    b.sol(1, 1, 1, 5, 0, "white_wool")
    b.sol(20, 1, 26, 5, 5, "d:carrelage_blanc")
    b.sol(1, 9, 6, 9, 5, "d:carrelage_blanc")
    b.escalier(24, 9, 0, 5, "west", 1)
    for x in range(18, 22):
        v.pose(ox + x, 6, oz + 7, "d:garde_corps[south=true]") if v.lire(ox + x, 6, oz + 7) in (0, 1) else None
    b.chainage(r, 2, 9, harpe=True)
    b.appuis(r, faces=("south", "east", "west"))
    b.appuis(e, haut=P["dalle"])
    etage_et_toit(b, e, 10)
    for x, z in ((ox + 6, oz + 4), (ox + 21, oz + 6)):               # cheminées
        for y in range(12, 18):
            v.pose(x, y, z, "bricks")
            v.pose(x + 1, y, z, "bricks")
        v.pose(x, 18, z, "stone_brick_wall")
        v.pose(x + 1, 18, z, "stone_brick_wall")
    # avant-corps à fronton et horloge, au-dessus des portes
    x0, x1 = ox + 8, ox + 13
    for x in range(x0 - 1, x1 + 2):
        for y in range(10, 14):
            if y < 12 or x0 + (y - 12) <= x <= x1 - (y - 12):
                v.pose(x, y, oz + 11, P["mur"])
        v.pose(x, 11, oz + 11, P["cadre"])
    v.pose((x0 + x1) // 2, 12, oz + 12, "d:horloge_murale[facing=south]")
    marquise(v, ox - 1, ox + 28, 2, QUAI - 1, 4 + 1 if False else 4, 6)
    v.pose(c - 4, 3, QUAI - 1, "u:tableau_gare[facing=north,genre=nom]")
    v.pose(c + 6, 3, QUAI - 1, "u:tableau_gare[facing=north,genre=horaire]")
    v.pose(c + 1, 3, QUAI - 1, "d:horloge_gare[facing=north]")
    for x in (ox + 6, ox + 14, ox + 22):
        for k in (0, 1):
            v.pose(x + k, 1, QUAI - 1, "d:siege_gare[facing=north]") if v.libre(x + k, 1, QUAI - 1) else None
    bagages(v, (c - 11, c + 10), 3)
    perron(v, ox + 8, ox + 13, oz + 12)
    if lac:                                                          # terrasse du buffet, face au lac
        v.boite(ox + 31, -3, oz - 1, ox + 46, -1, oz + 11, "stone_bricks")
        v.boite(ox + 31, 0, oz - 1, ox + 46, 0, oz + 11, "spruce_planks")
        v.vide(ox + 31, 1, oz - 1, ox + 46, 4, oz + 11)
        for x in range(ox + 31, ox + 47):
            v.pose(x, 1, oz + 11, "d:balustrade_bois")
        for z in range(oz, oz + 12):
            v.pose(ox + 46, 1, z, "d:balustrade_bois")
        for i, (x, z) in enumerate(((33, 2), (38, 2), (42, 6), (35, 7))):
            v.meuble(ox + x, 1, oz + z, "table_cuisine" if i != 2 else "table_renversee", "south")
            v.meuble(ox + x, 1, oz + z + 1, "chaise_bois" if i % 2 else "chaise_bois_renversee", "north")
            if i in (0, 3):
                v.meuble(ox + x + 2, 1, oz + z, "parasol", "south")
        v.conteneur(ox + 44, 1, oz + 1, "nourriture2_loot_nourriture_4", "west") if "nourriture2_loot_nourriture_4" in CONT else None
        v.volee(ox + 38, 0, oz + 12, "north", 1, "stone_brick_stairs", 3)
    b.fondations(r)
    b.user(2, 9, 0.06)
    v.entree(ox + 10, oz + 14, "south", 0)
    b.finir(total=20, niveau=2)


@batiment("gare_bourg", "gare", (176, 24, 26), niveau=1, zones=("valmont", "aerodrome", "clairval"), cave=4, note="gare de bourg : salle d'attente, guichet, bagages, logement du chef de gare à l'étage, marquise")
def gare_bourg(v, alea, o):
    bourg(v, alea, o, ("brique_blanc", "pierre_beige", "claire_pierre")[int(alea.integers(3))])


@batiment("gare_bourg_court", "gare", (112, 24, 26), niveau=1, zones=("valmont",), cave=4, variantes=2, note="même gare de bourg, quai court (110) : l'avant et l'arrière du train dépassent")
def gare_bourg_court(v, alea, o):
    bourg(v, alea, o, ("pierre_beige", "claire_pierre")[int(alea.integers(2))])


@batiment("gare_lac", "gare", (176, 24, 26), niveau=2, zones=("clairval",), cave=4, unique=True, note="gare du lac : même famille, terrasse du buffet au-dessus de l'eau")
def gare_lac(v, alea, o):
    bourg(v, alea, o, "sable_blanc", True)


CHALET = """
#oo##oo##DD##oo##DD##oo##h#
#e.NN.ee...*..+..jj.k+t+t+#
#..NN..........ig.c...+d+d+#
"""
MONTAGNE = """
#hh##PP##DD##PP##DD##oo#
#t+................+jj.#
#d+.qqqq...qqqq....+.c.#
#.d....*......*....d..n#
#l+................iggk#
##+..TT..........S.+++++
#V...QQ....qqqq....+.ss.
"""
RDC_M = """
##PP##DD##PP##PP##oo##oo#
#qqqq......qqqq..+jj..kK#
#................+.c...n#
#.....*......*...d...*..#
#e.............1.iggg...#
#NN.TT...........++++d+++
#NN..............+.....a#
#eJ...QQ..qqqq...+w....a#
#.....*......*...d......#
#t+l...........p.+......#
#o+++##DDDD##oo##oo##oo##
"""


@batiment("gare_montagne", "gare", (176, 24, 28), niveau=2, zones=("belcourt",), cave=4, unique=True, note="chalet-gare : soubassement de pierre, étage en bois à balcon, grand toit débordant, salle au poêle, consigne à skis")
def gare_montagne(v, alea, o):
    v.bord = 0
    v.notes["sol"] = "pilotis"
    c = v.l // 2
    ox, oz = c - 13, QUAI + 1
    quai(v, 0, c, 30, garde="d:balustrade_bois", bati=(ox - 3, ox + 27))
    b = Ville(v, "pierre_grise", ox, oz)
    P = b.P
    P.update(sol="spruce_planks", mur="stone_bricks", use="cracked_stone_bricks", porte="d:porte_chalet_isolee", porte_int="d:porte_chalet_isolee", dedans="spruce_planks", cloison="stripped_spruce_wood[axis=y]", cadre="stripped_spruce_wood[axis=y]",
             toit="deepslate_tile_stairs", toit_plein="deepslate_tiles", toit_dalle="deepslate_tile_slab", dalle="spruce_slab", corniche="spruce_stairs", poteau="stripped_spruce_log[axis=y]")
    parvis(v, ox - 5, ox + 30, oz + 12, oz + 16)
    r = b.etage("""
#hh##PP##DD##PP##DD##oo##o#
#t+....................+jj#
#d+.qqqq...qqqq.......1+.c#
#.d....*......*........d..#
#l+....................iggg
##+..TT...............+..k#
#V...QQ....qqqq....+++++d+#
#V.................+......#
#.....*......*.....d...*..#
#n................p+.....+#
#2.3.............X.+.....+#
#oo##oo##DDDD##oo##oo##oo##
""".replace("iggg\n", "igg#\n").replace(".....+#\n#2", "......#\n#2").replace("X.+.....+#", "X.+......#"), 0, 4, LEG, dessous=3, bande="stone_bricks", planches=0.1)
    e = b.etage("""
#oo##oo##oo##oo##oo##oo##o#
#LL..A.+yUUfR..NN..+LL..A.#
#LL..A.+.......eJ..+LL..A.#
#..*...d....*......d...*..#
#r.....+QQ.....WW..+......#
#++d+++++++++++++++++++d++#
#.........*.......*.......#
#t.l+.........+++++.......#
#...d....aa...+...ssss....#
#bb.+..u......+...ssss..w.#
#...+.........d...........#
#oo##oo##PPBBPP##oo##oo##o#
""", 5, 4, LEG, bande="stripped_spruce_log[axis=x]", mur="spruce_planks", sol="d:parquet_sombre", allege="spruce_planks", dedans="spruce_planks", cloison="spruce_planks")
    b.escalier(24, 9, 0, 5, "west", 1, bloc="spruce_stairs", palier="spruce_planks")
    # balcon de bois tout le long de la façade
    for x in range(ox - 1, ox + 28):
        for z in (oz + 13, oz + 14):
            v.pose(x, 5, z, "spruce_planks")
            v.pose(x, 6, z, "air")
        v.pose(x, 6, oz + 14, "d:balustrade_bois")
        if (x - ox) % 7 == 6:
            for y in range(0, 5):
                v.pose(x, y, oz + 14, "stripped_spruce_log[axis=y]")
            for y in range(6, 10):
                v.pose(x, y, oz + 14, "stripped_spruce_log[axis=y]")
    v.pose(ox - 1, 6, oz + 13, "d:balustrade_bois")
    v.pose(ox + 27, 6, oz + 13, "d:balustrade_bois")
    # grand toit débordant à deux pentes
    v.toit_pentes(ox - 1, oz - 1, ox + 27, oz + 12, 10, P["toit"], axe="x", pignon="spruce_planks", debord=3, faitage="deepslate_tile_slab[type=bottom]", pente=1.0)
    for x in (ox + 8, ox + 20):
        for y in range(12, 21):
            v.pose(x, y, oz + 4, "stone_bricks")
            v.pose(x, y, oz + 5, "stone_bricks")
        v.pose(x, 21, oz + 4, "stone_brick_wall")
        v.pose(x, 21, oz + 5, "stone_brick_wall")
    # poêle de la salle d'attente
    v.pose(ox + 16, 1, oz + 9, "blast_furnace[facing=north]") if v.libre(ox + 16, 1, oz + 9) else None
    marquise(v, ox - 1, ox + 27, 2, QUAI - 1, 4, 7, fer="stripped_spruce_log[axis=x]", verre="spruce_planks", casse=0, bord="spruce_slab[type=bottom]")
    for x in range(ox - 1, ox + 28):
        if (x - ox + 1) % 7 == 0:
            for y in range(1, 4):
                v.pose(x, y, 3, "stripped_spruce_log[axis=y]")
    v.pose(c - 4, 3, QUAI - 1, "u:tableau_gare[facing=north,genre=nom]")
    v.pose(c + 6, 3, QUAI - 1, "u:tableau_gare[facing=north,genre=horaire]")
    v.pose(c + 1, 3, QUAI - 1, "d:horloge_gare[facing=north]")
    perron(v, ox + 9, ox + 12, oz + 13)
    bagages(v, (c - 8,), 3)
    b.fondations(r)
    v.entree(ox + 10, oz + 15, "south", 0)
    b.finir(total=20, niveau=2)


@batiment("gare_halte_bois", "gare", (176, 14, 20), niveau=2, zones=("marbois",), cave=4, unique=True, note="halte forestière : abri de rondins, guichet, atelier du cantonnier, quai de chargement du bois")
def halte_bois(v, alea, o):
    v.bord = 0
    v.notes["sol"] = "pilotis"
    c = v.l // 2
    ox, oz = c - 9, QUAI + 1
    quai(v, 0, c, 20, garde="spruce_fence", bati=(ox - 2, ox + 19))
    b = Ville(v, "pierre_grise", ox, oz)
    P = b.P
    P.update(sol="spruce_planks", mur="spruce_log[axis=x]", use="stripped_spruce_log[axis=x]", bas="cobblestone", bas_use="mossy_cobblestone", porte="spruce_door", porte_int="spruce_door", dedans="spruce_planks",
             cloison="spruce_planks", cadre="spruce_log[axis=y]", angle="spruce_log[axis=y]", dalle="spruce_slab", corniche="spruce_stairs", toit="d:tuile_brune_escalier", toit_plein="d:tuile_brune", toit_dalle="d:tuile_brune_dalle")
    r = b.etage("""
#o##PP##DD##oo##oo#
#qqqq.......+4488.#
#..........1+.....#
#...TT..*...d..*..#
#QQ.........+..77.#
#n......p..X+M...w#
#o##oo##DD##oo##DD#
""", 0, 4, LEG, dessous=3, bas=1, planches=0.1)
    b.chainage(r, 0, 4)
    v.toit_pentes(ox - 1, oz - 1, ox + 19, oz + 7, 5, P["toit"], axe="x", pignon="spruce_planks", debord=2)
    parvis(v, ox - 3, ox + 21, oz + 7, oz + 11, "d:couche_terre[niveau=8]")
    v.pose(c - 4, 3, QUAI - 1, "u:tableau_gare[facing=north,genre=nom]")
    v.pose(c + 3, 3, QUAI - 1, "u:tableau_gare[facing=north,genre=horaire]")
    v.pose(c - 1, 3, QUAI - 1, "d:horloge_gare[facing=north]")
    for i in range(3):                                               # tas de grumes sur le quai
        for x in range(c + 26, c + 36):
            for k in range(3 - i):
                v.pose(x, 1 + i, 2 + k + (i + 1) // 2, "spruce_log[axis=x]")
    for x in (c - 40, c - 34):
        v.meuble(x, 1, 3, "cartons_archives", "north")
    perron(v, ox + 8, ox + 9, oz + 8)
    perron(v, ox + 16, ox + 17, oz + 8)
    b.fondations(r)
    v.entree(ox + 8, oz + 10, "south", 0)
    b.finir(total=10, niveau=2)


@batiment("gare_halte_beton", "gare", (176, 14, 24), niveau=4, zones=("radio",), cave=4, unique=True, note="halte des années 70 au bord de la zone irradiée : béton, vitres cassées, poste de contrôle et de décontamination abandonné")
def halte_beton(v, alea, o):
    v.bord = 0
    v.notes["sol"] = "pilotis"
    c = v.l // 2
    ox, oz = c - 13, QUAI + 1
    quai(v, 0, c, 24, garde="d:balustrade_fer", bati=(ox - 2, ox + 27))
    b = Ville(v, "beton", ox, oz)
    P = b.P
    P.update(sol="d:linoleum_gris", porte="birch_door", porte_int="birch_door", vitre="glass_pane")
    r = b.etage("""
#PPPP##DD##PPPPPP##DD##oo##
#qqq......qqq...+..jj..kK.#
#...............+...c....n#
#.....*.....*...d....*....#
#..TT..........p+.......aa#
#...qqqq...v....+++d+++++++
#X..............+......+t.#
#.....*.....*...d......d..#
#1........2.....+.ww.Y.+.l#
#PPPP##DDDD##PPPP##oo##h###
""".replace("+++d+++++++\n", "+++d++++++#\n").replace("##h###", "##hh##"), 0, 4, LEG, dessous=3, casse=0.45, planches=0.12)
    b.terrasse(r, 5, "gravel", 1, "smooth_stone_slab", P["mur"])
    # auvent de béton en porte-à-faux sur le quai
    v.boite(ox - 3, 5, 1, ox + 28, 5, QUAI - 1, "smooth_stone")
    for x in range(ox, ox + 27, 8):
        v.boite(x, 1, 4, x, 4, 4, "light_gray_concrete")
    parvis(v, ox - 4, ox + 30, oz + 10, oz + 14, "d:couche_beton[niveau=8]")
    # contrôle et décontamination devant la gare
    for x in (ox - 2, ox + 2, ox + 20, ox + 24):
        v.meuble(x, 0, oz + 13, "sacs_sable", "south")
        v.meuble(x + 1, 0, oz + 13, "sacs_sable", "south")
    v.pose(ox + 16, 0, oz + 12, "d:panneau_radiation[facing=south]") if "heraliz_decors:panneau_radiation" in B.DEFS else v.pose(ox + 16, 0, oz + 12, "u:panneau_radiation[facing=south]")
    v.conteneur(ox + 5, 1, oz + 8, "t4_caisse_munitions", "south") if "t4_caisse_munitions" in CONT and v.libre(ox + 5, 1, oz + 8) else None
    v.pose(c - 4, 3, QUAI - 1, "u:tableau_gare[facing=north,genre=nom]")
    v.pose(c + 6, 3, QUAI - 1, "u:tableau_gare[facing=north,genre=horaire]")
    v.pose(c + 1, 3, QUAI - 1, "d:horloge_gare[facing=north]")
    perron(v, ox + 7, ox + 10, oz + 11)
    b.fondations(r)
    b.user(1, 5, 0.12)
    v.entree(ox + 8, oz + 13, "south", 0)
    b.finir(total=16, niveau=3)


@batiment("gare_desert", "gare", (176, 24, 30), niveau=2, zones=("mirage",), cave=4, unique=True, note="gare du désert : murs de sable, galerie d'arcades sur le quai et sur la place, patio à bassin, tour carrée, salle des bagages")
def gare_desert(v, alea, o):
    v.bord = 0
    v.notes["sol"] = "pilotis"
    c = v.l // 2
    ox, oz = c - 18, QUAI + 2
    quai(v, 0, c, 36, garde="d:pierre_sable_mur", bati=(ox - 3, ox + 38))
    b = Ville(v, "sable_blanc", ox, oz)
    P = b.P
    P.update(mur="d:enduit_sable", use="d:enduit_sable_use", bas="d:pierre_sable", bas_use="d:pierre_sable", cadre="d:pierre_sable", angle="d:pierre_sable", dalle="d:pierre_sable_dalle", corniche="d:pierre_sable_escalier",
             dedans="d:enduit_sable", cloison="d:enduit_sable", sol="d:pierre_sable", porte="d:porte_orientale", porte_int="d:porte_orientale", plafond="smooth_sandstone", poteau="d:pierre_sable")
    r = b.etage("""
#oo##oo##PP##DD##DD##PP##oo##oo##oo#
#qqqq......+............+jj..kK+t+t#
#..........+............+.c....+d+d#
#....*..TT.d............iggg.*.d...#
#qqqq......+............+......+..l#
#..........+............+++d+++++++#
#..*.......d...ssssss...+.........a#
#QQ........+...ssssss...d...*..w...#
#......TT..+...ssssss...+......w..a#
#p.........+............+++++d++++++
#+++d+++++++............+..........#
#yUfR......+............d..NN..NN..#
#......NN..d............+..eJ..ee..#
#H.....ee..+............+X........p#
#oo##oo##oo##DDDDDDDDDD##oo##oo##oo#
""".replace("+++++d++++++\n", "+++++d+++++#\n").replace("ssssss", "......"), 0, 4, LEG, dessous=3, bas=1, planches=0.08)
    # patio : ciel ouvert, bassin, banquettes
    v.boite(ox + 12, 5, oz + 1, ox + 23, 5, oz + 13, "air")
    for x in range(ox + 12, ox + 24):
        for z in (oz + 1, oz + 2, oz + 12, oz + 13):
            v.pose(x, 5, z, "smooth_sandstone")
    v.boite(ox + 15, 0, oz + 6, ox + 20, 0, oz + 8, "water")
    v.boite(ox + 15, -1, oz + 6, ox + 20, -1, oz + 8, "d:pierre_sable")
    for x in range(ox + 14, ox + 22):
        for z in range(oz + 5, oz + 10):
            if not (ox + 15 <= x <= ox + 20 and oz + 6 <= z <= oz + 8):
                v.pose(x, 0, z, "c:damier_marbre" if False else "smooth_sandstone")
    for x in (ox + 14, ox + 21):
        for z in (oz + 3, oz + 11):
            v.meuble(x, 1, z, "jardiniere", "south")
    b.terrasse(r, 5, "smooth_sandstone", 1, P["dalle"], P["mur"])
    v.vide(ox + 12, 5, oz + 3, ox + 23, 9, oz + 11)
    for x in range(ox + 12, ox + 24):
        for z in (oz + 2, oz + 12):
            v.pose(x, 6, z, "d:pierre_sable_mur")
    for z in range(oz + 3, oz + 12):
        for x in (ox + 11, ox + 24):
            v.pose(x, 6, z, "d:pierre_sable_mur")
    # arcades : quai et place
    for z, dz in ((QUAI, 1), (oz + 17, -1)):
        for x in range(ox - 1, ox + 37, 2):
            for k, cote in ((0, "gauche"), (1, "droite")):
                v.pose(x + k, 1, z, "air")
                v.pose(x + k, 2, z, "d:arcade_sable[axis=x,cote=%s,rang=bas]" % cote)
                v.pose(x + k, 3, z, "d:arcade_sable[axis=x,cote=%s,rang=haut]" % cote)
                v.pose(x + k, 1, z, "d:arcade_sable[axis=x,cote=%s,rang=bas]" % cote) if False else None
    for x in range(ox - 1, ox + 37):
        for z in list(range(QUAI, oz - 1)) + list(range(oz + 16, oz + 18)):
            v.pose(x, 4, z, "smooth_sandstone")
            v.pose(x, 0, z, "smooth_sandstone")
    for x in range(ox - 1, ox + 38, 2):
        for z in (QUAI, oz + 17):
            v.pose(min(x, ox + 36), 1, z, "d:pierre_sable_mur")
    # tour carrée
    tx, tz = ox + 30, oz + 3
    v.murs(tx, 5, tz, tx + 5, 15, tz + 5, P["mur"])
    v.vide(tx + 1, 6, tz + 1, tx + 4, 15, tz + 4)
    for y in (8, 12):
        for k in (2, 3):
            v.pose(tx + k, y, tz + 5, "d:moucharabieh" if "heraliz_decors:moucharabieh" in B.DEFS else "iron_bars")
            v.pose(tx + 5, y, tz + k, "iron_bars")
    v.boite(tx - 1, 16, tz - 1, tx + 6, 16, tz + 6, "smooth_sandstone")
    v.murs(tx, 17, tz, tx + 5, 17, tz + 5, "d:pierre_sable_mur")
    cadran(v, tx + 2, 13, tz + 5) if False else None
    v.pose(tx + 2, 10, tz + 6, "d:horloge_murale[facing=south]")
    parvis(v, ox - 4, ox + 40, oz + 18, oz + 20, "d:couche_pave[niveau=8]")
    v.pose(c - 4, 3, oz - 2, "u:tableau_gare[facing=north,genre=nom]")
    v.pose(c + 6, 3, oz - 2, "u:tableau_gare[facing=north,genre=horaire]")
    for x in (ox + 14, ox + 18, ox + 22):
        v.pose(x, 0, oz + 18, "d:pierre_sable_escalier[facing=north]")
    for x in range(ox + 12, ox + 24):
        v.pose(x, 0, oz + 18, "d:pierre_sable_escalier[facing=north]")
    bagages(v, (c - 8, c + 10), 3)
    b.fondations(r)
    b.user(1, 8, 0.1)
    v.entree(ox + 17, oz + 20, "south", 0)
    b.finir(total=22, niveau=2)


@batiment("gare_fret", "gare", (176, 26, 34), niveau=2, zones=("port", "gaz"), cave=4, variantes=2, note="gare de marchandises : grande halle à portes coulissantes, quai de chargement, bureaux à l'étage, portique au-dessus de la voie, caisses et tourets")
def gare_fret(v, alea, o):
    v.bord = 10
    v.notes["sol"] = "pilotis"
    c = v.l // 2
    z0 = v.bord + QUAI
    ox, oz = c - 26, z0 + 1
    quai(v, v.bord, c, 36, bati=(ox - 2, ox + 53))
    b = Ville(v, "brique_gris", ox, oz)
    P = b.P
    P.update(sol="smooth_stone", porte="d:porte_atelier", porte_int="d:porte_atelier", cadre="smooth_stone", angle="stone_bricks", poteau="d:tole_grise", toit="d:tole_grise_escalier", toit_plein="d:tole_grise", toit_dalle="d:tole_grise_dalle")
    r = b.etage("""
##GGGG####GGGG####GGGG####GGGG#######DD##oo##hh##oo#
#5......%.........%.........%.....+......+t+..kK.jj#
#5.88...........6........9..99....+......+d+......c#
#..88......................*99....d...*..+.d...*..n#
#......%....*..%........%......7..+......+l+......g#
#..5..........................77..+++d+++++++++d+++#
#..55...........0...........*.....+................#
#......%....*..%........%.........d...*.......*....#
#..................44.............+.X..............#
#.9.99...6.........44......5.55..M+++++d+++++++d+++#
#...99.............c...........5.M+V...*..+QQ....NN#
#w.w..............................+V......+f.*...eJ#
##GGGG####GGGG####GGGG####GGGG#######DD##oo##oo##oo#
""", 0, 6, LEG, dessous=3, bas=1, planches=0.02)
    b.fondations(r)
    # toit de la halle : deux pentes douces en tôle, verrière au faîte
    v.toit_pentes(ox - 1, oz - 1, ox + 34, oz + 13, 7, P["toit"], axe="x", pignon=P["mur"], debord=1, faitage="glass")
    m = np.zeros((v.p, v.l), bool)
    m[oz - 1:oz + 14, ox + 34:ox + 53] = True
    for z, x in np.argwhere(m):
        if v.lire(x, 7, z) < 2 or True:
            v.pose(x, 7, z, "gravel")
    for x in range(ox + 34, ox + 53):
        for z in (oz - 1, oz + 13):
            v.pose(x, 7, z, P["mur"])
            v.pose(x, 8, z, "smooth_stone_slab[type=bottom]")
    for z in range(oz - 1, oz + 14):
        v.pose(ox + 52, 7, z, P["mur"])
        v.pose(ox + 52, 8, z, "smooth_stone_slab[type=bottom]")
    b.ventilation(40, 4, 8)
    b.ventilation(46, 7, 8)
    # portique de levage au-dessus de la voie et du quai
    px = c - 52
    for x in (px, px + 7):
        for z in (1, v.bord + QUAI - 1):
            for y in range(-3 if z == 1 else 1, 11):
                v.pose(x, y, z, "d:treillis_acier" if y > 0 else "stone_bricks")
        for z in range(0, v.bord + QUAI + 3):
            v.pose(x, 11, z, "d:tole_grise")
    for x in range(px - 1, px + 9):
        v.pose(x, 12, 6, "d:tole_grise")
        v.pose(x, 12, 7, "d:tole_grise")
    v.boite(px + 3, 11, 5, px + 4, 11, 8, "d:tole_grise")
    for y in range(7, 11):
        v.pose(px + 3, y, 6, "chain")
    v.boite(px + 2, 5, 5, px + 5, 6, 7, "d:tole_toit_rouille" if False else "blue_concrete" if False else "d:tole_grise")
    # caisses, tourets et palettes sur le quai
    for x, n in ((c + 32, "touret_cable"), (c + 34, "touret_cable"), (c - 34, "cartons_archives"), (c - 43, "caisses_militaires_renversees"), (c + 40, "cartons_eventres")):
        v.meuble(x, 1, v.bord + 4, n, "north")
    for x in (c + 46, c + 50):
        v.conteneur(x, 1, v.bord + 4, "t3_caisse_police" if "t3_caisse_police" in CONT else "t2_malle", "north")
    parvis(v, ox - 4, ox + 56, oz + 13, oz + 15, "d:couche_beton[niveau=8]")
    for x in range(ox, ox + 34):
        v.pose(x, 0, oz + 14, "smooth_stone") if (x - ox) % 8 in (2, 3, 4, 5) else None
    perron(v, ox + 37, ox + 38, oz + 14)
    v.pose(c - 4, 3, v.bord + QUAI - 1, "u:tableau_gare[facing=north,genre=nom]")
    v.pose(c + 24, 3, v.bord + QUAI - 1, "u:tableau_gare[facing=north,genre=horaire]")
    b.chainage(r, 0, 6)
    b.user(1, 8, 0.08)
    v.entree(ox + 37, oz + 15, "south", 0)
    b.finir(total=26, niveau=2)
