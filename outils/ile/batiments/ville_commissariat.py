"""Commissariat : accueil protégé, dépôt de plaintes, bureaux, salle d'interrogatoire à vitre, garage à voitures de police ; cellules, scellés et armurerie en sous-sol ; vestiaires,
salle de briefing et transmissions à l'étage. Dernier carré : barricades dans le hall."""
import sys

sys.path.insert(0, __file__.rsplit("/", 1)[0])
from _ville import *  # noqa: E402,F401,F403

LEG = {
    "g": "comptoir_accueil", "q": "=d:siege_gare", "b": "l:t3_bureau_police", "j": "bureau_travail", "c": "chaise_bureau", "z": "chaise_bureau_renversee", "K": "classeur_metal", "k": "l:t1_classeur_metal",
    "P_": "", "p": "plante_morte", "v": "papiers_au_sol", "n": "tableau_liege@1", "W": "tableau_blanc@1", "E": "ecran_mural@1", "t": "toilettes", "l": "lavabo_colonne + miroir_mural@1",
    "V": "l:t3_casier_police", "Z": "casiers_ecole", "C": "l:t3_cage_scelles", "u": "l:t3_caisse_preuves", "a": "etagere_archives", "A": "etagere_archives_penchee", "S": "l:t3_sac_saisie",
    "1": "l:t3_caisse_cartouches", "2": "l:t3_gilet_caisse", "3": "l:t3_boucliers", "4": "l:t3_valise_arme", "5": "l:t3_sac_tactique", "6": "l:t3_mallette_radar", "7": "l:t3_herse_cloutee",
    "8": "l:t3_caisse_police", "R": "ratelier_vide", "L": "=d:lit_prison[cote=gauche]", "T": "=d:table_metal", "H": "=d:chaise_metal", "F": "fontaine_eau", "X": "l:t1_distributeur_snacks", "f": "l:t2_frigo",
    "y": "cuisine_evier + cuisine_meuble_haut@1", "U": "cuisine_meuble_bas + cuisine_meuble_haut@1", "M": "l:t1_micro_ondes", "N": "table_cuisine", "h_": "", "e": "chaise_bois", "I": "armoire_electrique",
    "Q": "canape_use", "w": "table_renversee", "Y": "l:t1_etagere_garage", "$": "l:t1_pneus", "&": "l:t2_servante", "r": "=d:radio_militaire", "m": "=d:toilettes_sales", "9": "l:t3_loot_police_1",
}
LEG = {k: e for k, e in LEG.items() if e}
SOUS = """
##############################
#C.uu.S..aa.C+....+RRR.1.2.3.#
#............+....+..........#
#C..aa.AA.aa.+....+R..45.88..#
#....*..MM...+....+...*.....2#
#C..aa..MM..u+....+R.........#
#++++++d++++++....+++d+++++++#
#..*.....*.......*.....*.....#
#............................#
#++++++++++++++++++++++++d+++#
#..%..%..%..%..%..%..+I.I....#
#..%..%..%..%..%..%..+...*...#
#m.%m.%m.%m.%m.%m.%m.+....I..#
##############################
"""
RDC = """
##oo###oo##h##hh#####GGGG#####
#jj.KK+t+t+l.+....+Y........Y#
#.c...+d+d+l.+....+..........#
#..v..+......+....+..........#
#jj..k+...M..+....+.........&#
#.c...+......+....+.........$#
#++d++++++d+++....d..........#
#....*.......*....+..........#
#.................+++++++++++#
#....*.........*..d.jj.jj..kK#
#++d+++++d++++__+++..c..z....#
#bb..+.......+....+.jj.jj....#
#.c..i..HTH..+....d..c..c....o
#....i..HTH..+....+....*.....o
#K.K.+...*...+....++++++++d++#
#....c...c........+jj..k.K...#
#ggggggg.ggg......+.c........o
#.................d.....*....o
#.qq.qq...*..ww..p+.qq....p..#
##OO###OO###DD#OO#####oo##oo##
"""
ETAGE = """
##oo###oo#####hh####oo##oo####
#VZ.VV.ZV.VZ.+ssss+EE.r..I.I.#
#............+ssss+..........#
#....qq.qq...+ssss+.jj.jj.jj.#
#ZV..........+ssss+..c..z..c.#
#....*...VZ..+....+....*.....#
#++++d++++++++....+++d+++++++#
#..*.....*........*.....*....o
#............................o
#+++++d+++++++d++++++++++d+++#
#WW.....WW...+.yUfM.+.aa..kk.#
#............+......+........#
#.ee.ee.ee.e.+......+..jj..p.o
#............+.NNNN.+..c.....o
#.ee.ez.ee.e.+.eeee.+...*....#
#......*.....+......+........#
#.ee.ee.ee...+QQ.*.X+.QQ.T...#
#............+......+........o
#p.........F.+......+p.....v.#
##oo###oo######oo#####oo##oo##
"""


