"""Formes des plantes de l'île, toutes faites de blocs : arbres (8 à 12 formes par essence), palmiers, buissons, rochers, souches, troncs couchés.
Une forme = tableau [dx, dy, dz, identifiant, rang] autour du pied (dy 0 = premier bloc au-dessus du sol) ; rang : 0 feuille, 1 branche, 2 tronc, 3 racine
(posée à la hauteur du sol de sa propre case). Tout est tiré de graines fixes : relancer redonne les mêmes arbres."""
import math

import numpy as np

import blocs as B

F, BR, TR, RA = 0, 1, 2, 3
FE = "%s_leaves[distance=1,persistent=true]"


class Arbre:
    def __init__(self, graine, bois, feuille, barriere=None, feuille2=None):
        self.r = np.random.default_rng(graine)
        self.c = {}
        self.bois, self.fe, self.fe2 = B.ID(bois), B.ID(FE % feuille), B.ID(FE % feuille2) if feuille2 else None
        # rameaux : le jeu dessine une barrière en rameau si elle touche une feuille ou un tronc ; sans feuilles (arbre mort), il faut un portillon
        self.port = {"x": B.ID(barriere + "[facing=north]"), "z": B.ID(barriere + "[facing=east]")} if barriere and barriere.endswith("_gate") else None
        self.bar = -1 if self.port else B.ID(barriere) if barriere else self.bois

    def mettre(self, x, y, z, i, rang):
        k = (int(round(x)), int(round(y)), int(round(z)))
        a = self.c.get(k)
        if a is None or rang > a[1] or (rang == a[1] and rang >= BR): self.c[k] = (i, rang)

    def ligne(self, p, q, i, rang, epais=0.0):
        """Segment de blocs reliés par les faces (jamais en diagonale : une branche reste d'un seul tenant)."""
        p, q = np.array(p, float), np.array(q, float); n = max(1, int(np.abs(q - p).sum() * 2))
        if i == -1: i = self.port["x" if abs(q[0] - p[0]) >= abs(q[2] - p[2]) else "z"]
        av = None
        for t in np.linspace(0, 1, n + 1):
            v = np.rint(p + (q - p) * t).astype(int)
            if av is not None:
                d = v - av
                while np.abs(d).sum() > 1:                        # coin : on passe par une case intermédiaire
                    k = int(np.abs(d).argmax()) if np.abs(d).max() > 0 else 0
                    ks = [j for j in range(3) if d[j] != 0]; k = ks[0] if len(ks) == 1 else (1 if d[1] != 0 and self.r.random() < 0.5 else ks[int(self.r.integers(len(ks)))])
                    av = av.copy(); av[k] += np.sign(d[k]); self.mettre(*av, i, rang); d = v - av
            self.mettre(*v, i, rang); av = v

    def touffe(self, x, y, z, rx, ry, plein=0.93, bas=0.55, i=None):
        """Bouquet de feuilles : ellipsoïde cabossé, aplati dessous."""
        i = self.fe if i is None else i
        ph = self.r.uniform(0, 6.28, 3); am = 0.24
        R = int(math.ceil(rx)) + 1; H = int(math.ceil(ry)) + 1
        for a in range(-R, R + 1):
            for b in range(-H, H + 1):
                for c in range(-R, R + 1):
                    e = b / ry if b >= 0 else b / (ry * bas)
                    w = math.sqrt((a * a + c * c) / (rx * rx) + e * e)
                    an = math.atan2(c, a)
                    lim = 1 + am * (math.sin(3 * an + ph[0]) * 0.6 + math.sin(5 * an + ph[1] + b) * 0.5)
                    if w <= lim and (w < lim * 0.72 or self.r.random() < plein * 0.86): self.mettre(x + a, y + b, z + c, i, F)

    def pied(self, larg, force=1.0):
        """Racines qui dépassent autour du tronc."""
        base = [(a, c) for a in range(larg) for c in range(larg)]
        for a, c in base:
            for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                p = (a + dx, c + dz)
                if p in base or self.r.random() > 0.55 * force: continue
                self.mettre(p[0], 0, p[1], self.bois, RA)
                if larg == 2 and self.r.random() < 0.30: self.mettre(p[0], 1, p[1], self.bois, TR) if self.r.random() < 0.6 else self.mettre(p[0] + dx, 0, p[1] + dz, self.bois, RA)

    def fini(self, nettoyer=True):
        c = self.c
        if self.bar > 0 and self.bar != self.bois:                     # une barrière qui ne touche ni feuille ni bois : une touffe dessus
            S6 = ((0, 1, 0), (1, 0, 0), (-1, 0, 0), (0, 0, 1), (0, 0, -1), (0, -1, 0))
            for k in [k for k, (i, r) in c.items() if i == self.bar]:
                v = [c.get((k[0] + a, k[1] + b, k[2] + d)) for a, b, d in S6]
                if any(q is not None and q[0] != self.bar for q in v): continue
                self.mettre(k[0], k[1] + 1, k[2], self.fe, F)
        if nettoyer:
            # feuilles que personne ne voit : entourées des six côtés
            plein = set(c); mort = []
            for k, (i, r) in c.items():
                if r == F and all((k[0] + a, k[1] + b, k[2] + d) in plein for a, b, d in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))): mort.append(k)
            for k in mort: del c[k]
            # feuilles seules, qui ne touchent rien
            for _ in range(2):
                for k in [k for k, (i, r) in c.items() if r == F and sum((k[0] + a, k[1] + b, k[2] + d) in c for a, b, d in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))) == 0]: del c[k]
        a = np.array([(*k, i, r) for k, (i, r) in c.items()], np.int32)
        return a[np.argsort(a[:, 4], kind="stable")]


