"""Raffinerie de Gaz : salle de contrôle (béton, étage en porte-à-faux vitré qui regarde les unités) et sa salle à carte verte."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _industrie import *  # noqa: F401,F403,E402
from _salles import porte_a_carte, salle  # noqa: E402

LEG = {
    "1": "l:t4_caisse_genie", "2": "l:t3_malle_pompier", "3": "l:t4_futs", "4": "l:t3_tenue_feu", "5": "l:t4_caisse_radio", "6": "l:t5_caisse_nrbc", "7": "l:t4_jerricans", "8": "l:t3_caisse_securite_civile",
    "9": "l:munitions3_loot_munitions_4", "0": "table_metal",
    "r": "baie_serveurs", "R": "baie_serveurs_eteinte|baie_serveurs_ouverte|baie_serveurs", "q": "baie_serveurs>n", "Q": "baie_serveurs_ouverte>n", "w": "l:t3_valise_scientifique", "u": "cables_au_sol",
    "a": "armoire_electrique", "A": "armoire_electrique_ouverte", "z": "l:t4_bobine_cable", "Z": "l:t2_caisse_outils",
    "v": "casiers_ecole", "V": "casiers_ecole_ouverts", "x": "l:t1_vestiaire", "X": "l:t3_extincteurs", "n": "combinaison_nrbc", "N": "siege_gare",
    "t": "toilettes", "T": "toilettes_sales", "l": "lavabo_colonne + miroir_mural@1", "L": "lavabo_sale",
    "C": "comptoir_accueil>s", "p": "plante_morte", "f": "fontaine_eau", "b": "bureau_travail", "c": "chaise_bureau", "k": "classeur_metal", "K": "l:t1_classeur_metal", "y": "photocopieur",
    "Y": "classeur_ouvert", "m": "l:t2_sacoche",
}
LEG2 = {
    "W": "pupitre_commande>s|pupitre_commande>s|pupitre_commande_eteint>s", "Q": "pupitre_commande_eteint>s + ecran_controle@1>s", "c": "chaise_bureau", "C": "chaise_bureau_renversee", "t": "table_tactique",
    "k": "classeur_metal", "K": "l:t1_classeur_metal", "w": "l:t3_valise_scientifique", "r": "l:t4_poste_radio", "m": "l:t2_sacoche", "b": "bureau_travail", "p": "plante_renversee", "M": "table_metal",
    "a": "chaise_metal", "f": "refrigerateur_ouvert", "I": "cuisine_evier", "E": "cuisine_meuble_bas + l:t1_micro_ondes@1", "g": "l:t1_distributeur_snacks", "j": "table_bistrot", "J": "chaise_bistrot",
    "x": "l:t3_extincteurs", "z": "papiers_au_sol", "u": "cuisine_meuble_casse",
}


@batiment("gaz_controle", "industrie", (37, 21, 25), niveau=3, zones=("gaz",), cave=3, unique=True, note="salle de contrôle, automates, permis de travail ; salle à carte verte")
def gaz_controle(v, alea, o):
    b = Bat(v, "usine", 4, 3, cadre="polished_deepslate", dalle="polished_deepslate_slab", sol="d:sol_prison", mur="d:beton_banche", bas="polished_deepslate", dedans="lapis_block/d:enduit_blanc", cloison="lapis_block/d:enduit_blanc")
    rdc = """
