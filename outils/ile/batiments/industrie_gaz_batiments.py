"""Raffinerie de Gaz : bureaux, vestiaires et réfectoire, atelier, station de pompage, poste de garde."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _industrie import *  # noqa: F401,F403,E402
from industrie_gaz_unites import charpente  # noqa: E402
from _degats import enlever, incendie, lierre, mur_ouvert, plancher_effondre, trou_toit  # noqa: E402,F401

JAUNE = "yellow_terracotta"
MED = {"1": "armoire_pharmacie", "2": "l:soins2_loot_medical_3", "3": "l:t3_trousse_soins", "4": "lit_hopital", "5": "paravent_hopital"}


def bande_jaune(v, b, n, y):
    for x, z in couronne(b.emprise(n)):
        v.pose(x, y, z, JAUNE)


@batiment("gaz_bureaux", "industrie", (34, 20, 20), niveau=2, zones=("gaz",), cave=3, unique=True, note="bureaux de la raffinerie : hall, réunion, infirmerie, archives, étages de bureaux, direction, terrasse")
def gaz_bureaux(v, alea, o):
    b = Bat(v, "usine", 3, 3, mur="light_gray_concrete", use="light_gray_wool", bas="d:beton_banche", cadre="polished_deepslate", dalle="polished_deepslate_slab", dedans="lapis_block/d:enduit_blanc",
            cloison="lapis_block/d:enduit_blanc", sol="d:linoleum_gris", porte="birch_door", porte_int="d:porte_motel", carrele="d:carrelage_blanc")
    leg = dict(LEGENDE, **MED, **{"6": "canape_use", "7": "l:t4_cantine_officier", "8": "l:t3_valise_scientifique", "9": "l:t1_distributeur_snacks", "0": "l:t2_malle", "A": "fauteuil_use"})
    rdc = """
##oo##oo###hh######oo##oo###
#.cccccc.+....|t|t+1.4.4.4k#
#.MMMMMM.+....|&|&+2.4.4.4.#
#.cccccc.+....|...+........#
#k......p+....|l.L+3.....bb#
#+++d+++++....|+d++......c.#
#k.K....y+........d........o
#........d........+++++++++#
#........i...cc...+EEEEEE.m#
#c..c..c.ifp.RRRR.d........#
#bb.bb.bb+........+.xzEEEE.#
##oo##oo##OO#DD#OO##oo##oo##"""
    un = """
##o##oo####hh######oo##oo###
#bb.+.bb.+ssss|t|t+x.EEEE.k#
#c..+.c..+ssss|&|&+......c.#
#...+....+ssss|...+k....bb.#
#k..+k..K+....|l.L+K......p#
#+d+++d+++....|+d+++++d++++#
o........_........_........o
#++d++++++........+++++d++++
#k.....CK+n......f+k......K#
#c..c..c.+n.......+.c..c..y#
#bb.bb.bb+..p..9..+bb.bb..m#
##oo##oo###OO##OO###oo##oo##"""
    deux = """
##oo##oo###hh######
#k.bb..EE+ssss|t|t#
#...c....+ssss|&|&#
#........+ssss|...#
#K.x...p.+....|l.L#
#+++d+++++....|+d+#
o........_........D
#++++d++++........#
#k.a...66+.cccc...#
#7..bb..A+.MMMM.p.#
#0..c...8+.cccc...#
##OO##OO###OO##OO##"""
    n0 = b.etage(rdc, 0, 4, leg, soub=1, sols=[(15, 1, 17, 4, "d:carrelage_blanc", "d:carrelage_blanc"), (19, 1, 26, 6, "d:linoleum_vert", "d:carrelage_blanc/d:enduit_blanc"), (1, 1, 8, 4, "d:moquette_grise")])
    n1 = b.etage(un, 5, 3, leg, bande="polished_deepslate", sol="d:moquette_grise", sols=[(15, 1, 17, 4, "d:carrelage_blanc", "d:carrelage_blanc")])
    n2 = b.etage(deux, 9, 3, leg, bande="polished_deepslate", plafond="smooth_stone", sol="d:moquette_grise", sols=[(15, 1, 17, 4, "d:carrelage_blanc", "d:carrelage_blanc"), (1, 7, 8, 10, "d:parquet_sombre")])
    X, Z = b.ox, b.oz
    cage(v, X + 10, 0, Z + 5, 5, "north", 2, entree=1)
    cage(v, X + 10, 5, Z + 5, 4, "north", 2, entree=2)
    b.tremie(n1, sauf={(10, 3), (11, 3)})
    b.tremie(n2, sauf={(10, 3), (11, 3)})
    # terrasse de la direction, au-dessus de l'aile est
    t = b.emprise(n1) - b.emprise(n2)
    for x, z in t:
        v.pose(x, 9, z, "d:beton_piste")
    garde(v, t, 9)
    v.meuble(X + 22, 10, Z + 6, "table_renversee", "south")
    v.meuble(X + 24, 10, Z + 3, "plante_morte", "south")
    v.pose(X + 21, 10, Z + 9, "d:chaise_metal[facing=north]"), v.pose(X + 25, 10, Z + 8, "d:chaise_metal[facing=west]")
    # toit
    b.terrasse(n2, 14, "gravel", 1)
    bande_jaune(v, b, n2, 14)
    for a, c, p in ((0, 0, "no"), (1, 0, "ne"), (0, 1, "so"), (1, 1, "se")):
        v.pose(X + 4 + a, 15, Z + 4 + c, "d:grand_groupe_ventilation[partie=%s]" % p)
    v.pose(X + 14, 15, Z + 8, "d:antenne_parabolique[facing=south]")
    tuyau(v, [(X + 6, 15, Z + 4), (X + 12, 15, Z + 4), (X + 12, 15, Z + 2)], "d:gaine_calorifugee")
    # poteaux de façade et auvent d'entrée
    b.pilastres(n0, 1, 4, 5, "d:beton_banche", dec=4) if False else None
    for x in (-1, 4, 9, 18, 23, 28):
        for z, f in ((12, "south"), (-1, "north")):
            q = Z + z + (1 if f == "south" else -1)
            for y in range(1, 9 if x > 18 else 14):
                if v.dedans(X + x, y, q):
                    v.pose(X + x, y, q, "d:beton_banche")
    for x in range(10, 18):
        for z in range(13, 16):
            v.pose(X + x, 5, Z + z, "polished_deepslate" if z == 15 or x in (10, 17) else "d:beton_banche")
    for x in (10, 17):
        v.boite(X + x, 1, Z + 15, X + x, 4, Z + 15, "d:beton_banche")
        v.boite(X + x, -2, Z + 15, X + x, 0, Z + 15, "d:beton_banche")
    for x in range(10, 18):
        for z in (13, 14, 15):
            v.pose(X + x, 0, Z + z, "d:beton_piste") if v.libre(X + x, 0, Z + z) else None
    v.pose(X + 13, 4, Z + 14, "d:lampe_urgence")
    b.lampes([(4, 3), (22, 3), (4, 8), (13, 7), (22, 7)], 4)
    b.lampes([(2, 3), (6, 3), (5, 6), (13, 6), (22, 6), (4, 9), (13, 9), (22, 9), (22, 3)], 8)
    b.lampes([(4, 3), (5, 6), (13, 6), (4, 9), (12, 9)], 12)
    b.user(1, 13, .07)
    b.fondations(n0)
    v.entree(X + 19, Z + 6, "east", 10, False) if False else None
    d = o.get("degats", 0)
    if d:
        mur_ouvert(v, X + 28, 6, Z + 9, "east", 4 + d, 4)
    if d > 1:
        plancher_effondre(v, X + 20, Z + 8, X + 26, Z + 10, 5, vers="west")
    if d > 2:
        incendie(v, X, 9, Z, X + 9, 13, Z + 11, .5)
    eclairer(v)
    butin(v, (1, 3), 18)