def tronc(A, H, larg, penche=0.0, deux=0.0):
    """Tronc légèrement courbe ; renvoie la fonction hauteur -> centre."""
    an = A.r.uniform(0, 6.28); ph = A.r.uniform(0, 6.28); s = A.r.uniform(0.3, 0.8)
    def c(y):
        t = y / H; q = penche * t * t + 0.35 * s * math.sin(t * 4 + ph) * t
        return (larg - 1) / 2 + q * math.cos(an) * 1.0, (larg - 1) / 2 + q * math.sin(an)
    av = None
    for y in range(H):
        x, z = c(y)
        if larg == 2 and y < deux * H:
            for a in (0, 1):
                for b in (0, 1): A.mettre(math.floor(x - 0.5 + 0.5) + a - (1 if x < 0.5 else 0) * 0, y, math.floor(z - 0.5 + 0.5) + b, A.bois, TR)
        else:
            p = (round(x), y, round(z))
            if av is not None and (av[0] != p[0] or av[2] != p[2]): A.mettre(av[0], y, av[2], A.bois, TR); A.mettre(p[0], y, av[2], A.bois, TR)
            A.mettre(*p, A.bois, TR); av = p
    return c


def chene(g, H, R):
    A = Arbre(g, "oak_wood", "oak", "oak_fence")
    r = A.r; larg = 2 if H >= 12 else 1
    h = int(H * 0.72); c = tronc(A, h, larg, r.uniform(0, 1.3), 0.62); A.pied(larg, 1.3)
    n = int(r.integers(6, 9)) + (H > 13) * 2; a0 = r.uniform(0, 6.28); tetes = []
    for k in range(n):
        t = k / (n - 1); y0 = h * (0.42 + 0.56 * t); an = a0 + k * 2.399 + r.normal(0, 0.25)
        l = R * (1.0 - 0.45 * t) * r.uniform(0.82, 1.12); el = 0.30 + 0.75 * t + r.normal(0, 0.10)
        x, z = c(y0); m = (x + math.cos(an) * l * 0.55, y0 + l * 0.55 * el, z + math.sin(an) * l * 0.55); q = (x + math.cos(an + 0.18) * l, y0 + l * el * 1.05 + 0.6, z + math.sin(an + 0.18) * l)
        A.ligne((x, y0, z), m, A.bois if larg == 2 and l > 3.4 else A.bar, BR); A.ligne(m, q, A.bar, BR); tetes.append((q, l))
        for sg in (1, -1):                                       # rameaux
            if r.random() < 0.75:
                w = an + sg * r.uniform(0.6, 1.0); u = l * r.uniform(0.35, 0.5); e = (m[0] + math.cos(w) * u, m[1] + u * 0.55, m[2] + math.sin(w) * u)
                A.ligne(m, e, A.bar, BR); tetes.append((e, l * 0.7))
    x, z = c(h - 1); tetes.append(((x, h + 0.10 * H, z), R * 0.8))
    for (x, y, z), l in tetes:
        rr = np.clip(0.42 * l + r.uniform(0.7, 1.2), 1.6, 3.3); A.touffe(x, y + 0.5, z, rr, rr * r.uniform(0.62, 0.78))
    return A.fini()


