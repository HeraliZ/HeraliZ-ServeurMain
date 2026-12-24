"""Services de la ville : station-service avec auvent, boutique et tunnel de lavage ; garage automobile à trois postes ; halle de marché à charpente et lanterneau."""
import sys

sys.path.insert(0, __file__.rsplit("/", 1)[0])
from _ville import *  # noqa: E402,F401,F403

BOU = {
    "E": "l:t1_etagere_garage", "Z": "l:t1_palette_cartons", "t": "toilettes", "l": "lavabo_colonne", "K": "classeur_metal", "k": "l:t1_classeur_metal", "j": "bureau_travail", "c": "chaise_bureau",
    "f": "vitrine_refrigeree", "F": "l:t1_frigo_boissons", "r": "=d:rayonnage_boutique", "R": "=d:rayonnage_renverse", "w": "rayon_magasin_tombe", "g": "comptoir_accueil", "C": "=d:comptoir_caisse",
    "5": "l:t1_presentoir_journaux", "u": "=d:presentoir_huile", "X": "l:t1_distributeur_snacks", "J": "l:t3_jerricans_essence", "p": "papiers_au_sol", "S": "l:nourriture3_loot_nourriture_1", "q": "=d:jonchee[taille=grand]",
    "m": "l:t1_matelas", "M": "l:t2_sac_randonnee", "A": "l:t2_caisse_outils",
}
BOUTIQUE = """
###hh##D#####hh###hh##
#EE.ZZ..+t.l+K.jj..k.#
#.......+...+..c..p..#
#E..*...++d++....*...#
#+++d++++...+++++d+++#
#ffffF.....rrr.r..Su.#
#....................#
#....rr.rR.r..*..gggC#
#.*..rr.rr.w.....c...#
#..............q.....#
#5.X..J.........gg..u#
#OOOOOO##DD##OOOOOOOO#
"""


@batiment("ville_station_service", "commerce", (46, 16, 38), niveau=2, zones=("tcherno", "clairval", "port", "routes"), cave=3,
          note="station-service : auvent à quatre pompes, boutique, tunnel de lavage ; accès voiture par les deux côtés de la façade sud")
