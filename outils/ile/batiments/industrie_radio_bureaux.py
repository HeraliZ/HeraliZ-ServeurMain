"""Zone irradiée : bâtiment administratif de la centrale et laboratoire (salle à carte bleue)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _industrie import *  # noqa: F401,F403,E402
from _degats import incendie, mur_ouvert, plancher_effondre, trou_toit  # noqa: E402,F401
from _salles import porte_a_carte, salle  # noqa: E402

BET, SOMBRE, CLAIR = "d:beton_banche", "polished_deepslate", "d:beton_piste"
LEG_R = dict(LEGENDE, **{
    "1": "chaise_metal>o", "2": "l:t5_poste_commandement", "3": "l:t5_caisse_transmissions", "4": "l:t4_caisse_radio", "5": "l:t5_kit_decontamination", "6": "l:t5_caisse_nrbc", "7": "l:t4_cantine_officier",
    "8": "l:t4_caisse_medicale", "9": "l:t5_caisse_medicale_onu", "0": "l:t6_coffre_mural", "A": "armoire_combinaisons", "N": "combinaison_nrbc", "Q": "table_tactique", "R": "comptoir_accueil>s",
    "Z": "canape_use", "J": "fauteuil_use", "X": "l:t4_rations", "V": "l:t5_casier_gris_18", "?": "lit_camp_militaire", "!": "=d:radio_militaire", "u": "bibliotheque", "r": "l:t4_lit_picot", "S": "l:t3_sac_secours",
    "q": "l:t6_valise_diplomatique", "g": "l:t1_distributeur_snacks", "w": "l:t4_table_armurier", "T": "table_basse", "W": "bureau_renverse",
})


def atome(v, x, y, z, face="west", fond_="d:enduit_blanc", c1="yellow_terracotta", c2="d:enduit_bleu", c3="red_concrete", r=5):
    """Mosaïque : un atome (trois orbites et son noyau), sur un mur aveugle ; (x, y, z) : centre."""
    dx, dz = VEC[DROITE[face]]
    for i in range(-r - 1, r + 2):
        for j in range(-r - 1, r + 2):
            v.pose(x + dx * i, y + j, z + dz * i, fond_)
    for k, c in ((0, c1), (60, c2), (120, c1)):
        a = math.radians(k + 30)
        for t in range(0, 360, 4):
            p, q = r * math.cos(math.radians(t)), r * .38 * math.sin(math.radians(t))
            i, j = p * math.cos(a) - q * math.sin(a), p * math.sin(a) + q * math.cos(a)
            v.pose(x + dx * int(round(i)), y + int(round(j)), z + dz * int(round(i)), c)
    v.pose(x, y, z, c3)


@batiment("radio_administration", "industrie", (44, 26, 23), niveau=4, zones=("radio",), cave=3, unique=True, note="administration de la centrale : hall, salle de conférence, bureaux, cellule de crise des secours, direction")
def radio_administration(v, alea, o):
    b = Bat(v, "panneaux", 4, 4, mur="d:enduit_blanc_use", cadre="d:enduit_blanc_use", bas=BET, dedans="d:beton_peint_vert/d:enduit_blanc", cloison="d:beton_peint_vert/d:enduit_blanc", sol="d:linoleum_gris",
            carrele="d:carrelage_blanc", porte="birch_door", dalle="smooth_stone_slab")

    def base():
        t = Toile(36, 14).cadre()
        t.mur(12, 1, 12, 12).mur(23, 1, 23, 12).mur(17, 1, 17, 5, "|").mur(17, 5, 22, 5, "|")
        t.met("&", (18, 2), (20, 2), (22, 2)).met("|", (19, 1), (21, 1), (19, 2), (21, 2)).met("t", (18, 1), (20, 1), (22, 1)).met("l", (18, 4), (19, 4)).met("L", (22, 4)).met("d", (20, 5))
        for x in (1, 2, 4, 5, 7, 8, 10, 11, 24, 25, 27, 28, 30, 31, 33, 34):
            t.met("o", (x, 0), (x, 13))
        for x in (14, 15):
            t.met("h", (x, 0))
        return t

    def coin(t, txt):
        l = txt.strip("\n").split("\n")
        l.remove("...........")
        t.colle(24, 8, "\n".join(l))
    # ---- rez-de-chaussée
    t = base()
    t.met("d", (12, 8), (12, 9), (23, 6), (23, 10)).mur(24, 7, 34, 7).met("O", (14, 13), (15, 13), (20, 13), (21, 13)).met("D", (17, 13), (18, 13)).met("B", (16, 13), (19, 13)) if False else None
    t.met("d", (12, 8), (12, 9), (23, 6), (23, 10)).mur(24, 7, 34, 7).met("O", (13, 13), (14, 13), (15, 13), (20, 13), (21, 13), (22, 13)).met("B", (17, 13), (18, 13))
    t.colle(1, 1, """