def hetre(g, H, R):
    A = Arbre(g, "acacia_wood", "azalea", "dark_oak_fence", "oak")
    r = A.r; larg = 2 if H >= 15 else 1
    h = int(H * 0.80); c = tronc(A, h, larg, r.uniform(0, 1.0), 0.70); A.pied(larg, 1.0)
    n = int(r.integers(8, 11)); a0 = r.uniform(0, 6.28); T = []
    for k in range(n):
        t = k / (n - 1); y0 = h * (0.40 + 0.58 * t); an = a0 + k * 2.399; l = R * math.sin(math.pi * (0.28 + 0.62 * t)) * r.uniform(0.85, 1.1)
        x, z = c(y0); q = (x + math.cos(an) * l, y0 + l * (0.62 + 0.4 * t), z + math.sin(an) * l)
        A.ligne((x, y0, z), (x + (q[0] - x) * 0.45, y0 + (q[1] - y0) * 0.45, z + (q[2] - z) * 0.45), A.bois if larg == 2 and l > 3.8 else A.bar, BR); A.ligne((x, y0, z), q, A.bar, BR); T.append((q, l)); T.append((((x + q[0]) / 2, (y0 + q[1]) / 2 + 1.2, (z + q[2]) / 2), l * 0.75))
    x, z = c(h - 1); T.append(((x, H - 2.2, z), R * 0.7))
    for (x, y, z), l in T:
        rr = np.clip(0.40 * l + r.uniform(0.6, 1.1), 1.5, 3.0); A.touffe(x, y + 0.4, z, rr, rr * r.uniform(0.70, 0.95), i=A.fe if r.random() < 0.8 else A.fe2)
    return A.fini()


def bouleau(g, H, R):
    A = Arbre(g, "birch_log[axis=y]", "birch", "birch_fence")
    r = A.r; h = int(H * 0.88); c = tronc(A, h - 2, 1, r.uniform(0.3, 1.8))
    for y in range(int(H * 0.46), H + 1):                             # houppier plein autour de l'axe
        t = (y - H * 0.46) / (H * 0.54); x, z = c(min(y, h - 3)); A.touffe(x, y, z, 0.9 + (0.40 * R + 0.5) * math.sin(math.pi * min(1.0, 0.18 + 0.82 * t)) ** 0.8, 0.7, 0.96, 1.0)
    n = int(H * 0.75); a0 = r.uniform(0, 6.28)
    for k in range(n):
        t = k / (n - 1); y0 = h * (0.36 + 0.62 * t); an = a0 + k * 2.399 + r.normal(0, 0.2); l = R * math.sin(math.pi * min(0.94, 0.30 + 0.68 * t)) * r.uniform(0.75, 1.15)
        x, z = c(y0); q = (x + math.cos(an) * l, y0 + l * 0.75, z + math.sin(an) * l)
        if l > 1.2: A.ligne((x, y0, z), q, A.bar, BR)
        rr = r.uniform(1.15, 1.75); A.touffe(q[0], q[1], q[2], rr, rr * 0.85, 0.85, 1.0)
        if r.random() < 0.55: A.touffe(q[0] + math.cos(an) * 0.7, q[1] - 1.7, q[2] + math.sin(an) * 0.7, 1.05, 1.2, 0.7, 1.0)      # retombe
    x, z = c(h - 1); A.touffe(x, h, z, 1.5, 1.9, 0.85, 1.0); A.touffe(x, h + 1.6, z, 0.9, 1.3, 0.8, 1.0)
    return A.fini()


