"""Église : nef à bas-côtés et fenêtres hautes, transept, chœur en abside, contreforts, clocher-porche à flèche d'ardoise. Des réfugiés y ont campé."""
import sys

sys.path.insert(0, __file__.rsplit("/", 1)[0])
from _ville import *  # noqa: E402,F401,F403

LEG = {
    "B": "banc_eglise", "J": "chaise_bois_renversee", "Y": "bougeoir", "A": "=quartz_pillar[axis=x] + =candle[candles=3,lit=false]@1", "m": "l:t1_matelas", "c": "lit_camp_militaire", "s_": "",
    "1": "l:t2_sac_randonnee", "2": "l:nourriture2_loot_nourriture_4", "3": "l:t2_trousse_secours", "4": "l:t2_coffre_bois", "5": "l:t2_armoire", "6": "l:t3_sac_secours", "7": "l:t2_caisse_lait",
    "8": "l:t1_cartons_demenagement", "k": "papiers_au_sol", "g": "=d:gravats[taille=moyen]", "p": "plante_morte", "f": "=stone_brick_wall", "u": "comptoir_accueil", "r": "bibliotheque", "q": "chaise_bois",
    "t": "table_cuisine", "e": "l:t1_fut_brule", "z": "=d:jonchee[taille=grand]",
}
LEG.pop("s_")
LEG["b"] = LEG.pop("B")
PLAN = """
          ##oo##
        ##......##
       #..........#
      o............o
      #.....AA.....#
      o..Y......Y..o
      #............#
##oo###............###oo##
#r.45..............m..m.1#
o....................m...o
o.tt..................k..o
#.qq................e..m.#
#.....................2..#
##oo##..%........%..##oo##
     #..............#
     o...bb....bb...o
     o..............o
     #..%bb....bb%..#
     #........k.....#
     o...bb....bb...o
     o......z.......o
     #..%bb....bb%..#
     #..............#
     o...bb....bb...o
     o..............o
     #..%.b....bb%..#
     #...b..........#
     o..........g...o
     o3...........u.o
     #f.%........%.8#
     ####+......+####
         #......#
         #......#
         #......#
         #......#
         #......#
         ###DD###
"""


@batiment("ville_eglise", "public", (34, 52, 48), niveau=2, zones=("tcherno", "valmont", "belcourt", "clairval"), cave=3, unique=False,
          note="église : clocher-porche à flèche, nef et bas-côtés, transept, abside ; campement de réfugiés")