def station_service(v, alea, o):
    b = Ville(v, "beton", 4, 4)
    P, ox, oz = b.P, b.ox, b.oz
    P.update(mur="d:bardage_blanc", use="d:bardage_blanc", bas="stone_bricks", cadre="polished_deepslate", angle="polished_deepslate", dalle="polished_deepslate_slab", porte="d:porte_station_service",
             porte_int="acacia_door", corniche="polished_deepslate_stairs", lampe="c:neon_plafond", colonne="smooth_stone")
    teinte = ("d:mur_prison_bas", "red_concrete", "blue_wool")[int(alea.integers(3))]
    v.boite(1, 0, oz + 13, 44, 0, 36, "black_wool")                  # piste en bitume, îlots
    N = b.etage(BOUTIQUE, 0, 4, BOU, sol="d:linoleum_gris", bas=1, casse=0.2, planches=0.2)
    b.sol(1, 1, 7, 3, 0, "smooth_stone")
    b.terrasse(N, 5, "gravel", 0, P["dalle"], teinte, corniche=False)
    b.ventilation(15, 3, 6)
    # auvent
    z0, z1, x0, x1 = oz + 16, oz + 27, ox + 1, ox + 24
    v.boite(x0, 6, z0, x1, 6, z1, "smooth_stone")
    for x in range(x0 - 1, x1 + 2):
        for z in range(z0 - 1, z1 + 2):
            if x in (x0 - 1, x1 + 1) or z in (z0 - 1, z1 + 1):
                v.pose(x, 6, z, teinte)
                v.pose(x, 7, z, "polished_deepslate_slab[type=bottom]")
            else:
                v.pose(x, 7, z, "gravel" if alea.random() < 0.0 else "smooth_stone_slab[type=bottom]")
    for x in (ox + 5, ox + 20):
        for z in (oz + 18, oz + 25):
            pass
    for x in (ox + 6, ox + 19):                                      # deux îlots de deux pompes
        v.boite(x - 1, 0, oz + 17, x + 1, 0, oz + 26, "smooth_stone")
        for z in (oz + 18, oz + 25):
            b.colonne(x, z, 1, 5, P["colonne"])
        for z in (oz + 20, oz + 23):
            for k, q in ((1, "bas"), (2, "haut")):
                v.pose(x, k, z, "d:pompe_essence[facing=east,partie=%s]" % q)
        v.pose(x, 1, oz + 19, "l:t1_poubelle_metal[facing=south]") if False else None
        v.pose(x, 5, oz + 21, "c:neon_plafond[facing=north,lit=%s]" % ("true" if x < ox + 10 else "false"))
    v.conteneur(ox + 6, 1, oz + 21, "t1_poubelle_metal", "west")
    v.conteneur(ox + 19, 1, oz + 26, "t3_jerricans_essence", "south")
    v.conteneur(ox + 11, 1, oz + 22, "vehicules_voiture_civile_1_verte", "north")
    v.conteneur(ox + 24, 1, oz + 21, "vehicules_pick_up", "south") if v.libre(ox + 24, 1, oz + 21) else None
    # totem des prix
    v.boite(ox + 31, 1, oz + 29, ox + 32, 9, oz + 29, "smooth_stone")
    v.boite(ox + 29, 7, oz + 29, ox + 34, 11, oz + 29, teinte)
    v.boite(ox + 30, 8, oz + 29, ox + 33, 8, oz + 29, "snow_block")
    v.boite(ox + 30, 10, oz + 29, ox + 33, 10, oz + 29, "snow_block")
    # tunnel de lavage
    X0, X1, Z0, Z1 = ox + 26, ox + 33, oz, oz + 11
    v.boite(X0, 0, Z0 - 2, X1, 0, oz + 13, "smooth_stone")
    v.piece(X0, 0, Z0, X1, 6, Z1, "d:bardage_blanc", "smooth_stone", "d:tole_grise")
    v.vide(X0 + 1, 1, Z0, X1 - 1, 4, Z0)
    v.vide(X0 + 1, 1, Z1, X1 - 1, 4, Z1)
    for y in range(1, 3):
        for z in range(Z0, Z1 + 1):
            for x in (X0, X1):
                v.pose(x, y, z, "stone_bricks")
    for z in (Z0, Z1):
        v.boite(X0, 5, z, X1, 5, z, teinte)
        for x in (X0, X1):
            b.colonne(x, z, 1, 4, "polished_deepslate")
    for z in (Z0 + 3, Z0 + 7):
        for x in (X0 + 1, X1 - 1):
            for k, q in ((1, "bas"), (2, "haut")):
                v.pose(x, k, z, "d:rouleau_lavage[facing=south,partie=%s]" % q)
    v.pose(X0 + 1, 2, Z0 + 5, "d:lance_haute_pression[facing=east]") if "heraliz_decors:lance_haute_pression" in B.DEFS else None
    v.conteneur(X1 - 1, 1, Z0 + 5, "t2_caisse_outils", "west")
    for z in range(Z0 + 1, Z1):
        v.pose(X0 + 3, 0, z, "gravel")
        v.pose(X0 + 4, 0, z, "gravel")
    # gonflage, aspirateur, benne derrière
    v.conteneur(ox + 23, 1, oz + 3, "t1_benne", "east")
    v.conteneur(ox + 23, 1, oz + 7, "t1_pneus", "east")
    for z in range(oz + 14, 36, 4):
        v.pose(2, 0, z, "d:marquage_jaune")
    b.fondations(N)
    v.entree(ox + 9, oz + 14, "south", 1)
    v.entree(ox + 7, oz - 3, "north", 1, principale=False)
    b.finir(total=15, niveau=2)


GAR = {
    "T": "l:t2_etabli_outils", "v": "l:t2_servante", "A": "l:t2_caisse_outils", "p": "l:t1_pneus", "E": "l:t1_etagere_garage", "J": "l:t3_jerricans_essence", "F": "l:t1_fut_brule", "f": "=d:fut_renverse[facing=south]",
    "k": "l:t1_pots_peinture", "a": "l:t2_etagere_garage", "[": "l:t2_etagere_garage_penchee", "{": "l:t2_etagere_garage_tombee", "j": "bureau_travail", "c": "chaise_bureau", "K": "classeur_metal", "g": "comptoir_accueil", "q": "=d:siege_gare", "t": "toilettes", "l": "lavabo_colonne",
    "Z": "l:t1_vestiaire", "X": "l:t1_distributeur_snacks", "h_": "", "u": "=d:presentoir_huile", "r": "=d:rayonnage_boutique", "n": "tableau_liege@1", "y": "papiers_au_sol", "S": "l:t1_etagere_garage",
}
GAR = {k: e for k, e in GAR.items() if e}
GARAGE = """
###hhh####hhh####hhh###hh##oo###
#TT.v.p.EE...kk.TT.v..p+t+Z.ZK.#
#......................+d+.....#
#p.....................+.l.....#
#.....................p+++d+++++
#..*.......*.......*...+..*....o
#......................+aa.[[..o
#......................+.......#
#E.....................d..y..{{#
#......................+aa...{{#
#J.....................++++d++++
#......................+K.jj...o
#A.....p........v......+..c..*.o
#......................+g.gg...#
#.k...........F.......A+......r#
##GGGG###GGGG###GGGG###OO#DD#OO#
"""