def pin(g, H, R):
    A = Arbre(g, "spruce_wood", "spruce", "spruce_fence")
    r = A.r; larg = 2 if H >= 19 else 1; h = int(H * 0.90); c = tronc(A, h - 3, larg, r.uniform(0.4, 2.4), 0.45); A.pied(larg, 0.8)
    for k in range(int(r.integers(2, 5))):                       # chicots morts sur le tronc nu
        y0 = h * r.uniform(0.25, 0.55); an = r.uniform(0, 6.28); x, z = c(y0); A.ligne((x, y0, z), (x + math.cos(an) * 1.6, y0 + 0.3, z + math.sin(an) * 1.6), A.bar, BR)
    n = int(r.integers(6, 9)); a0 = r.uniform(0, 6.28)
    for k in range(n):
        t = k / (n - 1); y0 = h * (0.60 + 0.38 * t); an = a0 + k * 2.399 + r.normal(0, 0.3); l = R * (1.05 - 0.6 * t) * r.uniform(0.75, 1.2)
        x, z = c(y0); q = (x + math.cos(an) * l, y0 + l * (0.18 + 0.45 * t) + 0.5, z + math.sin(an) * l)
        A.ligne((x, y0, z), (x + (q[0] - x) * 0.4, y0 + (q[1] - y0) * 0.4, z + (q[2] - z) * 0.4), A.bois if larg == 2 and l > 3.6 else A.bar, BR); A.ligne((x, y0, z), q, A.bar, BR); rr = np.clip(0.36 * l + r.uniform(1.0, 1.5), 1.6, 3.0)
        A.touffe(q[0], q[1] + 0.5, q[2], rr, rr * 0.48, 0.9, 0.5)
        if l > 3: A.touffe(x + (q[0] - x) * 0.55, q[1] + 0.9, z + (q[2] - z) * 0.55, rr * 0.7, rr * 0.4, 0.85, 0.5)
    for y, k in ((0.70, 0.50), (0.80, 0.62), (0.90, 0.60), (1.0, 0.44)):            # parasol plein : le tronc ne se voit plus dans la cime
        x, z = c(min(int(h * y), h - 4)); A.touffe(x, h * y + 0.6, z, R * k + 0.4, 1.7, 0.95, 0.7)
    return A.fini()


def sapin(g, H, R, neige=False):
    """Cône plein à étages retombants ; aucun rondin sur les trois derniers blocs."""
    A = Arbre(g, "spruce_log[axis=y]", "spruce", "spruce_fence")
    r = A.r; larg = 2 if H >= 20 else 1; ph = r.uniform(0, 6.28, 3); bas = max(1, int(round(H * r.uniform(0.08, 0.16))))
    for y in range(max(2, H - 3)):
        for a in range(larg if y < H * 0.45 else 1):
            for b in range(larg if y < H * 0.45 else 1): A.mettre(a, y, b, A.bois, TR)
    A.pied(larg, 0.6); o = (larg - 1) / 2
    for y in range(bas, H + 1):
        t = (H - y) / (H - bas); et = ((H - y) % 3) / 2.0; q = o if y < H * 0.45 else 0.0
        l = 0.35 + (R + 0.35) * t ** 0.92 * (0.80 + 0.26 * et); k = int(math.ceil(l)) + 1
        for a in range(-k, k + 2):
            for b in range(-k, k + 2):
                d = math.hypot(a - q, b - q); an = math.atan2(b - q, a - q)
                if d <= l * (1 + 0.13 * math.sin(5 * an + ph[0] + y) + 0.08 * math.sin(3 * an + ph[1] - 0.7 * y)): A.mettre(a, y, b, A.fe, F)
    a = A.fini()
    if neige:
        haut = {}
        for x, yy, z, i, rg in a: haut[x, z] = max(haut.get((x, z), -1), yy)
        s = [B.ID("snow[layers=%d]" % q) for q in (1, 2)]
        plus = [(x, yy + 1, z, s[int(r.random() < 0.3)], F) for (x, z), yy in haut.items() if r.random() < 0.72]
        a = np.concatenate([a, np.array(plus, np.int32)])
    return a


