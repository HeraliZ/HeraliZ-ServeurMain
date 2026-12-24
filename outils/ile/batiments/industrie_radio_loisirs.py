"""Ville-dortoir de la centrale : salle des fêtes (foyer, salle à gradins, scène, bibliothèque) et hôtel de six niveaux à restaurant panoramique."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _industrie import *  # noqa: F401,F403,E402
from _degats import incendie, lierre, mur_ouvert, plancher_effondre, trou_toit, verdure  # noqa: E402,F401

BET, SOMBRE, CLAIR = "d:beton_banche", "polished_deepslate", "d:beton_piste"


@batiment("radio_fetes", "public", (50, 25, 46), niveau=5, zones=("radio",), cave=5, unique=True, note="salle des fêtes : colonnade, foyer vitré sur deux niveaux, salle de 180 places en pente, scène et cintres, loges, bibliothèque à l'étage")
def radio_fetes(v, alea, o):
    BL = "d:enduit_blanc"
    # volumes : foyer au sud (z 30..41), salle au milieu (z 9..29), cage de scène au nord (z 3..8, plus haute)
    x0, x1 = 6, 43
    H1, H2, H3 = 11, 13, 19
    def coque(a0, a1, c0, c1, h, mur, sol):
        for x in range(a0, a1 + 1):
            for z in range(c0, c1 + 1):
                bord = x in (a0, a1) or z in (c0, c1)
                v.pose(x, 0, z, sol), v.pose(x, -1, z, "stone")
                for y in range(1, h + 1):
                    v.pose(x, y, z, mur if bord else "air")
                v.pose(x, h + 1, z, "smooth_stone" if not bord else mur)
                v.pose(x, h + 2, z, "gravel" if not bord else mur)
                if bord:
                    v.pose(x, h + 3, z, "smooth_stone_slab[type=bottom]"), v.boite(x, -5, z, x, 0, z, BET)
    coque(x0, x1, 30, 41, H1, BL, "d:carrelage_damier")
    coque(x0 + 3, x1 - 3, 11, 30, H2, BL, "d:moquette_rouge")
    coque(x0 + 5, x1 - 5, 3, 11, H3, "d:enduit_blanc_use", "d:parquet_sombre")
    # ---- foyer : façade vitrée entre des piliers fins, colonnade devant
    for x in range(x0 + 1, x1):
        n = (x - x0) % 4
        for y in range(1, H1 - 1):
            if n and y != 6:
                v.pose(x, y, 41, "d:verriere" if alea.random() > .12 else "air")
    for x in (x0, x1):
        for z in range(32, 40):
            if (z - 30) % 4:
                for y in range(2, H1 - 2):
                    v.pose(x, y, z, "d:verriere" if y != 6 and alea.random() > .1 else BL if y == 6 else "air")
    for x in range(x0, x1 + 1, 4):
        v.boite(x, -2, 44, x, H1, 44, BL), v.pose(x, 0, 44, BET)
    for x in range(x0 - 1, x1 + 2):
        for z in range(42, 46):
            v.pose(x, H1 + 1, z, "smooth_stone" if z < 45 and x not in (x0 - 1, x1 + 1) else BL)
            v.pose(x, H1 + 2, z, "smooth_stone_slab[type=bottom]")
            v.pose(x, 0, z, CLAIR)
    for a in (22, 23, 24, 25, 26, 27):
        v.vide(a, 1, 41, a, 3, 41) if a not in (22, 27) else None
    for a in (23, 24, 25, 26):
        v.porte(a, 1, 41, "birch_door", "south", "left" if a % 2 else "right", a == 25), v.pose(a, 3, 41, "glass_pane")
    v.entree(24, 43), v.entree(26, 43, principale=False)
    # mosaïque du foyer, au-dessus de la passerelle : un soleil rond sur deux rangs de vagues
    for x in range(12, 38):
        for y in range(8, 12):
            d = math.hypot(x - 24.5, y - 10.6)
            e = "yellow_terracotta" if d < 2.4 else "blue_concrete" if y == 8 or y == 9 and math.sin(x * .95) > -.1 else BL
            v.pose(x, y, 30, e)
    # mezzanine du foyer (y 6) sur trois côtés et passerelle devant la cabine de projection ; deux escaliers
    mez = {(x, z) for x in range(x0 + 1, x1) for z in range(31, 41) if x <= 12 or x >= 37 or z <= 32}
    for x, z in mez:
        v.pose(x, 6, z, "d:parquet_clair")
    for s, a in ((1, 13), (-1, 36)):                                 # escaliers symétriques
        for i in range(6):
            for z in (33, 34):
                x = a + s * (5 - i)
                v.pose(x, 1 + i, z, "quartz_stairs[facing=%s]" % ("west" if s > 0 else "east"))
                for y in range(1, 1 + i):
                    v.pose(x, y, z, BL)
    esc = {(a + s * k, z) for s, a in ((1, 13), (-1, 36)) for k in range(0, 6) for z in (33, 34)}
    garde(v, mez - esc, 6, sauf={(a, z) for a in (13, 36) for z in (33, 34)})
    # ---- salle : gradins en pente douce vers la scène (nord), sièges, allée centrale et deux bas-côtés
    for z in range(12, 30):
        k = max(0, (z - 14) // 4)                                     # 0 près de la scène, 3 au fond
        for x in range(x0 + 4, x1 - 3):
            for y in range(1, k + 1):
                v.pose(x, y, z, "d:moquette_rouge" if y == k else BET)
            if z >= 15 and (z - 14) % 4 == 0 and k:
                pass
        if z in range(16, 29) and (z - 14) % 2 == 1:
            for x in range(x0 + 6, x1 - 5):
                if x not in (23, 24, 25, 26) and alea.random() < .9 and not (z > 26 and 20 <= x <= 29):
                    v.pose(x, k + 1, z, "d:fauteuil_spectacle%s[facing=north]" % ("_casse" if alea.random() < .14 else ""))
    # portes foyer - salle : deux doubles, au niveau du haut des gradins (marches dedans)
    for a in (22, 23, 26, 27):
        v.vide(a, 1, 30, a, 3, 30)
        v.porte(a, 1, 30, "dark_oak_door", "south", "left" if a in (22, 26) else "right", a == 23)
    for a in range(21, 29):                                          # sas en pente : du niveau du foyer au haut des gradins
        for i, z in enumerate((29, 28, 27)):
            for y in range(1, 5):
                v.pose(a, y, z, "air")
            for y in range(1, i + 1):
                v.pose(a, y, z, BET)
            v.pose(a, i + 1, z, "stone_brick_stairs[facing=north]")
    for a in range(23, 27):                                          # allée centrale : marches douces vers la scène
        for z in range(14, 27):
            k = max(0, (z - 14) // 4)
            kk = max(0, (z - 1 - 14) // 4)
            if k > kk:
                v.pose(a, k, z, "stone_brick_stairs[facing=south]")
    # ---- scène : plancher à 2, rideau, coulisses, cintres, loges
    for x in range(x0 + 6, x1 - 5):
        for z in range(4, 14):
            if z >= 11 and not 14 <= x <= 35:
                continue
            v.pose(x, 1, z, BET), v.pose(x, 2, z, "d:parquet_sombre")
            for y in range(3, H2 if z >= 11 else H3 + 1):
                if v.lire(x, y, z) > 1 and z == 11 and 14 <= x <= 35 and y < 11:
                    v.pose(x, y, z, "air")
    for x in range(14, 36):
        for z in (12, 13):
            v.pose(x, 1, z, BET), v.pose(x, 2, z, "d:parquet_sombre")
    for x in (14, 15, 16, 33, 34, 35):                               # rideau rouge ouvert, un pan décroché
        for y in range(3, 11 if x != 33 else 7):
            v.pose(x, y, 11, "red_wool")
    for y in (12, 15):
        for x in range(x0 + 6, x1 - 5, 1):
            for z in (5, 8):
                v.pose(x, y + 2, z, TREILLIS) if x % 1 == 0 and (z == 5 or x % 2) else None
    for x in (18, 24, 30):
        v.pose(x, 13, 8, "d:projecteur[facing=south,pose=plafond]") if v.lire(x, 14, 8) < 2 else v.pose(x, 13, 8, "d:lampe_suspendue[taille=grand]")
    for s, a in ((1, 14), (-1, 35)):                                  # marches de la salle à la scène
        for i in range(2):
            v.pose(a - s * 1, 1 + i, 14 - i, "stone_brick_stairs[facing=north]") if False else None
    for a in (17, 32):
        v.pose(a, 1, 15, "stone_brick_stairs[facing=north]"), v.pose(a, 2, 14, "stone_brick_stairs[facing=north]"), v.pose(a, 1, 14, BET)
        for y in (2, 3, 4):
            v.pose(a, y, 15, "air")
        for y in (3, 4):
            v.pose(a, y, 14, "air")
    # porte des artistes au nord, loges sous les coulisses
    v.porte(24, 3, 3, "acacia_door", "north"), v.entree(24, 1, "north", 1, False)
    for i in range(2):
        v.pose(24, 2 - i, 2 - i, "stone_brick_stairs[facing=south]") if i == 0 else v.pose(24, 1, 1, "stone_brick_stairs[facing=south]")
    v.pose(24, 1, 2, BET), v.pose(24, 0, 1, CLAIR), v.pose(24, 0, 0, CLAIR)
    v.notes["entrees"][-1]["p"] = [24, 1, 0]
    v.boite(x0 + 4, 7, 29, x1 - 4, 12, 29, BL)                        # doublage du fond de la salle : la mosaïque ne se voit que du foyer
    # cabine de projection : une boîte au fond de la salle, on y entre par la passerelle du foyer
    for x in range(20, 30):
        for z in range(27, 30):
            v.pose(x, 6, z, "d:parquet_sombre"), v.pose(x, 10, z, SOMBRE)
            for y in (7, 8, 9):
                bord = x in (20, 29) or z == 27
                v.pose(x, y, z, ("air" if z == 27 and y == 8 and x in (22, 23, 26, 27) else BL) if bord else "air")
    v.porte(24, 7, 30, "d:porte_motel", "south")
    for x, z, n, f in ((22, 28, "=d:projecteur", "north"), (22, 29, "etagere_archives", "north"), (26, 28, "l:t5_caisse_optiques", "north"), (28, 29, "etagere_archives_penchee", "north"), (28, 28, "cartons_eventres", "west")):
        objet(v, x, 7, z, n, f)
    # écran de cinéma au milieu de la scène, un coin déchiré ; derrière, la réserve des costumes
    for x in range(14, 36):
        for y in range(3, 12):
            bord = x in (14, 35) or y in (3, 11)
            dech = x + (11 - y) * 1.6 > 34 + (y % 3) and not bord
            v.pose(x, y, 7, SOMBRE if bord else "air" if dech or (x in (15, 16) and y < 6) else "smooth_quartz")
    for x in (15, 16):
        v.pose(x, 3, 7, "air")
    for x, z, n, f in ((13, 4, "etagere_vetements", "south"), (15, 4, "etagere_vetements_penchee", "south"), (17, 4, "portant_vetements", "south"), (20, 4, "l:t2_malle", "south"), (21, 4, "mannequin", "south"), (22, 5, "l:t4_cantine_officier", "south"),
                       (27, 4, "portant_vetements", "south"), (29, 4, "etagere_vetements", "south"), (32, 5, "etagere_vetements_tombee", "south"), (35, 4, "l:t6_brouilleur", "south"), (34, 6, "cartons_eventres", "north"), (30, 6, "l:t5_caisse_optiques", "north"),
                       (18, 10, "=d:auto_tamponneuse", "east"), (31, 10, "=d:cheval_carrousel", "west"), (20, 12, "l:t5_poste_commandement", "south"), (28, 12, "table_tactique", "south"), (29, 11, "chaise_bureau_renversee", "south"), (23, 9, "tableau_liege", "south")):
        objet(v, x, 3, z, n, f) if v.libre(x, 3, z) else None
    # ---- meubles et butin
    for x, y, z, n, f in ((10, 1, 35, "comptoir_accueil", "east"), (10, 1, 36, "comptoir_accueil", "east"), (10, 1, 37, "comptoir_accueil", "east"), (8, 1, 36, "chaise_bureau", "east"), (7, 1, 33, "portant_vetements", "east"), (7, 1, 38, "l:t5_caisse_medicale_onu", "east"),
                          (38, 1, 35, "=d:table_bistrot", "south"), (39, 1, 35, "=d:chaise_bistrot", "west"), (40, 1, 38, "=d:table_bistrot", "south"), (41, 1, 38, "=d:chaise_bistrot", "west"), (36, 1, 39, "l:t1_distributeur_snacks", "north"), (42, 1, 33, "l:t4_rations", "west"),
                          (18, 1, 38, "lit_hopital", "south"), (20, 1, 38, "lit_hopital", "south"), (22, 1, 38, "lit_hopital_renverse", "south"), (17, 1, 36, "l:t4_sac_infirmier", "south"), (29, 1, 38, "l:t5_bidons_eau_onu", "north"), (31, 1, 38, "l:t5_aide_humanitaire", "north"),
                          (8, 7, 32, "etagere_archives", "south"), (10, 7, 32, "etagere_archives_vide", "south"), (7, 7, 35, "bureau_travail", "east"), (8, 7, 35, "chaise_bureau", "west"), (7, 7, 38, "l:t4_caisse_radio", "east"), (10, 7, 39, "l:t5_poste_commandement", "north"),
                          (38, 7, 31, "bibliotheque", "south"), (39, 7, 31, "bibliotheque", "south"), (40, 7, 33, "bibliotheque_renversee", "south"), (41, 7, 31, "bibliotheque", "south"), (42, 7, 34, "bibliotheque", "west"), (42, 7, 35, "bibliotheque", "west"), (42, 7, 37, "bibliotheque", "west"),
                          (38, 7, 36, "table_cuisine", "south"), (39, 7, 37, "chaise_bois", "north"), (38, 7, 35, "chaise_bois_renversee", "south"), (38, 7, 39, "cartons_eventres", "south"), (40, 7, 39, "l:t6_valise_diplomatique", "north"),
                          (12, 1, 27, "l:t4_paquetage", "east"), (37, 1, 27, "l:t4_sac_marin", "west")):
        if v.dedans(x, y, z) and v.libre(x, y, z):
            objet(v, x, y, z, n, f)
    for x, z in ((12, 35), (24, 36), (37, 35)):
        v.pose(x, H1, z, "d:lustre_oriental" if False else "d:lampe_suspendue[taille=grand]")
    for z in (15, 20, 25):                                            # appliques des deux côtés de la salle, un lustre au milieu
        for x, f in ((x0 + 4, "east"), (x1 - 4, "west")):
            v.pose(x, 6, z, "d:projecteur[facing=%s,pose=mur]" % f)
    for z in (15, 23):
        v.boite(24, 9, z, 24, H2, z, "chain"), v.pose(24, 8, z, "d:lampe_suspendue[taille=grand]")
    v.pose(10, 5, 13, "d:lampe_urgence") if False else None
    # toit crevé au-dessus de la salle : la pluie entre, l'herbe pousse entre les fauteuils
    d = o.get("degats", 2)
    if d:
        trou_toit(v, 31, 22, 2.2 + .7 * d)
        verdure(v, 24, 0, 16, 39, 6, 28, .35)
    if d > 1:
        lierre(v, "east", .25)
    machines(v, x0, 1, 3, x1, H3, 41)
    eclairer(v)
    butin(v, (4, 6), 28)
    moins_t6(v, 1)


# chambres de 5 x 6 : la fenêtre en haut, la porte du couloir en bas à droite (4e case), la salle de bain à gauche de l'entrée
CHAMBRES = ["""
nLLn.
.LL.v
....v
|||..
Xl|.A
Xt&.a""", """
yny..
y.y.J
.....
|||.m
Xl|..
Xt&.x""", """
nLLn.
.LL..
J...W
|||..
Xl|.A
Xt&..""", """
n.1.5
yy...
..z.W
|||..
Xl|..
Xt&.2""", """
bb.k.
.c..3
.z...
|||.y
Xl|.y
Xt&..""", """
.LL.x
.LL..
.z..v
|||.v
Xl|..
Xt&.4"""]
SUITE = """
nLLn.J
.LL...
.....v
|||..v
Xl|...
Xt&..A"""


@batiment("radio_hotel", "immeuble", (52, 43, 27), niveau=4, zones=("radio",), cave=3, unique=True, note="hôtel de la place : hall, restaurant, quatre étages de chambres avec salle de bain et balcon, restaurant panoramique en haut et sa terrasse")
def radio_hotel(v, alea, o):
    b = Bat(v, "panneaux", 3, 4, mur="d:brique_claire", cadre="d:enduit_blanc", bas=BET, dedans="d:papier_peint_rayures", cloison="d:papier_peint_rayures", sol="d:moquette_rouge", carrele="d:carrelage_blanc", porte="birch_door", porte_int="d:porte_motel",
            dalle="smooth_stone_slab")
    leg = dict(LEGENDE, **{
        "X": "baignoire", "l": "lavabo_colonne + miroir_mural@1", "t": "toilettes|toilettes_sales", "L": "lit_double|lit_double|lit_defait", "y": "lit_simple", "n": "table_chevet", "A": "l:t2_armoire", "v": "meuble_tele", "J": "fauteuil_use", "m": "poubelle_bureau",
        "a": "l:t2_commode", "x": "l:t2_valises_anciennes|l:t1_valise_ouverte", "W": "chaise_bois_renversee", "1": "l:t4_paquetage", "2": "l:t5_cantine_onu", "3": "l:t4_caisse_radio", "4": "l:t4_sac_a_dos", "5": "l:t4_rations", "6": "l:t6_valise_diplomatique",
        "7": "l:t6_coffre_fort_grand", "8": "l:t5_bidons_eau_onu", "9": "l:t5_poste_observation", "0": "l:t5_sac_radio", "R": "comptoir_accueil>s", "S": "canape_use", "T": "table_cuisine|table_cuisine|table_cuisine|table_renversee", "j": "chaise_bois|chaise_bois|chaise_bois_renversee",
        "u": "cuisine_meuble_bas", "q": "cuisine_plaques + cuisine_hotte@1", "V": "l:t1_chariot_menage", "C": "l:t2_casier_vin", "Q": "tabouret_bar", "M": "comptoir_accueil>o", "Z": "table_basse", "E": "etagere_conserves", "N": "etagere_vetements", "g": "machine_a_laver",
        "Y": "chariot_linge", "B_": "", "U": "etagere_conserves_penchee", "r": "comptoir_accueil"})
    leg.pop("B_")
    # ---- rez-de-chaussée : cuisine, bureau, escalier, sanitaires, lingerie ; devant : restaurant, hall, bar
    t = Toile(46, 18).cadre().mur(1, 7, 44, 7).mur(12, 1, 12, 7).mur(21, 1, 21, 7).mur(26, 1, 26, 7).mur(35, 1, 35, 7)
    t.colle(1, 1, """
