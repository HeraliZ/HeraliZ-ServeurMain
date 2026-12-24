"""Petits services de village : poste de police (accueil, bureau, deux cellules, armurerie et scellés) et cabinet médical (attente, deux salles de soins, réserve)."""
import sys

sys.path.insert(0, __file__.rsplit("/", 1)[0])
from _ville import *  # noqa: E402,F401,F403

POL = {
    "m": "=d:toilettes_sales", "t": "toilettes", "l": "lavabo_colonne + miroir_mural@1", "j": "bureau_travail", "c": "chaise_bureau", "K": "classeur_metal", "k": "classeur_ouvert", "v": "papiers_au_sol", "R": "ratelier_vide",
    "1": "l:t3_armoire_fusils_ouverte", "2": "l:t3_caisse_cartouches", "4": "l:t3_gilet_caisse", "u": "l:t3_etagere_scelles", "a": "l:t3_etagere_scelles_penchee", "A": "l:t3_etagere_scelles", "g": "comptoir_accueil",
    "C": "=d:comptoir_caisse", "q": "=d:siege_gare", "X": "l:t1_distributeur_snacks", "p": "plante_morte", "n": "tableau_liege@1", "Z": "cartons_archives", "w": "cartons_eventres", "J": "=d:jonchee[taille=moyen]",
}
POSTE = """
##hh###hh##oo##oo#
#m.%m.+t.+.jj.K.K#
#..%..+.l+..c...k#
#..%..++d+.......#
#..%.....+jj.jj.wo
#........+.c..c..o
#.*......d...*...#
#+++d++__++++++++#
#R...1+.......Z.n#
#R.*.2+..*....*..#
#uu...+ggC.gggg.g#
#....4+...J......#
#aa.AA+qq.q....Xp#
##hh####OO#DD#OO##
"""


@batiment("ville_poste_police", "public", (30, 16, 21), niveau=3, zones=("clairval", "valmont", "marbois", "valdoree"), cave=3,
          note="petit poste de police de village, un niveau : accueil, bureau, deux cellules, armurerie et scellés ; auvent à voiture à l'est (compris) ; bandeau bleu, façade au sud")
def poste_police(v, alea, o):
    b = Ville(v, o.get("palette", ("creme_gris", "claire_gris", "pierre_beige", "gris_blanc")[int(alea.integers(4))]), 3, 3)
    P, ox, oz = b.P, b.ox, b.oz
    P.update(o.get("toit") or (TUILE_GRISE, ARDOISE, TUILE)[int(alea.integers(3))])
    P.update(porte="birch_door", porte_int="spruce_door", sol="d:linoleum_gris", poteau="d:beton_peint_bleu", lampe="c:neon_plafond", dedans="d:enduit_blanc", cloison="d:enduit_blanc")
    N = b.etage(POSTE, 0, 4, POL, bas=1, bande=P["bas"], plafond="d:plafond_dalles", planches=0.1)
    b.peindre(0, 0, 6, 4, 1, 4, "d:beton_peint_bleu")
    b.sol(1, 1, 5, 4, 0, "smooth_stone")
    b.sol(7, 1, 8, 2, 0, "d:carrelage_blanc")
    b.sol(1, 8, 5, 12, 0, "smooth_stone")
    for x in (1, 4):                                                 # deux cellules : grille et porte
        for y in range(1, 5):
            v.pose(ox + x + 1, y, oz + 4, "iron_bars")
            if y > 2:
                v.pose(ox + x, y, oz + 4, "iron_bars")
        v.porte(ox + x, 1, oz + 4, "d:cellule_door", "south", ouverte=x == 1 or alea.random() < 0.5)
    for x in (2, 5):
        v.pose(ox + x, 1, oz + 2, "d:lit_prison[cote=gauche,facing=south]")
        v.pose(ox + x, 1, oz + 1, "d:lit_prison[cote=droite,facing=south]")
    b.chainage(N, 2, 5)
    for X, Z, n, c in b.coque(N):                                    # bandeau bleu sous le toit
        v.pose(X, 5, Z, P["cadre"])
        if n == "south":
            v.pose(X, 4, Z, "d:beton_peint_bleu")
    v.toit_pentes(ox - 1, oz - 1, ox + 18, oz + 14, 6, P["toit"], "x", P["mur"], debord=1, faitage=avec(P["toit_dalle"], type="bottom"), pente=0.5)
    b.fermer_pignons((ox - 1, ox + 18), oz - 1, oz + 14, 6)
    for x in (10, 13):
        v.pose(ox + x, 5, oz + 15, "d:gyrophare")
    # auvent d'entrée, parvis, voiture sous abri
    v.boite(ox + 9, 0, oz + 15, ox + 14, 0, oz + 17, "smooth_stone")
    v.boite(ox + 20, 0, oz + 2, ox + 26, 0, oz + 17, "d:bitume_fissure")
    for x, z in ((20, 3), (26, 3), (20, 11), (26, 11)):
        b.colonne(ox + x, oz + z, 1, 4, "d:beton_banche_mur")
    v.boite(ox + 20, 5, oz + 2, ox + 26, 5, oz + 12, avec("d:tole_grise_dalle", type="bottom"))
    v.conteneur(ox + 23, 1, oz + 8, "vehicules_voiture_de_police", "south")
    for x, z, n, f in ((21, 3, "t2_servante", "south"), (25, 3, "t1_pneus", "south"), (21, 14, "t3_malle_balisage", "south")):
        if v.libre(ox + x, 1, oz + z):
            v.conteneur(ox + x, 1, oz + z, n, f)
    v.pose(ox + 7, 1, oz + 16, "d:banc_parc[facing=south]")
    for y in range(8, 14):
        v.pose(ox + 3, y, oz + 4, "stone_brick_wall" if y < 13 else "lightning_rod[facing=up]") if v.libre(ox + 3, y, oz + 4) else None
    b.fondations(N)
    b.user(2, 5, 0.05)
    v.entree(ox + 11, oz + 17, "south", 1)
    b.finir(total=18, niveau=3)