def mort(g, H, noir=False):
    A = Arbre(g, "dark_oak_wood" if noir else "stripped_spruce_wood" if g % 3 == 0 else "spruce_wood", "oak", None)
    r = A.r; larg = 2 if H >= 13 else 1; c = tronc(A, H, larg, r.uniform(0.3, 2.6), 0.42); A.pied(larg, 1.0)
    for k in range(int(r.integers(3, 6))):                            # grosses branches seulement : sans feuilles, le jeu dessine les rameaux détachés
        t = r.uniform(0.35, 0.92); y0 = H * t; an = r.uniform(0, 6.28); l = (1.3 - t) * r.uniform(2.6, 5.2) + 0.8; x, z = c(y0)
        m = (x + math.cos(an) * l * 0.6, y0 + l * 0.35, z + math.sin(an) * l * 0.6); q = (m[0] + math.cos(an + r.normal(0, 0.5)) * l * 0.5, m[1] + l * r.uniform(-0.05, 0.6), m[2] + math.sin(an + r.normal(0, 0.5)) * l * 0.5)
        A.ligne((x, y0, z), m, A.bois if l > 4.4 and larg == 2 else A.bar, BR); A.ligne(m, q, A.bar, BR)
    return A.fini(False)


def saule(g, H, R):
    A = Arbre(g, "mangrove_wood", "oak", "oak_fence", "birch")
    r = A.r; h = int(H * 0.55); c = tronc(A, h, 1 if H < 9 else 2, r.uniform(0.6, 2.0), 0.8); A.pied(1 if H < 9 else 2, 1.2)
    n = int(r.integers(6, 9)); a0 = r.uniform(0, 6.28)
    for k in range(n):
        an = a0 + k * 6.283 / n + r.normal(0, 0.2); l = R * r.uniform(0.75, 1.1); x, z = c(h - 1); m = (x + math.cos(an) * l * 0.5, h + l * 0.55, z + math.sin(an) * l * 0.5); q = (x + math.cos(an) * l, h + l * 0.45, z + math.sin(an) * l)
        A.ligne((x, h - 1, z), m, A.bois if l > 4.0 else A.bar, BR); A.ligne(m, q, A.bar, BR); A.touffe(m[0], m[1] + 0.6, m[2], 1.9, 1.2, 0.9, 0.6); A.touffe(q[0], q[1] + 0.3, q[2], 1.6, 1.0, 0.85, 0.6)
        for _ in range(4):                                       # rideaux
            w = an + r.normal(0, 0.35); s = l * r.uniform(0.8, 1.25); X, Z = x + math.cos(w) * s, z + math.sin(w) * s
            for d in range(int(r.integers(2, min(6, h + 2)))): A.mettre(X, q[1] - d, Z, A.fe, F)
    return A.fini()


def palmier(g, H):
    """Stipe courbe, couronne de huit palmes arquées et de palmes retombantes, une ou deux palmes sèches."""
    r = np.random.default_rng(g); L = []
    f = int(r.integers(4)); V = {"north": (0, -1), "east": (1, 0), "south": (0, 1), "west": (-1, 0)}; H4 = ["north", "east", "south", "west"]
    fa = H4[f]; vx, vz = V[fa]; dec = r.choice([1, 2, 2, 3]) if H > 8 else r.choice([0, 1, 1, 2]); pas = sorted((r.choice(np.arange(1, H - 2), dec, replace=False) + 0).tolist()) if dec else []
    # la courbure se fait surtout dans le bas du tronc
    pas = sorted({max(1, int(p * 0.75)) for p in pas})
    x = z = 0
    for y in range(H):
        if y in pas: L.append((x, y, z, B.ID("d:palmier_stipe_penche[facing=%s]" % fa), TR)); x += vx; z += vz
        else: L.append((x, y, z, B.ID("d:palmier_stipe[facing=%s]" % H4[(y * 3 + g) % 4]), TR))
    y = H; L.append((x, y, z, B.ID("d:palmier_coeur[facing=%s]" % fa), TR))
    for i, d in enumerate(H4):
        a, b = V[d]; c, e = V[H4[(i + 1) % 4]]
        L.append((x + a, y, z + b, B.ID("d:palme[facing=%s]" % d), F)); L.append((x + 2 * a, y - 1 if r.random() < 0.75 else y, z + 2 * b, B.ID("d:palme_retombante[facing=%s]" % d), F))
        L.append((x + a + c, y, z + b + e, B.ID("d:palme_diagonale[facing=%s]" % d), F))
        if r.random() < 0.35: L.append((x + a, y - 1, z + b, B.ID("d:palme_seche[facing=%s]" % d), F))
    return np.array(L, np.int32)


