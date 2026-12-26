"""Avion de transport en blocs (on entre dedans ; un bloc = un mètre), nez au SUD : renvoie un Volume à coller. Les autres appareils sont de vrais modèles : _grands.poser_grand."""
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
    s.p(0, 5, 3, st(K, "north", True))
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
        if 1 < dx <= 9:
            s.p(dx, 7, bord + 1, da(K, "top"))
    s.b(0, 7, 13, 1, 7, 13, st(K, "south"))
    # moteurs et hélices
    for dx in (7, 13):
        s.b(dx, 6, 17, dx, 6, 24, K)
        s.p(dx, 6, 16, st(K, "south", True))
        s.b(dx, 7, 21, dx, 7, 24, K)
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
        for z in range(0, 5 - dx // 3):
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