SOIN = {
    "j": "bureau_travail", "c": "chaise_bureau", "a": "armoire_pharmacie", "b": "lit_hopital", "e": "chariot_soins_renverse", "M": "moniteur_medical", "y": "pied_perfusion", "t": "toilettes", "l": "lavabo_colonne + miroir_mural@1",
    "A": "l:soins2_etagere_medicale_penchee", "u": "l:soins2_cartons_medicaux_eventres", "K": "classeur_metal", "k": "l:t2_classeur_ouvert", "g": "comptoir_accueil", "C": "=d:comptoir_caisse", "q": "=d:siege_gare", "T": "table_basse",
    "p": "plante_morte", "v": "papiers_au_sol", "f": "fauteuil_roulant_renverse", "w": "l:t1_coffre_jouets", "5": "l:soins3_etagere_medicale", "3": "l:t2_trousse_secours", "h_": "", "W": "paravent_hopital",
}
SOIN = {k: e for k, e in SOIN.items() if e}
CABINET = """
##oo##hh##oo##oo##
#jj.aa+t.l+55.b.e#
#.c...+...+...b..o
#..*..+.*.+..*..M#
ob....++d++....jj#
ob...y+...+..u.c.#
#+++d++...++d++++#
#.........AA.....D
#.*......*.....*.#
oKK.c.g..q.q.q...#
o..jj.g........f.#
#k....C..qq.TT.wp#
##oo###DD##OOOO###
"""


@batiment("ville_cabinet_medical", "public", (24, 15, 20), niveau=2, zones=("clairval", "valmont", "marbois", "valdoree", "belcourt"), cave=3,
          note="cabinet médical de village, un niveau : accueil et salle d'attente, deux salles de soins, réserve ; croix verte sur mât, façade au sud")
