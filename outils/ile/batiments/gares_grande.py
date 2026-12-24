"""Grande gare de Bellerive : hall à double hauteur, guichets, salle d'attente, buffet, bureau du chef de gare, régulation à l'étage, tour à horloge, et la halle de fer et de verre
qui couvre le quai et la voie."""
import sys

sys.path.insert(0, __file__.rsplit("/", 1)[0])
from _gares import *  # noqa: E402,F401,F403

LEG = {
    "q": "=d:siege_gare", "T": "table_basse", "p": "plante_morte", "X": "l:t1_distributeur_snacks", "n": "tableau_liege@1", "t": "toilettes", "l": "lavabo_colonne + miroir_mural@1",
    "a": "etagere_archives", "u": "etagere_archives_tombee", "k": "l:t1_classeur_metal", "K": "classeur_metal", "w": "cartons_archives", "g": "comptoir_accueil", "j": "bureau_travail",
    "c": "chaise_bureau", "z": "chaise_bureau_renversee", "b": "l:t2_bureau_travail" if "t2_bureau_travail" in CONT else "bureau_travail", "e": "chaise_bois", "N": "table_cuisine", "f": "refrigerateur", "U": "cuisine_meuble_bas + cuisine_meuble_haut@1",
    "y": "cuisine_evier + cuisine_meuble_haut@1", "R": "l:t1_micro_ondes", "Q": "canape_use", "v": "papiers_au_sol", "S": "l:t2_valises_anciennes", "V": "l:t1_vestiaire", "r": "=d:radio_militaire",
    "P_": "", "m": "bureau_metal", "E": "ecran_mural@1", "W": "tableau_blanc@1", "L": "lit_simple", "o_": "", "h_": "", "A": "armoire_chambre", "C": "l:t1_chariot_menage", "I": "armoire_electrique",
    "1": "l:t2_sac_randonnee", "2": "l:t1_valise_ouverte", "3": "l:t2_malle", "4": "l:t3_sac_saisie", "J": "chaise_bois_renversee", "H": "l:nourriture2_loot_nourriture_4",
}
LEG = {k: e for k, e in LEG.items() if e}
RDC = """
#hh##oo##PP##DD##PP###DD##PPPPPPPP##DD####oo##oo##oo##DD##o###
#t+t+qqqq.......qqqq+....................+gjj..+kK.bb....aa.e#
#d+d+...............+..%.....*..*.....%..igc...+...c........p#
#...+qqqq...*...qqqq+......qqqqqqqq......ig....+..........n..#
#l..d...............+....................igc.c.+...*.....QQ..#
#l..+...qqqqqqqq....+..%..............%..ig....d............W#
#++++...............+......p......p......++++++++++++++++++++#
#aaa+...............d........*..*........+................+..#
#...d....TT..TT.....d..%..............%..d.NN..NN..NN..ffy+..#
#uu.+...qqqqqqqq....+......qqqqqqqq......d.ee..ee..eJ..H.U+..#
#uu.+...*.......*...+....................+.......*.....*.R+..#
#...+X............p.+..%.....*..*.....%..+.NN..NN..NN.gggg+..#
#kk.+...qqqq..qqqq..+S.................2.+.ee..eJ..ee.....+..#
#ww.+n..............+....................+p...............d..#
#oo##oo##oo##oo##oo#####OO##DDDDDDDD##OO####oo##oo##oo##o#D#o#
"""
ETAGE = """
#oo##oo##oo##oo##oo###oo##oo##oo##oo##oo##oo##oo##oo##oo##oo##
#aa..aa..aa.+I.r....+....................+....mm.mm.....+.VV.#
#...........+.......+....................+.....c..c.....+....#
#.uu...v....d..EE...d....................d..............d....#
#.uu........+..mm...+ssssssssssssssssssss+.....*......kk+....#
#......*....+...c...+ssssssssssssssssssss+WW...........n+..C.#
#kk.........+.......+ssssssssssssssssssss++++++d+++++++++++d+#
#K..aa.aa...+..*....+ssssssssssssssssssss+..............+..ss#
#...........+.......+ssssssssssssssssssss+.LL..*..A.....+..ss#
#++++d+++++++++d++++#ssssssssssssssssssss+.LL.....A.....d..ss#
#....................ssssssssssssssssssss+..........NN..+..ss#
#.jj...*...kk...*....ssssssssssssssssssss+QQ........ee.f+..ss#
#..c....v...a........ssssssssssssssssssss+QQ...........y+..ss#
#...................pssssssssssssssssssss+..............+..ss#
#oo##oo##oo##oo##oo#######PPPPPPPP#########oo##oo##oo##oo##oo#
"""