uuqquIuu.F.
...........
..uuuuuu..C
...........
F..........
EE.UU....FF""").colle(13, 1, """
K.bb..k7
...c....
........
5.....k.
......k.
EE...x..""").colle(27, 1, """
t|t|t|t|
.|.|.|.|
&|&|&|&|
........
........
l.l..l.l""").colle(36, 1, """
ggg.NN.NN
.........
.........
.Y.......
x....Y..V
x.x......""")
    t.colle(1, 8, """
..............
.jj.jj..jj.jj.
.TT.TT..TT.TT.
.jj.jj..jj.jj.
..............
.jj.jj..jj.jj.
.TT.TT..TT.TT.
.jj.jj..jj.jj.
p............p""").mur(15, 8, 15, 16, "i").met("_", (15, 11), (15, 12)).colle(16, 8, """
.................
.c..c...........4
RRRRRR.......SS..
.............ZZ..
..............J..
.................
.................
.p.............p.
.................""").colle(33, 8, """
............
.......QM..C
.SS....QM..C
.ZZ....QM..C
.SS.....M..u
.......QM..u
........M..F
.jTTj.......
..........p.""")
    t.met("d", (8, 7), (17, 7), (31, 7), (40, 7)).met("_", (22, 7), (23, 7), (24, 7), (25, 7)).met("D", (22, 17), (23, 17), (45, 4)).met("O", *[(x, 17) for x in range(2, 44) if x % 4 and x not in (21, 22, 23, 25)], *[(0, z) for z in (10, 11, 13, 14)], *[(45, z) for z in (10, 11, 13, 14)])
    t.met("h", (3, 0), (4, 0), (8, 0), (15, 0), (16, 0), (29, 0), (33, 0), (39, 0), (42, 0))
    n0 = b.etage(t.texte(), 0, 4, leg, soub=1, sols=[(1, 1, 11, 6, "d:carrelage_blanc", "d:carrelage_blanc"), (13, 1, 20, 6, "d:parquet_sombre"), (22, 1, 25, 7, "d:linoleum_gris", "d:enduit_blanc"), (27, 1, 34, 6, "d:carrelage_blanc", "d:carrelage_blanc"),
                                                     (36, 1, 44, 6, "d:linoleum_gris", "d:enduit_blanc"), (0, 8, 14, 17, "d:parquet_sombre", "d:lambris_blanc/d:papier_peint_rayures"), (15, 8, 45, 17, "d:carrelage_damier", "d:lambris_blanc/d:enduit_blanc")], casse=.12, plafond="d:plafond_dalles")
    N = [n0]
    ETA = [0] + [5 * k + 1 for k in range(1, 5)] + [26]
    # ---- étages : couloir de 2 au milieu, six chambres au nord, sept au sud (balcon), escalier, lingerie
    for k in range(1, 5):
        t = Toile(46, 18).cadre().mur(1, 7, 44, 7).mur(1, 10, 44, 10).mur(21, 1, 21, 7).mur(26, 1, 26, 7)
        ordre = [CHAMBRES[int(i)] for i in alea.permutation(6)] + [CHAMBRES[int(i)] for i in alea.permutation(6)]
        for i, x in enumerate((1, 7, 13, 27, 33)):
            t.colle(x, 1, ordre[i]).mur(x + 5, 1, x + 5, 7).met("d", (x + 3, 7)).met("o", (x + 1, 0), (x + 2, 0))
        t.colle(39, 1, SUITE).met("d", (42, 7)).met("o", (40, 0), (41, 0), (45, 2), (45, 5))
        t.colle(19, 1, ".N\n.N\n..\n..\nV.\n..").met("d", (19, 7))
        for i, x in enumerate((1, 7, 13, 19, 25, 31, 37)):
            t.colle(x, 11, "\n".join(ordre[5 + i].strip("\n").split("\n")[::-1])).mur(x + 5, 10, x + 5, 16).met("d", (x + 3, 10)).met("o", (x + 1, 17)).met("B", (x + 3, 17))
        t.colle(43, 11, "..\n.N\n.N\n..\nY.\nx.").met("d", (43, 10)).met("s", *[(x, z) for x in (22, 23, 24, 25) for z in (1, 2, 3)]).met("_", (22, 7), (23, 7), (24, 7), (25, 7)).met("o", (0, 8), (0, 9), (45, 8), (45, 9)).met("h", (23, 0), (24, 0))
        for x in range(4, 42, 6):                                     # devant la porte du balcon : rien
            if t.g[16][x] not in ".":
                t.g[16][x] = "."
        N.append(b.etage(t.texte(), ETA[k], 3, leg, bande="d:enduit_blanc", plafond="d:enduit_blanc", casse=.13, planches=.03, sols=[(22, 1, 25, 7, "d:linoleum_gris", "d:enduit_blanc")] + [(x, z0, x + 1, z1, "d:carrelage_blanc", "d:carrelage_blanc") for x in (1, 7, 13, 27, 33, 39) for z0, z1 in ((5, 6),)]
                          + [(x, 11, x + 1, 12, "d:carrelage_blanc", "d:carrelage_blanc") for x in (1, 7, 13, 19, 25, 31, 37)]))
    # ---- dernier niveau : restaurant panoramique en retrait, terrasse au sud
    t = Toile(46, 12).cadre().mur(1, 8, 14, 8).mur(14, 1, 14, 8).mur(21, 1, 21, 7).mur(26, 1, 26, 7)
    t.colle(1, 1, """