u.........p
...11.1111.
M..11.1111.
M..11.1111.
M..11.1111.
...........
...........
M..11.1111.
M..11.1111.
M..11.1111.
...11.11C1.
f..........""".replace("C1", "11"))
    t.colle(13, 6, """
f.........
.p......c.
...RRRR...
...c..c...
n.........
n........n
n........n""".replace(".p......c.", ".........."))
    t.g[8][20], t.g[9][16], t.g[9][19] = ".", "c", "."
    t.colle(24, 1, """
V.bb..bb..X
..c....c...
...........
...........
k.K....vvVv""")
    coin(t, """
A.A.N..5.8.
...........
...........
.nnn...nnn.
...........
S.........x""")
    n0 = b.etage(t.texte(), 0, 4, LEG_R, soub=1, sols=[(18, 1, 22, 4, "d:carrelage_blanc", "d:carrelage_blanc"), (1, 1, 11, 12, "d:parquet_clair", "d:lambris_blanc/d:enduit_blanc")])
    # ---- premier : bureaux
    t = base()
    t.met("s", *[(x, z) for x in (13, 14, 15, 16) for z in (1, 2, 3)]).mur(1, 6, 11, 6).mur(24, 7, 34, 7).mur(6, 1, 6, 5).met("d", (12, 4), (12, 9), (23, 6), (23, 10), (6, 4))
    t.colle(1, 1, "k.bb.\n..c..\n.....\n.....\nK...p").colle(7, 1, "bb..k\nc....\n.....\n.....\ny..x.")
    t.colle(1, 7, """
k.k..K....p
...........
...........
.c..c...c..
bb.bb..bb..
...........""")
    t.colle(13, 7, "f........p\n..........\n..........\n..........\n.nn..nn...\n..........")
    t.colle(24, 1, """
EEEE.EEEE.x
...........
...........
..c........
.bb..EEEE..""")
    coin(t, """
k....K...ym
...........
...........
..c...c..C.
.bb..bb..bb
...........""")
    n1 = b.etage(t.texte(), 5, 3, LEG_R, bande="blue_concrete", sols=[(18, 1, 22, 4, "d:carrelage_blanc", "d:carrelage_blanc")])
    # ---- deuxième : cellule de crise des secours (lits de camp, radio, tables), service de dosimétrie
    t = base()
    t.met("s", *[(x, z) for x in (13, 14, 15, 16) for z in (1, 2, 3)]).mur(24, 7, 34, 7).met("d", (12, 4), (12, 9), (23, 6), (23, 10))
    t.colle(1, 1, """
?..?..?..?.
...........
...........
6..........
6..........
...........
QQ.QQ......
.c..c......
...........
..........3
...........
4..X.22...w""".replace("6..........\n6..........", "66.........\n..........."))
    t.colle(13, 7, "f........p\n..........\n..........\n.n........\n.n........\n.......J..")
    t.colle(24, 1, """
rr..rr..rr.
...........
...........
...........
9....8...5.""")
    coin(t, """
bb..bb..k.K
.c...c.....
...........
...........
...........
A.A.A..N.N.""")
    n2 = b.etage(t.texte(), 9, 3, LEG_R, bande="blue_concrete", sols=[(18, 1, 22, 4, "d:carrelage_blanc", "d:carrelage_blanc")])
    # ---- troisième : direction
    t = base()
    t.met("s", *[(x, z) for x in (13, 14, 15, 16) for z in (1, 2, 3)]).mur(1, 5, 11, 5).met("d", (12, 3), (12, 9), (23, 6), (23, 10), (5, 5)).mur(24, 7, 34, 7)
    t.colle(1, 1, "uuu.....k.q\n...........\n...........\n0....f.....")
    t.colle(1, 6, """
