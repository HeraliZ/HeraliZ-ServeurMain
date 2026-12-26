"""Aérodrome, les services : caserne des pompiers de piste, baraquement brûlé, mess à rotonde vitrée."""
import math

from _militaire import *  # noqa: F401,F403
from _militaire import batiment, loger, Volume, etage, colle, coin, lampes, rail, socle, hazard, terrasse, ventilation, disque, semer  # noqa: F401
from _degats import incendie, toit_effondre, plancher_effondre

VUES = {"aero_pompiers": [("Devant les portes", 14.0, 2.62, 31.0, 200, -4), ("Dans la remise", 20.4, 2.62, 8.0, 50, 0), ("Réserve de matériel", 26.5, 2.62, 10.4, 95, 8), ("Salle de veille", 29.4, 2.62, 17.6, 60, 6), ("Chambrée", 27.4, 7.62, 11.4, 120, 8), ("Salle commune", 28.6, 7.62, 12.4, 232, 8)],
        "aero_baraquement": [("Couloir", 4.6, 2.62, 11.0, 270, 2), ("Chambrée", 13.4, 2.62, 9.4, 120, 8), ("Le bout brûlé", 33.0, 2.62, 11.0, 270, 0), ("À l'étage, au bord du trou", 31.0, 7.62, 11.0, 270, 14), ("De dehors, à l'est", 54.0, 4.0, 24.0, 125, -4)],
        "aero_mess": [("Sous la rotonde", 14.0, 2.62, 21.5, 200, -4), ("Bar", 20.6, 2.62, 8.0, 60, 4), ("Cuisine", 40.4, 2.62, 14.6, 125, 8), ("Réserve", 34.4, 2.62, 7.4, 125, 8), ("Terrasse", 24.0, 3.0, 28.0, 150, 0)]}


@batiment("aero_pompiers", "militaire", (40, 20, 30), niveau=4, zones=("aerodrome",), cave=3, unique=True,
          note="caserne des pompiers de piste : remise à trois travées (portes rouges : une levée, une à demi, une fermée), réserve de matériel, salle de veille vitrée, infirmerie, logement à l'étage, tour de séchage des tuyaux")