############hh####hh########
#12.33.45+rrRrRr+aaAaa+....#
#........+......+....a+....#
#8..00..9+.qqQq.+z...a+....#
#7.......+......+....Z+....#
#66......+w.u..R+.....+....#
#+++++++++++d+++++e+++.....#
D..........................o
#......................p...o
#++d++++d++.......+++d++++##
#v...xV+...l+f....N+k....KY#
#v....V+...L+..c..N+.bb.bb.#
#v.NN.n+&|&|+.CCC..+.c...c.#
#v.X..n+t|T|+......+...m..y#
##o##o###hh###PDDP###oo#oo##"""
    etage = """
##oo#oo#o#oo#oo##oo#oo##oo##
#.aaa.k+k.c.rp+fEIu..g+ssss#
#.MMMM.+..bb..+......j+ssss#
#.aaa..+......+.jJ..J.+ssss#
#+++d+++++d++++++++d+++....#
#...................+......#
#...................d......o
#..WWWW.WWWW.WWWW...d......o
#..c..c.c..c.c..C...+......#
#...................##DD####
O...k.QQQQ...QQQQ..w#
O...K..c.......c...x#
O...................O
#..m....tt..........O
O.......cc.........pO
O...................#
#PPP#PPPP#PPPP#PPPP##"""
    n0 = b.etage(rdc, 0, 4, LEG, soub=1, casse=.1, sols=[(8, 10, 11, 13, "white_wool", "quartz_bricks"), (1, 1, 8, 5, "d:tole_larmee", "d:beton_banche"), (10, 1, 15, 5, "sponge")])
    n1 = b.etage(etage, 5, 4, LEG2, mur="light_gray_concrete", bande="polished_deepslate", plafond="smooth_stone", casse=.12,
                 sols=[(1, 5, 19, 15, "d:sol_prison"), (1, 1, 7, 3, "blue_wool"), (8, 1, 13, 3, "blue_wool"), (15, 1, 21, 3, "white_wool")])
    ox, oz = b.ox, b.oz
    cage(v, ox + 23, 0, oz + 5, 5, "north", 2, palier="d:beton_piste")
    b.tremie(n1, sauf={(23, 3), (24, 3)})
    # salle à carte verte
    porte_a_carte(v, ox + 5, 1, oz + 6, "qe_sliding_door", "south")
    salle(v, "Local sûreté", (ox + 1, 1, oz + 1, ox + 8, 4, oz + 5))
    # terrasse au-dessus des bureaux
    t = b.emprise(n0) - b.emprise(n1)
    t = {q for q in t if q[0] > ox + 10}
    for x, z in t:
        v.pose(x, 5, z, "d:beton_piste")
    b.bandeau(n0, 5, "polished_deepslate_slab", "bottom", faces=("north", "east", "west")) if False else None
    # escalier extérieur vers la terrasse, le long du mur est
    escalier_droit(v, ox + 29, 1, oz + 7, "south", 5, cotes=(False, True))
    v.entree(ox + 29, oz + 6, "north", principale=False)
    garde(v, t, 5, sauf={(ox + 29, oz + 11)})
    # toit : graviers, centrale d'air, antennes, échelle depuis la terrasse
    b.terrasse(n1, 11, "gravel", 1, mur="light_gray_concrete")
    for x, z in couronne(b.emprise(n1)):
        v.pose(x, 11, z, "yellow_terracotta")
    X, Z = ox + 6, oz + 5
    for p, a, c in (("no", 0, 0), ("ne", 1, 0), ("so", 0, 1), ("se", 1, 1)):
        v.pose(X + a, 12, Z + c, "d:grand_groupe_ventilation[partie=%s]" % p)
        v.pose(X + 4 + a, 12, Z + c, "d:grand_groupe_ventilation[partie=%s]" % p)
    tuyau(v, [(X + 2, 12, Z), (X + 3, 12, Z)], "d:gaine_calorifugee")
    tuyau(v, [(X + 6, 12, Z), (X + 12, 12, Z), (X + 12, 12, Z + 5)], "d:gaine_calorifugee")
    v.pose(X + 12, 12, Z + 6, "d:groupe_ventilation")
    for x, z, f in ((22, 2, "south"), (24, 3, "west")):
        v.pose(ox + x, 12, oz + z, "d:antenne_parabolique[facing=%s]" % f)
    for y in range(12, 19):
        v.pose(ox + 26, y, oz + 1, "u:lampadaire_mat")
    v.pose(ox + 26, 19, oz + 1, "d:lampe_rouge_clignotante[allume=true,facing=south]")
    echelle(v, ox + 26, oz + 11, 6, 12, "south")
    v.vide(ox + 26, 12, oz + 10, ox + 26, 13, oz + 10)
    # brise-soleil et nervures de la grande baie
    for x in range(-1, 22):
        v.pose(ox + x, 10, oz + 18, "polished_deepslate_slab[type=bottom]")
    for x in (0, 4, 9, 14, 20):
        for y in range(6, 10):
            v.pose(ox + x, y, oz + 18, "polished_deepslate_wall")
        v.pose(ox + x, 5, oz + 18, "polished_deepslate_stairs[facing=north,half=top]")
    # consoles de béton sous le porte-à-faux
    for x in (0, 7, 14, 20):
        v.pose(ox + x, 4, oz + 16, "d:beton_banche_escalier[facing=north,half=top]")
    # appliques et tuyauteries de la façade arrière
    for x, z, f in ((13, 16, "south"), (18, 16, "south")):
        v.pose(ox + x, 3, oz + z, "d:projecteur[facing=%s,pose=mur]" % f)
    tuyau(v, [(ox + 22, 1, oz - 2), (ox + 22, 14, oz - 2), (ox + 22, 14, oz), (ox + 22, 12, oz)], "d:gaine_calorifugee")
    v.pose(ox + 22, 1, oz - 2, "d:gaine_calorifugee")
    v.meuble(ox + 6, 1, oz - 3, "transformateur", "north")
    v.meuble(ox + 9, 1, oz - 2, "armoire_electrique", "north")
    # lumières
    b.lampes([(4, 3), (12, 2), (19, 3), (6, 8), (14, 8), (21, 8), (15, 11), (22, 12), (3, 12)], 4)
    b.lampes([(4, 2), (10, 2), (18, 2), (5, 9), (12, 9), (17, 12), (7, 12), (23, 6)], 9)
    v.pose(ox + 5, 4, oz + 8, "d:lampe_urgence")
    # grands écrans au mur du fond
    for x, q in ((1, 0), (6, 0), (8, 1), (12, 0), (14, 0), (16, 1)):
        v.meuble(ox + x, 8, oz + 5, "ecran_mural_casse" if q else "ecran_mural", "south")
        if x not in (1, 4, 12):
            v.meuble(ox + x, 7, oz + 5, "ecran_mural", "south")
    for x, z in ((3, 9), (9, 11), (14, 12)):
        if v.libre(ox + x, 6, oz + z):
            v.pose(ox + x, 6, oz + z, "d:papiers_au_sol[facing=south]")
    v.pose(ox + 16, 9, oz + 9, "d:cables_pendants")
    b.fondations(n0)
    v.usure(0, 1, 0, v.l - 1, 4, v.p - 1, "d:beton_banche", "light_gray_concrete", .10)
    butin(v, (2, 4), 24)
    return n0