7..........
....ZZ...uu
..J........
....TT.....
...........
.....a..a..
.....bb...p""")
    t.g[11][6] = "a"
    t.colle(13, 7, "J.TT......\nJ........p\n..........\n.......c..\n.k....bb..\n..........")
    t.colle(24, 1, "k.k.bb..K.x\n.....c.....\n...........\n...........\n..EEEE.....")
    coin(t, """
.ccccccc...
.MMMMMMM..u
.MMMMMMM..u
.cccCccc...
...........
p.........f""")
    n3 = b.etage(t.texte(), 13, 3, LEG_R, bande="blue_concrete", plafond="smooth_stone", sol="d:parquet_sombre", sols=[(18, 1, 22, 4, "d:carrelage_blanc", "d:carrelage_blanc")])
    X, Z = b.ox, b.oz
    cage(v, X + 13, 0, Z + 5, 5, "north", 2, entree=1, bloc="stone_brick_stairs")
    cage(v, X + 13, 5, Z + 5, 4, "north", 2, entree=2, bloc="stone_brick_stairs"), cage(v, X + 13, 9, Z + 5, 4, "north", 2, entree=2, bloc="stone_brick_stairs")
    for n in (n1, n2, n3):
        b.tremie(n, sauf={(13, 3), (14, 3)})
    # ---- façades : nervures blanches, allèges de mosaïque bleue entre elles
    for (x, z), l in n0["coque"].items():
        for n, c, _ in l:
            if n in ("north", "south") and x % 3 == 0 and not (n == "south" and 13 <= x <= 22):
                for y in range(1, 18):
                    v.pose(X + x, y, Z + z + (1 if n == "south" else -1), "d:enduit_blanc")
                for y in (0, -1, -2):
                    v.pose(X + x, y, Z + z + (1 if n == "south" else -1), BET)
            if n in ("north", "south") and x % 3 and not (n == "south" and 13 <= x <= 22):
                for y in (6, 10, 14):
                    v.pose(X + x, y, Z + z, "blue_concrete")
    # milieu de la façade : grand vitrage sur trois étages, auvent du hall
    for x in range(13, 23):
        for y in range(6, 17):
            if y in (9, 13):
                v.pose(X + x, y, Z + 14, "d:enduit_blanc")
            elif x in (13, 22):
                v.pose(X + x, y, Z + 14, "d:enduit_blanc")
            else:
                v.pose(X + x, y, Z + 14, ""), v.pose(X + x, y, Z + 13, "d:verriere" if alea.random() > .13 else "air")
    for x in range(12, 24):
        for z in (15, 16, 17):
            v.pose(X + x, 5, Z + z, SOMBRE if z == 17 or x in (12, 23) else BET)
    for x in (12, 23):
        v.boite(X + x, -2, Z + 17, X + x, 4, Z + 17, "d:enduit_blanc")
    for x in range(12, 24):
        for z in (15, 16, 17, 18):
            if v.libre(X + x, 0, Z + z):
                v.pose(X + x, 0, Z + z, CLAIR)
    # pignon ouest : l'atome
    for y in range(6, 17):
        for z in range(-1, 15):
            if "glass" in v.nom_de(X, y, Z + z) or v.lire(X - 1, y, Z + z) == 0:
                pass
    atome(v, X - 1, 11, Z + 6, "west", "d:enduit_blanc")
    # toit
    b.terrasse(n3, 18, "gravel", 1, mur="d:enduit_blanc_use")
    v.boite(X + 14, 19, Z + 2, X + 19, 21, Z + 6, "d:enduit_blanc_use"), v.boite(X + 13, 22, Z + 1, X + 20, 22, Z + 7, "polished_deepslate_slab[type=bottom]")
    for a, c, p in ((0, 0, "no"), (1, 0, "ne"), (0, 1, "so"), (1, 1, "se")):
        v.pose(X + 26 + a, 19, Z + 5 + c, "d:grand_groupe_ventilation[partie=%s]" % p)
    for x in (6, 8):
        v.pose(X + x, 19, Z + 4, "d:antenne_parabolique[facing=south]")
    for y in range(19, 25):
        v.pose(X + 31, y, Z + 9, "u:lampadaire_mat")
    for l, y in (([(6, 4), (6, 9), (17, 8), (28, 3), (28, 9)], 4), ([(3, 3), (9, 3), (5, 9), (17, 8), (28, 3), (28, 9)], 8), ([(4, 4), (8, 8), (17, 8), (28, 3), (28, 9)], 12), ([(5, 3), (6, 9), (17, 8), (28, 3), (28, 9)], 16)):
        b.lampes(l, y)
    b.user(1, 18, .08, "d:enduit_blanc_use", "d:enduit_blanc")
    b.fondations(n0)
    v.pose(X + 16, 4, Z + 16, "d:lampe_urgence")
    d = o.get("degats", 0)
    if d:
        mur_ouvert(v, X + 36, 10, Z + 9, "east", 4 + d, 4)
    if d > 1:
        plancher_effondre(v, X + 25, Z + 8, X + 33, Z + 11, 9, vers="west")
    if d > 2:
        trou_toit(v, X + 29, Z + 8, 4)
    eclairer(v)
    butin(v, (4, 6), 38)
    moins_t6(v, 1)


LEG_L = dict(LEG_R, **{
    "P_": "", "a": "paillasse_labo", "A": "paillasse_labo_cassee", "m": "=d:microscope_labo", "f": "l:t6_frigo_labo", "F": "refrigerateur_ouvert", "1": "l:t6_caisse_labo", "2": "l:t6_capsule_echantillons",
    "3": "l:t5_caisse_nrbc", "4": "l:t6_fut_biologique", "5": "l:t5_kit_decontamination", "6": "l:t6_dewar_azote", "7": "l:t5_glaciere_vaccins", "8": "l:t6_caisson_plomb", "9": "l:t3_valise_scientifique",
    "0": "l:t6_coffre_fort_grand", "N": "combinaison_nrbc", "J": "armoire_combinaisons", "q": "=d:cuve_specimen[cassee=false]|=d:cuve_specimen[cassee=true]", "Q": "=d:cuve_specimen[cassee=true]",
    "g": "groupe_electrogene_polaire", "u": "armoire_pharmacie", "U": "douche", "X": "=d:fut_radioactif", "Y": "=d:fut_renverse", "r": "baie_serveurs_eteinte", "W": "l:t5_bloc_batteries",
    "V": "l:t5_caisse_medicale_onu", "S": "l:t5_armoire_armes", "T": "l:t6_caisse_scellee", "Z": "l:t5_caisse_optiques", "w": "l:t6_caisse_prototype", "R": "comptoir_accueil>s",
})
LEG_L.pop("P_")


@batiment("radio_labo", "industrie", (43, 20, 31), niveau=5, zones=("radio",), cave=3, unique=True,
          note="laboratoire de la centrale : sas de décontamination, chimie, cellules blindées à hublots jaunes, étage de mesure ; chambre forte des sources (salle à carte bleue)")
def radio_labo(v, alea, o):
    b = Bat(v, "panneaux", 4, 4, mur="light_gray_concrete", cadre=SOMBRE, bas=BET, dedans="d:carrelage_blanc/d:enduit_blanc", cloison="d:carrelage_blanc/d:enduit_blanc", sol="d:linoleum_vert", carrele="d:carrelage_vert",
            porte="acacia_door", porte_int="d:porte_atelier", hbas=2, dalle="polished_deepslate_slab")
    # 35 x 23 : aile ouest (sas, chimie), milieu (couloir, escalier), aile est (cellules blindées et chambre forte)
    t = Toile(35, 23).cadre()
    t.mur(13, 1, 13, 21).mur(18, 1, 18, 21).mur(1, 8, 13, 8).mur(1, 15, 13, 15)
    t.colle(14, 1, "....\n....\n....\n....\n....\n....\n....")
    t.met("d", (13, 5), (13, 11), (13, 18)).met("o", *[(x, 0) for x in (2, 3, 4, 6, 7, 8, 10, 11)], *[(0, z) for z in (2, 3, 4, 5, 10, 11, 12, 17, 18, 19, 20)], *[(x, 22) for x in (2, 3, 4, 8, 9, 10)]).met("D", (15, 22), (16, 22)).met("h", (15, 0), (16, 0))
    # chimie (nord-ouest), microscopie (milieu), sas de décontamination (sud-ouest)
    t.colle(1, 1, """