def aero_pompiers(v, alea, o):
    M, P, S, R = BRIQUE_B, BETON, SOMBRE, "d:conteneur_paroi_rouge[facing=south]"
    # remise : poteaux, poutre, trois portes
    v.piece(3, 0, 5, 21, 7, 21, mur=M, sol=BETON_P, plafond=P)
    for x in (3, 9, 15, 21):
        for z in (5, 21):
            v.boite(x, -3, z, x, 7, z, P)
    for x in (9, 15):
        v.boite(x, 6, 6, x, 6, 20, P)
    v.boite(3, 6, 21, 21, 7, 21, P)
    for i, x in enumerate((4, 10, 16)):
        v.vide(x, 1, 21, x + 4, 5, 21)
        hazard(v, x, 0, 21, x + 4, 21)
        v.boite(x, (5, 3, 1)[i], 21, x + 4, 5, 21, R)
        v.boite(x + 1, 3, 5, x + 3, 4, 5, VITRE_G)
        v.boite(x, 0, 6, x, 0, 20, "d:marquage_jaune")
        v.boite(x + 4, 0, 6, x + 4, 0, 20, "d:marquage_jaune")
    for z in (9, 13, 17):
        v.boite(3, 3, z, 3, 4, z + 1, VITRE_G)
    # bloc de vie : deux niveaux à l'est
    leg = {"G": "t4_ratelier_pompier s", "g": "ratelier_pompier s", "H": "t3_devidoir_lances n", "h": "t3_ratelier_pompier n", "E": "soins4_etagere_medicale s", "A": "armoire_pharmacie s", "M": "bureau_metal s", "R": "lit_hopital n", "r": "t3_brancard n",
           "C": "console_radar s", "c": "t3_pupitre_commande s", "m": "t3_classeur_ouvert s", "n": "chaise_bureau n", "K": "t4_bureau_militaire n", "T": "table_tactique n", "p": "plante_morte s"}
    bas = ["###==####==####",
           "#G,.g,+E,.A.M,#",
           "#.....+.......=",
           "#.....+.......=",
           "#H..h,+R...r,.#",
           "#,....+,......#",
           "#++o++++o++++++",
           "o.............#",
           "o.............#",
           "#+++o+++++....#",
           "%C,.c,..m+....#",
           "%,.......+....=",
           "%.n..n...+....=",
           "%K,..T,..+p...#",
           "#%%%%%%%%##11##"]
    etage(v, 0, 4, bas, leg, 21, 7, mur=M, cloison=CREPI, sol=LINO, vitre=VITRE_G, porte="b:door_office", portes={"1": "birch_door s"}, bas="d:beton_peint_vert", hbas=2, lum=0.6, plafond=P, sols=[(28, 8, 34, 12, "d:carrelage_blanc"), (22, 8, 26, 12, BETON_P)])
    leg = {"B": "lit_superpose s", "b": "lit_superpose s", "V": "casier_militaire n", "v": "t3_casier_militaire_ouvert n", "W": "t3_tenue_feu n", "Q": "cuisine_plaques s; cuisine_hotte s 2", "E": "cuisine_evier s", "q": "nourriture3_cuisine_meuble_bas s", "F": "refrigerateur s",
           "T": "table_cuisine s", "x": "chaise_bois n", "L": "lavabo_colonne s; miroir_mural s 2", "d": "douche n", "t": "toilettes n", "S": "canape_use n", "Y": "meuble_tele s", "k": "t1_bibliotheque w"}
    haut = ["###==###==#####",
            "#B.B.B.+Q.EqF.#",
            "#,.,.,.+......=",
            "#......+......=",
            "#......+.T,...#",
            "#V.V.W.+.x....#",
            "#+++o+++++++o++",
            "#.............#",
            "#.............#",
            "#+++o++++++...#",
            "#L.L.+Y,.k+...#",
            "#....+....+...=",
            "#....+....o...=",
            "#d.t.+S,..+...#",
            "###=####==#####"]
    etage(v, 5, 3, haut, leg, 21, 7, mur=M, cloison=CREPI, sol="d:linoleum_gris", vitre=VITRE_G, porte="b:door_office", lum=0.6, plafond=P, sols=[(22, 17, 25, 20, "d:carrelage_blanc")])
    v.vide(33, 5, 15, 34, 5, 19)
    v.volee(33, 1, 19, "north", 5, "polished_deepslate_stairs", 2, sous=M, degager=4)
    rail(v, 32, 15, 32, 19, 6, "east")
    rail(v, 33, 20, 34, 20, 6, "north")
    # tour de séchage au nord, tuyaux pendus, vigie en haut
    v.piece(22, 0, 2, 26, 15, 7, mur=M, sol=BETON_P, plafond=P)
    for x in (22, 26):
        for z in (2, 7):
            v.boite(x, -3, z, x, 15, z, P)
    v.boite(22, 0, 7, 26, 9, 7, M)
    for y in (0, 4, 5, 9):
        v.boite(22, y, 7, 26, y, 7, P)
    v.vide(24, 1, 7, 24, 3, 7)
    for y in (4, 7, 10):
        v.boite(24, y, 2, 24, y + 1, 2, "iron_bars")
        v.boite(22, y, 4, 22, y + 1, 4, "iron_bars")
    for y in range(1, 13):
        v.pose(25, y, 3, "ladder[facing=south]")
    v.boite(23, 12, 3, 25, 12, 6, TOLE)
    v.pose(25, 12, 3, "ladder[facing=south]")
    v.vide(23, 13, 3, 25, 14, 6)
    for x, z in ((24, 2), (24, 7), (22, 5), (26, 5)):
        v.vide(x, 13, z, x, 14, z)
    for x, z in ((23, 5), (24, 6)):
        v.boite(x, 5, z, x, 11, z, "chain")
    v.boite(21, 15, 1, 27, 15, 8, P)
    v.boite(22, 16, 2, 26, 16, 7, "d:beton_banche_dalle[type=bottom]")
    v.boite(24, 16, 4, 24, 18, 4, "lightning_rod[facing=up]")
    # toits plats, casquette au-dessus des portes
    terrasse(v, 3, 5, 21, 21, 7, dalle=P, acrotere=P, gravier="gravel")
    terrasse(v, 21, 7, 35, 21, 9, dalle=P, acrotere=P, gravier="gravel")
    v.boite(2, 6, 22, 22, 6, 23, "d:beton_banche_dalle[type=bottom]")
    v.boite(32, 4, 22, 35, 4, 23, "d:beton_banche_dalle[type=bottom]")
    ventilation(v, 29, 10, 12)
    socle(v, 3, 5, 35, 21, P, 1, de=M)
    for x in (4, 10):                                                # le soubassement ne barre pas les portes ouvertes
        v.vide(x, 1, 21, x + 4, 1, 21)
    v.boite(16, 1, 21, 20, 1, 21, R)
    v.murs(3, -3, 5, 35, -1, 21, P)
    # véhicules et matériel dans la remise
    coin(v, 4, 1, 9, "vehicules_camionnette_rouge", "south")
    coin(v, 16, 1, 9, "vehicules_camion_citerne_orange", "south")
    for x, z, n, f in ((10, 6, "t3_ratelier_pompier", "south"), (13, 6, "ratelier_pompier", "south"), (4, 6, "t3_extincteur_chariot", "south"), (6, 6, "t3_malle_pompier", "south"), (18, 6, "etabli_outils", "south"), (12, 11, "t3_motopompe", "south"), (13, 16, "t3_etagere_garage_tombee", "south"),
                       (20, 19, "t2_servante", "west")):
        coin(v, x, 1, z, n, f)
    lampes(v, 5, [(6, 12), (12, 12), (18, 12), (12, 18)], eteintes=(1,))
    v.boite(3, 0, 22, 35, 0, 25, BETON_P)
    v.usure(3, 1, 5, 35, 15, 21, M, "lime_concrete", 0.10)
    v.entree(6, 24, "south")
    v.entree(33, 24, "south", principale=False)


