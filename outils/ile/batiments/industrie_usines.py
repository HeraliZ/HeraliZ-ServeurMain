"""Usine de conserves (toits en dents de scie, chaîne, autoclaves, magasin de boîtes) et silo à grain de la coopérative (quatre cylindres, tour de manutention, fosse de déchargement)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _industrie import *  # noqa: F401,F403,E402
from _degats import incendie, lierre, tas, toit_effondre, trou_toit, verdure  # noqa: E402,F401

BET, SOMBRE, CLAIR, BLANC, BLEU = "d:beton_banche", "polished_deepslate", "d:beton_piste", "d:enduit_blanc", "d:beton_peint_bleu"


@batiment("conserverie", "industrie", (56, 29, 43), niveau=3, zones=("campagne", "port"), cave=3, unique=True, note="usine de conserves en brique : halle à sheds (chaîne, autoclaves), magasin de boîtes en rayons, quai, bureaux à l'étage, haute cheminée")
def conserverie(v, alea, o):
    b = Bat(v, "brique", 4, 5, mur="gray_terracotta", cadre="smooth_stone", bas="stone_bricks", dedans="d:beton_peint_vert/d:enduit_blanc", cloison="d:beton_peint_vert/d:enduit_blanc", sol=CLAIR, carrele="d:carrelage_blanc", porte="spruce_door", porte_int="d:porte_atelier", porte_ser="d:porte_chambre_froide",
            dalle="smooth_stone_slab", garde="d:garde_corps")
    leg = dict(LEGENDE, **{"A": "etagere_conserves", "Y": "etagere_conserves_penchee", "Z": "etagere_conserves_tombee", "1": "l:t4_caisse_conserves", "2": "l:t2_etagere_conserves", "3": "l:t4_rations", "4": "l:t3_extincteurs", "5": "l:t2_servante", "6": "l:t4_caisse_genie", "7": "l:t3_valise_scientifique",
                            "8": "l:t1_palette_cartons", "9": "l:t2_cartons", "T": "convoyeur>e", "X": "etabli_outils", "u": "casiers_ecole", "R": "comptoir_accueil>s", "M": "moteur_diesel", "Q": "armoire_electrique_ouverte", "C": "cuve_inox"})
    # ---- rez-de-chaussée 46 x 32 : halle (x 1..29), magasin (x 31..44, nord), quai et local (x 31..44, sud)
    t = Toile(46, 32).cadre().mur(30, 1, 30, 30).mur(31, 17, 44, 17).mur(37, 18, 37, 30)
    # magasin de boîtes : rangées de rayons, une penchée, une couchée, cartons éventrés
    t.colle(31, 1, """