aa.Aa.aa..uu
............
............
...aa.aa....
...aa.Aa....
...........f
7..k.k...1..""".replace("Aa", "AA"))
    t.colle(1, 9, """
qq..Q.q.q.6
............
.c..c.......
aa.aa......x
............
9....2...ff.""".replace("qq..Q.q.q.6", "q..q..Q..q.6"))
    t.colle(1, 16, """
U|U|..J.J.N.
..........N.
..........N.
......nnn...
............
5..3v.vvVv..""".replace("5..3v.vvVv..", "5..33.vvVv.."))
    t.colle(14, 8, "....\n....\n....\n....\n....\n....\n....\n.RR.\n.c..\n....\n...p\n....\nn...\nn...")
    # aile est : couloir de service, quatre cellules, chambre forte
    t.met("d", (18, 10), (18, 19)).mur(18, 7, 34, 7).mur(19, 13, 34, 13)
    t.mur(23, 1, 23, 6).mur(28, 1, 28, 6)
    t.colle(19, 1, "4.X.\n....\n..q.\n....\n....\n....").colle(24, 1, "X.2.\n....\n.aa.\n....\n....\n....").colle(29, 1, "..Y.8\n.....\n.q...\n.....\n.....\n.....")
    t.met("e", (20, 7), (26, 7), (32, 7))
    t.colle(19, 8, """
