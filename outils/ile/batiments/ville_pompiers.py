"""Caserne de pompiers : trois travées pour les camions, tour de séchage et d'exercice, atelier, vestiaires de feu, salle de garde, dortoir, réfectoire et bureau du chef."""
import sys

sys.path.insert(0, __file__.rsplit("/", 1)[0])
from _ville import *  # noqa: E402,F401,F403

LEG = {
    "F": "l:t3_tenue_feu", "L": "l:t3_devidoir_lances", "M": "l:t3_malle_pompier", "m": "l:t3_motopompe", "e": "l:t3_extincteurs", "E": "l:t3_extincteur_chariot", "C": "l:t3_caisse_securite_civile",
    "!": "l:t3_malle_balisage", "s_": "", "S": "l:t3_sac_secours", "R": "=d:rack_bouteilles_plongee", "V": "casiers_ecole", "Z": "l:t1_vestiaire", "a": "l:t3_etagere_atelier", "T": "l:t3_etabli_outils",
    "v": "l:t2_servante", "g": "l:t1_pneus", "j": "bureau_travail", "c": "chaise_bureau", "K": "classeur_metal", "k": "l:t1_classeur_metal", "r": "=d:radio_militaire", "I": "ecran_mural@1", "W": "tableau_blanc@1",
    "q": "=d:siege_gare", "t": "toilettes", "l": "lavabo_colonne + miroir_mural@1", "y": "douche", "N": "table_cuisine", "H": "chaise_bois", "z": "chaise_bois_renversee", "u": "cuisine_meuble_bas + cuisine_meuble_haut@1",
    "w": "cuisine_evier + cuisine_meuble_haut@1", "Q": "cuisine_plaques + cuisine_hotte@1", "f": "l:t2_frigo", "n": "table_chevet", "b": "lit_simple", "A": "l:t2_armoire", "U": "canape_use", "J": "l:t1_fauteuil",
    "p": "plante_morte", "X": "l:t1_distributeur_snacks", "1": "papiers_au_sol", "2": "l:t2_sac_sport", "3": "l:t2_trousse_secours", "Y": "meuble_tele", "$": "l:t3_jerricans_essence", "&": "l:t3_brancard",
}
LEG = {k: e for k, e in LEG.items() if e}
RDC = """
##oo####oo####oo####oo####hh####oo##
#T.v..aa..e.LL.C.m..R.F.+yy.t+K.jj.#
#T......................+...t+I.c..#
#..*......*......*......+l.l.+I...1#
#$......................++d+++..r..#
#F......................d....+jj..k#
#F......................+....+.c...o
#M......................+.*..d..*..o
#.......................+....+++++++
#.......................+....+VV.ZV#
#F......................+....d.....#
#S......................d....+.qq..#
#.......................+....+VZ.VV#
#F..*......*......*.....+....+++++++
#.......................+....+.q.q.o
#M.....!.......!.......L+.*..d.....o
#E.....!.......!.......L+....+WW.1p#
##GGGG###GGGG###GGGG######DD####oo##
"""
ETAGE = """
##oo####oo####oo####oo####hh####oo##
#nb.bn.A+nb.bn.A+uwuQ.f.+ssss+.K.aa#
#.b.b..2+.b.b...+.......+ssss+.....#
#.......+.......+...*...+ssss+.jj..#
#...*...+...*...+.NNN...+ssss+..c..#
#.b.b...+.b.b...+.NNN...+....+....1#
#nb.bn.A+nb.bn..+.HzH.X.+....+..*..o
#++d+++++++d+++++d+++++++....d.....o
#............................+++++++
#...*.......*........*.......d.V.Z.#
#............................+....l#
#+d++++d++++++++__+++++++++d++.*..t#
#t.t+y.y+J.UU.J.....YY....+.C+yy...#
#.......+..TT....*...*....+..+++++++
#l..+...+..............1..+.3+q...qo
#l..+.l.+p..............p.+..d..*..o
"""


@batiment("ville_pompiers", "public", (42, 34, 27), niveau=3, zones=("tcherno", "belcourt"), cave=3,
          note="caserne de pompiers : trois grandes portes au sud (prévoir une dalle devant), tour d'exercice à l'est ; dortoirs, réfectoire et bureau à l'étage")
