"""Culture et argent : cinéma de quartier à marquise (hall à confiserie, deux salles en gradins, cabine de projection), banque à colonnade (guichets, bureaux, salle des coffres), bibliothèque à verrière."""
import sys

sys.path.insert(0, __file__.rsplit("/", 1)[0])
from _ville import *  # noqa: E402,F401,F403

CIN = {
    "g": "comptoir_accueil", "C": "=d:comptoir_caisse", "X": "l:t1_distributeur_snacks", "F": "l:t1_frigo_boissons", "r": "=d:rayonnage_boutique", "q": "=d:siege_gare", "t": "toilettes", "l": "lavabo_colonne + miroir_mural@1",
    "p": "plante_morte", "k": "papiers_au_sol", "Z": "l:t1_cartons_ecrases", "M": "l:t1_chariot_menage", "K": "classeur_metal", "j": "bureau_travail", "c": "chaise_bureau", "a": "etagere_archives", "J": "=d:jonchee[taille=grand]",
    "V": "l:t1_vestiaire", "A": "etagere_archives_penchee", "u": "etagere_archives_tombee", "w": "cartons_eventres", "E": "cartons_archives",
}
SALLE = "#" + "." * 28 + "#"
HALL = """
#++++++++++++++++++++++++++++#
#t.t.l+................+K.jj.#
#.....d....*......*....d..c..#
#t.t.l+................+aa.V.#
#+++++++......J.......++++++++
#aa.Z.+.................rrrrr#
#uu...d...qq......qq..X......#
#uu.E.+..............F.CgggggO
O++++++.....*......*.........O
O.p.......................p..O
O.qq..k.........k.........qq.O
#OOOOO#OOOOO#DDDD#OOOOO#OOOOO#
"""


@batiment("ville_cinema", "commerce", (36, 24, 40), niveau=1, zones=("tcherno", "belcourt"), cave=3,
          note="cinéma de quartier : marquise au sud, hall à confiserie, deux salles en gradins au nord, cabine de projection à l'étage, sorties de secours au nord")
