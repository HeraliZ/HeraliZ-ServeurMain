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
#CC.uu.S+RR.1.2.3+....+aa.aaA#
#.......+........+....+......#
#C...a..+R..45.8.+....+aa..aa#
#C.*.a..+R...*..2+....+...*..#
#.......+........+....+aa..aa#
#++++d++++++d+++++....++d+++++
#.......................*....#
#...*.......*........*.......#
#+++d+++++++d+++++d+++++d+++++
#L..+L......+L....+L...+....I#
#...+.......+.....+....+..*..#
#...+.......+.....+....+.....#
#m..+m.....L+m...L+m..L+I....#
##############################
"""
SOUS = """
##############################
#C.uu.S+RR.1.2.3.+....+aa.aaA#
#......+.........+....+......#
#C...aa+R..45.8..+....+aa..aa#
#C.*...+R...*..2.+....+...*..#
#......+.........+....+aa..aa#
#++++d+++++++d++++....+++d++++
#.......................*....#
#...*.......*........*.......#
#++++++++++++++++++++++++d++++
#L.%L.%L.%L.%L.%L.%L.+......I#
#..%..%..%..%..%..%..+...*...#
#m.%m.%m.%m.%m.%m.%m.+......I#
#++++++++++++++++++++++++++++#
##############################
"""
RDC = """
##oo###oo####hh###hh###GGGG###
#jj.KK+t.t.t.+....+..........#
#.c...++d+d++++...+..........#
#.....+......l+...+.........Y#
#..v..d......l+...+..........#
#jj...+......l+...d.........Y#
#.c..K+++d+++++...+..........#
#++d+++.........._+....$..&..#
#.........*.......+++++++++d+#
#..........*.........*.......o
#++d+++++d++++__+++++++d++++d#
#bb..n+..T.+......+KK..+jj.kk#
#..c..+.HTH+..F...+....+.c...#
#...e.i..T.+......+bb..+.....o
#p..e.i....+.ggggg+.c..+..v..o
#+++d++d++++.c..c.d.e..+jj..K#
#.........................c..#
#qq.qq..w....*......qq.v.....#
#.................q......p..X#
##OO##OO####DD##OO##OO##oo####
"""
ETAGE = """
##oo##oo##oo#hh##oo##oo##oo###
#VV.VVZ.ZZ.+....+E.E..I+..n..#
#..........+....+.jj.r.+.jj.k#
#ZZ.qq..VV.+....+..c...+..c..o
#.......*..+....+....*.+.....#
#t+t+.l.l..+....+jj..jj+p...K#
#d+d+......+....+.c..c.+....Q#
#.......d..d....+++d++++++d++#
#+++++++++++.................#
#.......*..........*.........o
#+++d+++++++__+++++++++d+++++#
#WWW.WWW..+......+UyUfM.+aa.k#
#.........+.*....+......+....#
#.ee.ee.e.+.....p+.NN.e.d...ao
#.ee.ez.e.+......+eNNe..+.*.a#
#.ee.ee.e.+......+......+aa..#
#.......n.d......+QQ..X.+..v.#
##oo##oo##oo##oo##oo##oo##oo##
"""


@batiment("ville_commissariat", "public", (36, 20, 26), niveau=3, zones=("tcherno", "belcourt"), cave=8,
          note="commissariat : hall barricadé, bureaux, interrogatoire, garage (porte au nord) ; cellules, scellés et armurerie au sous-sol ; vestiaires et transmissions à l'étage")
def commissariat(v, alea, o):
    b = Ville(v, o.get("palette", ("brique_gris", "claire_gris", "blanche_gris")[int(alea.integers(3))]), 3, 3)
    P, ox, oz = b.P, b.ox, b.oz
    P.update(porte="birch_door", porte_int="spruce_door", sol="d:linoleum_gris", poteau="iron_bars", lampe="c:neon_plafond")
    s = b.etage(SOUS, -5, 4, LEG, sol="smooth_stone", mur="smooth_stone", dedans="d:beton_peint_bleu", cloison="d:beton_peint_bleu", casse=0)
    for x in range(1, 22):                                           # grilles des cellules : une porte par cellule
        c = (x - 1) % 3
        for y in range(-4, 0):
            v.pose(ox + x, y, oz + 9, "d:beton_peint_bleu" if c == 2 or y > -2 else "iron_bars")
        if c == 0:
            v.porte(ox + x, -4, oz + 9, "d:cellule_door", "north", ouverte=alea.random() < 0.5)
        for z in (10, 11, 12):
            if c == 2:
                for y in range(-4, 0):
                    v.pose(ox + x, y, oz + z, "d:beton_peint_bleu")
    r = b.etage(RDC, 0, 4, LEG, bas=2, bande=P["bas"], dedans="d:enduit_blanc", cloison="d:enduit_blanc", planches=0.15)
    e = b.etage(ETAGE, 5, 4, LEG, bande=P["cadre"], allege=P["cadre"], sol="d:moquette_grise")
    b.escalier(18, 7, -5, 5, "north", 2, premier=True) if False else None
    b.escalier(14, 7, -5, 5, "north", 1, premier=True) if False else None
    # escalier commun : au sous-sol x 18 à 21, au rez-de-chaussée x 14 à 17
    b.escalier(12, 7, 0, 5, "north", 2, premier=True) if False else None
    b.sol(19, 1, 28, 7, 0, "smooth_stone")
    b.fondations(r)
    b.finir()
