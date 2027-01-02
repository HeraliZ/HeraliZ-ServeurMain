"""Cases invisibles : un petit jeu de formes de collision, et les côtés qui arrêtent la lumière. Une case = (forme, côtés de lumière, lampe)."""
# boîtes en seizièmes de bloc
COTE = {"north": (0, 0, 0, 16, 16, 2), "south": (0, 0, 14, 16, 16, 16), "west": (0, 0, 0, 2, 16, 16), "east": (14, 0, 0, 16, 16, 16)}
EPAIS = {"west": (0, 0, 0, 5, 16, 16), "east": (11, 0, 0, 16, 16, 16)}
LETTRE = {"north": "n", "south": "s", "west": "o", "east": "e"}
BOITES = {"vide": [], "plein": [(0, 0, 0, 16, 16, 16)], "demi": [(0, 0, 0, 16, 8, 16)], "haut": [(0, 8, 0, 16, 16, 16)], "poteau": [(7, 0, 7, 9, 16, 9)], "tapis": [(0, 0, 0, 16, 1, 16)],
          "marche_s": [(0, 0, 0, 16, 16, 8), (0, 0, 8, 16, 8, 16)], "gaz": [(2, 0, 2, 12, 8, 14)],
          "grille_x": [(0, 0, 7, 16, 16, 9)], "grille_z": [(7, 0, 0, 9, 16, 16)], "barbele_x": [(0, 0, 2, 16, 8, 9)], "barbele_z": [(7, 0, 0, 14, 8, 16)]}


def boites(forme):
    """Une forme : des morceaux joints par « + » (paroi_n, bout_e, haut...)."""
    o = []
    for q in forme.split("+"):
        if q.startswith("paroi_"):
            o.append(COTE[{v: k for k, v in LETTRE.items()}[q[6:]]])
        elif q.startswith("bout_"):
            o.append(EPAIS[{v: k for k, v in LETTRE.items()}[q[5:]]])
        else:
            o += BOITES[q]
    return o


class Grille:
    def __init__(self):
        self.formes, self.murs, self.lampes, self.ombre, self.ouvrants = {}, {}, {}, set(), {}

    def ajoute(self, c, forme):
        f = set(self.formes.get(c, "vide").split("+")) | {forme}
        f.discard("vide")
        self.formes[c] = "+".join(sorted(f))

    def mur(self, c, cote):
        self.murs[c] = self.murs.get(c, 0) | {"down": 1, "up": 2, "north": 4, "south": 8, "west": 16, "east": 32}[cote]


def caravane():
    import caravane as C
    g, r = Grille(), C.reservees()
    for c, f, d, fd, sorte in C.bords():
        epais = fd in EPAIS and d not in r
        ici, forme = (d, ("bout_" if epais else "paroi_") + LETTRE[fd]) if d not in r else (c, "paroi_" + LETTRE[f])
        assert ici not in r, "paroi sans case libre : %s" % (c,)
        if sorte == "mur":
            g.ajoute(ici, forme)
            g.mur(*((d, fd) if d not in r else (c, f)))
        else:                                                            # porte et fenêtres : la paroi n'est là que fermée ; la lumière passe toujours (rien à recalculer)
            g.ouvrants.setdefault(sorte, []).append((ici, forme))
            if sorte == "porte":
                g.mur(*((d, fd) if d not in r else (c, f)))
    for x in range(C.L):
        for z in range(C.P):
            g.ajoute((x, 0, z), "plein")
            g.ombre.add((x, 0, z))
            g.mur((x, 0, z), "up")
            g.ajoute((x, 3, z), "haut")
            g.mur((x, 3, z), "up")
    g.ajoute((4, 0, 4), "marche_s")
    for x, z in ((2, 6), (7, 6)):
        for y in range(3):
            g.ajoute((x, y, z), "poteau")
    for z in (1, 2):
        g.ajoute((-1, 0, z), "plein"), g.ajoute((-1, 1, z), "gaz"), g.ajoute((-2, 0, z), "demi")
    for x in (5, 6):                                                     # cuisine, réfrigérateur, lit, table
        g.ajoute((x, 1, 0), "plein")
    g.ajoute((7, 1, 0), "plein"), g.ajoute((7, 2, 0), "plein")
    for z in (0, 1):
        g.ajoute((0, 1, z), "demi")
    g.ajoute((8, 1, 3), "plein")
    g.ajoute((8, 0, 4), "demi"), g.ajoute((1, 0, -1), "demi"), g.ajoute((2, 0, -1), "demi")
    for x, y, z in C.LAMPES:
        g.lampes[(int(x), 3, int(z) if z % 1 else int(z) - 1)] = 14
    return g