...............
...............
...c....c......
..bb....bb....W
rr...rr...k.k.x""")
    # chambre forte (salle à carte bleue) : 19..33 x 14..21
    t.mur(19, 14, 20, 21).mur(20, 14, 20, 21)
    t.colle(21, 14, """
0.T.w.8.6.2..
.............
S............
............Z
S.....MM.....
......MM.....
.............
4..V..33.....""")
    txt = t.texte()
    n0 = b.etage(txt, 0, 4, LEG_L, soub=1, sols=[(1, 1, 12, 7, "d:carrelage_blanc"), (1, 16, 12, 21, "d:carrelage_vert", "d:carrelage_vert"), (21, 14, 33, 21, SOMBRE, BET), (19, 1, 33, 6, "d:tole_larmee", BET)])
    X, Z = b.ox, b.oz
    # la chambre forte : murs de béton doublés, porte étanche bleue vers le couloir
    for y in range(1, 5):
        for z in range(13, 23):
            for x in (18, 19, 20):
                if (x, z) != (18, 19):
                    v.pose(X + x, y, Z + z, BET)
        for x in range(18, 35):
            v.pose(X + x, y, Z + 13, BET)
    for y in (1, 2):                                                  # on n'entre que par la porte à carte
        v.pose(X + 18, y, Z + 19, BET)
    for y in range(1, 4):
        for z in (17, 18, 19):
            for x in (19, 20):
                v.pose(X + x, y, Z + z, "air")
        for z in (17, 18, 19):
            v.pose(X + 18, y, Z + z, "air")
    porte_a_carte(v, X + 19, 1, Z + 18, "water_door", "west")
    # cellules blindées : hublots de verre au plomb, éclairage jaune
    for a, w in ((21, (21, 22)), (26, (24, 25)), (31, (29, 30))):
        for x in w:
            for y in (2, 3):
                v.pose(X + x, y, Z + 7, "yellow_stained_glass")
        v.pose(X + a, 4, Z + 3, "d:lampe_urgence")
    # ---- étage : salle de mesure, bureaux, stockage ; ouvert sur une terrasse à l'est
    t = Toile(19, 23).cadre()
    t.mur(13, 1, 13, 21).mur(1, 8, 13, 8).mur(1, 15, 13, 15).met("d", (13, 4), (13, 11), (13, 18)).met("D", (18, 11), (18, 12))
    t.met("o", *[(x, 0) for x in (2, 3, 4, 6, 7, 8, 10, 11)], *[(0, z) for z in (2, 3, 4, 5, 10, 11, 12, 17, 18, 19, 20)], *[(x, 22) for x in (2, 3, 4, 8, 9, 10)], (15, 22), (16, 22), (18, 3), (18, 4), (18, 17), (18, 18))
    t.met("s", *[(x, z) for x in (14, 15, 16, 17) for z in (1, 2, 3)])
    t.colle(1, 1, "rr.rrr..rr.r\n............\n..cc..c.....\n..bb..bb....\n............\n............\nk.K....9...f".replace("..cc..c.....", "..c...c....."))
    t.colle(1, 9, "aa.AA.aa.u.u\n............\n............\n............\n............\n7...aa.aa..V")
    t.colle(1, 16, "EEEE.EE.EE.x\n............\n............\nEE.YY.MM....\n......MM..Z.\n.bbc........")
    t.colle(14, 16, "....\n....\n....\nn..p\nn...\n....")
    n1 = b.etage(t.texte(), 5, 3, dict(LEG_L, **{"E": "etagere_labo", "Y": "etagere_labo_penchee", "M": "etagere_labo_tombee"}), bande=SOMBRE, plafond="smooth_stone")
    cage(v, X + 14, 0, Z + 5, 5, "north", 2, bloc="stone_brick_stairs")
    b.tremie(n1, sauf={(14, 3), (15, 3)})
    # terrasse technique sur l'aile est : filtres, gaines
    est = b.emprise(n0) - b.emprise(n1)
    bord = couronne(b.emprise(n0))
    for x, z in est:
        v.pose(x, 5, z, "smooth_stone"), v.pose(x, 6, z, "d:tole_larmee_dalle[type=bottom]" if False else "")
        if (x, z) in bord:
            v.pose(x, 5, z, SOMBRE)
    garde(v, est, 5)
    for x, z in ((24, 3), (29, 3), (24, 9), (29, 9)):
        for a, c, p in ((0, 0, "no"), (1, 0, "ne"), (0, 1, "so"), (1, 1, "se")):
            v.pose(X + x + a, 6, Z + z + c, "d:grand_groupe_ventilation[partie=%s]" % p)
    for z in (3, 9):
        tuyau(v, [(X + 26, 6, Z + z), (X + 28, 6, Z + z)], "d:gaine_calorifugee")
        tuyau(v, [(X + 31, 6, Z + z), (X + 32, 6, Z + z)], "d:gaine_calorifugee")
    tuyau(v, [(X + 32, 6, Z + 3), (X + 32, 6, Z + 12)], "d:gaine_calorifugee")
    s = rond(X + 31, Z + 16, 1.5)
    for x, z in couronne(s):
        for y in range(6, 19):
            v.pose(x, y, z, "d:panneau_polaire_blanc" if y % 6 else "d:carlingue_grise")
    v.conteneur(X + 22, 6, Z + 20, "t5_poste_observation", "north"), v.meuble(X + 25, 6, Z + 20, "armoire_electrique", "north")
    # toit de l'aile haute
    b.terrasse(n1, 10, "gravel", 1, mur="light_gray_concrete")
    v.pose(X + 4, 11, Z + 4, "d:antenne_parabolique[facing=south]"), v.pose(X + 9, 11, Z + 16, "d:groupe_ventilation"), v.pose(X + 9, 11, Z + 17, "d:groupe_ventilation")
    # auvent, nervures
    for x in range(13, 19):
        for z in (24, 25):
            v.pose(X + x, 4, Z + z, "polished_deepslate_slab[type=top]"), v.pose(X + x, 0, Z + z, CLAIR)
    for z in range(-1, 24, 6):
        v.boite(X - 2, -2, Z + z, X - 2, 9, Z + z, BET)
    for x in (-1, 5, 12):
        for z in (-2, 24):
            v.boite(X + x, -2, Z + z, X + x, 9, Z + z, BET)
    b.lampes([(6, 4), (6, 11), (6, 18), (15, 9), (15, 14), (22, 10), (30, 10), (25, 17), (30, 17)], 4)
    b.lampes([(6, 4), (6, 11), (6, 18), (15, 9), (15, 17)], 8)
    v.pose(X + 21, 4, Z + 18, "d:lampe_urgence")
    v.pose(X + 20, 1, Z + 16, BET) if v.libre(X + 20, 1, Z + 16) else None
    salle(v, "Chambre forte des sources", (X + 21, 1, Z + 14, X + 33, 4, Z + 21))
    b.user(1, 11, .08, "light_gray_concrete", "light_gray_wool")
    b.fondations(n0)
    v.pose(X + 12, 1, Z + 25, "u:panneau_radiation[facing=south]") if v.dedans(X + 12, 1, Z + 25) and v.lire(X + 12, 0, Z + 25) > 1 else None
    eclairer(v)
    moins_t6(v, 9)                                                    # la passe commune en ajoute un : 17 en tout, dont 7 dans la chambre forte
