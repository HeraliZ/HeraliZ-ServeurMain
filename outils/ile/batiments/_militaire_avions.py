"""Avions et hélicoptères en blocs (silhouette juste, un bloc = un mètre). Nez au SUD ; chaque fonction renvoie un Volume à coller (tourner avec quarts)."""
from _militaire import *  # noqa: F401,F403
from _militaire import Volume, B, avec, coin

K, G = "d:carlingue_kaki", "d:carlingue_grise"


class Sym:
    """Pose en miroir de part et d'autre de l'axe cx."""

    def __init__(self, v, cx):
        self.v, self.cx = v, cx

    def p(self, dx, y, z, e):
        i = B.ID(e)
        self.v.pose(self.cx + dx, y, z, i)
        if dx:
            self.v.pose(self.cx - dx, y, z, B.miroir_id(i))

    def b(self, dx0, y0, z0, dx1, y1, z1, e):
        for dx in range(min(dx0, dx1), max(dx0, dx1) + 1):
            for y in range(min(y0, y1), max(y0, y1) + 1):
                for z in range(min(z0, z1), max(z0, z1) + 1):
                    self.p(dx, y, z, e)


def st(m, face, haut=False):
    return "%s_escalier[facing=%s,half=%s]" % (m, face, "top" if haut else "bottom")


def da(m, t="bottom"):
    return "%s_dalle[type=%s]" % (m, t)