def cabinet_medical(v, alea, o):
    b = Ville(v, o.get("palette", ("creme_pierre", "blanche_gris", "sable_blanc", "claire_pierre")[int(alea.integers(4))]), 3, 3)
    P, ox, oz = b.P, b.ox, b.oz
    P.update(o.get("toit") or (TUILE, ARDOISE, TUILE_BRUNE)[int(alea.integers(3))])
    P.update(porte="birch_door", porte_int="d:porte_motel", sol="d:linoleum_vert", lampe="c:neon_plafond", dedans="d:enduit_blanc", cloison="d:enduit_blanc")
    N = b.etage(CABINET, 0, 4, SOIN, bas=1, bande=P["bas"], plafond="d:plafond_dalles")
    b.sol(7, 1, 9, 5, 0, "d:carrelage_blanc")
    b.sol(11, 1, 16, 5, 0, "d:carrelage_blanc")
    b.chainage(N, 2, 5)
    for X, Z, n, c in b.coque(N):
        v.pose(X, 5, Z, P["cadre"])
    v.toit_pentes(ox - 1, oz - 1, ox + 18, oz + 13, 6, P["toit"], "x", P["mur"], debord=1, faitage=avec(P["toit_dalle"], type="bottom"), pente=0.5)
    b.fermer_pignons((ox - 1, ox + 18), oz - 1, oz + 13, 6)
    for k in range(9, 13):                                           # souche de cheminée
        v.pose(ox + 14, k, oz + 4, "bricks" if k < 12 else P["cadre"])
    v.boite(ox + 6, 0, oz + 14, ox + 9, 0, oz + 16, "smooth_stone")
    v.boite(ox + 6, 4, oz + 14, ox + 9, 4, oz + 15, avec(P["dalle"], type="top"))
    # croix blanche sur fond vert, sur mât
    X, Z = ox + 13, oz + 15
    b.colonne(X, Z, 1, 3, "stone_brick_wall")
    for i in (-1, 0, 1):
        for k in (0, 1, 2):
            v.pose(X + i, 4 + k, Z, "snow_block" if i == 0 or k == 1 else "d:beton_peint_vert")
    v.pose(ox + 3, 1, oz + 15, "d:banc_parc[facing=south]")
    b.fondations(N)
    b.user(2, 5, 0.05)
    v.entree(ox + 7, oz + 16, "south", 1)
    b.finir(total=18, niveau=2)


POS = {
    "Z": "cartons_archives", "w": "cartons_eventres", "e": "l:t2_cartons_eventres", "3": "l:t3_cartons_eventres", "E": "l:t2_etagere_archives", "F": "l:t2_etagere_archives_tombee", "K": "classeur_metal", "g": "comptoir_accueil",
    "C": "=d:comptoir_caisse", "I": "boite_lettres_pied", "q": "=d:siege_gare", "5": "l:t1_presentoir_journaux", "p": "plante_morte", "v": "papiers_au_sol", "J": "=d:jonchee[taille=grand]",
    "L": "lit_double", "A": "armoire_chambre", "b": "baignoire", "l": "lavabo_colonne + miroir_mural@1", "t": "toilettes", "f": "refrigerateur", "u": "cuisine_meuble_bas + cuisine_meuble_haut@1", "Q": "cuisine_plaques + cuisine_hotte@1",
    "y": "cuisine_evier + cuisine_meuble_haut@1", "r": "bibliotheque", "V": "meuble_tele", "T": "table_basse", "c": "canape_use>n", "W": "table_cuisine", "H": "chaise_bois", "N": "table_chevet",
}
POSTE_REZ = """
#hh###oo##D###
#....+EE.e..Z#
#....+......w#
#....+EE.*..Z#
#....+FF....E#
#....+FF3...E#
#....++d+++++#
#....d.......#
#+++++.*...K.#
#.....ggCg.gg#
#I....*....*.#
#I...J.......#
#p.qq......5p#
#OOOO##DD##OO#
"""
POSTE_ETAGE = """
#hh###oo##oo##
#ssss+LL.+bb.#
#ssss+LLN+..l#
#ssss+..*+t.*#
#ssss+A..+...#
#....+A..++d+#
#....++d+....#
#....d.......#
#+++++..*....#
#fuQy......r.#
#........VV.r#
#.WWH*...TT..#
#.HWW....cc.p#
##oo##oo##oo##
"""


@batiment("ville_bureau_poste", "public", (20, 22, 21), niveau=2, zones=("clairval", "valmont", "marbois", "valdoree", "belcourt"), cave=3,
          note="bureau de poste de village : guichet et tri des colis au rez-de-chaussée (colis éventrés à fouiller, un ou deux de bon niveau), logement du receveur à l'étage ; façade au sud")