@batiment("ville_garage", "commerce", (38, 14, 26), niveau=2, zones=("tcherno", "clairval", "port", "valmont"), cave=3,
          note="garage automobile : trois postes de travail, magasin de pièces, bureau et vitrine ; dalle devant pour les voitures")
def garage(v, alea, o):
    b = Ville(v, o.get("palette", "brique_gris"), 3, 3)
    P, ox, oz = b.P, b.ox, b.oz
    P.update(porte="birch_door", porte_int="acacia_door", lampe="c:neon_plafond", sol="smooth_stone", cadre="stone_bricks")
    g = GARAGE
    N = b.etage(g, 0, 5, GAR, bas=1, bande=P["bas"], sol="smooth_stone", dedans="d:enduit_gris", cloison="d:enduit_gris", casse=0.2)
    b.sol(24, 11, 30, 14, 0, "d:carrelage_damier")
    # toit à deux pentes de tôle grise, lanterneaux
    for X, Z, n, c in b.coque(N):
        v.pose(X, 6, Z, P["cadre"])
    for z in range(0, 16):
        for x in range(0, 32):
            v.pose(ox + x, 6, oz + z, "d:tole_grise" if (x % 8) not in (3, 4) or z in (0, 1, 14, 15) else "glass")
    b.terrasse({**N, "y": 6}, 6, "d:tole_grise", 0, P["dalle"], P["cadre"], corniche=False) if False else None
    v.toit_pentes(ox - 1, oz - 1, ox + 32, oz + 16, 7, "d:tole_grise_escalier", "x", P["mur"], debord=1, faitage="d:tole_grise", pente=0.5)
    # ponts élévateurs et voitures, fosse
    for x, car, h in ((3, "vehicules_voiture_civile_1_rouge", 1), (18, "vehicules_camionnette_verte", 1)):
        v.conteneur(ox + x, h, oz + 8, car, "south")
    for z in range(6, 13):
        for x in (10, 11):
            v.pose(ox + x, 0, oz + z, "air")
            v.pose(ox + x, -1, oz + z, "air")
            v.pose(ox + x, -2, oz + z, "smooth_stone")
        for x in (9, 12):
            v.pose(ox + x, 0, oz + z, "d:marquage_jaune")
            v.pose(ox + x, -1, oz + z, "stone_bricks")
    for z, y in ((5, 0), (13, 0)):
        for x in (9, 10, 11, 12):
            v.pose(ox + x, 0, oz + z, "d:marquage_jaune")
            v.pose(ox + x, -1, oz + z, "stone_bricks")
    v.volee(ox + 10, -1, oz + 11, "south", 2, "stone_brick_stairs", 1)
    v.conteneur(ox + 11, -1, oz + 6, "t2_servante", "south") if v.libre(ox + 11, -1, oz + 6) else None
    # portes sectionnelles : ouverte, à moitié, fermée
    for i, x in enumerate((2, 9, 16)):
        for a in range(x, x + 4):
            for y in range(5 - (1, 3, 2)[i], 5):
                v.pose(ox + a, y, oz + 15, "diamond_block")
    v.boite(ox + 1, 0, oz + 17, ox + 21, 0, oz + 21, "black_wool")
    v.boite(ox + 22, 0, oz + 17, ox + 31, 0, oz + 18, "smooth_stone")
    v.conteneur(ox + 26, 1, oz + 20, "vehicules_moto", "east") if False else None
    v.conteneur(ox + 21, 1, oz + 18, "t1_pneus", "south")
    v.conteneur(ox + 1, 1, oz + 18, "t1_benne", "south")
    b.enseigne("GARAGE", 3, 9, 17, "snow_block", ("blue_wool", "red_concrete", "d:mur_prison_bas")[int(alea.integers(3))]) if v.h > 15 else None
    b.fondations(N)
    b.user(2, 5, 0.05)
    v.entree(ox + 26, oz + 18, "south", 1)
    v.entree(ox + 4, oz + 20, "south", 1, principale=False)
    b.finir(total=18, niveau=2)


ETAL = {"m": "l:t1_etal_marche", "n": "l:t1_cagettes_marche", "T": "table_rustique", "t": "=d:table_rustique", "a": "l:t2_caisses_pommes", "b": "l:t1_caisses_biere", "c": "table_renversee", "f": "l:t2_congelateur_coffre",
        "g": "comptoir_accueil", "k": "=d:jonchee[taille=grand]", "S": "l:t2_caisse_ferme", "B": "", "p": "l:t2_panier", "M": "l:t2_bidons_lait", "q": "=d:banc_parc", "z": "l:t1_caddie_renverse", "u": "vitrine_refrigeree",
        "w": "=d:gravats[taille=petit]", "V": "l:nourriture2_loot_nourriture_4"}
