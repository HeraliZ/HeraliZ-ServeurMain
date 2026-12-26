"""Supermarché de plain-pied : grande surface à gondoles, cinq caisses, galerie d'entrée, réserve et chambre froide, quai de livraison, bloc du personnel. Pillé, puis barricadé."""
import sys

sys.path.insert(0, __file__.rsplit("/", 1)[0])
from _ville import *  # noqa: E402,F401,F403

LEG = {
    "E": "etagere_archives", "e": "l:t1_etagere_garage", "A": "etagere_archives_penchee", "u": "etagere_archives_tombee", "Z": "l:t1_palette_cartons", "f": "l:t2_congelateur_coffre",
    "1": "l:t2_cartons", "2": "l:t1_matelas", "3": "l:t2_caisses_pommes", "4": "l:t1_benne", "5": "l:t1_fut_brule", "6": "l:nourriture3_loot_nourriture_1", "7": "l:nourriture4_loot_nourriture_3",
    "v": "vitrine_refrigeree", "r": "rayon_magasin", "R": "rayon_magasin_vide", "w": "rayon_magasin_tombe", "m": "l:t1_etal_marche", "n": "l:t1_cagettes_marche", "C": "caisse_supermarche",
    "q": "chaise_bureau", "g": "=cauldron", "c": "chaise_bureau", "N": "l:t1_distributeur_snacks", "I": "l:t1_frigo_boissons", "a": "comptoir_accueil", "p": "plante_morte", "b": "=d:siege_gare",
    "W": "casiers_ecole", "V": "l:t1_vestiaire", "t": "toilettes", "l": "lavabo_colonne + miroir_mural@1", "M": "l:t1_chariot_menage", "U": "cuisine_meuble_bas + cuisine_meuble_haut@1",
    "y": "cuisine_evier + cuisine_meuble_haut@1", "8": "l:t1_micro_ondes", "F": "l:t2_frigo", "H": "chaise_bois", "T": "table_cuisine", "K": "l:t1_classeur_metal", "k": "classeur_metal",
    "j": "bureau_travail", "S": "l:t3_caisse_preuves", "Q": "fauteuil_use", "z": "l:t1_caddie_renverse", "Y": "l:t3_casier_police", "J": "=d:jonchee[taille=grand]", "X": "papiers_au_sol",
    "L": "ecran_mural@1", "$": "l:t2_etagere_conserves", "&": "chariot_courses",
    "[": "l:nourriture2_etagere_conserves", "{": "l:nourriture3_etagere_conserves_tombee",
}
PLAN = """
####hh####hh####D####hh####hh######GGGG#GGGG##
#[[.EE.[[.EE.[[.EE.EE..e.+ff.ff..+...........#
#........................+.......+.ZZ....ZZ..#
#..*.......*......*......+...*...+.ZZ..*.....#
#EE.EE.AA..{{..EE.EE.....d.......d...........#
#EE.EE.AA..{{..EE.EE..e..+..X....+......5....#
#........................+.......+...........#
#.ZZ...1..2...ZZ....3....+ff...ff+..44.......#
#++++++++dd++++++++dd++++++++++++++d+++++++++#
#vvvvvvvv..vvvvvvvv..vvvvvvvvvvvv.+..+WWW.VWW#
#.................................+..+.......o
#m.rr...rR...rr...wr...rr...$r....+*.d..bb...o
#m.rr...rr...Rr...w....rR...rr....+..+WWV.WWW#
#..rR...rr...rr...rr...rr...rr..n.+..++++++++#
#n.rr...r6...rr...Rr...rr...Rr....+..+t+t+t.l#
#..............*.............*....+..d......l#
#....*......J..........*..........+..+...M..lh
#m.rr...rr...rr...rr...Rr...rr....+..++++++++#
#m.Rr...rr...7r...rr...rr...rr....+*.+Uy8.F.N#
#..rr...Rw...rr...rr..w.r...rR....+..+.......o
#n.rr...rw...rr...rR..w.r...rr....+..d..HTTH.o
#.................................d..+..HTTH.#
#....C....C....C....C....C........+..++++++++#
#....Cq...Cq...Cq...C....Cq..z....+..+K.k..S.#
#....................q............+..+..jj...o
#.................................+..d...c...o
#gg......*...........*.......NNI..+*.+p..Q.Q.#
#gg...............................+..++++++++#
#gg..bb.p..........p.bb...aaa.....+..+LL.jj..#
#...................X......c......d..d...c..Y#
#g................................+..+X....Y.#
#OOOOOO#OOOOO#DD#DD#OOOOOO#OOOOOO####oo##oo###
"""