def bureau_poste(v, alea, o):
    b = Ville(v, o.get("palette", ("brique_blanc", "claire_pierre", "creme_blanc", "beige_blanc")[int(alea.integers(4))]), 3, 3)
    P, ox, oz = b.P, b.ox, b.oz
    P.update(o.get("toit") or (TUILE, ARDOISE, TUILE_GRISE)[int(alea.integers(3))])
    P.update(porte="dark_oak_door", porte_int="spruce_door", dedans="d:enduit_blanc", cloison="d:enduit_blanc")
    N = b.etage(POSTE_REZ, 0, 4, POS, sol="smooth_stone", bas=1, bande=P["bas"])
    b.sol(1, 9, 12, 12, 0, "d:carreaux_terre_cuite")
    M = b.etage(POSTE_ETAGE, 5, 4, POS, sol=PARQUETS[int(alea.integers(4))], bande=P["cadre"], allege=P["cadre"], dedans=PAPIERS[int(alea.integers(5))], cloison=PAPIERS[int(alea.integers(5))])
    b.sol(10, 1, 12, 4, 5, "d:carrelage_blanc")
    b.escalier(1, 7, 0, 5, "north", 2, "spruce_stairs", "spruce_planks", premier=True)
    b.garde({"y": 5, (3, 5): "n", (4, 5): "n", (2, 4): "e"})
    b.chainage(N, 2, 9)
    for X, Z, n, c in b.coque(M):
        v.pose(X, 10, Z, P["cadre"])
    b.corniche(M, 10, faces=("south", "north"))
    v.toit_pentes(ox - 1, oz - 1, ox + 14, oz + 14, 11, P["toit"], "x", P["mur"], debord=1, faitage=avec(P["toit_dalle"], type="bottom"), pente=0.5)
    b.fermer_pignons((ox - 1, ox + 14), oz - 1, oz + 14, 11)
    zf = oz + 14                                                     # fronton de façade et horloge
    for k, (x0, x1) in enumerate(((4, 9), (4, 9), (4, 9), (5, 8), (6, 7))):
        v.boite(ox + x0, 11 + k, zf, ox + x1, 11 + k, zf, P["mur"] if k < 3 else P["cadre"])
        for z in range(zf - 4, zf):
            for x in range(x0, x1 + 1):
                if v.lire(ox + x, 11 + k, z) < 2:
                    v.pose(ox + x, 11 + k, z, P["toit_plein"])
    v.pose(ox + 6, 12, zf + 1, "d:horloge_murale[facing=south]")
    for k in range(13, 19):
        v.pose(ox + 11, k, oz + 4, "bricks" if k < 18 else P["cadre"])
    v.boite(ox + 5, 0, zf + 1, ox + 10, 0, zf + 2, "smooth_stone")
    v.boite(ox + 5, 4, zf + 1, ox + 10, 4, zf + 2, P["cadre"])
    for x in (5, 10):
        b.colonne(ox + x, zf + 2, 1, 3, P["colonne"])
    v.boite(ox + 8, 0, oz - 3, ox + 12, 0, oz - 2, "smooth_stone")
    v.pose(ox + 2, 1, zf + 1, "d:boite_lettres_pied[facing=south]")
    b.fondations(N)
    b.user(2, 9, 0.05)
    v.entree(ox + 7, zf + 3, "south", 1)
    b.finir(total=18, niveau=2)


FET = {
    "N": "table_cuisine", "H": "chaise_bois", "I": "chaise_bois_renversee", "f": "l:t2_frigo", "u": "cuisine_meuble_bas + cuisine_meuble_haut@1", "q": "cuisine_plaques + cuisine_hotte@1", "e": "cuisine_evier",
    "2": "l:t2_congelateur_coffre", "t": "toilettes", "l": "lavabo_colonne + miroir_mural@1", "M": "l:t1_matelas", "S": "l:t2_sac_randonnee", "p": "plante_morte", "Z": "cartons_archives", "w": "cartons_eventres",
    "3": "l:t3_caisse_securite_civile", "E": "etagere_garage", "J": "=d:jonchee[taille=grand]", "k": "l:t1_coffre_jouets",
}
FETES = """
######oo##oo##oo#D##hh##hh##
#..................+fuqeuu.#
#....*.....*.....*.d......2#
#......HH.H.H.HH...+.NN..*2#
#......NNNN.NNNN...+.NN....#
#......H.HH.HHI....+......w#
#..................+++d++++#
#......H.HH.HH.H...+.......#
#......NNNN.NNNN...d...*...#
#......HH.H.H.IH...++d++d++#
#..........J.......+t.+t.l.#
#....*.....*.....*.+l.+.*..#
#..................++++++++#
#MM..S.............+Z.ZZ.3.#
#.k.........*.....*d....*..#
#M.M...p.........p.+ZEE.NN.#
##oo##oo##DDDD##oo##hh##oo##
"""


@batiment("ville_salle_fetes", "public", (34, 20, 24), niveau=1, zones=("clairval", "valmont", "marbois", "valdoree", "belcourt"), cave=3,
          note="salle des fêtes de village : grande salle sous charpente avec estrade, banquet abandonné, cuisine, sanitaires, réserve ; servait de refuge ; façade au sud")