def buisson(g, essence):
    n = {"vert": ("oak", "oak_fence"), "clair": ("azalea", "oak_fence"), "fleuri": ("flowering_azalea", "oak_fence"), "sombre": ("spruce", "spruce_fence"), "bouleau": ("birch", "birch_fence")}[essence]
    A = Arbre(g, n[1], n[0], n[1]); r = A.r; A.mettre(0, 0, 0, A.fe, F)
    k = (g % 8) / 7; A.touffe(0, 0.6 + 0.6 * k, 0, r.uniform(1.0, 1.3) + 1.1 * k, r.uniform(0.9, 1.2) + 1.0 * k, 0.85, 1.0)
    if r.random() < 0.6: A.touffe(r.integers(-1, 2) * (1.4 + k), 0.4, r.integers(-1, 2) * (1.4 + k), r.uniform(1.0, 1.5), 1.0, 0.8, 1.0)
    a = A.fini(); return a[a[:, 1] >= 0]


def rocher(g, R, H, matiere):
    """Rocher d'un seul tenant, à demi enterré, taillé en facettes ; dessus adouci d'une couche fine."""
    r = np.random.default_rng(g); blocs_, co = {"gris": (["stone"], "d:couche_roche"), "moussu": (["stone", "stone", "mossy_cobblestone"], "d:couche_mousse"), "sable": (["sandstone"], "d:couche_sable"), "neige": (["stone"], "snow")}[matiere]
    bl = [B.ID(b) for b in blocs_]; n = int(R * 1.5) + 2; al = r.uniform(0.70, 1.0); C = set(); ph = r.uniform(0, 6.28, 3)
    P = [(r.uniform(0, 6.28), r.uniform(-0.15, 0.95), r.uniform(0.66, 0.92)) for _ in range(6)]
    for x in range(-n, n + 1):
        for z in range(-n, n + 1):
            for y in range(-2, int(H) + 2):
                u, v, w = x / R, z / (R * al), y / H
                if u * u + v * v + w * w < 1.12 and all((u * math.cos(t) + v * math.sin(t)) * math.sqrt(1 - s * s) + w * s < d for t, s, d in P): C.add((x, y, z))
    C |= {(0, y, 0) for y in range(-2, 1)}; reste = {(0, 0, 0)}; pile = [(0, 0, 0)]
    while pile:                                                       # d'un seul tenant
        a, b, c = pile.pop()
        for q in ((a + 1, b, c), (a - 1, b, c), (a, b + 1, c), (a, b - 1, c), (a, b, c + 1), (a, b, c - 1)):
            if q in C and q not in reste: reste.add(q); pile.append(q)
    L = [(x, y, z, bl[int((math.sin(0.5 * x + ph[0]) + math.sin(0.6 * y + ph[1]) + math.sin(0.5 * z + ph[2]) + 3) / 6 * len(bl) * 0.999)], TR) for x, y, z in reste if y > -2]
    for (x, y, z) in reste:
        if (x, y + 1, z) not in reste and y >= 0:
            v = sum((x + a, y + 1, z + b) in reste for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))
            if v: L.append((x, y + 1, z, B.ID("%s[%s=%d]" % (co, "layers" if co == "snow" else "niveau", min(7, 1 + 2 * v))), F))
    return np.array(L, np.int32)


def souche(g, bois):
    r = np.random.default_rng(g); w = B.ID(bois + "_log[axis=y]"); L = [(0, 0, 0, w, TR)]
    if r.random() < 0.4: L.append((0, 1, 0, w, TR))
    for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        if r.random() < 0.45: L.append((a, 0, b, B.ID("d:couche_mousse[niveau=%d]" % r.integers(2, 6)), RA))
    return np.array(L, np.int32)


def tronc_couche(g, bois, l):
    """Tronc couché dans le sens x ; mousse dessus, une branche cassée, la souche arrachée au bout."""
    r = np.random.default_rng(g); w = B.ID(bois + "_log[axis=x]"); L = []
    for x in range(l):
        L.append((x, 0, 0, w, RA))
        if r.random() < 0.55: L.append((x, 1, 0, B.ID("moss_carpet"), 4))
    f = B.ID(bois + "_fence")
    for _ in range(int(r.integers(1, 4))): L.append((int(r.integers(1, l)), 0, int(r.choice([-1, 1])), f, RA))
    m = B.ID(bois + "_wood[axis=y]")
    for z in (-1, 0, 1):
        for y in (0, 1):
            if r.random() < 0.72: L.append((-1, y, z, m, RA if y == 0 else 5))
    return np.array(L, np.int32)