@batiment("ville_supermarche", "commerce", (52, 18, 44), niveau=2, zones=("tcherno", "clairval"), cave=3,
          note="supermarché de plain-pied avec réserve, chambre froide, quai de livraison à l'arrière et locaux du personnel ; prévoir un parking devant")
def supermarche(v, alea, o):
    b = Ville(v, "beton", 3, 3)
    P, ox, oz = b.P, b.ox, b.oz
    P.update(mur="d:tole_grise", use="d:tole_grise", bas="d:brique_claire", bas_use="d:brique_claire", cadre="polished_deepslate", angle="polished_deepslate", dalle="polished_deepslate_slab",
             corniche="polished_deepslate_stairs", porte="birch_door", porte_int="acacia_door", dedans="d:enduit_blanc", cloison="d:enduit_blanc", colonne="polished_deepslate")
    N = b.etage(PLAN, 0, 6, LEG, sol="d:linoleum_gris", bas=3, lampe="c:neon_plafond", plafond="d:plafond_dalles", bande=P["bas"], casse=0.12, planches=0.25)
    b.sol(1, 1, 24, 7, 0, "smooth_stone")
    b.sol(34, 1, 44, 7, 0, "smooth_stone")
    b.sol(26, 1, 32, 7, 0, "d:carrelage_blanc")
    b.sol(38, 14, 44, 16, 0, "d:carrelage_blanc")
    b.sol(1, 24, 33, 30, 0, "d:carrelage_blanc")
    b.peindre(25, 1, 33, 8, 1, 6, "d:tole_blanche")
    # poteaux de la grande salle, verrières dans le toit
    for x in (6, 16, 26):
        for z in (10, 21, 27):
            b.colonne(ox + x, oz + z, 1, 6, "smooth_stone")
    b.terrasse(N, 7, "smooth_stone", 1, P["dalle"], P["cadre"], corniche=False)
    for x in (4, 12, 20, 28):
        for z in range(12, 20):
            for k in (0, 1):
                v.pose(ox + x + k, 7, oz + z, "glass")
        v.boite(ox + x - 1, 8, oz + 11, ox + x + 2, 8, oz + 20, P["cadre"])
        v.vide(ox + x, 8, oz + 12, ox + x + 1, 8, oz + 19)
    for x, z in ((36, 12), (40, 12), (38, 18), (8, 4), (18, 4)):
        b.ventilation(x, z, 8)
    for x in range(20, 36):
        v.pose(ox + x, 8, oz + 5, "d:conduit")
    # auvent d'entrée, piliers et grande enseigne
    z1 = oz + 32
    v.boite(ox + 7, 5, z1 + 1, ox + 25, 5, z1 + 5, "smooth_stone")
    for x in range(7, 26):
        v.pose(ox + x, 5, z1 + 6, avec(P["corniche"], facing="north", half="top"))
    v.boite(ox + 7, 6, z1 + 1, ox + 25, 6, z1 + 5, "polished_deepslate_slab[type=bottom]")
    for x in (8, 13, 19, 24):
        b.colonne(ox + x, z1 + 5, 0, 4, P["colonne"])
    v.boite(ox + 1, 0, z1 + 1, ox + 31, 0, z1 + 6, "smooth_stone")
    for x in (10, 22):
        v.pose(ox + x, 4, z1 + 3, "c:neon_plafond[facing=north,lit=%s]" % ("true" if x == 10 else "false"))
    b.enseigne("MARCHE", 5, 8, 32, "snow_block", "d:mur_prison_bas")
    # dehors : chariots abandonnés, quai
    for x, z in ((3, 34), (4, 34), (28, 35)):
        v.pose(ox + x, 1, oz + z, "cauldron")
    if v.libre(ox + 27, 1, oz + 34):
        v.conteneur(ox + 27, 1, oz + 34, "t1_caddie_renverse", "south")
    v.boite(ox + 34, 5, oz - 2, ox + 44, 5, oz - 2, "smooth_stone_slab[type=top]")
    for x in (35, 36, 37, 38):                                       # rideau métallique à moitié baissé
        v.pose(ox + x, 4, oz - 1, "diamond_block")
        v.pose(ox + x, 3, oz - 1, "diamond_block")
    b.fondations(N)
    v.entree(ox + 14, z1 + 7, "south", 1)
    v.entree(ox + 41, oz - 3, "north", 1, principale=False)
    b.finir(total=40, niveau=2)