AAAA.AA.AAAA.k
..............
..............
AAAA.AA.YYYY..
..............
..............
AAAA.AA...AA.x
........ZZ....
........ZZ....
AAAA.AA...AA.z
..............
..............
AAAA.YY.AAAA..
..............
.xx.........p.
1.............""")
    t.colle(31, 18, "uuu.vV\n......\n..nn..\n......\nV..n..\n......\n......\nt.l.t.\n......\n......\n......\n......\n......".replace("t.l.t.\n......\n......\n......\n......\n......", "......\n......\n......\n......\n......\n......"))
    t.colle(38, 18, "bb.k.K.\n.c.....\n.......\n.......\nR.R.R..\n.......\n.......\n.nn..f.\n.......\n......p\n.......\n.......\n.......".replace("R.R.R..", "RRRR..."))
    # halle : préparation, chaîne, autoclaves posés après
    t.colle(1, 1, "QQ.QQ....Q.................4.\n")
    t.met("d", (30, 5), (30, 21), (37, 20), (40, 17), (34, 17)).met("G", (8, 31), (9, 31), (10, 31), (11, 31), (20, 31), (21, 31), (22, 31), (23, 31), (45, 7), (45, 8), (45, 9)).met("D", (41, 31)).met("O", *[(x, 31) for x in (2, 3, 5, 6, 14, 15, 17, 18, 26, 27)], (33, 31), (34, 31), (43, 31), *[(0, z) for z in (4, 5, 7, 8, 12, 13, 15, 16, 20, 21, 23, 24, 27, 28)])
    t.met("h", (33, 0), (34, 0), (38, 0), (39, 0), (42, 0), (45, 13), (45, 14)).met("O", (45, 20), (45, 21), (45, 25), (45, 26))
    n0 = b.etage(t.texte(), 0, 7, leg, soub=1, casse=.14, sols=[(38, 18, 44, 30, "d:linoleum_vert"), (31, 18, 36, 30, "d:carrelage_blanc", "d:carrelage_blanc/d:enduit_blanc")])
    X, Z = b.ox, b.oz
    # toit : sheds au-dessus de la halle, terrasse au-dessus du magasin et des bureaux
    sheds(v, X - 1, Z - 1, X + 30, Z + 32, 8, 4, 4, "d:tole_grise", "d:tole_grise_dalle", "d:verriere", mur="gray_terracotta", vers="north")
    for x in range(X + 31, X + 47):
        for z in range(Z - 1, Z + 33):
            bord = x == X + 46 or z in (Z - 1, Z + 32)
            v.pose(x, 8, z, "smooth_stone" if not bord else "gray_terracotta"), v.pose(x, 9, z, "gravel" if not bord else "smooth_stone")
            if bord:
                v.pose(x, 10, z, "smooth_stone_slab[type=bottom]")
    for z in range(Z - 1, Z + 33, 8):                                 # fermes de la halle
        ferme(v, "x", min(z, Z + 31), X, X + 29, 8, TREILLIS)
    # bureaux : plancher à 4 au-dessus des vestiaires et du comptoir, vitrés sur la halle
    for x in range(X + 31, X + 45):
        for z in range(Z + 18, Z + 31):
            v.pose(x, 4, z, "d:parquet_clair")
    for x in range(X + 30, X + 46):
        for y in (5, 6, 7):
            if v.lire(x, y, Z + 17) > 1 and y == 6 and X + 32 < x < X + 44:
                pass
    v.volee(X + 43, 1, Z + 28, "north", 4, "d:beton_banche_escalier") if False else None
    for i in range(4):
        for a in (0, 1):
            v.pose(X + 43 + a, 1 + i, Z + 29 - i, "d:beton_banche_escalier[facing=north]")
            for q in range(1, 1 + i):
                v.pose(X + 43 + a, q, Z + 29 - i, BET)
            for q in range(2 + i, 5 + i):
                v.pose(X + 43 + a, q, Z + 29 - i, "air") if q != 4 or i > 0 else v.pose(X + 43 + a, q, Z + 29 - i, "air")
    for z in range(Z + 27, Z + 31):
        v.pose(X + 42, 5, z, "d:garde_corps[east=true]")
    for x in (X + 43, X + 44):
        v.pose(x, 4, Z + 30, "air"), v.pose(x, 5, Z + 30, "d:garde_corps[south=true]") if False else None
    for x, y, z, n, f in ((32, 5, 18, "etagere_archives", "south"), (34, 5, 18, "etagere_archives_penchee", "south"), (36, 5, 18, "l:t3_valise_scientifique", "south"), (40, 5, 18, "bureau_travail", "south"), (40, 5, 19, "chaise_bureau", "north"), (43, 5, 18, "classeur_metal", "south"), (44, 5, 18, "classeur_ouvert", "south"),
                          (32, 5, 29, "bureau_travail", "north"), (33, 5, 28, "chaise_bureau_renversee", "south"), (39, 5, 29, "photocopieur", "north"), (31, 5, 24, "l:t4_caisse_radio", "east"), (36, 5, 24, "table_metal", "south"), (44, 5, 23, "l:t3_armoire_fusils", "west")):
        tente(v, X + x, y, Z + z, n, f, 1)
    v.vide(X + 37, 5, Z + 22, X + 37, 6, Z + 23)                       # à l'étage, les deux bureaux communiquent
    for z in (Z + 20, Z + 21, Z + 24, Z + 25):                         # vitrage sur la halle
        v.pose(X + 30, 6, z, "glass_pane")
    # chaîne : tables d'inox, convoyeur, autoclaves ronds, cuves, monte-charge
    for z0 in (6, 12):
        for x in range(3, 24):
            v.meuble(X + x, 1, Z + z0, "convoyeur", "east") if (x % 11) != 10 and v.lire(X + x, 1, Z + z0) < 2 else None
    for k, x in enumerate((5, 11, 17, 23)):                           # autoclaves couchés, porte ronde
        for a in range(0, 5):
            for p, q in rond(0, 0, 1.4):
                v.pose(X + x + p, 2 + q + 0 if 2 + q > 0 else 1, Z + 21 + a, ("d:panneau_carlingue" if a else "d:carlingue_grise"))
        v.pose(X + x, 1, Z + 20, "d:gravats[taille=petit]") if k == 2 else v.pose(X + x + 1, 1, Z + 20, "u:vanne[facing=north]")
        tuyau(v, [(X + x, 4, Z + 23), (X + x, 7, Z + 23)], "d:conduit")
    tuyau(v, [(X + 3, 7, Z + 23), (X + 27, 7, Z + 23)], GROS_GRIS)
    for x, z, n, f in ((26, 9, "cuve_inox", "west"), (26, 13, "cuve_inox", "west"), (2, 9, "paillasse_labo", "east"), (12, 9, "table_plateau", "south"), (15, 9, "paillasse_labo_cassee", "south"), (6, 9, "chariot_linge", "south"), (3, 29, "l:t2_servante", "north"), (5, 29, "etabli_outils", "north"),
                       (28, 28, "l:t4_caisse_conserves", "west"), (16, 28, "l:t4_caisse_conserves", "north"), (24, 28, "l:t1_palette_cartons", "north"), (13, 28, "l:t1_palette_cartons", "north"), (2, 17, "l:t3_extincteurs", "east"), (28, 17, "l:t4_caisse_genie", "west"), (20, 16, "=d:jonchee[taille=grand]", "south"), (9, 16, "cartons_eventres", "south")):
        tente(v, X + x, 1, Z + z, n, f, 2)
    b.lampes([(35, 4), (41, 4), (35, 12), (41, 12)], 7, eteintes=.4), b.lampes([(33, 24), (41, 22)], 3, eteintes=.4), b.lampes([(34, 22), (40, 26)], 7, eteintes=.4)
    for x, z in ((8, 9), (20, 9), (8, 18), (20, 18)):
        v.boite(X + x, 7, Z + z, X + x, 7, Z + z, "d:lampe_suspendue[taille=grand]") if v.lire(X + x, 8, Z + z) > 1 else None
    # quai de chargement à l'est, auvent ; auvent sud
    for z in range(Z + 5, Z + 12):
        for x in (X + 47, X + 48, X + 49):
            v.pose(x, 0, z, CLAIR) if v.dedans(x, 0, z) else None
            v.pose(x, 5, z, "polished_deepslate_slab[type=top]") if v.dedans(x, 5, z) else None
    # cheminée de brique, au nord-ouest, contre la halle
    cx, cz = 3, 3
    for y in range(-2, 27):
        r = 1.9 if y < 6 else 1.4 if y < 16 else 1.0
        for x, z in rond(cx, cz, r):
            v.pose(x, y, z, "gray_terracotta" if y not in (6, 16, 24, 25) else "stone_bricks") if v.dedans(x, y, z) else None
    # façade : pilastres, fronton au nom effacé
    b.pilastres(n0, -1, 8, 8, "gray_terracotta", 4, faces=("south", "west"))
    b.user(1, 8, .05, "gray_terracotta", "light_blue_terracotta")
    b.fondations(n0)
    d = o.get("degats", 1)
    if d:
        toit_effondre(v, X + 17, Z + 25, X + 27, Z + 30, vers="south") if False else trou_toit(v, X + 22, Z + 12, 3.2)
        verdure(v, X + 14, 0, Z + 6, X + 29, 6, Z + 18, .3)
    if d > 1:
        lierre(v, "west", .4)
    machines(v, X, 2, Z, X + 29, 13, Z + 31)
    eclairer(v, maxi=110)
    butin(v, (2, 4), 34)


@batiment("silo_cooperative", "industrie", (42, 38, 29), niveau=2, zones=("campagne", "bourg"), cave=5, unique=True, note="silo de la coopérative : quatre cylindres de béton, tour de manutention à échelle et galerie du haut, fosse de déchargement couverte, pesée")
def silo_cooperative(v, alea, o):
    fond(v, rect(2, 2, 39, 24), 2, BET, CLAIR)
    H = 24
    C = [(17, 8), (25, 8), (17, 16), (25, 16)]
    for k, (cx, cz) in enumerate(C):                                  # cylindres : creux, trappe en bas du premier
        s = rond(cx, cz, 3.7)
        for y in range(1, H + 1):
            for x, z in s:
                v.pose(x, y, z, (BET if (y - 1) % 6 else "smooth_stone") if (x, z) in couronne(s) else "air" if k in (2,) else BET if y in (1, H) else "air")
        for x, z in s:
            v.pose(x, H + 1, z, "smooth_stone")
    for y in range(1, H + 1):                                         # l'étoile entre les quatre
        for x in range(20, 23):
            for z in range(11, 14):
                if v.libre(x, y, z):
                    v.pose(x, y, z, BET)
    # galerie du haut : au-dessus des quatre, bardée de tôle
    for x in range(12, 31):
        for z in range(6, 19):
            bord = x in (12, 30) or z in (6, 18)
            v.pose(x, H + 1, z, "smooth_stone")
            for y in range(H + 2, H + 6):
                v.pose(x, y, z, ("d:tole_grise" if not (y in (H + 3, H + 4) and (x + z) % 4 in (1, 2)) else "glass_pane" if alea.random() > .2 else "air") if bord else "air")
            v.pose(x, H + 6, z, "d:tole_grise")
            v.pose(x, H + 7, z, "polished_deepslate_slab[type=bottom]") if bord else None
    for x in range(14, 29):                                           # transporteur dans la galerie, têtes de silo
        v.meuble(x, H + 2, 12, "convoyeur", "east") if x % 7 else None
    for (cx, cz) in C:
        v.pose(cx, H + 2, cz, "d:carlingue_grise") if v.lire(cx, H + 2, cz) == 1 else None
    # tour de manutention à l'ouest : 6 x 7, escalier à volées dedans, jusqu'à la galerie
    x0, x1, z0, z1 = 5, 12, 8, 15
    for y in range(1, H + 10):
        for x, z in rect(x0, z0, x1, z1):
            bord = (x, z) in couronne(rect(x0, z0, x1, z1))
            fen = y % 5 in (3, 4) and (x, z) in ((x0, 11), (x0, 12), (8, z0), (9, z0), (8, z1), (9, z1))
            v.pose(x, y, z, ("glass_pane" if fen and alea.random() > .15 else "d:enduit_gris" if y > 1 else BET) if bord else "air")
    for x, z in rect(x0, z0, x1, z1):
        v.pose(x, H + 10, z, "smooth_stone"), v.pose(x, H + 11, z, "gravel" if (x, z) not in couronne(rect(x0, z0, x1, z1)) else "smooth_stone_slab[type=bottom]")
    for k in range(5):                                                # cinq volées de 5 : 0 -> 25
        y = 5 * k
        for x, z in rect(x0 + 1, z0 + 1, x1 - 1, z1 - 1):
            if k:
                v.pose(x, y, z, "d:tole_larmee")
        cage(v, x0 + 1, y, z1 - 1, 5, "north", 2, entree=1, bloc="d:tole_larmee_escalier", palier="d:tole_larmee") if False else None
    for x, z in rect(x0 + 1, z0 + 1, x1 - 1, z1 - 1):
        v.pose(x, H + 1, z, "d:tole_larmee")
    for k in range(5):
        cage(v, x0 + 1, 5 * k, z1 - 1, 5, "north", 2, entree=1, bloc="d:tole_larmee_escalier", palier="d:tole_larmee")
    for x in (x0 + 1, x0 + 2):
        v.pose(x, H + 1, z1 - 1, "d:tole_larmee")
    f = {(x, z) for x, z in rect(x0 + 1, z0 + 1, x1 - 1, z1 - 1) if v.lire(x, H + 1, z) == 1}
    garde(v, {(x, z) for x, z in rect(x0 + 1, z0 + 1, x1 - 1, z1 - 1) if (x, z) not in f}, H + 1, sauf={(x0 + 1, z1 - 3), (x0 + 2, z1 - 3)}) if False else None
    v.vide(x1, H + 2, 12, x1, H + 4, 13)                              # vers la galerie
    v.vide(x0 + 3, 1, z1, x0 + 3, 2, z1), v.porte(x0 + 3, 1, z1, "spruce_door", "south"), v.entree(x0 + 3, z1 + 1)
    # godets : colonne du monte-charge dans l'angle
    v.boite(x1 - 1, 1, z0 + 1, x1 - 1, H + 8, z0 + 1, "d:panneau_carlingue_use")
    # silo ouvert : porte d'homme, grain au fond, butin caché
    v.vide(17, 1, 19, 17, 2, 20) if False else None
    cz = 16
    zf = max(z for x, z in rond(17, cz, 3.7) if x == 17)
    v.vide(17, 1, zf, 17, 2, zf), v.pose(17, 3, zf, "smooth_stone"), v.entree(17, zf + 1, principale=False)
    for x, z in rond(17, cz - 1, 2.6):
        if v.lire(x, 1, z) == 1 and math.hypot(x - 17, z - cz + 2) < 2.2:
            v.pose(x, 1, z, "hay_block[axis=y]")
    v.conteneur(19, 1, cz + 1, "t4_sac_a_dos", "west"), v.conteneur(15, 1, cz + 1, "t3_sac_carabine", "east")
    # fosse de déchargement à l'est, sous un auvent de tôle
    for x, z in rect(31, 5, 39, 19):
        v.pose(x, 0, z, CLAIR if not (33 <= x <= 37 and 9 <= z <= 15) else "d:grille_toit" if "heraliz_decors:grille_toit" in B.DEFS and False else "d:tole_larmee")
    for x in (31, 39):
        for z in (5, 12, 19):
            v.boite(x, 1, z, x, 6, z, "d:poutre_acier" if "heraliz_decors:poutre_acier" in B.DEFS else SOMBRE)
    for x, z in rect(30, 4, 40, 20):
        v.pose(x, 7, z, "d:tole_grise" if (x, z) not in couronne(rect(30, 4, 40, 20)) else SOMBRE)
    v.meuble(38, 1, 6, "armoire_electrique", "west"), v.conteneur(32, 1, 18, "t2_sac_grain" if "t2_sac_grain" in CONT else "t2_caisse_outils", "north"), v.pose(35, 1, 8, "d:ballot_foin" if "heraliz_decors:ballot_foin" in B.DEFS else "hay_block[axis=x]")
    # bureau de pesée au sud
    b = Bat(v, "brique", 27, 21, mur="gray_terracotta", cadre="smooth_stone", bas="stone_bricks", dedans="d:lambris_blanc/d:enduit_blanc", sol="d:linoleum_vert", porte="spruce_door")
    leg = dict(LEGENDE, **{"1": "l:t2_malle", "2": "l:t3_valise_scientifique", "R": "comptoir_accueil>s", "Y": "etagere_archives_penchee"})
    n = b.etage("##o##oo####\n#EE.YY..bb#\n#.......c.o\n#x........o\n#k.RRRR..2#\n##D##OO####".replace("RRRR", "...."), 0, 3, leg, soub=1, plafond="d:plafond_dalles")
    b.terrasse(n, 5, "gravel", 0, mur="gray_terracotta"), b.lampes([(3, 2), (7, 3)], 3), b.fondations(n)
    for x, z, n_, f_ in ((8, 21, "l:vehicules_tracteur_1_vert", "south"), (15, 22, "l:t1_palette_cartons", "south"), (3, 20, "l:t2_brouette", "south"), (20, 22, "=d:tas_fer[taille=petit]", "south"), (33, 3, "l:t2_bidons_lait", "south")):
        tente(v, x, 1, z, n_, f_, 2)
    v.conteneur(28, H + 2, 8, "t4_paquetage", "west"), v.conteneur(14, H + 2, 16, "t5_poste_observation", "east"), v.pose(20, H + 2, 16, "d:jonchee[taille=grand]")
    v.usure(0, 2, 0, v.l - 1, H, v.p - 1, BET, "d:enduit_gris", .05)
    machines(v, 0, 2, 0, v.l - 1, v.h - 1, v.p - 1)
    eclairer(v, "d:lampe_urgence", haute=None)
    butin(v, (2, 4), 14, garder=("t4_sac_a_dos", "t3_sac_carabine", "t4_paquetage", "t5_poste_observation"))
