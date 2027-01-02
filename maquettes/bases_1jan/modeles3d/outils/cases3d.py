"""Cases invisibles : un petit jeu de formes de collision, et les côtés qui arrêtent la lumière. Une case = (forme, côtés de lumière, lampe)."""
import batiment as B

# boîtes en seizièmes de bloc
COTE = {"north": (0, 0, 0, 16, 16, 2), "south": (0, 0, 14, 16, 16, 16), "west": (0, 0, 0, 2, 16, 16), "east": (14, 0, 0, 16, 16, 16)}
EPAIS = {"west": (0, 0, 0, 5, 16, 16), "east": (11, 0, 0, 16, 16, 16)}
LETTRE = {"north": "n", "south": "s", "west": "o", "east": "e"}
BOITES = {"vide": [], "plein": [(0, 0, 0, 16, 16, 16)], "demi": [(0, 0, 0, 16, 8, 16)], "haut": [(0, 8, 0, 16, 16, 16)], "poteau": [(7, 0, 7, 9, 16, 9)], "tapis": [(0, 0, 0, 16, 1, 16)],
          "marche_s": [(0, 0, 0, 16, 16, 8), (0, 0, 8, 16, 8, 16)], "socle_z": [(0, 0, 0, 16, 5, 16), (5, 5, 0, 11, 16, 16)], "socle_x": [(0, 0, 0, 16, 5, 16), (0, 5, 5, 16, 16, 11)], "gaz": [(2, 0, 2, 12, 8, 14)],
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
        self.formes[c] = "+".join(sorted(f)) or "vide"

    def mur(self, c, cote):
        self.murs[c] = self.murs.get(c, 0) | {"down": 1, "up": 2, "north": 4, "south": 8, "west": 16, "east": 32}[cote]


def batiment(C):
    """Collisions et lumière d'un bâtiment (caravane, maison, garage)."""
    g, r = Grille(), B.reservees(C)
    for c, f, d, fd, sorte in B.bords(C):
        epais = fd in C.EPAIS and sorte != "cloison" and d not in r
        ici, cote, forme = (d, fd, ("bout_" if epais else "paroi_") + LETTRE[fd]) if d not in r else (c, f, "paroi_" + LETTRE[f])
        assert ici not in r, "%s : paroi sans case libre : %s %s" % (C.NOM, c, f)
        if sorte in ("mur", "cloison"):
            g.ajoute(ici, forme)
            g.mur(ici, cote)
        else:                                                            # porte et fenêtres : la paroi n'est là que fermée ; la lumière passe toujours par une fenêtre, jamais par une porte (rien à recalculer)
            g.ouvrants.setdefault(sorte, []).append((ici, forme))
            if sorte in [q[0] for q in C.PORTES]:
                g.mur(ici, cote)
    for x in range(C.L):
        for z in range(C.P):
            if C.SOL:
                g.ajoute((x, 0, z), "plein")
                g.ombre.add((x, 0, z))
                g.mur((x, 0, z), "up")
            t = C.SOL + C.HAUT - 1
            g.ajoute((x, t, z), "haut") if C.PLAF % 1 else g.ajoute((x, t + 1, z), "plein")
            g.mur((x, t, z), "up")
    for x, y, z in C.LAMPES:
        g.lampes[(int(x), C.SOL + C.HAUT - 1, int(z) if z % 1 else int(z) - 1)] = 14
    C.cases(g)
    return g