def transport(epave=False, graine=0, charge=True):
    """Avion de transport à quatre hélices, aile haute, rampe arrière baissée (43 x 16 x 36)."""
    v = Volume(43, 16, 37, cave=0, nom="avion_transport", graine=graine)
    s = Sym(v, 21)
    # fuselage : z 9 à 28
    for z in range(9, 29):
        s.b(0, 1, z, 1, 1, z, da(G, "top"))
        s.p(2, 1, z, da(G, "top"))
        s.b(0, 2, z, 2, 2, z, TOLE)
        s.p(3, 2, z, st(G, "west", True))
        s.p(3, 3, z, G)
        s.b(3, 4, z, 3, 5, z, K)
        s.p(3, 6, z, st(K, "west"))
        s.b(0, 6, z, 2, 6, z, K)
        s.b(0, 7, z, 1, 7, z, da(K))
        s.b(0, 3, z, 2, 5, z, "air")
    # arrière relevé : z 1 à 8, ouvert dessous (rampe)
    for z in range(1, 9):
        l = 3 if z >= 5 else 2 if z >= 3 else 1
        bas = {8: 3, 7: 3, 6: 4, 5: 4, 4: 5, 3: 5, 2: 6, 1: 6}[z]
        for y in range(bas, 6):
            s.p(l, y, z, K if y > 3 else G)
        s.b(0, 6, z, l - 1, 6, z, K)
        s.p(l, 6, z, st(K, "west"))
        if z >= 3:
            s.b(0, max(3, bas - 1), z, l - 1, 5, z, "air")
            s.b(0, 7, z, 1, 7, z, da(K))
    s.p(0, 6, 0, da(K, "top"))
    for x in (0, 1):
        s.p(x, 5, 3, st(K, "north", True)) if x == 0 else None
    s.b(0, 5, 2, 1, 5, 2, st(K, "north", True))
    s.p(0, 6, 1, K)
    # rampe : trois demi-marches
    s.b(0, 2, 8, 2, 2, 8, "d:tole_larmee_dalle[type=bottom]")
    s.b(0, 1, 7, 2, 1, 7, "d:tole_larmee_dalle[type=top]")
    s.b(0, 1, 6, 2, 1, 6, "d:tole_larmee_dalle[type=bottom]")
    s.p(3, 2, 8, "air")
    # poste de pilotage : z 29 à 33
    for z, l in ((29, 3), (30, 2), (31, 2)):
        s.b(0, 1, z, l - 1, 1, z, da(G, "top"))
        s.b(0, 2, z, l, 2, z, G)
        s.b(0, 3, z, l, 3, z, G)
        s.b(0, 4, z, l, 4, z, K)
    s.b(0, 3, 29, 2, 3, 29, TOLE)
    s.b(0, 4, 29, 2, 5, 29, "air")
    s.b(0, 4, 30, 1, 4, 30, "air")
    s.p(3, 4, 29, K)
    s.p(3, 5, 29, "black_stained_glass")
    s.p(3, 6, 29, st(K, "west"))
    s.b(0, 6, 29, 2, 6, 29, K)
    s.b(0, 7, 29, 1, 7, 29, st(K, "north"))
    s.b(0, 5, 30, 1, 5, 30, "air")
    s.p(2, 5, 30, "black_stained_glass")
    s.b(0, 6, 30, 1, 6, 30, st(K, "north"))
    s.p(2, 6, 30, da(K))
    s.b(0, 5, 31, 1, 5, 31, "black_stained_glass")
    s.p(2, 5, 31, st(K, "north"))
    s.p(2, 4, 31, K)
    s.b(0, 4, 31, 1, 4, 31, K)
    s.p(3, 2, 29, st(G, "west", True))
    s.b(0, 4, 32, 1, 4, 32, st(K, "north"))
    s.b(0, 3, 32, 1, 3, 32, SOMBRE)
    s.p(2, 3, 32, st(K, "north"))
    s.b(0, 2, 32, 1, 2, 32, st(G, "north", True))
    s.p(0, 3, 33, da("d:carlingue_grise", "bottom"))
    s.p(3, 3, 29, G)
    # cloison et marche du poste de pilotage
    s.b(1, 3, 28, 2, 5, 28, K)
    v.boite(21, 3, 28, 21, 5, 28, "air")
    v.pose(21, 3, 28, "d:tole_larmee_dalle[type=bottom]")
    # aile haute
    for dx in range(0, 21):
        bord = 21 - (dx // 8)
        fuite = 14 + (dx // 6)
        for z in range(fuite, bord + 1):
            if dx <= 9:
                s.p(dx, 7, z, K)
            else:
                s.p(dx, 7, z, da(K, "top"))
        if dx > 1:
            s.p(dx, 7, bord + 1, da(K, "top")) if dx <= 9 else None
    s.b(0, 7, 13, 1, 7, 13, st(K, "south"))
    # moteurs et hélices
    for dx in (7, 13):
        s.b(dx, 6, 17, dx, 6, 24, K)
        s.p(dx, 6, 16, st(K, "south", True))
        s.b(dx, 7, 21, dx, 7, 24, st(K, "north") if False else K)
        s.p(dx, 7, 24, st(K, "north"))
        s.p(dx, 5, 23, da(K, "top"))
        s.p(dx, 5, 22, da(K, "top"))
        s.p(dx, 6, 25, "polished_blackstone_button[face=wall,facing=south]")
        if not (epave and dx == 13):
            for k in (1, 2):
                s.p(dx, 6 + k, 25, "chain[axis=y]")
                s.p(dx, 6 - k, 25, "chain[axis=y]")
                s.p(dx + k, 6, 25, "chain[axis=x]")
                s.p(dx - k, 6, 25, "chain[axis=x]")
    # train
    s.b(4, 2, 14, 4, 2, 20, G)
    s.p(4, 2, 21, st(G, "north"))
    s.p(4, 2, 13, st(G, "south"))
    s.b(4, 3, 14, 4, 3, 20, da(G))
    for z in (15, 16, 18, 19):
        s.p(4, 1, z, "d:pneu[axis=x]")
    s.p(1, 1, 29, "air")
    v.pose(21, 1, 28, "d:pneu[axis=x]")
    # empennage
    for y in range(7, 14):
        z1 = 7 - int((y - 7) * 0.7)
        for z in range(0, z1):
            v.pose(21, y, z, K)
        v.pose(21, y, z1, st(K, "north"))
    v.pose(21, 14, 0, da(K))
    v.pose(21, 14, 1, da(K))
    v.pose(21, 14, 2, da(K))
    for dx in range(1, 8):
        for z in range(0 if dx < 5 else 0, 5 - dx // 3):
            s.p(dx, 7, z, da(K, "bottom"))
    # porte latérale ouverte, deux hublots
    v.boite(18, 3, 25, 18, 4, 25, "air")
    v.pose(17, 2, 25, "d:tole_larmee_escalier[facing=east,half=bottom]")
    v.pose(16, 1, 25, "d:tole_larmee_escalier[facing=east,half=bottom]")
    v.pose(17, 1, 25, "d:tole_larmee")
    for z in (12, 23):
        s.p(3, 4, z, "gray_stained_glass")
    # intérieur
    for z in range(10, 27):
        if z not in (24, 25, 26):
            for x in (19, 23):
                if v.libre(x, 3, z):
                    v.pose(x, 3, z, "d:bache_kaki_dalle[type=bottom]")
    if charge:
        for x, z, n, f in ((20, 12, "t5_palette_largage", "north"), (20, 16, "t5_sac_parachute", "north"), (22, 18, "t4_caisse_bois_longue", "west"), (20, 21, "t5_caisse_mines", "north"), (22, 23, "t4_cantine", "west")):
            coin(v, x, 3, z, n, f)
        coin(v, 19, 3, 26, "t5_sac_radio", "east")
        coin(v, 23, 3, 26, "t4_sac_infirmier", "west")
    coin(v, 20, 4, 30, "d:console_navigation", "north")
    coin(v, 22, 4, 30, "d:console_navigation", "north")
    v.pose(21, 4, 30, "air")
    coin(v, 20, 4, 29, "d:siege_avion", "south")
    coin(v, 22, 4, 29, "d:siege_avion", "south")
    v.notes["entrees"] = [{"p": [21, 1, 5], "face": "north", "principale": True}, {"p": [15, 1, 25], "face": "west", "principale": False}]
    return v


def chasseur(etat="entier", graine=0):
    """Avion de chasse à aile en delta (15 x 9 x 23). etat : entier, abime (aile arrachée, verrière partie, traces de feu)."""
    v = Volume(15, 9, 23, cave=0, nom="avion_chasse", graine=graine)
    s = Sym(v, 7)
    N = "polished_blackstone"
    # fuselage : 3 de large, 2 de haut (de 1,5 à 3,5), arrondi
    for z in range(1, 18):
        s.p(0, 2, z, G)
        s.p(0, 1, z, da(G, "top"))
        s.p(0, 3, z, G if z <= 7 or z in (12, 13) else da(G))
    for z in range(2, 16):
        s.p(1, 2, z, G if 5 <= z <= 14 else st(G, "west"))
    for z in range(6, 14):                                           # épaules des entrées d'air
        s.p(1, 3, z, da(G))
        s.p(1, 1, z, da(G, "top"))
    s.p(1, 2, 15, N)                                                 # bouches d'air
    s.p(1, 2, 16, st(G, "west"))
    # verrière
    s.p(0, 3, 14, "black_stained_glass")
    s.p(0, 3, 15, "black_stained_glass")
    s.p(0, 3, 16, N + ("_slab[type=bottom]" if etat == "abime" else "_stairs[facing=north]"))
    s.p(0, 3, 17, da(G))
    # nez effilé
    s.p(0, 2, 18, G)
    s.p(0, 1, 18, da(G, "top"))
    s.p(0, 2, 19, G)
    s.p(0, 3, 18, 0)
    s.p(0, 2, 20, da(G))
    s.p(0, 2, 21, "chain[axis=z]")
    # tuyère
    s.p(0, 2, 0, "d:pneu[axis=z]")
    # aile delta et empennage
    for dx in range(2, 7):
        for z in range(4 if dx < 6 else 3, int(round(14 - (dx - 1) * 1.9)) + 1):
            s.p(dx, 2, z, da(G))
    for dx, z0, z1 in ((2, 0, 2), (3, 0, 1)):
        s.b(dx, 2, z0, dx, 2, z1, da(G))
    s.p(1, 2, 1, da(G))
    # dérive mince, en flèche
    for y, z0, z1 in ((4, 1, 7), (5, 0, 5), (6, 0, 4), (7, 0, 2)):
        for z in range(z0, z1 + 1):
            v.pose(7, y, z, "d:panneau_polaire_gris_mur")
    # train
    s.p(2, 1, 7, "d:pneu[axis=x]")
    v.pose(7, 1, 16, "d:pneu[axis=x]")
    # points d'emport sous l'aile
    for z in (7, 8, 9):
        s.p(4, 1, z, "polished_blackstone_button[face=ceiling,facing=north]") if z == 8 else None
    if etat == "abime":
        for z in range(0, 15):                                       # aile est arrachée
            for x in range(9, 15):
                if v.lire(x, 2, z) and x - 9 + z * 0.25 > 2.2:
                    v.pose(x, 2, z, 0)
        v.pose(9, 1, 7, 0)
        v.pose(9, 1, 6, da(G))
        for x, z in ((11, 6), (12, 6), (12, 5), (13, 5), (11, 5), (13, 4), (12, 4)):       # morceau tombé
            v.pose(x, 1, z, da(G))
        for x, y, z in ((7, 3, 5), (7, 3, 6), (8, 2, 5), (8, 2, 6), (6, 2, 6), (7, 3, 4)):
            v.pose(x, y, z, "d:panneau_carlingue_brule")
        for x, y, z in ((8, 2, 10), (6, 2, 12), (7, 2, 18)):
            v.pose(x, y, z, "d:panneau_carlingue_use")
        v.pose(7, 3, 14, "air")                                      # verrière partie, siège éjecté
        v.pose(7, 3, 15, "air")
        for x, z in ((10, 13), (4, 2), (11, 9)):
            v.pose(x, 1, z, "d:gravats[taille=petit]")
    return v


def liaison(demonte=False, graine=0):
    """Bimoteur de liaison à aile basse (25 x 12 x 19). demonte : sur vérins, aile gauche déposée, nez ouvert, un moteur en moins."""
    v = Volume(27, 12, 19, cave=0, nom="avion_liaison", graine=graine)
    s = Sym(v, 13)
    b = 1 if demonte else 0
    C, H = "d:panneau_carlingue_bande", "d:panneau_carlingue"
    for z in range(3, 15):
        s.b(0, 2 + b, z, 1, 2 + b, z, da(G, "top"))
        s.p(0, 3 + b, z, H)
        s.p(0, 4 + b, z, H)
        s.p(1, 3 + b, z, C)
        s.p(1, 4 + b, z, "d:hublot_carlingue[facing=east]" if z % 2 == 0 and 4 <= z <= 12 else H)
        s.b(0, 5 + b, z, 1, 5 + b, z, da(G))
    v.pose(12, 4 + b, 11, "d:hublot_carlingue_use[facing=west]")
    # nez et poste de pilotage
    s.p(1, 4 + b, 14, "black_stained_glass")
    s.b(0, 4 + b, 15, 1, 4 + b, 15, "black_stained_glass" if not demonte else "gray_stained_glass")
    s.b(0, 5 + b, 14, 1, 5 + b, 14, st(G, "north"))
    s.b(0, 5 + b, 15, 1, 5 + b, 15, 0)
    s.b(0, 3 + b, 15, 1, 3 + b, 15, H)
    s.b(0, 2 + b, 15, 1, 2 + b, 15, da(G, "top"))
    if demonte:
        s.b(0, 3 + b, 16, 1, 3 + b, 16, "jack_o_lantern[facing=south]")
        for x, z in ((17, 17), (18, 17)):
            v.pose(x, 1, z, da(G))
    else:
        s.b(0, 3 + b, 16, 1, 3 + b, 16, st(G, "north"))
        s.p(0, 3 + b, 17, da(G))
    # queue
    for z in range(0, 3):
        s.p(0, 4 + b, z, H)
        s.p(1, 4 + b, z, st(G, "west", True)) if z == 2 else None
        s.p(0, 5 + b, z, G)
    s.p(1, 3 + b, 2, 0)
    s.p(0, 3 + b, 2, st(G, "south", True))
    for y, z1 in ((6, 3), (7, 2), (8, 2), (9, 1)):
        for z in range(0, z1 + 1):
            v.pose(13, y + b, z, "d:panneau_polaire_gris_mur")
    for dx in range(1, 6):
        s.b(dx, 5 + b, 0, dx, 5 + b, 1, da(G))
    # aile basse
    for dx in range(2, 13):
        for z in range(6 + dx // 6, 11):
            s.p(dx, 2 + b, z, da(G, "top") if dx > 3 else G)
    # moteurs
    s.b(4, 2 + b, 5, 4, 2 + b, 12, G)
    s.b(4, 3 + b, 6, 4, 3 + b, 11, da(G))
    s.p(4, 2 + b, 13, SOMBRE + "_slab[type=top]")
    for k in (1, 2):
        s.p(4, 2 + b + k, 13, "chain[axis=y]")
        s.p(4 - k, 2 + b, 13, "chain[axis=x]")
        s.p(4 + k, 2 + b, 13, "chain[axis=x]")
        if k == 1:
            s.p(4, 2 + b - k, 13, "chain[axis=y]")
    if demonte:
        for x in range(0, 11):                                       # aile ouest déposée : nervures apparentes à l'emplanture
            for z in range(4, 15):
                for y in range(1, 8):
                    if v.lire(x, y, z):
                        v.pose(x, y, z, 0)
        v.boite(11, 2 + b, 6, 11, 2 + b, 10, "iron_bars")
        v.boite(17, 2 + b, 9, 17, 3 + b, 14, 0)                      # moteur est déposé
        v.boite(15, 2 + b, 13, 19, 6, 13, 0)
        v.pose(17, 2 + b, 9, SOMBRE)
        for x, z in ((13, 4), (12, 13), (14, 13), (18, 8), (22, 8)):  # vérins
            v.boite(x, 1, z, x, 1 + b, z, "d:tole_larmee_mur")
    else:
        s.p(4, 1, 8, "d:pneu[axis=x]")
        v.pose(13, 1, 14, "d:pneu[axis=x]")
    return v


def aile_deposee(v, x, y, z):
    """Aile posée sur tréteaux, le long de z (12 de long, 5 de corde), coin nord-ouest en (x, z)."""
    for i in range(12):
        for k in range(5 - i // 6):
            v.pose(x + k, y + 1, z + i, da(G))
    for i in (2, 8):
        for k in (0, 3):
            v.pose(x + k, y, z + i, "u:echaf_croix[facing=south]")


def helicoptere(etat="entier", graine=0):
    """Hélicoptère de transport (17 x 8 x 23), nez au sud. etat : entier ; ecrase (sans rotor, poutre de queue cassée, couché dans la terre : le crash y ajoute ses débris)."""
    v = Volume(19, 9, 25, cave=0, nom="helicoptere", graine=graine)
    s = Sym(v, 9)
    # cabine : z 9 à 18, 3 dedans, 5 dehors
    for z in range(10, 19):
        s.b(0, 1, z, 1, 1, z, da(K, "top"))
        s.p(2, 1, z, st(K, "west", True))
        s.b(0, 2, z, 1, 3, z, "air")
        s.p(2, 2, z, K)
        s.p(2, 3, z, K)
        s.b(0, 4, z, 1, 4, z, K)
        s.p(2, 4, z, st(K, "west"))
    for z in (12, 13, 14):                                           # portes latérales coulissées
        s.p(2, 2, z, "air")
        s.p(2, 3, z, "air")
    s.p(2, 3, 16, "gray_stained_glass")
    # nez vitré
    s.p(2, 3, 18, "black_stained_glass")
    s.b(0, 3, 19, 1, 3, 19, "black_stained_glass")
    s.p(2, 3, 19, st(K, "north"))
    s.p(2, 2, 19, K)
    s.b(0, 2, 19, 1, 2, 19, K)
    s.b(0, 4, 19, 1, 4, 19, st(K, "north"))
    s.b(0, 1, 19, 1, 1, 19, da(K, "top"))
    s.b(0, 2, 20, 1, 2, 20, st(K, "north"))
    s.p(0, 1, 20, da(K, "top"))
    # cloison arrière, turbines, mât
    s.b(0, 2, 10, 1, 3, 10, K)
    s.b(0, 5, 11, 1, 5, 16, K)
    s.b(0, 5, 17, 1, 5, 17, st(K, "north"))
    s.b(0, 5, 10, 1, 5, 10, st(K, "south"))
    s.p(1, 5, 9, "d:pneu[axis=z]") if False else None
    v.boite(9, 6, 14, 9, 7, 14, SOMBRE)
    # poutre de queue
    casse = etat == "ecrase"
    for z in range(1, 10):
        if casse and z in (4, 5):
            continue
        y = 3 if not (casse and z < 4) else 1
        s.p(0, y, z, K)
        s.p(1, y, z, st(K, "west", True)) if z >= 7 else None
        s.p(0, y + 1, z, da(K)) if z >= 6 else None
    s.p(1, 4, 9, st(K, "west"))
    y = 1 if casse else 3
    for k in range(1, 4):
        v.pose(9, y + k, 1, K if k < 3 else da(K))
        if k < 3:
            v.pose(9, y + k, 2, st(K, "north"))
    s.b(1, y + 1, 1, 3, y + 1, 1, da(K))
    if not casse:
        for d in (1, 2):                                             # rotor de queue
            v.pose(10, 5 + d, 1, "chain[axis=y]")
            v.pose(10, 5 - d, 1, "chain[axis=y]")
        for d in range(1, 9):                                        # quatre pales un peu tombantes
            e = "polished_deepslate_slab[type=%s]"
            for x, z in ((9 + d, 14), (9 - d, 14), (9, 14 + d), (9, 14 - d)):
                v.pose(x, 7, z, e % "bottom") if d < 6 else v.pose(x, 6, z, e % "top")
        for z in (12, 17):                                           # patins
            s.p(2, 0, z, 0)
        for z in range(11, 19):
            s.p(2, 0, z, 0)
    # intérieur
    for x, z, n, f in ((8, 18, "d:siege_avion", "south"), (10, 18, "d:siege_avion", "south")):
        coin(v, x, 2, z, n, f)
    v.pose(9, 2, 18, "air")
    return v