ETAL = {k: e for k, e in ETAL.items() if e and e != "table_rustique"}
HALLE = """
%..%...%...%....%...%...%..%
.mm..tt.mm.n....tt..mm.tta..
.......................k....
%..%...%...%....%...%...%..%
.tt.a.mm..tt....mm.n.tt..mm.
............................
.gg.uu..tt..........cc..uu..
.....................w......
%..%...%...%....%...%...%..%
.mm.S..tt.mm....tt.p.mm..tt.
.......k....................
%..%...%...%....%...%...%..%
.tt..mm..b.......mm..tt..M..
.................z..........
%..%...%...%....%...%...%..%
"""


@batiment("ville_marche_couvert", "commerce", (36, 20, 24), niveau=1, zones=("tcherno", "valmont", "port", "clairval"), cave=3,
          note="halle de marché ouverte sur quatre côtés : poteaux de bois sur dés de pierre, charpente, toit d'ardoise à lanterneau, étals ; au milieu d'une place")
def marche(v, alea, o):
    ox, oz = 4, 4
    toit = ("deepslate_tile_stairs", "d:tuile_brune_escalier", "d:tuile_grise_escalier")[int(alea.integers(3))]
    g = HALLE.strip("\n").split("\n")
    v.boite(ox - 2, 0, oz - 2, ox + 29, 0, oz + 16, "d:pierre_seche")
    v.boite(ox - 1, 0, oz - 1, ox + 28, 0, oz + 15, "smooth_stone")
    v.vide(ox - 1, 1, oz - 1, ox + 28, 8, oz + 15)
    b = Ville(v, "creme_gris", ox, oz)
    for z, l in enumerate(g):
        for x, c in enumerate(l):
            if c == "%":
                v.pose(ox + x, 1, oz + z, "stone_bricks")
                for y in range(2, 6):
                    v.pose(ox + x, y, oz + z, "stripped_spruce_log" if y < 5 else "stripped_spruce_log")
    v.boite(ox, 6, oz, ox + 27, 6, oz, "spruce_planks")
    for z in (0, 3, 8, 11, 14):                                      # sablières, entraits et aisseliers
        v.boite(ox, 6, oz + z, ox + 27, 6, oz + z, "stripped_spruce_log[axis=x]")
        for x in (0, 3, 7, 11, 16, 20, 24, 27):
            for d, f in ((-1, "east"), (1, "west")):
                if 0 <= x + d <= 27 and v.libre(ox + x + d, 5, oz + z):
                    v.pose(ox + x + d, 5, oz + z, "spruce_stairs[facing=%s,half=top]" % f)
    for x in (0, 3, 7, 11, 16, 20, 24, 27):
        for z in range(15):
            if v.libre(ox + x, 6, oz + z):
                v.pose(ox + x, 6, oz + z, "stripped_spruce_log[axis=z]")
    haut = v.toit_pentes(ox, oz, ox + 27, oz + 14, 6, toit, "x", None, debord=2, faitage=None)
    for y in range(7, haut + 1):                                     # pignons en planches ajourées
        pass
    for x in (0, 27):
        for z in range(15):
            for y in range(7, 15):
                if v.lire(ox + x, y, oz + z) in (0, 1) and abs(z - 7) < 7 - (y - 7) + 0.5:
                    v.pose(ox + x, y, oz + z, "spruce_planks" if (z + y) % 1 == 0 else "air")
    # lanterneau vitré
    for x in range(8, 20):
        for z in (5, 9):
            v.pose(ox + x, haut - 1, oz + z, "glass_pane")
            v.pose(ox + x, haut, oz + z, "glass_pane")
    v.toit_pentes(ox + 8, oz + 5, ox + 19, oz + 9, haut + 1, toit, "x", "spruce_planks", debord=1)
    N = dict(g=g, D=len(g), W=len(g[0]), y=0, h=4, car=lambda x, z: g[z][x] if 0 <= z < len(g) and 0 <= x < len(g[0]) else ".", coque={}, coins=[])
    b._meubler(N, g, N["car"], 0, ETAL)
    b.niv.append(N)
    for x, z in ((5, 7), (13, 7), (22, 7)):
        v.pose(ox + x, 5, oz + z, "d:lampe_suspendue[taille=grand]")
    v.entree(ox + 14, oz + 17, "south", 1)
    v.entree(ox + 13, oz - 3, "north", 1, principale=False)
    b.finir(total=14, niveau=1)