@batiment("aero_baraquement", "militaire", (52, 18, 23), niveau=4, zones=("aerodrome",), cave=3, unique=True,
          note="baraquement à deux niveaux le long d'un couloir : huit chambrées, douches, salle de détente ; le bout est a brûlé, toit et plancher sont tombés jusqu'au rez-de-chaussée")
def aero_baraquement(v, alea, o):
    M, P, S, I = CREPI, BETON, SOMBRE, CREPI_U
    # une travée de chambrée : 6 de large + cloison
    n = ["##==##", "B..B..", ",..,..", "......", "V.C.T,"]
    nb = ["##==##", "B..B..", ",..,..", "......", "V.V.c."]
    s = ["V..C.x", "......", "B..B..", ",..,..", "##==##"]
    m = ["#"] + ["+"] * 4
    bord = ["#"] * 5
    esc = ["##==##", "......", "......", "......", "......"]
    san = ["##==##", "L.L.L.", "......", "......", "d.d.tt"]
    nord = colle(bord, esc, m, n, m, nb, m, san, m, n, m, nb, bord)
    sud = colle(["+"] * 4 + ["#"], ["K,..k.", ".n....", "......", "p....q", "##11##"], ["+"] * 4 + ["#"], s, ["+"] * 4 + ["#"], s, ["+"] * 4 + ["#"], ["Y,..G.", "......", ".J,...", "S,.S,.", "##==##"], ["+"] * 4 + ["#"], s, ["+"] * 4 + ["#"], s, ["#"] * 5)
    W = len(nord[0])
    sud[0:4] = ["#" + l[1:] for l in sud[0:4]]
    cn = list("+" * W)
    cs = list("+" * W)
    for i in range(6):                                               # une porte par travée, de part et d'autre du couloir
        cn[1 + 7 * i + 3], cs[1 + 7 * i + 2] = "^", "v"
    cn[2], cn[3], cn[4], cs[3], cs[4] = "o", "o", "+", "o", "o"
    cn[0] = cn[-1] = cs[0] = cs[-1] = "#"
    couloir = ["<" + "." * (W - 2) + ">", "#" + "." * (W - 2) + "#"]
    plan = nord + ["".join(cn)] + couloir + ["".join(cs)] + sud
    leg = {"B": "lit_superpose s", "V": "casier_militaire s", "C": "t4_casier_militaire s", "c": "t4_casier_militaire_ouvert s", "T": "table_cuisine s", "x": "t4_sac_marin s", "L": "lavabo_colonne s; miroir_mural s 2", "d": "douche n", "t": "toilettes n",
           "K": "t4_bureau_militaire s", "k": "t4_classeur_metal s", "n": "chaise_bureau n", "p": "plante_morte n", "q": "t4_armoire_fusils_ouverte n", "Y": "meuble_tele s", "G": "t1_distributeur_snacks s", "J": "table_basse s", "S": "canape_use n"}
    x0, z0 = 3, 4
    nz = len(plan)
    X1, Z1 = x0 + W - 1, z0 + nz - 1
    etage(v, 0, 4, plan, leg, x0, z0, mur=M, cloison=I, sol="d:linoleum_vert", vitre=VITRE_G, porte="b:door_office", portes={"1": "birch_door s", "<": "d:porte_douane w", ">": "d:porte_douane e"}, bas="d:beton_peint_vert", hbas=2, lum=0.55, plafond=P,
          sols=[(x0 + 22, z0 + 1, x0 + 27, z0 + 4, "d:carrelage_blanc")])
    haut = [l.replace("K", ".").replace("k", ".").replace("q", ".").replace("n", ".").replace("p", ".").replace("1", "=").replace("Y", "V").replace("G", "C").replace("J", ".").replace("S", ".").replace("<", "=").replace(">", "=").replace("x", ".").replace("c", "V") for l in plan]
    haut[7], haut[8] = "#" + haut[7][1:-1] + "#", haut[8]
    etage(v, 5, 3, haut, leg, x0, z0, mur=M, cloison=I, sol="d:linoleum_vert", vitre=VITRE_G, porte="b:door_office", bas="d:beton_peint_vert", hbas=2, lum=0.55, plafond=P, sols=[(x0 + 22, z0 + 1, x0 + 27, z0 + 4, "d:carrelage_blanc")])
    # escalier dans la première travée nord
    v.vide(x0 + 1, 5, z0 + 1, x0 + 5, 5, z0 + 3)
    v.volee(x0 + 1, 1, z0 + 1, "east", 5, "polished_deepslate_stairs", 2, sous=I, degager=4)
    v.boite(x0 + 6, 5, z0 + 1, x0 + 6, 5, z0 + 4, "d:linoleum_vert")
    rail(v, x0 + 1, z0 + 3, x0 + 5, z0 + 3, 6, "north")
    v.murs(x0, -3, z0, X1, -1, Z1, P)
    # dehors : bandeaux, allèges, perron, toit de tôle à deux pentes, cheminées
    for y in (0, 4, 5, 9):
        for x in range(x0, X1 + 1):
            for z in (z0, Z1):
                v.pose(x, y, z, P)
        for z in range(z0, Z1 + 1):
            for x in (x0, X1):
                v.pose(x, y, z, P)
    for x in [x0] + [x0 + 7 * i for i in range(1, 7)]:
        for z, d in ((z0, -1), (Z1, 1)):
            v.boite(x, -2, z + d, x, 8, z + d, P)
            v.pose(x, 9, z + d, "d:beton_banche_dalle[type=bottom]")
    v.boite(x0, 9, z0, X1, 9, Z1, P)
    v.toit_pentes(x0, z0, X1, Z1, 10, "d:tole_grise_escalier", axe="x", pignon=M, debord=1, faitage="d:tole_grise", pente=0.5)
    v.a[v.cave + 10:][v.a[v.cave + 10:] == 1] = 0
    v.boite(4, 0, Z1 + 1, 9, 0, Z1 + 3, LINO)
    v.boite(4, 4, Z1 + 1, 9, 4, Z1 + 2, "d:beton_banche_dalle[type=top]")
    for x in (4, 9):
        v.boite(x, 1, Z1 + 2, x, 3, Z1 + 2, P)
    socle(v, x0, z0, X1, Z1, P, 1, de=M)
    v.usure(x0, 1, z0, X1, 9, Z1, M, CREPI_U, 0.14)
    # le bout est : obus incendiaire ; toit et plancher tombés, le rez-de-chaussée reste ouvert sur le ciel
    toit_effondre(v, X1 - 9, z0 + 1, X1 - 1, Z1 - 1, vers="east", matiere="d:tole_grise")
    plancher_effondre(v, X1 - 8, z0 + 1, X1 - 1, z0 + 5, 5, vers="west", matiere=P)
    incendie(v, X1 - 15, 0, z0, X1, 9, Z1, 0.62)
    v.entree(6, Z1 + 3, "south")
    v.entree(1, z0 + 6, "west", principale=False)