def pompiers(v, alea, o):
    b = Ville(v, o.get("palette", ("brique_blanc", "brique_gris", "claire_gris")[int(alea.integers(3))]), 3, 3)
    P, ox, oz = b.P, b.ox, b.oz
    P.update(porte="birch_door", porte_int="spruce_door", sol="d:linoleum_gris", lampe="c:neon_plafond")
    r = b.etage(RDC, 0, 5, LEG, bas=1, bande=P["bas"], sol="smooth_stone")
    b.sol(25, 1, 28, 3, 0, "d:carrelage_blanc")
    e_ = [l for l in ETAGE.strip("\n").split("\n")]
    e_.append("##oo####oo####oo####oo####oo####oo##"[:36])
    while len(e_) < 18:
        e_.insert(-1, "#...+...+..............." + "..+..+.....#")
    e = b.etage("\n".join(e_[:18]), 6, 4, LEG, bande=P["cadre"], allege=P["cadre"], sol="d:linoleum_vert")
    b.sol(1, 1, 15, 6, 6, "d:parquet_clair")
    b.sol(9, 12, 25, 16, 6, "d:parquet_clair")
    b.sol(17, 1, 23, 6, 6, "d:carrelage_blanc")
    b.sol(1, 12, 7, 16, 6, "d:carrelage_blanc")
    b.escalier(25, 7, 0, 6, "north", 2, premier=True)
    b.garde({"y": 6, (27, 6): "n", (28, 6): "n"})
    # camion de service, portes à moitié ouvertes
    v.conteneur(ox + 4, 1, oz + 9, "vehicules_camion_citerne_orange", "south")
    v.conteneur(ox + 18, 1, oz + 9, "vehicules_camionnette_rouge", "south")
    for i, x in enumerate((2, 9, 16)):
        h = (2, 4, 1)[i]
        for a in range(x, x + 4):
            v.pose(ox + a, 5, oz + 18, P["cadre"])
            for y in range(5 - h, 5):
                v.pose(ox + a, y, oz + 17, "red_concrete" if y % 2 else "red_concrete")
        for y in range(1, 5):
            v.pose(ox + x - 1, y, oz + 18, P["cadre"])
            v.pose(ox + x + 4, y, oz + 18, P["cadre"])
    b.chainage(r, 2, 10)
    b.terrasse(e, 11, "smooth_stone", 1, P["dalle"], P["mur"])
    # tour de séchage et d'exercice, à l'angle nord-est
    X0, X1, Z0, Z1 = ox + 29, ox + 35, oz + 7, oz + 13
    X0, X1, Z0, Z1 = ox + 28, ox + 36, oz - 1, oz + 7
    for y in range(11, 25):
        for x in range(X0, X1 + 1):
            for z in range(Z0, Z1 + 1):
                bord = x in (X0, X1) or z in (Z0, Z1)
                coin = x in (X0, X1) and z in (Z0, Z1)
                v.pose(x, y, z, (P["angle"] if coin else P["mur"]) if bord else "air")
    for y in (11, 16, 21):
        v.boite(X0 + 1, y, Z0 + 1, X1 - 1, y, Z1 - 1, "smooth_stone")
        for x in range(X0 + 2, X1 - 1, 2):
            for z in (Z0, Z1):
                if y < 21:
                    v.pose(x, y + 2, z, "air")
                    v.pose(x, y + 3, z, "air")
        for z in range(Z0 + 2, Z1 - 1, 2):
            for x in (X0, X1):
                if y < 21:
                    v.pose(x, y + 2, z, "air")
                    v.pose(x, y + 3, z, "air")
    for y in range(7, 25):
        v.pose(X0 + 2, y, Z0 + 2, "ladder[facing=south]")
        v.pose(X0 + 2, y, Z0 + 1, P["mur"])
    v.vide(X0 + 1, 22, Z0 + 1, X1 - 1, 24, Z1 - 1)
    for y in range(7, 23):
        v.pose(X0 + 2, y, Z0 + 2, "ladder[facing=south]")
        v.pose(X0 + 2, y, Z0 + 1, P["mur"])
    for x in range(X0, X1 + 1):
        for z in range(Z0, Z1 + 1):
            if x in (X0, X1) or z in (Z0, Z1):
                for y in (23, 24):
                    v.pose(x, y, z, "air" if y == 24 else P["cadre"])
                v.pose(x, 22, z, P["mur"])
    for x in range(X0 - 1, X1 + 2):
        for z, f in ((Z0 - 1, "south"), (Z1 + 1, "north")):
            if v.dedans(x, 21, z) and v.libre(x, 21, z):
                v.pose(x, 21, z, avec(P["corniche"], facing=f, half="top"))
    for z in range(Z0, Z1 + 1):
        for x, f in ((X0 - 1, "east"), (X1 + 1, "west")):
            if v.dedans(x, 21, z) and v.libre(x, 21, z):
                v.pose(x, 21, z, avec(P["corniche"], facing=f, half="top"))
    v.conteneur(X0 + 5, 17, Z0 + 5, "t3_caisse_securite_civile", "north")
    v.conteneur(X0 + 5, 22, Z0 + 5, "t3_valise_arme", "north")
    v.conteneur(X0 + 2, 22, Z0 + 5, "t2_sac_randonnee", "north")
    b.ventilation(10, 5, 12)
    v.boite(ox + 1, 0, oz + 19, ox + 22, 0, oz + 22, "smooth_stone")
    v.boite(ox + 25, 0, oz + 19, ox + 28, 0, oz + 21, "smooth_stone")
    v.boite(ox + 24, 5, oz + 19, ox + 29, 5, oz + 20, "smooth_stone_slab[type=top]")
    b.fondations(r)
    b.user(2, 10, 0.05)
    v.entree(ox + 10, oz + 22, "south", 1)
    v.entree(ox + 26, oz + 21, "south", 1, principale=False)
    b.finir(total=34, niveau=3)