@batiment("gaz_vestiaires", "industrie", (42, 14, 24), niveau=2, zones=("gaz",), cave=3, unique=True, note="vestiaires, douches et réfectoire des ouvriers : brique, toit de tôle à deux pentes")
def gaz_vestiaires(v, alea, o):
    b = Bat(v, "brique", 3, 3, cadre="smooth_stone", dedans="d:carrelage_vert/d:enduit_blanc", cloison="d:carrelage_vert/d:enduit_blanc", sol="d:linoleum_gris", carrele="d:carrelage_blanc", hbas=2,
            porte_int="d:porte_atelier", porte_ser="d:porte_chambre_froide", porte="birch_door")
    leg = dict(LEGENDE, **{"1": "l:t2_congelateur_coffre", "2": "l:t2_etagere_conserves", "3": "l:nourriture2_loot_nourriture_4", "4": "etagere_archives_vide", "5": "l:t1_chariot_menage", "6": "l:t3_tenue_feu",
                            "7": "l:t2_sac_sport", "8": "l:t1_tas_vetements", "9": "combinaison_nrbc", "0": "cuisine_plaques + cuisine_hotte@1", "A": "l:t1_frigo_boissons", "Z": "l:t3_caisse_securite_civile"})
    # ouest : deux vestiaires, douches ; au sud d'eux, le couloir ; est : cuisine, chambre froide, réfectoire
    plan = """
##hh##hh##hhh##hh#hh####hh##hh##hh##
#vvvvvv.|U|U|U+vVv.vv+2.00qu.I|11.4#
#......v|.....+......+u.......|...4#
#nnn..8.d.....+.nn.7.+u.uuu...e....#
#......V|t|t|t+......+.......F|3.2.#
#vv.vvv.|&|&|&+vv.vvv++++_++++++++++
#.......|.....+......+.............#
#.nn.nn.d..l.L+.nn...+..RRRRR..A.g.#
#.......+++++++......+.............#
#v6vV.vvvX+t|t+v9v.Vv+.jj.jj.jj.jj.#
#++++d++++|&|&++++d+++.TT.TT.TT.TT.o
D...........p........d.jj.jj.jj.jJ.o
#5......z............d.............#
##########DD##########.jj.jj.jj.jj.#
                     #.TT.TT.TT.TT.o
                     #.jj.Jj.jj.jj.o
                     ##oo##DD###oo##"""
    n = b.etage(plan, 0, 4, leg, soub=1, sols=[(8, 1, 13, 5, "d:carrelage_vert", "d:carrelage_blanc"), (8, 6, 13, 7, "d:carrelage_vert"), (22, 1, 34, 4, "d:carrelage_blanc", "d:carrelage_blanc"),
                                              (22, 6, 34, 15, "d:carrelage_damier", "d:lambris_blanc/d:enduit_blanc")])
    X, Z = b.ox, b.oz
    ouest = rect(X, Z, X + 20, Z + 13) | rect(X + 21, Z, X + 35, Z + 4)
    for x, z in b.emprise(n):
        if (x, z) in couronne(b.emprise(n)):
            v.pose(x, 5, z, "gray_terracotta")
        elif (x, z) in ouest:
            v.pose(x, 5, z, "d:plafond_dalles")
        elif v.lire(x, 5, z) == 0:
            v.pose(x, 5, z, "air")
    for x in range(X + 21, X + 36):
        v.pose(x, 5, Z + 5, "d:enduit_blanc")
    for z in range(Z + 5, Z + 14):
        v.pose(X + 21, 5, z, "d:enduit_blanc")
    toit_doux(v, X - 1, Z - 1, X + 21, Z + 14, 6, "d:tole_grise_dalle", "d:tole_grise", "x", 1, "gray_terracotta", comble="")
    # aile du réfectoire : faîtage nord-sud, pignon vitré au sud ; combles ouverts sur la salle
    for z in range(Z + 5, Z + 16):
        for x in range(X + 22, X + 35):
            for y in range(6, 11):
                if v.lire(x, y, z) != 1:
                    v.pose(x, y, z, "")
    toit_doux(v, X + 20, Z - 1, X + 36, Z + 17, 6, "d:tole_grise_dalle", "d:tole_grise", "z", 1, "gray_terracotta", comble="air")
    for z in range(Z - 1, Z + 5):                                    # comble perdu au-dessus de la cuisine
        for x in range(X + 21, X + 36):
            for y in range(6, 10):
                if v.lire(x, y, z) == 1:
                    v.pose(x, y, z, "")
    for y in range(6, 11):
        for x in range(X + 21, X + 36):
            if v.lire(x, y, Z + 5) == 1:
                v.pose(x, y, Z + 5, "d:enduit_blanc")
    for x in range(X + 26, X + 31):
        for y in (6, 7):
            v.pose(x, y, Z + 17, ""), v.pose(x, y, Z + 16, "glass_pane")
    for j, l in enumerate(n["g"]):                                   # doublage blanc de la salle jusque sous le toit
        for i, c in enumerate(l):
            if j >= 5 and i >= 21 and c in EXT:
                for y in range(5, 11):
                    if v.lire(X + i, y, Z + j) == 1 and not (j == 16 and 26 <= i <= 30 and y in (6, 7)):
                        v.pose(X + i, y, Z + j, "d:enduit_blanc")
    for z in (Z + 9, Z + 13):
        ferme(v, "x", z, X + 22, X + 34, 5, "d:panneau_polaire_gris_mur")
    # cheminée d'extraction de la cuisine, gaines
    v.boite(X + 25, 6, Z + 2, X + 25, 12, Z + 2, "d:gaine_calorifugee")
    v.pose(X + 25, 13, Z + 2, "d:groupe_ventilation")
    for x in (10, 11):
        v.pose(X + x, 5, Z + 15, "polished_deepslate_slab[type=bottom]"), v.pose(X + x, 5, Z + 16, "polished_deepslate_slab[type=bottom]")
    for x in (9, 12):
        for z in (15, 16):
            v.pose(X + x, 5, Z + z, "polished_deepslate_slab[type=bottom]")
        v.boite(X + x, 1, Z + 16, X + x, 4, Z + 16, "polished_deepslate_wall")
    b.lampes([(3, 4), (4, 7), (11, 2), (11, 6), (17, 3), (17, 7), (4, 12), (11, 12), (17, 12), (25, 3), (33, 3)], 4)
    b.lampes([(25, 9), (31, 9), (25, 13), (31, 13)], 4, "d:lampe_suspendue[taille=grand]")
    b.user(1, 9, .10)
    b.fondations(n)
    d = o.get("degats", 0)
    if d:
        trou_toit(v, X + 28, Z + 11, 1.5 + d)
    if d > 1:
        mur_ouvert(v, X - 1, 1, Z + 6, "west", 4, 3)
    if d > 2:
        incendie(v, X + 21, 0, Z - 1, X + 36, 8, Z + 5, .7)
    eclairer(v)
    butin(v, (1, 3), 15)