@batiment("gare_grande", "gare", (176, 34, 44), niveau=2, zones=("tcherno",), cave=4, variantes=2, unique=True,
          note="grande gare : halle de verre sur le quai et la voie, hall, guichets, salle d'attente, buffet, régulation à l'étage, tour à horloge")
def gare_grande(v, alea, o):
    v.bord = 10                                                      # le volume couvre la voie : bord du quai à z = 10
    v.notes["sol"] = "pilotis"
    c = v.l // 2
    z0 = v.bord + QUAI
    ox, oz = c - 31, z0 + 1
    quai(v, v.bord, c, 52, bati=(ox - 2, ox + 63))
    b = Ville(v, o.get("palette", "creme_pierre"), ox, oz)
    P = b.P
    P.update(sol="smooth_stone", porte="birch_door", porte_int="d:porte_motel", poteau="quartz_pillar", lampe="d:lampe_suspendue")
    parvis(v, ox - 6, ox + 67, oz + 15, oz + 20)
    r = b.etage(RDC, 0, 4, LEG, dessous=3, bas=1, bande=P["bas"], planches=0.08)
    e = b.etage(ETAGE, 5, 4, LEG, bande=P["cadre"], allege=P["cadre"], sol="spruce_planks", plafond="smooth_stone")
    # sols
    b.sol(21, 1, 40, 13, 0, "c:damier_marbre")
    b.sol(5, 1, 19, 13, 0, "spruce_planks")
    b.sol(48, 1, 60, 5, 0, "spruce_planks")
    b.sol(42, 7, 57, 13, 0, "d:carrelage_blanc")
    b.sol(1, 1, 3, 5, 0, "d:carrelage_blanc")
    # mur clair du hall sur deux étages, colonnes jusqu'en haut
    for x in (23, 38):
        for z in (2, 5, 8, 11):
            b.colonne(ox + x, oz + z, 1, 9, P["poteau"], "quartz_bricks", "quartz_bricks")
    # galerie au-dessus des portes du quai, avec son garde-corps ; escalier de service
    for x in range(21, 41):
        if x not in (23, 38):
            v.pose(ox + x, 6, oz + 3, "d:garde_corps[south=true]")
    b.escalier(59, 13, 0, 5, "north", 1, premier=True, trou=0)
    for z in range(8, 14):
        v.pose(ox + 58, 6, oz + z, "d:garde_corps[east=true]") if v.lire(ox + 58, 6, oz + z) in (0, 1) else None
    # panneaux du hall
    for x in (27, 33):
        v.pose(ox + x, 4, oz + 1, "u:tableau_gare[facing=south,genre=horaire]")
    v.pose(ox + 30, 7, oz + 4, "d:horloge_gare[facing=south]")
    # façade : chaînages, corniches, grande baie du hall, horloge
    b.chainage(r, 2, 9)
    b.appuis(r, faces=("south", "east", "west"))
    b.appuis(e, haut=P["dalle"], faces=("south", "east", "west"))
    b.corniche(e, 10)
    # le hall monte plus haut : attique, toit en bâtière, fronton
    x0, x1, zz0, zz1 = ox + 20, ox + 41, oz - 1, oz + 15
    v.murs(x0, 10, zz0, x1, 14, zz1, P["mur"])
    v.vide(x0 + 1, 10, zz0 + 1, x1 - 1, 14, zz1 - 1)
    v.boite(x0 + 1, 10, zz0 + 1, x1 - 1, 10, oz + 3, "smooth_stone")
    for x in range(x0 + 5, x1 - 4):
        for y in range(7, 14):
            if y - 6 <= 7 - max(0, abs(x - (x0 + x1) / 2) - 3.5) * 0.9 and x not in (x0 + 8, x1 - 8):
                v.pose(x, y, zz1, "glass_pane" if alea.random() > 0.08 else "air")
                v.pose(x, y, zz1 - 1, "air")
    for x in (x0, x1):
        for y in range(1, 15):
            v.pose(x, y, zz1 + 1, P["cadre"])
    v.boite(x0 - 1, 15, zz0, x1 + 1, 15, zz1 + 1, P["cadre"])
    v.vide(x0 + 1, 15, zz0 + 1, x1 - 1, 15, zz1 - 1)
    v.toit_pentes(x0, zz0, x1, zz1, 16, P["toit"], axe="z", pignon=P["mur"], debord=1, faitage=P["toit_plein"])
    cadran(v, (x0 + x1) // 2, 18, zz1)
    # toits des ailes
    m = b.masque(e)
    m[:, x0:x1 + 1] = False
    b.croupes(m, 11, 5, dessus="gravel")
    # tour à horloge, à l'angle est
    tx0, tz0 = ox + 63, oz + 8
    v.murs(tx0, -3, tz0, tx0 + 6, 22, tz0 + 6, P["mur"])
    v.vide(tx0 + 1, 1, tz0 + 1, tx0 + 5, 22, tz0 + 5)
    v.boite(tx0 + 1, 0, tz0 + 1, tx0 + 5, 0, tz0 + 5, "smooth_stone")
    for q in (tx0, tx0 + 6):
        for w in (tz0, tz0 + 6):
            v.boite(q, 0, w, q, 22, w, P["cadre"])
    for y in range(1, 22):
        v.pose(tx0 + 1, y, tz0 + 3, "ladder[facing=east]")
    v.boite(tx0 + 1, 16, tz0 + 1, tx0 + 5, 16, tz0 + 5, "spruce_planks")
    v.pose(tx0 + 1, 16, tz0 + 3, "ladder[facing=east]")
    v.porte(tx0, 1, tz0 + 3, "birch_door", "west")
    for y in (5, 9, 13):
        v.pose(tx0 + 3, y, tz0 + 6, "glass_pane")
        v.pose(tx0 + 6, y, tz0 + 3, "glass_pane")
    cadran(v, tx0 + 3, 20, tz0 + 6)
    cadran(v, tx0 + 3, 20, tz0, "north")
    cadran(v, tx0 + 6, 20, tz0 + 3, "east")
    cadran(v, tx0, 20, tz0 + 3, "west")
    v.boite(tx0 - 1, 23, tz0 - 1, tx0 + 7, 23, tz0 + 7, P["cadre"])
    m = np.zeros((v.p, v.l), bool)
    m[tz0:tz0 + 7, tx0:tx0 + 7] = True
    b.croupes(m, 24, 4, raide=True)
    v.conteneur(tx0 + 4, 17, tz0 + 2, "t4_caisse_munitions" if "t4_caisse_munitions" in CONT else "t3_caisse_cartouches", "south")
    # halle : arcs de fer et verre au-dessus du quai et de la voie
    a0, a1 = ox - 2, ox + 63
    for x in range(a0, a1 + 1):
        ferme = (x - a0) % 6 == 0 or x == a1
        for z in range(1, v.bord + QUAI):
            u = (z - 9) / 8.0
            y = 7 + int(round(4.2 * np.sqrt(max(0, 1 - u * u * 0.96))))
            v.pose(x, y, z, "d:tole_grise" if ferme else "glass" if alea.random() > 0.10 else "air")
            if ferme and y > 7:
                v.pose(x, y - 1, z, "d:treillis_acier")
            if not ferme and z in (1, 9):
                v.pose(x, y, z, "d:tole_grise")
        if ferme:
            for y in range(-3, 8):
                v.pose(x, y, 1, "d:tole_grise" if y > 0 else "stone_bricks")
            for y in range(1, 7):
                v.pose(x, y, v.bord + 1 if False else v.bord + QUAI - 1, "d:tole_grise")
        else:
            v.boite(x, -3, 1, x, 1, 1, "stone_bricks")
            v.pose(x, 2, 1, "iron_bars")
            v.pose(x, 7, 1, "d:tole_grise")
    for x in (c - 18, c, c + 18):
        v.pose(x, 5, v.bord + 3, "u:tableau_gare[facing=west,genre=horaire]")
        v.pose(x, 6, v.bord + 3, "chain")
    v.pose(c - 9, 5, v.bord + 3, "d:horloge_gare[facing=west]")
    v.pose(c - 9, 6, v.bord + 3, "chain")
    for x in range(a0 + 8, a1 - 4, 13):                              # bancs dos au mur, sous la halle
        for k in range(3):
            v.pose(x + k, 1, v.bord + QUAI - 2, "d:siege_gare[facing=north]")
    bagages(v, (c - 24, c + 7, c + 21), v.bord + 3)
    # devant : marches sur toute la largeur du hall, et aux deux ailes
    perron(v, ox + 27, ox + 36, oz + 16)
    perron(v, ox + 57, ox + 59, oz + 16)
    b.enseigne("GARE", 15, 0, 0) if False else None
    b.fondations(r)
    b.user(2, 9, 0.05)
    v.entree(ox + 31, oz + 18, "south", 0)
    b.finir(total=34, niveau=2)