def tout():
    """{famille: [formes]} : 8 à 12 formes par essence, des petites aux grandes."""
    r = np.random.default_rng(1); f = {}
    f["chene"] = [chene(100 + i, h, R) for i, (h, R) in enumerate([(7, 3.2), (8, 3.6), (9, 4.0), (10, 4.4), (11, 4.8), (12, 5.0), (13, 5.4), (14, 5.8), (15, 6.0), (16, 6.6), (18, 7.0)])]
    f["hetre"] = [hetre(200 + i, h, R) for i, (h, R) in enumerate([(9, 3.0), (11, 3.4), (13, 3.8), (14, 4.2), (15, 4.4), (16, 4.6), (17, 4.8), (18, 5.0), (19, 5.4), (21, 5.6)])]
    f["bouleau"] = [bouleau(300 + i, h, R) for i, (h, R) in enumerate([(7, 1.8), (9, 2.2), (10, 2.4), (11, 2.5), (12, 2.7), (13, 2.9), (14, 3.0), (15, 3.1), (16, 3.3), (18, 3.6)])]
    f["pin"] = [pin(400 + i, h, R) for i, (h, R) in enumerate([(9, 2.8), (11, 3.2), (13, 3.6), (14, 3.8), (15, 4.0), (16, 4.2), (17, 4.4), (18, 4.6), (20, 5.0), (22, 5.2)])]
    f["sapin"] = [sapin(500 + i, h, R) for i, (h, R) in enumerate([(5, 1.9), (7, 2.3), (9, 2.8), (11, 3.2), (12, 3.4), (14, 3.8), (15, 4.0), (17, 4.3), (19, 4.6), (21, 5.0), (23, 5.4)])]
    f["sapin_neige"] = [sapin(600 + i, h, R, True) for i, (h, R) in enumerate([(5, 1.9), (7, 2.3), (9, 2.8), (11, 3.1), (13, 3.5), (15, 3.9), (17, 4.2), (19, 4.5)])]
    f["mort"] = [mort(700 + i, h) for i, h in enumerate([5, 7, 8, 9, 10, 11, 12, 14, 15, 17])]
    f["brule"] = [mort(750 + i, h, True) for i, h in enumerate([5, 7, 9, 10, 12, 13, 15, 16])]
    f["saule"] = [saule(800 + i, h, R) for i, (h, R) in enumerate([(6, 2.6), (7, 3.0), (8, 3.4), (9, 3.8), (10, 4.2), (11, 4.5)])]
    f["palmier"] = [palmier(900 + i, h) for i, h in enumerate([5, 6, 7, 8, 8, 9, 10, 10, 11, 12, 13, 14])]
    for e in ("vert", "clair", "fleuri", "sombre", "bouleau"): f["buisson_" + e] = [buisson(8 * (100 + 7 * k + sum(map(ord, e))) + k, e) for k in range(8)]
    for m in ("gris", "moussu", "sable", "neige"): f["rocher_" + m] = [rocher(1200 + 7 * k + len(m), R, H, m) for k, (R, H) in enumerate([(1.3, 1.2), (1.7, 1.5), (2.1, 1.8), (2.5, 2.4), (3.0, 2.2), (3.4, 3.4), (4.2, 3.6), (5.0, 5.2)])]
    for b in ("oak", "birch", "spruce"): f["souche_" + b] = [souche(1300 + k, b) for k in range(4)]; f["couche_" + b] = [tronc_couche(1350 + k, b, l) for k, l in enumerate((4, 5, 7, 9))]
    return f


if __name__ == "__main__":
    F_ = tout()
    for k, v in F_.items(): print("%-16s %2d formes, blocs %s, hauteur %s, rayon %s" % (k, len(v), [len(a) for a in v], [int(a[:, 1].max()) + 1 for a in v], [int(max(np.abs(a[:, 0]).max(), np.abs(a[:, 2]).max())) for a in v]))