@batiment("ville_commissariat", "public", (36, 22, 27), niveau=3, zones=("tcherno", "belcourt"), cave=8,
          note="commissariat : hall barricadé, bureaux, interrogatoire, garage (porte au nord) ; cellules, scellés et armurerie au sous-sol ; vestiaires, briefing et transmissions à l'étage")
def commissariat(v, alea, o):
    b = Ville(v, o.get("palette", ("brique_gris", "claire_gris", "blanche_gris")[int(alea.integers(3))]), 3, 3)
    P, ox, oz = b.P, b.ox, b.oz
    P.update(porte="birch_door", porte_int="spruce_door", sol="d:linoleum_gris", poteau="d:beton_peint_bleu", lampe="c:neon_plafond")
    leg = dict(LEG, a="l:t3_etagere_scelles", A="l:t3_etagere_scelles_penchee", M="l:t3_etagere_scelles_tombee")
    leg["4"] = "l:t3_armoire_fusils_ouverte"
    verte = o.get("salle") == "verte"                                # armurerie derrière une porte à carte
    if verte:
        leg.update({"8": "l:t4_caisses_munitions", "R": "ratelier_vide", "5": "l:t4_armoire_fusils_ouverte"})
    s = b.etage(SOUS, -5, 4, leg, sol="smooth_stone", mur="smooth_stone", dedans="d:beton_peint_bleu", cloison="d:beton_peint_bleu", casse=0)
    for c in range(7):                                               # cellules : grille, porte, lit de tôle
        x = 1 + 3 * c
        for y in range(-4, 0):
            v.pose(ox + x + 1, y, oz + 9, "iron_bars")
        for y in (-2, -1):
            v.pose(ox + x, y, oz + 9, "iron_bars")
        v.porte(ox + x, -4, oz + 9, "d:cellule_door", "north", ouverte=alea.random() < 0.6)
        if c != 4:                                                   # le lit derrière la grille, dos au mur : la porte ouvre sur le passage (29/12)
            v.pose(ox + x + 1, -4, oz + 10, "d:lit_prison[cote=gauche,facing=west]")
            v.pose(ox + x + 1, -4, oz + 11, "d:lit_prison[cote=droite,facing=west]")
    if verte:
        b.carte_verte("Armurerie", (ox + 19, -4, oz + 1, ox + 28, -1, oz + 5), (ox + 22, -4, oz + 6), "south")
    v.conteneur(ox + 15, 1, oz + 12, "t1_cadavre_zombie_9", "south")
    r = b.etage(RDC, 0, 4, LEG, bas=2, bande=P["bas"], planches=0.2)
    e = b.etage(ETAGE, 5, 4, LEG, bande=P["cadre"], allege=P["cadre"], sol="d:moquette_grise")
    b.sol(1, 1, 12, 5, 5, "d:linoleum_gris")
    b.sol(14, 10, 19, 18, 5, "d:carrelage_blanc")
    b.sol(19, 1, 28, 7, 0, "smooth_stone")
    b.sol(7, 1, 12, 5, 0, "d:carrelage_blanc")
    b.escalier(14, 7, -5, 5, "north", 2, premier=True)
    b.escalier(14, 7, 0, 5, "north", 2, premier=False)
    b.garde({"y": 5, (16, 5): "n", (17, 5): "n", (15, 4): "e"})
    # voitures de service, barricade du hall
    v.conteneur(ox + 23, 1, oz + 4, "vehicules_voiture_de_police", "north")
    for x in (3, 7):
        v.pose(ox + x + 9, 2, oz + 18, "air")
    # façade et toit
    b.chainage(r, 3, 9)
    b.terrasse(e, 10, "smooth_stone", 1, P["dalle"], P["mur"])
    v.boite(ox + 10, 4, oz + 20, ox + 15, 4, oz + 22, "smooth_stone")
    for x in (10, 15):
        b.colonne(ox + x, oz + 22, 0, 3, P["cadre"])
    v.boite(ox + 9, 0, oz + 20, ox + 16, 0, oz + 23, "smooth_stone")
    v.pose(ox + 10, 5, oz + 22, "d:gyrophare[allume=false]")
    v.pose(ox + 15, 5, oz + 22, "d:gyrophare[allume=false]")
    b.enseigne("POLICE", 4, 11, 20, "snow_block", "blue_wool")
    b.ventilation(21, 4, 11)
    b.ventilation(5, 6, 11)
    for y in range(11, 19):
        v.pose(ox + 26, y, oz + 3, "chain")
    v.boite(ox + 26, 11, oz + 3, ox + 26, 18, oz + 3, "stone_brick_wall")
    v.pose(ox + 26, 19, oz + 3, "lightning_rod[facing=up]")
    v.pose(ox + 24, 11, oz + 3, "d:antenne_parabolique")
    for x in range(21, 25):                                          # rideau du garage à moitié baissé
        v.pose(ox + x, 4, oz - 1, "diamond_block")
    b.fondations(r)
    b.user(3, 9, 0.05)
    v.entree(ox + 12, oz + 23, "south", 1)
    v.entree(ox + 22, oz - 3, "north", 1, principale=False)
    b.finir(total=32 if verte else 40, niveau=3)