@batiment("aero_mess", "militaire", (46, 13, 29), niveau=4, zones=("aerodrome",), cave=3, unique=True,
          note="mess des équipages : grande salle ronde vitrée sous une dalle mince, bar au centre, cuisine, réserve de vivres, terrasse au sud")
def aero_mess(v, alea, o):
    w = Volume(46, 13, 36, cave=3, nom=v.nom, graine=int(alea.integers(1 << 30)))
    _mess(w)
    loger(v, w, 0, 0, -5)                                            # emprise au plus juste : la voie ferrée passe derrière


def _mess(v):
    M, P, S, SOL = BRIQUE_B, BETON, SOMBRE, "d:parquet_sombre"
    cx, cz, R = 14, 18, 10
    # rotonde : parquet, vitrage entre meneaux, dalle ronde débordante, lanterneau
    for x, z in disque(cx, cz, R):
        v.pose(x, -1, z, P)
        v.pose(x, 0, z, SOL)
        v.vide(x, 1, z, x, 4, z)
    for x, z in disque(cx, cz, R, True):
        a = math.degrees(math.atan2(z - cz, x - cx)) % 30
        v.boite(x, -3, z, x, 0, z, P)
        v.boite(x, 1, z, x, 4, z, P if a < 7 else VITRE)
        if a >= 7:
            v.pose(x, 1, z, M)
    for x, z in disque(cx, cz, R + 2):
        v.pose(x, 5, z, P)
        v.pose(x, 6, z, "gravel")
    for x, z in disque(cx, cz, R + 2, True):
        v.pose(x, 6, z, S)
    for x, z in disque(cx, cz, 4.3):
        haut = math.hypot(x - cx, z - cz) <= 3.4
        v.vide(x, 5, z, x, 7, z) if haut else v.boite(x, 6, z, x, 7, z, VITRE_G)
        v.pose(x, 8, z, "d:tole_grise")
    # lien couvert vers la cuisine, comptoir de service
    v.boite(22, -3, 13, 26, 0, 21, P)
    v.boite(22, 0, 14, 26, 0, 20, SOL)
    for z in (13, 21):
        v.boite(24, 1, z, 26, 4, z, M)
    v.boite(22, 5, 12, 26, 5, 22, P)
    v.vide(22, 1, 14, 26, 4, 20)
    plan = ["####==###==######",
            "#G,.g,.K,+A..a.a#",
            "#........+......#",
            "#J,......o......#",
            "#,,..j...+......>",
            "+++++o+++++++o+++",
            "oE.Q.QU.u.f..R.r#",
            "o...............=",
            "o..T,..T,.......=",
            "o...............#",
            "o..UU.c,.C......#",
            "o..............H=",
            "o...............=",
            "+++++o++++++++o++",
            "#L.L...+V.V.W...#",
            "#......+.....n.D#",
            "#t.t...+.......,>",
            "##==###+##===####"]
    leg = {"G": "nourriture4_etagere_conserves s", "g": "etagere_conserves s", "K": "nourriture4_etagere_conserves_penchee s", "J": "nourriture3_etagere_conserves_tombee s", "j": "cartons_eventres s", "A": "refrigerateur s", "a": "nourriture3_refrigerateur s",
           "E": "cuisine_evier s", "Q": "cuisine_plaques s; cuisine_hotte s 2", "U": "cuisine_meuble_bas s", "u": "nourriture3_cuisine_meuble_bas s", "f": "cuisine_meuble_casse s", "R": "refrigerateur_ouvert s", "r": "nourriture4_refrigerateur s", "T": "table_cuisine s",
           "c": "table_renversee s", "C": "chariot_courses s", "H": "t3_extincteurs w", "L": "lavabo_colonne s; miroir_mural s 2", "t": "toilettes n", "V": "casier_militaire s", "W": "t4_casier_militaire_ouvert s", "n": "chaise_bureau e", "D": "t4_bureau_militaire w"}
    etage(v, 0, 4, plan, leg, 26, 8, mur=M, cloison=CREPI, sol=LINO, vitre=VITRE_G, porte="spruce_door", bas="d:carrelage_blanc", hbas=2, lum=0.6, plafond=P, sols=[(26, 14, 41, 20, "d:carrelage_blanc"), (27, 22, 32, 24, "d:carrelage_blanc")])
    terrasse(v, 26, 8, 42, 25, 5, dalle=P, acrotere=P)
    v.boite(26, 5, 13, 26, 6, 21, P)
    ventilation(v, 36, 6, 16)
    v.boite(29, 6, 14, 29, 8, 14, "d:conduit")
    for z in range(15, 20):
        v.meuble(25, 1, z, "comptoir_accueil", "west")
    # bar rond et poteaux
    for x, z in disque(cx, cz, 3.1, True):
        if x > cx - 3:
            v.pose(x, 1, z, SOL)
            v.pose(x, 2, z, "d:beton_banche_dalle[type=bottom]")
    v.boite(cx, 1, cz, cx, 7, cz, P)
    for x, z, n, f in ((cx + 1, cz - 1, "t1_bibliotheque", "east"), (cx + 1, cz + 1, "refrigerateur", "east")):
        coin(v, x, 1, z, n, f)
    for k in range(6):
        x, z = round(cx + 6.2 * math.cos(k * math.pi / 3 + 0.5)), round(cz + 6.2 * math.sin(k * math.pi / 3 + 0.5))
        v.boite(x, 1, z, x, 4, z, P)
    for x, z, f in ((cx - 1, cz - 4, "south"), (cx + 1, cz - 4, "south"), (cx - 1, cz + 4, "north"), (cx + 4, cz + 1, "west")):
        if v.libre(x, 1, z):
            coin(v, x, 1, z, "tabouret_bar", f)
    # tables le long du vitrage, quelques-unes renversées
    semer(v, 1, [(5, 14, "table_cuisine", "west"), (6, 14, "chaise_bois", "west"), (4, 18, "table_cuisine", "west"), (5, 19, "chaise_bois", "west"), (6, 21, "table_renversee", "west"), (8, 24, "chaise_bois_renversee", "south"), (10, 26, "table_cuisine", "south"), (10, 25, "chaise_bois", "south"),
                 (17, 26, "table_cuisine", "south"), (18, 25, "chaise_bois", "south"), (21, 23, "table_cuisine", "west"), (20, 24, "chaise_bois_renversee", "east"), (9, 10, "table_cuisine", "south"), (9, 11, "chaise_bois", "north"), (17, 11, "table_renversee", "south"),
                 (21, 13, "t1_distributeur_snacks", "west"), (7, 11, "t4_sac_a_dos", "south"), (19, 12, "plante_renversee", "south"), (7, 25, "plante_morte", "north"), (12, 10, "meuble_tele", "south"), (16, 27, "t3_sac_tactique", "north")])
    for x, z in ((8, 14), (20, 16), (9, 23), (18, 22)):
        if v.libre(x, 4, z):
            v.pose(x, 4, z, "d:lampe_suspendue[taille=moyen]")
    # portes : sud sur la terrasse, nord sur la cour
    v.vide(13, 1, 27, 15, 3, 28)
    v.vide(13, 1, 8, 15, 3, 9)
    for z in (28, 8):
        for x in (12, 16):
            v.boite(x, 1, z, x, 4, z, P)
        v.boite(13, 4, z, 15, 4, z, P)
    v.boite(4, 0, 29, 24, 0, 33, LINO)
    v.boite(12, 0, 5, 16, 0, 7, LINO)
    semer(v, 1, [(6, 30, "parasol", "south"), (7, 30, "d:table_bistrot", "south"), (7, 31, "d:chaise_bistrot", "north"), (20, 30, "parasol", "south"), (21, 31, "d:table_bistrot", "south"), (19, 32, "transat", "south"), (10, 32, "transat", "south"), (23, 30, "t1_poubelle_cuisine", "south")])
    v.murs(26, -3, 8, 42, -1, 25, P)
    socle(v, 26, 8, 42, 25, P, 0, de=M)
    v.boite(43, 0, 11, 45, 0, 13, LINO)
    v.boite(43, 0, 23, 45, 0, 25, LINO)
    v.usure(26, 1, 8, 42, 4, 25, M, "lime_concrete", 0.10)
    v.entree(14, 31, "south")
    v.entree(14, 6, "north", principale=False)
    v.entree(44, 12, "east", principale=False)