uuqquIuu.F..C
.............
..uuuuuu...8.
.............
EE.UU..EE....
.............
x............""").met("d", (14, 4)).met("s", *[(x, z) for x in (22, 23, 24, 25) for z in (1, 2, 3)]).met("_", (22, 7), (23, 7), (24, 7), (25, 7))
    t.colle(15, 1, """
SS..SS
.ZZ.J.
......
......
......
......
..rrr.""").colle(27, 1, """
.jj..jj...jj..jj..
.TT..TT...TT..TT..
.jj..jj...jj..jj..
..................
..................
.jj..jj...jj..jj..
.TT..TT...TT..TT..
..................
.jj..jj...jj..jj..
.TT..TT...TT..TT.0""").colle(1, 9, """
6.jj..jj..jj..jj..........
..TT..TT..TT..TT....9.....""")
    t.met("P", *[(x, 11) for x in range(1, 45) if x % 5 and x not in (22, 23)], *[(45, z) for z in range(1, 11) if z % 4], *[(0, z) for z in (9, 10)], *[(x, 0) for x in range(28, 44) if x % 5]).met("B", (22, 11), (23, 11)).met("h", (4, 0), (5, 0), (23, 0), (24, 0))
    n5 = b.etage(t.texte(), ETA[5], 3, leg, mur="d:enduit_blanc", bande="d:enduit_blanc", sol="d:parquet_clair", plafond="smooth_stone", casse=.16, sols=[(1, 1, 13, 7, "d:carrelage_blanc", "d:carrelage_blanc"), (22, 1, 25, 7, "d:linoleum_gris", "d:enduit_blanc")], entrees=False)
    X, Z = b.ox, b.oz
    # escalier unique, cage de 5 de profondeur ; il débouche dans le couloir
    for k in range(5):
        for x in range(22, 26):                                       # le plafond s'arrête au bord de l'escalier
            for z in (1, 2, 3) + ((4,) if x < 24 else ()):
                v.pose(X + x, ETA[k + 1] - 1, Z + z, "air")
        cage(v, X + 22, ETA[k], Z + 5, ETA[k + 1] - ETA[k], "north", 2, entree=1, bloc="stone_brick_stairs", palier="smooth_stone")
    b.tremie(n5, sauf={(22, 3), (23, 3)})
    # terrasse du haut
    ter = b.emprise(N[4]) - b.emprise(n5)
    for x, z in ter:
        v.pose(x, 26, z, CLAIR)
    garde(v, ter, 26)
    for x, z, n, f in ((8, 15, "table_renversee", "south"), (20, 15, "=d:table_bistrot", "south"), (21, 15, "=d:chaise_bistrot", "west"), (33, 15, "=d:table_bistrot", "south"), (34, 15, "=d:chaise_bistrot", "west"), (40, 15, "l:t5_mitrailleuse_trepied", "south"),
                       (42, 14, "l:t4_sacs_sable", "south"), (14, 15, "parasol", "south"), (28, 14, "transat", "south"), (30, 14, "transat", "south")):
        objet(v, X + x, 27, Z + z, n, f)
    # toit : gravier, édicule de l'escalier, antenne
    b.terrasse(n5, 31, "gravel", 0, mur="d:enduit_blanc")
    v.boite(X + 21, 31, Z + 1, X + 26, 33, Z + 6, "d:enduit_blanc"), v.boite(X + 21, 34, Z + 1, X + 26, 34, Z + 6, "smooth_stone_slab[type=bottom]")
    for y in range(35, 40):
        v.pose(X + 24, y, Z + 3, "u:lampadaire_mat")
    # ---- façade sud : bandeaux et balcons filants, séparations blanches ; nervures ; marquise de l'entrée
    for k in range(1, 5):
        y = ETA[k]
        for x in range(-1, 43):
            v.pose(X + x, y, Z + 19, "smooth_stone")
            if x % 6 == 0 and x or x == -1:
                v.boite(X + x, y + 1, Z + 19, X + x, y + 3, Z + 19, "d:enduit_blanc")
            else:
                v.pose(X + x, y + 1, Z + 19, "d:garde_corps[south=true]")
    for x in list(range(6, 43, 6)) + [-1, 46]:
        for zz in (Z + 18, Z - 1):
            v.boite(X + x, 5, zz, X + x, 25, zz, "d:enduit_blanc")
    for x in range(17, 29):
        for z in range(19, 23):
            if v.dedans(X + x, 5, Z + z):
                v.pose(X + x, 5, Z + z, SOMBRE if z == 22 or x in (17, 28) else "smooth_stone"), v.pose(X + x, 0, Z + z, CLAIR)
    for x in (17, 28):
        v.boite(X + x, -2, Z + 22, X + x, 4, Z + 22, "d:enduit_blanc")
    v.pose(X + 22, 4, Z + 20, "d:lampe_urgence")
    b.lampes([(6, 4), (17, 4), (40, 3), (30, 5), (7, 12), (22, 12), (38, 12)], 4)
    for k in range(1, 5):
        b.lampes([(10, 8), (23, 6), (36, 8)], ETA[k] + 3, eteintes=.6)
    b.lampes([(7, 4), (18, 5), (35, 4), (10, 9), (32, 8)], 29, "d:lampe_suspendue[taille=moyen]")
    b.user(1, 21, .05, "d:brique_claire", "d:enduit_terre") if False else None
    b.fondations(n0)
    d = o.get("degats", 1)
    if d:
        plancher_effondre(v, X + 31, Z + 11, X + 35, Z + 15, ETA[3], vers="east")
    if d > 1:
        mur_ouvert(v, X + 46, 10, Z + 12, "east", 5, 4)
    if d > 2:
        incendie(v, X, ETA[4], Z, X + 20, ETA[4] + 4, Z + 17, .6)
    eclairer(v, maxi=110)
    butin(v, (4, 6), 42)
    moins_t6(v, 1)