def salle_fetes(v, alea, o):
    b = Ville(v, o.get("palette", ("pierre_beige", "creme_pierre", "terre_blanc", "claire_gris")[int(alea.integers(4))]), 3, 3)
    P, ox, oz = b.P, b.ox, b.oz
    P.update(o.get("toit") or (TUILE_BRUNE, TUILE, ARDOISE)[int(alea.integers(3))])
    P.update(porte="dark_oak_door", porte_int="spruce_door", sol="d:parquet_clair", dedans="d:lambris_blanc", cloison="d:enduit_sable")
    N = b.etage(FETES, 0, 5, FET, bas=1, bande=P["bas"], fenetre=(2, 4), planches=0.12)
    for x0, z0, x1, z1, s in ((20, 1, 26, 5, "d:carrelage_blanc"), (20, 7, 26, 11, "d:carrelage_blanc"), (20, 13, 26, 15, "smooth_stone")):
        b.sol(x0, z0, x1, z1, 0, s)
    # estrade, rideaux, juke-box, guirlandes
    v.boite(ox + 1, 1, oz + 2, ox + 4, 1, oz + 11, "dark_oak_planks")
    for z in (6, 7):
        v.pose(ox + 5, 1, oz + z, "dark_oak_stairs[facing=west,half=bottom]")
    for y in range(2, 6):
        for z in (2, 3, 10, 11):
            v.pose(ox + 1, y, oz + z, "red_wool")
        for z in range(4, 10):
            v.pose(ox + 1, y, oz + z, "red_wool" if y == 5 else "air")
    v.pose(ox + 2, 2, oz + 4, "jukebox")
    v.conteneur(ox + 2, 2, oz + 8, "t2_malle", "east")
    v.conteneur(ox + 2, 2, oz + 10, "t2_valises_anciennes", "east")
    v.pose(ox + 4, 2, oz + 3, "d:projecteur[facing=west,pose=sol]")
    v.pose(ox + 4, 2, oz + 10, "d:projecteur[facing=west,pose=sol]")
    for X, Z, n, c in b.coque(N):
        v.pose(X, 6, Z, P["cadre"])
    b.corniche(N, 6, faces=("south", "north"))
    v.toit_pentes(ox - 1, oz - 1, ox + 28, oz + 17, 7, P["toit"], "x", P["mur"], debord=1, faitage=avec(P["toit_dalle"], type="bottom"), pente=0.5)
    b.fermer_pignons((ox - 1, ox + 28), oz - 1, oz + 17, 7)
    for x in (3, 8, 13, 18):                                         # fermes de charpente apparentes
        for z in range(0, 17):
            v.pose(ox + x, 6, oz + z, "stripped_dark_oak_log[axis=z]")
        for k in range(7, 11):
            if v.lire(ox + x, k, oz + 8) < 2:
                v.pose(ox + x, k, oz + 8, "stripped_dark_oak_log[axis=y]")
    for x in range(19, 28):                                          # services : plafond
        for z in range(1, 16):
            v.pose(ox + x, 5, oz + z, "spruce_planks") if v.lire(ox + x, 5, oz + z) < 2 or N["g"][z][x] in "+d" else None
            if N["g"][z][x] == "*":
                v.pose(ox + x, 5, oz + z, "spruce_planks")
                v.pose(ox + x, 4, oz + z, "d:lampe_suspendue[taille=moyen]")
    b.chainage(N, 2, 5)
    b.pilastres(N, 1, 5, 6, ("west", "east"))
    zf = oz + 17                                                     # porche de bois
    v.boite(ox + 8, 0, zf + 1, ox + 15, 0, zf + 3, "smooth_stone")
    for x in (8, 15):
        b.colonne(ox + x, zf + 3, 1, 3, "stripped_dark_oak_log[axis=y]")
    v.toit_pentes(ox + 8, zf + 1, ox + 15, zf + 3, 4, P["toit"], "z", "spruce_planks", debord=0, faitage=avec(P["toit_dalle"], type="bottom"), pente=0.5)
    v.boite(ox + 16, 0, oz - 2, ox + 18, 0, oz - 2, "smooth_stone")
    b.fondations(N)
    b.user(2, 5, 0.05)
    v.entree(ox + 11, zf + 4, "south", 1)
    b.finir(total=18, niveau=2)