def cinema(v, alea, o):
    b = Ville(v, o.get("palette", ("creme_blanc", "brique_blanc", "gris_blanc")[int(alea.integers(3))]), 3, 3)
    P, ox, oz = b.P, b.ox, b.oz
    P.update(porte="birch_door", porte_int="dark_oak_door", sol="d:moquette_rouge", dedans="d:enduit_sable", cloison="d:enduit_sable")
    plan = "\n".join(["#" * 30] + [SALLE] * 18) + HALL
    N = b.etage(plan, 0, 9, CIN, bas=1, bande=P["bas"])
    b.sol(1, 20, 5, 22, 0, "d:carrelage_blanc")
    b.sol(7, 20, 28, 29, 0, "c:damier_marbre")
    X, Z = (lambda x: ox + x), (lambda z: oz + z)
    # étage au-dessus du hall : cabine de projection et archives de films
    for z in range(20, 30):
        for x in range(1, 29):
            v.pose(X(x), 5, Z(z), "d:parquet_sombre")
            for y in range(6, 10):
                v.pose(X(x), y, Z(z), "air")
    v.boite(X(1), 5, Z(19), X(28), 9, Z(19), "d:enduit_sable")
    # deux salles : murs tendus de sombre, écran au nord, gradins qui montent vers le sud, un couloir d'entrée sous les gradins
    v.boite(X(14), 1, Z(1), X(15), 9, Z(18), "black_terracotta")
    for x0, x1, cx in ((1, 13, 7), (16, 28, 22)):
        for z in range(1, 19):
            h = max(0, (z - 5) // 3)                                  # 0 au pied de l'écran, 4 en haut
            for x in range(x0, x1 + 1):
                for y in range(0, h + 1):
                    v.pose(X(x), y, Z(z), "brown_wool")
                for y in range(h + 1, 10):
                    v.pose(X(x), y, Z(z), "air")
                if z >= 6 and (z - 5) % 3 == 1 and x not in (x0, x1, cx) and alea.random() > 0.07:
                    b.fauteuil(X(x), h + 1, Z(z))
            if (z - 5) % 3 == 0 and z >= 8:                           # marches des allées
                for x in (x0, cx, x1):
                    v.pose(X(x), h, Z(z), "d:tole_larmee_escalier[facing=south,half=bottom]")
        for y in range(1, 9):
            for x in range(x0, x1 + 1):
                v.pose(X(x), y, Z(0), "black_terracotta")
        v.boite(X(x0 + 2), 2, Z(1), X(x1 - 2), 7, Z(1), "snow_block")
        for x in (x0 + 1, x1 - 1):
            v.boite(X(x), 1, Z(1), X(x), 8, Z(1), "red_wool")
        v.boite(X(x0 + 1), 8, Z(1), X(x1 - 1), 8, Z(1), "red_wool")
        for z in range(9, 20):                                       # vomitoire : du hall au milieu de la salle, de plain-pied
            for a in (cx - 1, cx, cx + 1):
                for y in range(1, 5):
                    if a == cx and y < 4:
                        v.pose(X(a), y, Z(z), "air")
                    elif y <= max(0, (z - 5) // 3) or (a != cx and z < 19 and y < 4) or y == 4:
                        v.pose(X(a), y, Z(z), "black_terracotta" if z < 19 else "d:enduit_sable")
            v.pose(X(cx), 0, Z(z), "d:moquette_rouge")
        v.porte(X(cx), 1, Z(19), "dark_oak_door", "south", ouverte=True)
        for z in (7, 8):                                             # palier devant le vomitoire
            for a in (cx - 1, cx, cx + 1):
                for y in (1, 2, 3):
                    v.pose(X(a), y, Z(z), "air")
        s = x0 if x0 == 1 else x1                                    # sortie de secours derrière l'écran
        for q in (0, -1):
            v.vide(X(s), 1, Z(q), X(s), 2, Z(q))
        v.pose(X(s), 0, Z(-1), "smooth_stone")
        v.porte(X(s), 1, Z(0), "acacia_door", "north", ouverte=x0 == 1)
        v.pose(X(s), 3, Z(0), "black_terracotta")
        v.pose(X(s), 4, Z(1), "d:lampe_urgence")
        v.entree(X(s), oz - 2, "north", 1, principale=False)
    for x in range(8, 12):                                           # écran ouest crevé
        for y in range(2, 5):
            if alea.random() < 0.5:
                v.pose(X(x), y, Z(1), "black_terracotta")
    for z in range(1, 19):
        for x in (0, 29):
            for y in range(1, 10):
                v.pose(X(x), y, Z(z), "red_wool" if y <= 2 + max(0, (z - 5) // 3) else "black_terracotta")
        for x in range(1, 29):
            v.pose(X(x), 10, Z(z), "black_terracotta")
    # escalier vers la cabine, le long de la confiserie
    v.volee(X(9), 1, Z(29), "north", 5, "dark_oak_stairs", 1, sous="dark_oak_planks")
    for z in range(25, 30):
        v.pose(X(8), 6, Z(z), "d:garde_corps[east=true]")
        v.pose(X(10), 6, Z(z), "d:garde_corps[west=true]")
    for x in (6, 21):                                                # hublots et projecteurs
        for a in (0, 2):
            v.pose(X(x + a), 8, Z(19), "glass_pane")
        v.pose(X(x + 1), 6, Z(20), "d:console_navigation[facing=south]")
    for x, n, f in ((12, "t2_etagere_archives", "south"), (15, "t2_etagere_archives_penchee", "south"), (18, "t1_cartons_eventres", "south"), (26, "t1_classeur_metal", "south")):
        v.conteneur(X(x), 6, Z(20), n, f)
    v.conteneur(X(12), 6, Z(23), "t2_etagere_archives_tombee", "south")
    v.meuble(X(24), 6, Z(28), "bureau_travail", "north")
    v.meuble(X(24), 6, Z(26), "chaise_bureau", "south")
    v.conteneur(X(27), 6, Z(23), "t3_valise_scientifique", "west")
    v.conteneur(X(15), 6, Z(28), "t1_matelas", "north")
    v.conteneur(X(17), 6, Z(28), "t2_sac_randonnee", "north")
    v.conteneur(X(11), 1, Z(3), "t1_valise_ouverte", "south")
    v.conteneur(X(19), 1, Z(3), "t2_sac_sport", "south")
    v.conteneur(X(24), 1, Z(4), "nourriture2_loot_nourriture_4", "south")
    for x in (6, 14, 22):
        v.pose(X(x), 9, Z(24), "d:lampe_suspendue[taille=moyen]")
    for x in (3, 4, 9, 10, 14, 15, 19, 20, 25, 26):                  # fenêtres de l'étage
        for y in (7, 8):
            v.pose(X(x), y, Z(31), "air")
            v.pose(X(x), y, Z(30), "glass_pane" if alea.random() > 0.1 else "air")
    # toits
    b.terrasse(N, 10, "smooth_stone", 1, P["dalle"], P["mur"])
    b.ventilation(6, 6, 11)
    b.ventilation(20, 6, 11)
    b.chainage(N, 2, 9)
    b.pilastres(N, 1, 9)
    # marquise, enseigne, affiches
    zf = Z(31)
    v.boite(X(6), 5, zf + 1, X(23), 5, zf + 4, "smooth_stone")
    v.boite(X(6), 6, zf + 1, X(23), 6, zf + 4, "polished_deepslate_slab[type=bottom]")
    for x in range(6, 24):
        v.pose(X(x), 5, zf + 5, "red_concrete")
        v.pose(X(x), 6, zf + 5, "red_concrete" if x % 3 else "snow_block")
    for z in range(zf + 1, zf + 5):
        for x in (5, 24):
            v.pose(X(x), 5, z, "red_concrete")
            v.pose(X(x), 6, z, "red_concrete")
    for x in (9, 14, 20):
        v.pose(X(x), 4, zf + 2, "c:neon_plafond[facing=north,lit=%s]" % ("true" if x == 14 else "false"))
    b.enseigne("CINEMA", 4, 11, 32, "snow_block", "red_concrete")
    v.boite(X(0), 0, zf + 1, X(29), 0, zf + 5, "smooth_stone")
    for x in (6, 12, 17, 23):
        v.pose(X(x), 2, zf + 1, "c:affiche[facing=south,lit=false]")
    b.fondations(N)
    b.user(2, 9, 0.04)
    v.entree(X(14), zf + 5, "south", 1)
    for x, f in ((1, "east"), (13, "west"), (16, "east"), (28, "west")):     # appliques des salles : une sur deux tient encore
        for i, z in enumerate((4, 10, 16)):
            if v.libre(X(x), 7, Z(z)):
                v.pose(X(x), 7, Z(z), "c:applique_laiton[facing=%s,lit=%s]" % (f, "true" if (i + x) % 2 else "false"))
    import _degats as DG
    DG.trou_toit(v, X(4), Z(9), rayon=3)                             # la petite salle a perdu un morceau de toit
    b.finir(total=18, niveau=1)


BAN = {
    "g": "comptoir_accueil", "j": "bureau_travail", "c": "chaise_bureau", "z": "chaise_bureau_renversee", "K": "classeur_metal", "k": "l:t2_classeur_ouvert", "q": "=d:siege_gare", "p": "plante_pot", "X": "=d:distributeur_billets",
    "C": "canape_use", "T": "table_basse", "v": "papiers_au_sol", "a": "etagere_archives", "A": "etagere_archives_penchee", "u": "etagere_archives_tombee", "t": "toilettes", "l": "lavabo_colonne",
    "W": "casiers_ecole", "V": "l:t3_casiers_ecole_ouverts", "1": "l:t3_caisse_preuves", "2": "l:t3_valise_arme", "3": "l:t3_mallette_radar", "4": "l:t2_malle", "5": "l:t3_sac_saisie", "Y": "l:t1_distributeur_snacks",
    "m": "=d:gravats[taille=moyen]", "w": "l:t2_cartons_eventres", "Q": "l:t2_valise",
}
COFFRES = """
##########################
#WVW.WVW..+....+aa.Aa.aa.#
#.........+....+.........#
#W..1.2.V.+....+aa..uu.v.#
#W........+....+....uu*..#
#V...*..4.+....+aa..aa...#
#....m....d....d.........#
#W.5...3Q.+....+w.k.k..k.#
##########################
"""
BANQUE = """
##oo##oo###hh###oo##oo####
#jj..k.+t.+....+.jj..K..K#
o.c....+l.+....+..c......o
o....*.d..+....+.....*...o
#KK..C.++++....+.CC...TT.#
#+++d+++..+....+++++d+++++
#........*..............*#
#...jj..jj..jj..jj.......#
#...c...z...c...c....v...#
#.gggggg.ggg.ggggggggggg.#
o........................o
o........v...............o
#p.....................p.#
#..C.TT..%......%..TT.C..#
#XX......................#
#p.......%......%......Y.#
##oo##oo###DDDD###oo##oo##
"""


@batiment("ville_banque", "commerce", (32, 22, 27), niveau=3, zones=("tcherno",), cave=8,
          note="banque : colonnade et fronton au sud, guichets, bureaux ; sous-sol : salle des coffres ouverte par des pillards, archives")
def banque(v, alea, o):
    b = Ville(v, o.get("palette", ("pierre_beige", "pierre_grise")[int(alea.integers(2))]), 3, 3)
    P, ox, oz = b.P, b.ox, b.oz
    P.update(porte="d:porte_cloutee_sombre", porte_int="dark_oak_door", sol="c:damier_marbre", poteau="quartz_pillar")
    verte = o.get("salle") == "verte"                                # salle des coffres intacte, fermée par une porte à carte
    b.etage(COFFRES, -5, 3, dict(BAN, **{"4": "l:t4_cartons_eventres", "Q": "l:t4_classeur_ouvert", "1": "l:t4_classeur_metal"}) if verte else BAN, sol="smooth_stone", plafond="smooth_stone", mur="smooth_stone", dedans="d:beton_banche", cloison="d:beton_banche", casse=0)
    for y in range(-4, -1):                                          # blindage de la salle des coffres, passage découpé au chalumeau
        for z in range(0, 9):
            v.pose(ox, y, oz + z, "d:tole_larmee")
            if v.lire(ox + 10, y, oz + z) > 1 and z != 6:
                v.pose(ox + 10, y, oz + z, "d:tole_larmee")
        for x in range(1, 10):
            v.pose(ox + x, y, oz, "d:tole_larmee")
            v.pose(ox + x, y, oz + 8, "d:tole_larmee")
    if verte:
        b.carte_verte("Salle des coffres", (ox + 1, -4, oz + 1, ox + 9, -2, oz + 7), (ox + 10, -4, oz + 5), "east")
    else:
        v.vide(ox + 10, -4, oz + 5, ox + 10, -2, oz + 6)
    r = b.etage(BANQUE, 0, 6, BAN, bas=1, bande=P["bas"], fenetre=(2, 5), dedans="d:enduit_sable", cloison="d:enduit_sable", casse=0.08)
    b.sol(1, 1, 6, 4, 0, "d:parquet_sombre")
    b.sol(16, 1, 24, 4, 0, "d:parquet_sombre")
    b.sol(8, 1, 9, 5, 0, "d:carrelage_blanc")
    # escalier droit de deux de large, du couloir derrière les guichets vers les coffres
    v.volee(ox + 11, -4, oz + 5, "north", 5, "stone_brick_stairs", 2)
    b.chainage(r, 2, 6)
    b.terrasse(r, 7, "smooth_stone", 2, P["dalle"], P["cadre"])
    zf = oz + 17
    v.boite(ox + 6, 0, zf + 1, ox + 19, 0, zf + 4, "smooth_stone")
    for x in (7, 10, 15, 18):
        b.colonne(ox + x, zf + 3, 1, 6, "quartz_pillar", P["cadre"], P["cadre"])
    v.boite(ox + 6, 7, zf + 1, ox + 19, 7, zf + 3, P["cadre"])
    v.toit_pentes(ox + 6, zf + 1, ox + 19, zf + 3, 8, P["toit"], "z", P["cadre"], debord=0, faitage=avec(P["toit_dalle"], type="bottom"), pente=0.5)
    b.fondations(r)
    b.user(2, 6, 0.05)
    v.entree(ox + 12, zf + 5, "south", 1)
    b.finir(total=14 if verte else 24, niveau=3)


BIB = {
    "r": "bibliotheque", "L": "l:t1_bibliotheque", "w": "bibliotheque_renversee", "T": "table_cuisine", "H": "chaise_bois", "z": "chaise_bois_renversee", "g": "comptoir_accueil", "j": "bureau_travail", "c": "chaise_bureau",
    "F": "fauteuil_use", "p": "plante_morte", "q": "=d:siege_gare", "v": "papiers_au_sol", "a": "etagere_archives", "A": "etagere_archives_penchee", "u": "etagere_archives_tombee", "K": "classeur_metal",
    "k": "l:t2_cartons_eventres", "t": "toilettes", "l": "lavabo_colonne", "J": "l:t1_coffre_jouets", "M": "l:t1_matelas", "S": "l:t2_sac_randonnee", "e": "l:t1_fut_brule", "n": "l:nourriture2_loot_nourriture_4",
    "C": "canape_use", "3": "photocopieur", "W": "lampadaire_salon", "Z": "l:t1_paquets_journaux",
}
BIB0 = """
##oo##oo##oo##oo####hh###hh###
#rrLrrr.rrrrLrr.+....+t.t.l.K#
#...............+....+.....+.#
#.r.r.r.r.r.r.r.+....+..+++d+#
#.r.L.r.r.w.r.r.+....+....+jj#
#.r.r.r.r.w.r.L.+....d....+.c#
#.r.r.r.r...r.r._....+k...+..#
o...*......*...._....++++d++d+
o............................#
#.HTTH.HTTH.HTTH....*...*....#
#.HTTH.HTTH.zTTH.............#
#...................gggggg...#
o.......*......*.....jj.....po
o..CC.................c.....qo
#p.....FF...J.J.J.......v...qo
##OO##OO##OO##OO###DDDD###OO##
"""
BIB0 = BIB0.replace("#rrLrrr.rrrrLrr.+....+t.t.l.K#\n#...............+....+.....+.#\n#.r.r.r.r.r.r.r.+....+..+++d+#\n#.r.L.r.r.w.r.r.+....+....+jj#\n#.r.r.r.r.w.r.L.+....d....+.c#\n#.r.r.r.r...r.r._....+k...+..#",
                    "#rrLrrr.rrrrLrr.+....+t.l+jj.#\n#...............+....+...+.c.#\n#.r.r.r.r.r.r.r.+....+...+..K#\n#.r.L.r.r.w.r.r.+....+++d+...#\n#.r.r.r.r.w.r.L.+....+k..+.3.#\n#.r.r.r.r...r.r._....d...+...#")
BIB1 = """
##oo##oo##oo##oo####hh###oo###
#rrrrrr.rLrrrrr.+ssss+aa.aa..#
#...............+ssss+......A#
#.r.r.........r.+ssss+aa.uu.A#
#.r.r.........L.+ssss+...uu.k#
#.r.L.........r.+....d....v..#
#.r.r.........r._....+aa.aa..#
o....*........*._....+++++++++
o............................#
#.F.F.........M..........rrrr#
#.WTT..........eM...*........#
#...................TT.TT....#
o....*........*.....HH.zH..n.o
o.......................*....o
#rrrLrr.p..S.rrr.HTTH..rrLr.p#
##oo##oo##oo##oo##oo##oo##oo##
"""


@batiment("ville_bibliotheque", "public", (36, 20, 24), niveau=1, zones=("tcherno", "belcourt", "clairval"), cave=3,
          note="bibliothèque : deux niveaux autour d'un vide éclairé par une verrière, salle de lecture, réserve d'archives ; un survivant vit à l'étage")
def bibliotheque(v, alea, o):
    b = Ville(v, o.get("palette", ("beige_blanc", "brique_blanc", "terre_blanc")[int(alea.integers(3))]), 3, 3)
    P, ox, oz = b.P, b.ox, b.oz
    P.update(porte="dark_oak_door", porte_int="dark_oak_door", sol="d:parquet_sombre")
    r = b.etage(BIB0, 0, 4, BIB, bas=1, bande=P["bas"], dedans="d:lambris_blanc", cloison="d:enduit_sable", casse=0.1)
    e = b.etage(BIB1, 5, 4, BIB, bande=P["cadre"], allege=P["cadre"], dedans="d:papier_peint_vert", cloison="d:papier_peint_vert", casse=0.12)
    b.escalier(17, 7, 0, 5, "north", 2, "dark_oak_stairs", "dark_oak_planks", premier=True)
    for z in range(3, 12):                                           # vide central et garde-corps
        for x in range(6, 14):
            v.pose(ox + x, 5, oz + z, "air")
    for x in range(6, 14):
        v.pose(ox + x, 6, oz + 2, "d:garde_corps[south=true]")
        v.pose(ox + x, 6, oz + 12, "d:garde_corps[north=true]")
    for z in range(3, 12):
        v.pose(ox + 5, 6, oz + z, "d:garde_corps[east=true]")
        if v.libre(ox + 14, 6, oz + z):
            v.pose(ox + 14, 6, oz + z, "d:garde_corps[west=true]")
    b.garde({"y": 5, (19, 5): "n", (20, 5): "n"})
    b.chainage(r, 2, 9)
    for X, Z, n, c in b.coque(e):
        v.pose(X, 10, Z, P["cadre"])
    b.corniche(e, 10)
    b.terrasse(e, 10, "smooth_stone", 1, P["dalle"], P["cadre"], corniche=False)
    for z in range(3, 12):                                           # verrière à deux pans
        for x in range(6, 14):
            v.pose(ox + x, 10, oz + z, "air")
    for i in range(4):
        for z in range(2, 13):
            for x in (5 + i, 14 - i):
                v.pose(ox + x, 11 + i, oz + z, "polished_deepslate" if z % 5 == 2 else "glass" if alea.random() > 0.06 else "air")
        for z in (2, 12):
            for x in range(6 + i, 14 - i):
                v.pose(ox + x, 11 + i, oz + z, "glass")
    v.boite(ox + 9, 15, oz + 2, ox + 10, 15, oz + 12, "polished_deepslate_slab[type=bottom]")
    v.boite(ox + 18, 0, oz + 16, ox + 23, 0, oz + 18, "smooth_stone")
    v.boite(ox + 18, 4, oz + 17, ox + 23, 4, oz + 18, P["cadre"])
    for x in (18, 23):
        b.colonne(ox + x, oz + 18, 1, 3, P["colonne"])
    b.fondations(r)
    b.user(2, 9, 0.04)
    v.entree(ox + 20, oz + 19, "south", 1)
    b.finir(total=22, niveau=1)