@batiment("gaz_garde", "industrie", (26, 11, 17), niveau=3, zones=("gaz",), cave=3, unique=True, note="poste de garde : loge, vestiaire, auvent au-dessus de la voie (8 de large, nord-sud) et barrière levante")
def gaz_garde(v, alea, o):
    b = Bat(v, "usine", 2, 4, cadre="polished_deepslate", dedans="lapis_block/d:enduit_blanc", cloison="lapis_block/d:enduit_blanc", sol="d:linoleum_gris", carrele="d:carrelage_blanc")
    leg = dict(LEGENDE, **{"1": "l:t3_casier_police", "2": "l:t3_sac_tactique", "3": "lit_simple", "4": "l:t3_extincteurs", "5": "ecran_controle", "6": "l:t3_mallette_radar", "7": "bureau_metal>e + ecran_controle@1>e",
                            "8": "l:t3_trousse_soins"})
    plan = """
##oo#hh##
#1.3k|t.#
#1.3.|.l#
#2...++&#
#+d++...#
#......7O
#n.....7O
#n....c.O
#4.....7O
#p.6...7O
##OO#D###"""
    n = b.etage(plan, 0, 3, leg, soub=1, plafond="smooth_stone", sols=[(6, 1, 7, 2, "d:carrelage_blanc", "d:carrelage_blanc")])
    X, Z = b.ox, b.oz
    # toit commun à la loge et à la voie, porté par quatre poteaux
    for x in range(0, 25):
        for z in range(2, 16):
            bord = x in (0, 24) or z in (2, 15)
            v.pose(x, 5, z, JAUNE if bord else "smooth_stone")
            v.pose(x, 6, z, "polished_deepslate_slab[type=bottom]" if bord else "gravel" if False else "d:beton_banche_dalle[type=bottom]")
    for x, z in couronne(b.emprise(n)):
        v.pose(x, 4, z, "polished_deepslate") if v.dedans(x, 4, z) else None
    for z in (4, 13):
        v.boite(23, 1, z, 23, 4, z, "d:beton_banche"), v.boite(23, -2, z, 23, 0, z, "d:beton_banche")
        v.boite(13, 1, z, 13, 4, z, "d:beton_banche"), v.boite(13, -2, z, 13, 0, z, "d:beton_banche")
    # îlot, guérite des entrants, barrières
    for z in range(4, 14):
        v.pose(12, 0, z, "d:beton_piste"), v.pose(13, 0, z, "d:beton_piste"), v.pose(23, 0, z, "d:beton_piste")
    v.pose(13, 1, 9, "polished_deepslate"), v.pose(13, 2, 9, "d:marquage_jaune")
    for k, x in enumerate(range(14, 18)):                            # bras levé à moitié tordu
        v.pose(x, 2 + (k + 1) // 2, 9, "d:garde_corps[south=true]") if False else None
    for x, f in ((15, "south"), (17, "south"), (20, "south")):
        v.pose(x, 1, 10 if x != 20 else 6, "d:barrage_routier[facing=%s]" % f)
    v.conteneur(19, 1, 12, "t3_herse_cloutee", "south")
    v.pose(24, 1, 8, "d:panneau_danger[facing=south]") if False else None
    for x, z in ((16, 9), (20, 9)):
        v.pose(x, 4, z, "d:lampe_urgence")
    b.lampes([(3, 2), (4, 7)], 3)
    b.user(1, 4, .07)
    b.fondations(n)
    v.entree(18, 15, "south", principale=False)
    for x in range(14, 23):
        for z in range(3, 15):
            if v.lire(x, 0, z) == 0:
                v.pose(x, 0, z, "black_wool")
    eclairer(v)
    butin(v, (2, 3), 7)


@batiment("gaz_pompage", "industrie", (31, 17, 22), niveau=3, zones=("gaz",), cave=6, unique=True, note="station de pompage : voûte de béton, quatre groupes de pompes dans la fosse, passerelle et pupitre, collecteurs dehors")
def gaz_pompage(v, alea, o):
    x0, x1, z0, z1 = 3, 27, 4, 16
    # fosse des pompes : plancher à -3
    v.piece(x0, -4, z0, x1, 1, z1, mur="d:beton_banche", sol="d:beton_piste")
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            if x in (x0, x1) or z in (z0, z1):
                for y in range(-5, 6):
                    v.pose(x, y, z, "d:beton_banche" if y < 2 else "gray_terracotta")
            else:
                for y in range(1, 6):
                    v.pose(x, y, z, "air")
    # voûte : arc est-ouest continu, nervures dehors tous les 6 blocs
    R = (z1 - z0) / 2
    zc = (z0 + z1) / 2
    prof = {}
    for z in range(z0 - 1, z1 + 2):
        d = abs(z - zc)
        prof[z] = 5 + (math.sqrt(max(0, (R + 1.2) ** 2 - d * d)) - 1.2) * 0.86
    for x in range(x0, x1 + 1):
        for z in range(z0 - 1, z1 + 2):
            h = prof[z]
            yy, demi = int(h), h - int(h) >= .5
            bout = x in (x0, x1)
            if z0 <= z <= z1:
                for y in range(5, yy):
                    v.pose(x, y, z, ("gray_terracotta" if bout else "air") if (z not in (z0, z1)) else "d:beton_banche")
                v.pose(x, yy, z, "d:beton_banche")
                if abs(prof.get(z + 1, 0) - h) > 1.4 or abs(prof.get(z - 1, 0) - h) > 1.4:
                    v.pose(x, yy - 1, z, "d:beton_banche")
            v.pose(x, yy + 1, z, "d:beton_banche_dalle[type=bottom]" if demi else "") if z0 <= z <= z1 else None
            if x % 6 == 3 and z0 <= z <= z1:
                v.pose(x, yy + 1, z, "polished_deepslate")
    for x in range(x0, x1 + 1):
        v.pose(x, 5, z0 - 1, "d:beton_banche_dalle[type=top]"), v.pose(x, 5, z1 + 1, "d:beton_banche_dalle[type=top]")
    # contreforts, baies
    for x in range(x0, x1 + 1, 6):
        for z in (z0 - 1, z1 + 1):
            v.boite(x, -2, z, x, 5, z, "polished_deepslate")
    for x in range(x0 + 1, x1):
        if (x - x0) % 6 in (2, 3, 4):
            for z in (z0, z1):
                for y in (3, 4):
                    if not (z == z1 and 13 <= x <= 17):
                        v.pose(x, y, z, "glass_pane" if alea.random() > .1 else "air")
    for x in (x0, x1):                                                # pignons : grande baie en demi-lune
        for z in range(int(zc) - 3, int(zc) + 4):
            for y in range(6, int(prof[z]) - 1):
                v.pose(x, y, z, "glass_pane" if alea.random() > .08 else "air")
    # galerie à hauteur du sol, au sud et à l'ouest ; escalier vers la fosse
    gal = rect(x0 + 1, z1 - 3, x1 - 1, z1 - 1) | rect(x0 + 1, z0 + 1, x0 + 3, z1 - 1)
    for x, z in gal:
        v.pose(x, 0, z, "d:tole_larmee")
    bord = [(x, z1 - 4) for x in range(x0 + 4, x1)] + [(x0 + 4, z) for z in range(z0 + 1, z1 - 3)]
    garde(v, gal, 0, sauf={(x1 - 1, z1 - 4), (x1 - 2, z1 - 4)})
    for x in (x0 + 8, x0 + 16):
        v.boite(x, -3, z1 - 3, x, -1, z1 - 3, "d:beton_banche")
    v.volee(x1 - 1, -2, z0 + 6, "south", 2, "d:tole_larmee_escalier", 2) if False else None
    for i in range(4):                                               # quatre marches de la galerie (0) au fond (-4)
        for x in (x1 - 1, x1 - 2):
            z = z1 - 4 - i
            for q in range(-4 + 1, 4):
                v.pose(x, q, z, "air")
            v.pose(x, -1 - i + 0, z, "d:tole_larmee_escalier[facing=south]")
            for q in range(-3, -1 - i):
                v.pose(x, q, z, "d:beton_banche")
    v.pose(x1 - 3, 1, z1 - 4, "d:garde_corps[south=true,east=true]")
    # quatre groupes : moteur, pompe, aspiration et refoulement à travers les murs
    for k in range(4):
        x = x0 + 5 + k * 4
        for a in range(3):
            for c in range(z0 + 2, z0 + 7):
                pass
        v.boite(x - 1, -3, z0 + 2, x + 1, -3, z0 + 5, "d:beton_piste")
        v.meuble(x, -2, z0 + 3, "moteur_diesel", "south") if False else v.pose(x, -2, z0 + 4, "d:pompe_hydraulique[facing=south]")
        v.meuble(x - 1, -2, z0 + 5, "moteur_diesel", "south") if k != 2 else v.meuble(x, -2, z0 + 5, "pompe_industrielle", "south")
        tuyau(v, [(x, -2, z0 + 3), (x, -2, z0 + 1), (x, 2, z0 + 1), (x, 2, z0 - 3), (x, 1, z0 - 3)], GROS_JAUNE if k % 2 == 0 else GROS_GRIS, True)
        v.pose(x, 0, z0 - 3, "d:beton_banche"), v.pose(x, -1, z0 - 3, "d:beton_banche")
        v.meuble(x + 1, -3, z0 + 6, "vanne_volant", "south") if v.lire(x + 1, -3, z0 + 6) < 2 else None
    # collecteurs dehors au nord
    for x in range(1, 30):
        v.pose(x, 1, 0, GROS_JAUNE)
        if x % 7 == 1:
            v.pose(x, 0, 0, "d:beton_banche")
    for k in range(4):
        x = x0 + 5 + k * 4
        v.pose(x, 1, 1, GROS_JAUNE if k % 2 == 0 else GROS_GRIS)
        v.pose(x, 2, 0, "u:vanne[facing=south]")
    # pupitres sur la galerie sud, armoires, butin
    for x in (6, 9, 18, 21):
        v.meuble(x, 1, z1 - 1, "pupitre_commande" if x in (6, 21) else "pupitre_commande_eteint", "north")
        v.pose(x, 1, z1 - 2, "d:chaise_metal[facing=south]") if x == 9 else None
    v.meuble(x0 + 1, 1, z0 + 1, "armoire_electrique", "south"), v.meuble(x0 + 2, 1, z0 + 1, "armoire_electrique_ouverte", "south"), v.meuble(x0 + 3, 1, z0 + 1, "armoire_electrique", "south")
    v.conteneur(x0 + 1, 1, z0 + 5, "t2_servante", "east")
    v.conteneur(x0 + 1, 1, z0 + 8, "t3_valise_scientifique", "east")
    v.conteneur(24, 1, z1 - 1, "t3_extincteurs", "north")
    v.conteneur(5, -3, z1 - 1, "t4_futs", "north"), v.conteneur(12, -3, z1 - 1, "t4_caisse_genie", "north"), v.conteneur(17, -3, z1 - 1, "t2_etabli", "north")
    v.conteneur(4, -3, z0 + 8, "t3_motopompe", "east"), v.conteneur(21, -3, z1 - 1, "t4_bobine_cable", "north")
    v.pose(14, -3, z0 + 8, "d:flaque_toxique"), v.pose(11, -3, z0 + 9, "d:jonchee[taille=moyen]")
    for x in (6, 12, 18, 24):
        v.pose(x, -1, z1 - 2, "d:lampe_urgence") if x != 12 else None
        v.meuble(x, 9 if x in (12, 18) else 9, int(zc), "neon_plafonnier" if x != 18 else "neon_decroche", "south") if v.lire(x, 10, int(zc)) > 1 else None
    # portes : double au sud, une à l'ouest
    v.porte_double(15, 1, z1, "spruce_door", "south"), v.entree(15, z1 + 1), v.pose(15, 3, z1, "glass_pane"), v.pose(14, 3, z1, "glass_pane")
    v.porte(x0, 1, z0 + 7, "acacia_door", "west"), v.entree(x0 - 1, z0 + 7, "west", principale=False)
    v.pose(13, 4, z1 + 1, "d:projecteur[facing=south,pose=mur]")
    v.usure(x0, 2, z0, x1, 9, z1, "gray_terracotta", "light_blue_terracotta", .10)
    d = o.get("degats", 0)
    if d:
        trou_toit(v, 10, int(zc), 1.5 + d)
    eclairer(v)
    butin(v, (2, 4), 9)


@batiment("gaz_atelier", "industrie", (37, 17, 28), niveau=3, zones=("gaz",), cave=4, unique=True, note="atelier d'entretien : halle à toit en dents de scie, pont roulant, fosse, camion en réparation, magasin grillagé, bureau vitré en mezzanine")
def gaz_atelier(v, alea, o):
    x0, x1, z0, z1, H = 3, 31, 3, 23, 9
    SOU, BAR, POT = "d:beton_banche", "prismarine_bricks", "polished_deepslate"
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            bord = x in (x0, x1) or z in (z0, z1)
            v.pose(x, 0, z, "d:beton_piste"), v.pose(x, -1, z, "stone")
            for y in range(1, H + 1):
                v.pose(x, y, z, (SOU if y <= 2 else BAR) if bord else "air")
            if bord:
                for y in range(-3, 1):
                    v.pose(x, y, z, SOU)
    # poteaux en saillie, fermes dedans
    for x in range(x0, x1 + 1, 7):
        for z in (z0 - 1, z1 + 1):
            v.boite(x, -2, z, x, H, z, POT)
    for z in range(z0, z1 + 1, 5):
        for x in (x0 - 1, x1 + 1):
            v.boite(x, -2, z, x, H, z, POT)
    # fenêtres : bandeaux hauts sur les longs côtés
    for x in range(x0 + 1, x1):
        if (x - x0) % 7:
            for z in (z0, z1):
                for y in (6, 7):
                    v.pose(x, y, z, "glass_pane" if alea.random() > .1 else "air")
    for z in range(z0 + 1, z1):
        if (z - z0) % 5:
            for x in (x0, x1):
                for y in (6, 7):
                    v.pose(x, y, z, "glass_pane" if alea.random() > .1 else "air")
    # toit en trois dents, verrières au nord
    sheds(v, x0, z0, x1, z1, H + 1, 3, 4, "d:tole_grise", "d:tole_grise_dalle", "glass_pane", BAR)
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            if x in (x0, x1) or z in (z0, z1):
                continue
            if v.lire(x, H + 1, z) == 0:
                v.pose(x, H + 1, z, "air")
    for k in range(3):                                                # poutres sous chaque chéneau
        z = z0 + 21 * k // 3
        if k:
            for x in range(x0 + 1, x1):
                v.pose(x, H + 1, z, POT) if v.lire(x, H + 1, z) != 1 or True else None
                v.pose(x, H, z, TREILLIS)
            for x in (17,):
                v.boite(x, 1, z, x, H - 1, z, TREILLIS)
    # grandes portes au sud (rideau à moitié baissé), porte de service
    v.vide(8, 1, z1, 13, 5, z1), v.vide(16, 1, z1, 21, 5, z1)
    for a in (8, 16):
        for x in range(a, a + 6):
            v.pose(x, 5, z1, "d:tole_grise"), v.pose(x, 6, z1, POT), v.pose(x, 7, z1, BAR)
            if a == 16:
                v.pose(x, 4, z1, "d:tole_grise"), v.pose(x, 3, z1, "d:tole_grise_dalle[type=top]")
            v.pose(x, 0, z1, "d:tole_larmee"), v.pose(x, 0, z1 + 1, "d:beton_piste")
        for x in (a - 1, a + 6):
            v.boite(x, 1, z1, x, 5, z1, "cyan_concrete")
    v.entree(10, z1 + 1), v.entree(18, z1 + 1, principale=False)
    v.porte(x0, 1, 12, "acacia_door", "west"), v.entree(x0 - 1, 12, "west", principale=False)
    for x in range(7, 15):                                            # auvent
        for z in (z1 + 1, z1 + 2):
            v.pose(x, 7, z, "polished_deepslate_slab[type=bottom]")
    # pont roulant : deux chemins, une poutre jaune, chariot et crochet
    for z in range(z0 + 1, z1):
        v.pose(x0 + 1, 8, z, "polished_deepslate_slab[type=top]"), v.pose(x0 + 20, 8, z, "polished_deepslate_slab[type=top]")
    for x in range(x0 + 1, x0 + 21):
        v.pose(x, 9, 14, "yellow_terracotta")
    v.pose(14, 8, 14, POT), v.pose(14, 7, 14, "chain"), v.pose(14, 6, 14, "chain"), v.pose(14, 5, 14, "d:crochet_grue")
    # fosse de visite sous le camion
    for z in range(9, 19):
        for x in (10, 11):
            for y in (-2, -1, 0):
                v.pose(x, y, z, "air")
            v.pose(x, -3, z, "d:beton_piste")
        for x in (9, 12):
            v.pose(x, -1, z, SOU), v.pose(x, -2, z, SOU), v.pose(x, 0, z, "yellow_terracotta")
    for x in (10, 11):
        v.boite(x, -2, 8, x, -1, 8, SOU), v.boite(x, -2, 19, x, -1, 19, SOU)
        for k, y in enumerate((0, -1, -2)):
            v.pose(x, y, 18 - k, "d:beton_banche_escalier[facing=south]")
            for q in range(-2, y):
                v.pose(x, q, 18 - k, SOU)
    for z in range(9, 14):                                            # madriers en travers : on passe au-dessus
        for x in (10, 11):
            v.pose(x, 0, z, "d:tole_larmee" if z % 3 else "air")
    v.conteneur(11, 1, 11, "vehicules_camion_citerne_orange", "south")
    # atelier mécanique le long du mur ouest
    for z, n, f in ((5, "l:t2_etabli", "east"), (8, "l:t2_servante", "east"), (15, "l:t1_etagere_garage", "east"), (16, "=anvil", "east"), (18, "etabli_outils", "east"), (21, "l:t1_pneus", "east")):
        objet(v, x0 + 1, 1, z, n, f)
    v.pose(x0 + 1, 1, 10, "stonecutter[facing=east]") if "minecraft:stonecutter" in B.DEFS else None
    for x, z in ((6, 22), (7, 22), (6, 21)):
        v.pose(x, 1, z, "d:pneu") if v.libre(x, 1, z) else None
    # mur nord : bouteilles, tuyaux de rechange empilés
    for y, l in ((1, (15, 17, 19)), (2, (16, 18))):
        for x in l:
            pass
    for z in range(4, 5):
        for x in range(13, 20):
            v.pose(x, 1, 4, GROS_GRIS), v.pose(x, 1, 6, GROS_JAUNE)
    v.conteneur(6, 1, 4, "t4_futs", "south"), v.conteneur(9, 1, 4, "t3_extincteur_chariot", "south")
    # magasin grillagé au nord-est, sous la mezzanine ; bureau au-dessus
    mx0 = 24
    for x in range(mx0, x1):
        for z in range(z0 + 1, z1):
            v.pose(x, 5, z, "d:tole_larmee")
    for z in range(z0 + 1, 13):
        for y in (1, 2, 3):
            if not (z in (8, 9) and y < 3):
                v.pose(mx0, y, z, "d:grillage")
    for x in range(mx0, x1):
        for y in range(1, 5):
            v.pose(x, y, 13, SOU if y < 2 else "d:enduit_gris")
    for x, z, n, f in ((25, 4, "l:t1_etagere_garage", "south"), (27, 5, "l:t2_bac_rangement", "east"), (28, 4, "l:t4_caisse_genie", "south"), (30, 5, "l:t4_bobine_cable", "west"), (30, 7, "l:t3_valise_scientifique", "west"),
                       (30, 10, "l:t4_jerricans", "west"), (26, 6, "etagere_atelier", "south"), (28, 6, "etagere_atelier", "south"), (26, 11, "etagere_atelier_penchee", "south"), (28, 11, "etagere_atelier", "south"), (28, 9, "etagere_atelier_tombee", "south"), (26, 9, "cartons_eventres", "south")):
        objet(v, x, 1, z, n, f)
    # vestiaire et sanitaires sous la mezzanine, au sud
    for z in range(14, z1):
        for y in range(1, 5):
            v.pose(mx0, y, z, SOU if y < 2 else "d:enduit_gris")
    v.porte(mx0, 1, 16, "d:porte_atelier", "west")
    for y in range(1, 5):
        v.boite(27, y, 19, 27, y, z1 - 1, "d:carrelage_blanc")
        v.boite(28, y, 19, x1 - 1, y, 19, "d:carrelage_blanc")
    v.porte(27, 1, 20, "d:porte_sanitaires", "west")
    v.meuble(30, 1, 20, "toilettes", "west"), v.meuble(30, 1, 22, "lavabo_colonne", "west")
    for x, z, n, f in ((25, 14, "casiers_ecole", "south"), (26, 14, "l:t1_vestiaire", "south"), (27, 14, "casiers_ecole_ouverts", "south"), (28, 14, "l:t3_tenue_feu", "south"), (30, 17, "siege_gare", "west"), (25, 22, "l:t1_chariot_menage", "north")):
        objet(v, x, 1, z, n, f)
    # escalier de la mezzanine, garde-corps, bureau vitré
    v.volee(mx0 - 1, 1, 17, "south", 5, "d:tole_larmee_escalier")
    for i in range(5):
        v.pose(mx0 - 2, 1 + i + 1, 17 + i, "d:garde_corps[east=true]")
    v.pose(mx0 - 1, 5, 22, "d:tole_larmee")
    v.pose(mx0 - 2, 6, 22, "d:garde_corps[east=true]")
    mez = rect(mx0, z0 + 1, x1 - 1, z1 - 1) | {(mx0 - 1, 22)}
    garde(v, mez, 5, sauf={(mx0 - 1, 21)})
    for z in range(z0 + 1, 13):                                       # bureau : x 25..30, z 4..12
        v.pose(25, 6, z, "d:enduit_gris")
        for y in (7, 8):
            v.pose(25, y, z, "glass_pane")
        v.pose(25, 9, z, "d:enduit_gris")
    for x in range(25, x1):
        for y in range(6, 10):
            v.pose(x, y, 12, "d:enduit_gris" if y in (6, 9) or x in (25, 28) else "glass_pane")
    v.porte(28, 6, 12, "d:porte_motel", "south")
    for x in range(25, x1):
        for z in range(z0 + 1, 13):
            v.pose(x, 9, z, "d:plafond_dalles") if x > 25 and z < 12 else None
            v.pose(x, 10, z, "") if v.lire(x, 10, z) == 1 else None      # dessus du bureau : personne n'y va
            v.pose(x, 5, z, "d:linoleum_gris") if x > 25 and z < 12 else None
    v.meuble(27, 6, 6, "bureau_travail", "east"), v.pose(28, 6, 5, "d:chaise_bureau[facing=west]") if False else v.meuble(28, 6, 6, "chaise_bureau", "west")
    v.meuble(30, 6, 4, "classeur_metal", "west"), v.conteneur(30, 6, 6, "t1_classeur_metal", "west"), v.conteneur(26, 6, 10, "t2_sacoche", "east"), v.meuble(30, 6, 9, "tableau_liege", "west")
    v.meuble(28, 8, 8, "neon_plafonnier", "south")
    for x, z in ((26, 15), (29, 18), (26, 20)):
        objet(v, x, 6, z, ("l:t1_cartons_demenagement", "cartons_archives", "l:t2_cartons")[x % 3], "west")
    for x, z in ((8, 6), (8, 18), (20, 6), (20, 18)):
        v.pose(x, 9, z, "d:lampe_suspendue[taille=grand]")
    v.meuble(27, 4, 8, "neon_plafonnier", "south"), v.meuble(26, 4, 17, "neon_plafonnier_eteint", "south"), v.pose(29, 4, 21, "d:lampe_urgence")
    v.conteneur(19, 1, 16, "t2_caisse_outils", "south")
    v.meuble(17, 1, 9, "touret_cable", "south")
    v.pose(16, 1, 19, "d:flaque_toxique") if False else v.pose(15, 1, 19, "d:jonchee[taille=grand]")
    v.usure(x0, 3, z0, x1, H + 4, z1, BAR, "pink_wool", .08)
    d = o.get("degats", 0)
    if d:
        trou_toit(v, 13, 8, 1.5 + d)
    if d > 1:
        mur_ouvert(v, x0, 1, 18, "west", 5, 5)
    eclairer(v)
    butin(v, (2, 4), 22)


@batiment("gaz_quai", "industrie", (35, 24, 96), niveau=3, zones=("gaz",), cave=16, unique=True,
          note="appontement : quai à terre (au sud), estacade de 48 sur pieux avec sa nappe de tuyaux, plateforme de chargement (3 bras, tour passerelle), 4 ducs-d'Albe reliés ; la mer est au nord")
def gaz_quai(v, alea, o):
    BET, PIEU = "d:beton_piste", "d:beton_banche"
    v.notes["sol"] = "eau"                                            # posé au bord de l'eau, rien n'est aplani

    def pieu(x, z, l=1):
        v.boite(x, -v.cave, z, x + l - 1, -2, z + l - 1, PIEU)
    # ---- quai à terre
    terre = rect(1, 78, 33, 94)
    for x, z in terre:
        v.pose(x, 0, z, BET), v.pose(x, -1, z, PIEU)
    for x, z in couronne(terre):
        v.boite(x, -v.cave if z < 80 else -4, z, x, 0, z, PIEU)
    for x in range(1, 34):
        v.pose(x, 1, 78, "yellow_terracotta") if False else None
    # ---- estacade
    est = rect(12, 30, 22, 77)
    for x, z in est:
        v.pose(x, 0, z, BET if 13 <= x <= 21 else PIEU)
        v.pose(x, -1, z, PIEU) if x in (12, 17, 22) or z % 8 in (2, 3) else None
    for z in range(34, 78, 8):
        for x in (12, 21):
            pieu(x, z, 2)
        for x in range(12, 23):
            v.pose(x, -2, z, PIEU), v.pose(x, -2, z + 1, PIEU)
    # ---- plateforme de chargement
    plat = rect(2, 13, 32, 29)
    for x, z in plat:
        v.pose(x, 0, z, BET), v.pose(x, -1, z, PIEU)
    for x in (4, 12, 21, 29):
        for z in (15, 26):
            pieu(x, z, 2)
    for x, z in couronne(plat):
        v.pose(x, 0, z, PIEU)
        if z == 13:
            v.pose(x, -1, z, "d:pneu[axis=z]" if x % 3 == 0 else PIEU), v.pose(x, -2, z, "d:pneu[axis=z]" if x % 3 == 0 else PIEU), v.pose(x, -3, z, PIEU if x % 3 else "d:pneu[axis=z]")
    # ---- ducs-d'Albe et passerelles
    for cx, cz in ((4, 5), (30, 5), (12, 3), (22, 3)):
        s = rond(cx, cz, 2)
        for x, z in s:
            v.boite(x, -v.cave, z, x, 0, z, PIEU)
        for x, z in couronne(s):
            v.pose(x, 0, z, "yellow_terracotta" if (x + z) % 2 == 0 else BET) if False else v.pose(x, 0, z, BET)
        v.meuble(cx, 1, cz, "bitte_amarrage", "north")
    pas = rect(4, 8, 5, 12) | rect(29, 8, 30, 12) | rect(12, 6, 13, 12) | rect(21, 6, 22, 12)
    for x, z in pas:
        v.pose(x, 0, z, "d:tole_larmee")
    tout = terre | est | plat | pas
    for cx, cz in ((4, 5), (30, 5), (12, 3), (22, 3)):
        tout |= rond(cx, cz, 2)
    garde(v, tout - rect(1, 78, 33, 94), 0, sauf={(x, 78) for x in range(1, 34)})
    # ---- nappe de tuyaux le long de l'estacade, à l'est (mêmes écarts que le pont de tuyaux)
    N = ((17, GROS_GRIS), (19, GROS_JAUNE), (21, "d:gaine_calorifugee"))
    for z in range(26, 90):
        for x, e in N:
            v.pose(x, 2, z, e)
            if z % 6 == 0:
                v.pose(x, 1, z, "polished_deepslate_wall")
    for z in (36, 56, 72):                                            # marches qui enjambent la nappe
        pass
    # pertuis dans le tablier : le béton est tombé, on passe le long des tuyaux
    for x, z in rect(13, 50, 15, 55):
        if alea.random() < .85 or (x, z) in ((14, 52), (13, 52), (14, 53)):
            v.pose(x, 0, z, "")
            v.pose(x, -1, z, "")
    for x, z, t in ((13, 49, "petit"), (15, 56, "moyen"), (16, 52, "petit")):
        v.pose(x, 1, z, "d:gravats[taille=%s]" % t)
    # ---- collecteur et trois bras de chargement
    for x in range(11, 27):
        v.pose(x, 2, 25, GROS_JAUNE)
        if x % 5 == 0:
            v.pose(x, 1, 25, "polished_deepslate_wall")
    for z in (26,):
        for x, e in N:
            v.pose(x, 2, 26, e)
    for k, x in enumerate((12, 18, 24)):
        tuyau(v, [(x, 2, 24), (x, 2, 19)], GROS_JAUNE if k != 1 else GROS_GRIS)
        v.pose(x, 3, 22, "u:vanne[facing=south]")
        for z in (16, 17, 18):
            v.pose(x, 1, z, "d:beton_polaire") if z != 18 else None
        v.boite(x, 1, 17, x, 4, 17, "polished_deepslate")
        haut = (11, 9, 11)[k]
        tuyau(v, [(x, 2, 18), (x, 5, 18), (x, 5, 17), (x, haut, 17)], GROS_JAUNE if k != 1 else GROS_GRIS, True)
        if k == 1:                                                    # bras du milieu : tombé sur le quai, coudé
            tuyau(v, [(x, haut, 17), (x, haut, 15), (x, 6, 15)], GROS_GRIS)
            tuyau(v, [(x + 2, 1, 14), (x + 6, 1, 14), (x + 6, 1, 16)], GROS_GRIS)
        else:
            tuyau(v, [(x, haut, 17), (x, haut, 10), (x, 4, 10)], GROS_JAUNE)
            v.boite(x, haut, 19, x, haut + 1, 20, "polished_deepslate"), v.pose(x, haut, 18, GROS_JAUNE)
    # ---- tour passerelle (accès au navire) : charpente, trois paliers, escaliers
    charpente(v, 29, 20, 1, ((2, 11),), TREILLIS)
    for y, s_ in ((4, "a"), (8, "b"), (12, "c")):
        for x, z in rect(27, 18, 31, 22):
            if not v.nom_de(x, y, z).endswith("treillis_acier") or y == 12:
                v.pose(x, y, z, "d:tole_larmee")
    for k in range(3):
        y, f, x, zz = 4 * k, ("north", "south", "north")[k], (28, 30, 28)[k], (21, 19, 21)[k]
        if k == 0:
            zz = 22
        for i in range(4):
            z = zz - i if f == "north" else zz + i
            for q in range(1, 4):
                if "tole_larmee" in v.nom_de(x, y + 1 + i + q, z) and "escalier" not in v.nom_de(x, y + 1 + i + q, z):
                    v.pose(x, y + 1 + i + q, z, "air")
                elif any(t in v.nom_de(x, y + 1 + i + q, z) for t in ("treillis", "poutre")):
                    v.pose(x, y + 1 + i + q, z, "air")
            v.pose(x, y + 1 + i, z, "d:tole_larmee_escalier[facing=%s]" % f)
    v.pose(28, 1, 23, "air")
    t12 = rect(27, 18, 31, 22)
    pas2 = rect(29, 11, 30, 17)
    for x, z in pas2:
        v.pose(x, 12, z, "d:tole_larmee")
    ouv = {(x, z) for x, z in t12 if v.lire(x, 12, z) < 2 or "escalier" in v.nom_de(x, 12, z)}
    garde(v, (t12 | pas2) - ouv, 12, sauf=ouv)
    # ---- cabine de l'opérateur, incendie, butin
    v.piece(3, 0, 20, 8, 4, 26, mur="prismarine_bricks", sol="d:linoleum_gris", plafond="polished_deepslate")
    v.murs(3, 1, 20, 8, 1, 26, "d:beton_banche")
    for z in (22, 23, 24):
        v.pose(3, 2, z, "glass_pane")
    for x in (4, 5, 6, 7):
        v.pose(x, 2, 20, "glass_pane")
    v.porte(8, 1, 23, "spruce_door", "east")
    v.meuble(4, 1, 21, "pupitre_commande_eteint", "south"), v.meuble(6, 1, 21, "console_radar", "south") if False else v.meuble(7, 1, 21, "chaise_bureau", "west")
    v.conteneur(4, 1, 25, "t3_valise_scientifique", "north"), v.conteneur(6, 1, 25, "t4_poste_radio", "north"), v.meuble(7, 3, 24, "neon_plafonnier_eteint", "south")
    for x, z in rect(2, 19, 9, 27):
        v.pose(x, 4, z, "yellow_terracotta" if (x, z) in couronne(rect(2, 19, 9, 27)) else "polished_deepslate")
    v.conteneur(12, 1, 27, "t3_devidoir_lances", "south") if False else v.conteneur(11, 1, 28, "t3_extincteur_chariot", "north")
    v.conteneur(24, 1, 28, "t3_bouee_sauvetage", "north"), v.conteneur(5, 1, 15, "t4_caisse_filet" if False else "t4_caisse_genie", "south")
    v.conteneur(30, 13, 21, "t3_sac_tactique", "north") if v.lire(30, 12, 21) > 1 and "escalier" not in v.nom_de(30, 12, 21) else v.conteneur(31, 13, 20, "t3_sac_tactique", "west")
    # ---- à terre : bornes, bobines, abri
    for x in (4, 9, 26, 31):
        v.meuble(x, 1, 79, "bitte_amarrage", "north")
    v.meuble(6, 1, 86, "touret_cable", "south"), v.meuble(7, 1, 87, "touret_cable", "east")
    v.conteneur(28, 1, 88, "t2_caisse_outils", "south"), v.conteneur(30, 1, 84, "t4_futs", "west"), v.conteneur(4, 1, 90, "t3_motopompe", "south"), v.conteneur(27, 1, 82, "t3_caisse_securite_civile", "west")
    v.meuble(5, 1, 82, "casier_peche", "south"), v.meuble(8, 1, 82, "filet_peche", "south")
    for z in (34, 46, 60, 72):
        lampadaire(v, 12, z, "east", 1, 4)
        for f in ("d:garde_corps",):
            pass
    lampadaire(v, 2, 92, "north", 1, 5), lampadaire(v, 32, 92, "north", 1, 5, True), lampadaire(v, 2, 28, "east", 1, 5)
    v.usure(1, 0, 13, 33, 0, 94, "d:beton_piste", "smooth_stone", .10)
    v.entree(14, 95), v.entree(25, 95, principale=False)