def eglise(v, alea, o):
    b = Ville(v, o.get("palette", ("pierre_grise", "pierre_beige", "creme_gris")[int(alea.integers(3))]), 4, 4)
    P, ox, oz = b.P, b.ox, b.oz
    P["vitre"] = "light_gray_stained_glass_pane"
    P["porte"] = "d:porte_cloutee_sombre"
    P["poteau"] = P["mur"]
    pl = "\n".join(l.replace("s", ".") for l in PLAN.split("\n"))
    N = b.etage(pl, 0, 7, LEG, sol="smooth_stone", bas=1, bande=P["bas"], dedans="d:enduit_blanc", fenetre=(3, 6), casse=0.1, planches=0)
    X = lambda x: ox + x  # noqa: E731
    Z = lambda z: oz + z  # noqa: E731
    for (x, z), l in N["coque"].items():                              # vitraux : pied bleu, tête dorée
        n, c, (a, d) = l[0]
        if len(l) == 1 and c == "o":
            for y, q in ((3, "blue"), (6, "yellow")):
                if "glass" in v.nom_de(X(a), y, Z(d)):
                    v.pose(X(a), y, Z(d), q + "_stained_glass_pane")
    # damier du chœur
    v.boite(X(6), 0, Z(1), X(19), 0, Z(6), "c:damier_marbre")
    for z in range(1, 7):
        for x in range(26):
            if N["car"](x, z) == " ":
                pass
    # grande nef : murs hauts sur les arcades, fenêtres hautes
    for x in (8, 17):
        for z in range(7, 31):
            v.pose(X(x), 7, Z(z), P["cadre"])
            for y in range(8, 14):
                v.pose(X(x), y, Z(z), P["mur"])
            if z in range(14, 30) and N["car"](x, z) != "%":
                a, c = N["car"](x, z - 1) == "%", N["car"](x, z + 1) == "%"
                if a or c:
                    v.pose(X(x), 6, Z(z), avec(P["corniche"], facing="north" if a else "south", half="top"))
            if z in range(13, 30) and (z - 13) % 4 in (2, 3):
                for y in (10, 11, 12):
                    v.pose(X(x), y, Z(z), "light_gray_stained_glass_pane" if alea.random() > 0.15 else "air")
    v.boite(X(9), 8, Z(7), X(16), 13, Z(30), "air")
    # bas-côtés couverts d'un appentis
    for x0, pas, f in ((4, 1, "east"), (21, -1, "west")):
        for i in range(4):
            for z in range(14, 31):
                v.pose(X(x0 + pas * i), 8 + i, Z(z), avec(P["toit"], facing=f, half="bottom"))
                if i:
                    v.pose(X(x0 + pas * i), 7 + i, Z(z), "spruce_planks" if i > 0 and 6 <= x0 + pas * i <= 19 else P["mur"])
        for i in range(1, 4):                                         # petits triangles des bouts
            for y in range(8, 8 + i):
                for z in (30,):
                    v.pose(X(x0 + pas * i), y, Z(z), P["mur"])
    # transept et chœur : murs jusqu'à 13
    def rehausse(z0, z1, xs, y0, y1):
        for (x, z), l in N["coque"].items():
            if z0 <= z <= z1 and xs[0] <= x <= xs[1]:
                for y in range(y0, y1 + 1):
                    v.pose(X(x), y, Z(z), P["mur"])
        for x, z in N["coins"]:
            if z0 <= z <= z1 and xs[0] <= x <= xs[1]:
                for y in range(y0, y1 + 1):
                    v.pose(X(x), y, Z(z), P["angle"])
        for z in range(z0, z1 + 1):
            for x in range(xs[0], xs[1] + 1):
                if N["car"](x, z) not in " ":
                    dur = N["car"](x, z) in "#o"
                    for y in range(y0, y1 + 1):
                        v.pose(X(x), y, Z(z), "d:enduit_blanc" if dur else "air")
    rehausse(6, 14, (-1, 26), 8, 13)
    rehausse(-1, 6, (5, 20), 8, 11)
    v.boite(X(7), 8, Z(1), X(18), 11, Z(7), "air")
    v.boite(X(7), 8, Z(7), X(18), 13, Z(7), "air")
    for z in range(1, 7):                                            # murs du chœur retracés
        for x in range(26):
            if N["car"](x, z) in "#o":
                for y in range(8, 12):
                    v.pose(X(x), y, Z(z), "d:enduit_blanc")
    v.boite(X(7), 12, Z(6), X(18), 13, Z(6), P["mur"])
    # roses du transept
    for x, d in ((-1, -1), (26, 1)):
        for z, y in ((9, 9), (9, 10), (10, 9), (10, 10), (10, 11), (9, 11)):
            v.pose(X(x), y, Z(z), "yellow_stained_glass_pane" if y == 10 else "blue_stained_glass_pane")
            v.pose(X(x) - d, y, Z(z), "air")
    # plafonds de bois
    for z in range(7, 31):
        for x in range(9, 17):
            v.pose(X(x), 14, Z(z), "dark_oak_planks" if z % 4 == 1 else "spruce_planks")
    for z in range(8, 13):
        for x in range(1, 25):
            v.pose(X(x), 14, Z(z), "dark_oak_planks" if x % 4 == 0 else "spruce_planks")
    for z in range(1, 6):
        for x in range(7, 19):
            if N["car"](x, z) in ".AY":
                v.pose(X(x), 12, Z(z), "spruce_planks")
    # toits d'ardoise
    v.toit_pentes(X(8), Z(8), X(17), Z(30), 14, P["toit"], "z", None, debord=1, faitage=avec(P["toit_dalle"], type="bottom"))
    v.toit_pentes(X(-1), Z(7), X(26), Z(13), 14, P["toit"], "x", P["mur"], debord=1, faitage=P["toit_plein"])
    m = np.zeros((v.p, v.l), bool)
    for x, z in list(N["coque"]) + N["coins"] + [(x, z) for z in range(0, 7) for x in range(26) if N["car"](x, z) != " "]:
        if z <= 6 and 4 < x < 21:
            m[Z(z), X(x)] = True
    b.croupes(m, 12, 5, dessus=P["toit_plein"])
    # contreforts
    for z in (17, 21, 25, 29):
        for x, f in ((3, "east"), (22, "west")):
            b.colonne(X(x), Z(z), 0, 5, P["cadre"])
            v.pose(X(x), 6, Z(z), avec(P["corniche"], facing=f, half="bottom"))
    # clocher-porche
    X0, X1, Z0, Z1 = X(8), X(17), Z(30), Z(37)
    for y in range(8, 26):
        for x in range(X0, X1 + 1):
            for z in range(Z0, Z1 + 1):
                bord = x in (X0, X1) or z in (Z0, Z1)
                coin = x in (X0, X1) and z in (Z0, Z1)
                v.pose(x, y, z, (P["angle"] if coin else P["mur"]) if bord else "air")
    v.boite(X(10), 1, Z(30), X(15), 7, Z(30), "air")
    for y in (8, 17):
        v.boite(X0 + 1, y, Z0 + 1, X1 - 1, y, Z1 - 1, "spruce_planks")
    for y in (9, 17, 26):                                            # corniches du clocher
        for x in range(X0 - 1, X1 + 2):
            for z, f in ((Z0 - 1, "south"), (Z1 + 1, "north")):
                if v.libre(x, y, z):
                    v.pose(x, y, z, avec(P["corniche"], facing=f, half="top"))
        for z in range(Z0, Z1 + 1):
            for x, f in ((X0 - 1, "east"), (X1 + 1, "west")):
                if v.libre(x, y, z):
                    v.pose(x, y, z, avec(P["corniche"], facing=f, half="top"))
    for y in range(20, 25):                                          # baies des cloches
        for a in (X(11), X(12), X(13), X(14)):
            for z in (Z0, Z1):
                v.pose(a, y, z, "air" if y > 20 else P["cadre"])
        for z in range(Z0 + 2, Z1 - 1):
            for a in (X0, X1):
                v.pose(a, y, z, "air" if y > 20 else P["cadre"])
    for a, f in ((X(11), "west"), (X(14), "east")):
        for z in (Z0, Z1):
            v.pose(a, 24, z, avec(P["corniche"], facing=f, half="top"))
    v.pose(X(12), 25, Z(33), "spruce_planks")
    v.boite(X0 + 1, 25, Z0 + 3, X1 - 1, 25, Z0 + 3, "dark_oak_planks")
    v.pose(X(12), 24, Z0 + 3, "bell[attachment=ceiling,facing=east]")
    v.pose(X(13), 24, Z0 + 3, "bell[attachment=ceiling,facing=east]")
    # rosace au-dessus du portail
    for x in range(10, 16):
        for y in range(11, 16):
            if abs(x - 12.5) + abs(y - 13) <= 3:
                v.pose(X(x), y, Z1, ("yellow_stained_glass_pane", "red_stained_glass_pane", "blue_stained_glass_pane", "light_gray_stained_glass_pane")[int(abs(x - 12.5) + abs(y - 13))])
    # cadran d'horloge
    for x in range(11, 15):
        for y in (18, 19):
            pass
    k = np.zeros_like(m)
    k[Z0 - 1:Z1 + 2, X0 - 1:X1 + 2] = True
    y, reste = b.croupes(k, 26, 5, raide=True)
    v.pose(X(12), y, Z(33), P["toit_plein"])
    v.pose(X(13), y, Z(33), P["toit_plein"])
    v.pose(X(12), y, Z(34), P["toit_plein"])
    v.pose(X(13), y, Z(34), P["toit_plein"])
    v.boite(X(12), y + 1, Z(33), X(12), y + 3, Z(33), "stone_brick_wall")
    v.pose(X(12), y + 4, Z(33), "lightning_rod[facing=up]")
    # portail et parvis
    for x in (10, 11, 14, 15):
        b.colonne(X(x), Z1 + 1, 0, 4, P["cadre"])
    v.boite(X(10), 5, Z1 + 1, X(15), 5, Z1 + 1, P["cadre"])
    for x, f in ((10, "east"), (11, "east"), (14, "west"), (15, "west")):
        v.pose(X(x), 6, Z1 + 1, avec(P["corniche"], facing=f, half="bottom"))
    v.boite(X(12), 6, Z1 + 1, X(13), 6, Z1 + 1, P["cadre"])
    v.boite(X(8), 0, Z1 + 1, X(17), 0, Z1 + 3, "smooth_stone")
    for x in (10, 15):
        v.pose(X(x), 3, Z1 + 2, "d:lanterne_fer[facing=south,pose=mur]")
    # escalier du clocher (échelle derrière la porte : accès au beffroi)
    for y in range(1, 20):
        v.pose(X(10), y, Z(31), "ladder[facing=south]")
        if y > 7:
            v.pose(X(10), y, Z(30), P["mur"])
    v.pose(X(10), 8, Z(31), "ladder[facing=south]")
    v.pose(X(10), 17, Z(31), "ladder[facing=south]")
    v.conteneur(X(14), 18, Z(35), "t3_ratelier_chasse", "west")
    v.conteneur(X(14), 18, Z(33), "t2_sac_randonnee", "west")
    v.meuble(X(12), 18, Z(35), "lit_simple", "north") if v.libre(X(12), 18, Z(35)) else None
    for z in (10, 18, 26):
        v.pose(X(12), 13, Z(z), "c:lustre[lit=%s]" % ("true" if z != 18 else "false"))
    b.chainage(N, 2, 7)
    b.fondations(N)
    b.user(1, 13, 0.06)
    v.entree(X(12), Z1 + 3, "south", 1)
    b.finir(total=16, niveau=2)
