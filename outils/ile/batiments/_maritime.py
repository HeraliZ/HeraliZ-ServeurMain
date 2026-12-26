"""Aides du thème maritime : brouillon de blocs, coques de bateau calculées au demi-bloc, plongée et bord de mer pour l'aperçu.

Une coque = un gabarit continu (demi-largeur selon la longueur et la hauteur) ; chaque bloc prend la forme (cube, escalier dans un des huit
sens, rien) qui remplit le mieux ses huit huitièmes : vraies courbes, étrave qui s'évase, voûte arrière."""
import math

import numpy as np

import blocs as B
from volume import VEC, OPP, DROITE, GAUCHE  # noqa: F401

AIR = "air"
H4 = ("north", "east", "south", "west")


def liss(a, b, x):
    t = min(max((x - a) / (b - a), 0.0), 1.0)
    return t * t * (3 - 2 * t)


class Brouillon:
    """Blocs en repère libre (x, y, z négatifs permis), versés ensuite dans un Volume."""

    def __init__(self):
        self.b = {}

    def __getitem__(self, k):
        return self.b.get(k, "")

    def s(self, x, y, z, e):
        self.b[int(x), int(y), int(z)] = e

    def ote(self, x, y, z):
        self.b[int(x), int(y), int(z)] = AIR

    def libre(self, x, y, z):
        return self.b.get((x, y, z), "") in ("", AIR)

    def boite(self, x0, y0, z0, x1, y1, z1, e):
        for x in range(min(x0, x1), max(x0, x1) + 1):
            for y in range(min(y0, y1), max(y0, y1) + 1):
                for z in range(min(z0, z1), max(z0, z1) + 1):
                    self.s(x, y, z, e)

    def verser(self, v, dx, dy, dz):
        for (x, y, z), e in self.b.items():
            if e:
                v.pose(x + dx, y + dy, z + dz, e)


class Repere:
    """Le même repère libre, mais posé directement dans un Volume (meubles, conteneurs, portes)."""

    def __init__(self, v, dx, dy, dz):
        self.v, self.d = v, (dx, dy, dz)

    def _p(self, x, y, z):
        return x + self.d[0], y + self.d[1], z + self.d[2]

    def pose(self, x, y, z, e):
        self.v.pose(*self._p(x, y, z), e)

    def lire(self, x, y, z):
        return self.v.nom_de(*self._p(x, y, z))

    def libre(self, x, y, z):
        return self.v.libre(*self._p(x, y, z))

    def loot(self, x, y, z, nom, face="south"):
        return self.v.conteneur(*self._p(x, y, z), nom, face)

    def meuble(self, x, y, z, nom, face="south", **k):
        return self.v.meuble(*self._p(x, y, z), nom, face, **k)

    def porte(self, x, y, z, bloc, face="south", charniere="left", ouverte=False):
        self.v.porte(*self._p(x, y, z), bloc, face, charniere, ouverte)

    def couchette(self, x, y, z, face):
        """Lits superposés en fer : pied en (x, z), tête derrière."""
        dx, dz = VEC[OPP[face]]
        for a, c, k in ((x, z, "pied"), (x + dx, z + dz, "tete")):
            if not self.libre(a, y, c):
                self.v.avis.append("lit superposé : place prise en %s" % (self._p(a, y, c),))
            self.pose(a, y, c, "d:lit_superpose[facing=%s,partie=%s]" % (face, k))

    def rambarde(self, cases):
        """{(x, y, z): "nsew"} : garde-corps en métal sur ces côtés du bloc."""
        N = {"n": "north", "s": "south", "e": "east", "w": "west"}
        for (x, y, z), q in cases.items():
            if self.libre(x, y, z):
                self.pose(x, y, z, "d:garde_corps[%s]" % ",".join("%s=true" % N[k] for k in q))

    def tour(self, x0, z0, x1, z1, y, sauf=()):
        """Garde-corps tout autour d'un pont."""
        self.rambarde({(x, y, z): q for x in range(x0, x1 + 1) for z in range(z0, z1 + 1)
                       for q in [("n" if z == z0 else "") + ("s" if z == z1 else "") + ("w" if x == x0 else "") + ("e" if x == x1 else "")] if q and (x, z) not in sauf})

    def echelle(self, x, y0, y1, z, face, bloc="d:echelle_jaune"):
        """Échelle accrochée au bloc derrière elle (elle regarde vers `face`)."""
        for y in range(y0, y1 + 1):
            self.pose(x, y, z, "%s[facing=%s]" % (bloc, face))


def ajoure(d):
    """Garde-corps, « d:garde_corps[...] » : côtés donnés en lettres n s e w."""
    N = {"n": "north", "s": "south", "e": "east", "w": "west"}
    return "d:garde_corps[%s]" % ",".join("%s=true" % N[k] for k in d)


# ------------------------------------------------------------------------------------------------ coques
def _formes():
    f = {}
    for ha in ("bottom", "top"):
        for fa in H4:
            dx, dz = VEC[fa]
            o = np.zeros((2, 2, 2))
            o[:, 0 if ha == "bottom" else 1, :] = 1
            j = 1 if ha == "bottom" else 0
            for i in (0, 1):
                for k in (0, 1):
                    if (dx and i == (dx + 1) // 2) or (dz and k == (dz + 1) // 2):
                        o[i, j, k] = 1
            f[fa, ha] = o
    return f


FORMES = _formes()


class Coque:
    """Repère : x de la poupe (0) à l'étrave (long) ; z = 0 dans l'axe (bloc central), z > 0 à tribord ; y = 0 sous la quille.
    demi(w, y) : demi-largeur ; bord(w) : hauteur du plat-bord (pavois compris) ; haut, bas : (bloc plein, escalier) au-dessus et au-dessous de la flottaison."""

    def __init__(self, long, demi, bord, flot, haut=("d:roche_sombre", "d:roche_sombre_escalier"), bas=("d:roche_rouge", "d:roche_rouge_escalier"),
                 lisere=("polished_diorite_slab", "polished_diorite_stairs"), lissage=0.9, n=4):
        self.long, self.demi, self.bord, self.flot, self.haut, self.bas, self.lisere = long, demi, bord, flot, haut, bas, lisere
        X = int(long) + 2
        zm = int(math.ceil(max(demi(w, y) for w in np.linspace(0, long, 40) for y in np.linspace(0, 14, 20)))) + 1
        ym = int(math.ceil(max(bord(w) for w in np.linspace(0, long, 80)))) + 1
        self.cret = {x: int(math.floor(bord(min(max(x + 0.5, 0), long)) + 0.25)) for x in range(-1, X + 1)}    # hauteur entière du bordé
        m = 2 * n
        P = (np.arange(m) + 0.5) / m
        self.formes = {}
        for x in range(X):
            lim = [bord(x + p) for p in P]
            for y in range(min(ym, self.cret[x])):
                bl = np.array([[demi(x + px, y + py) if y + py <= max(lim[i], self.cret[x]) else -1 for py in P] for i, px in enumerate(P)])
                if bl.max() < 0:
                    continue
                for z in range(-zm, zm + 1):
                    t = np.abs(z + P - 0.5)
                    o = (t[None, None, :] <= bl[:, :, None]).astype(float).reshape(2, n, 2, n, 2, n).mean((1, 3, 5))
                    if o.mean() < 0.08:
                        continue
                    r = {"plein": np.abs(o - 1).sum(), None: o.sum() * 1.05}
                    for k, f in FORMES.items():
                        r[k] = np.abs(o - f).sum() + lissage
                    c = min(r, key=r.get)
                    if c is not None:
                        self.formes[x, y, z] = c

    def etat(self, k):
        c, m = self.formes[k], self.bas if k[1] < self.flot else self.haut
        return m[0] if c == "plein" else "%s[facing=%s,half=%s]" % (m[1], *c)

    def poser(self, D, fond=1):
        """Bordé et fond dans le brouillon D, l'intérieur creusé (un bloc d'épaisseur) ; renvoie les cases creuses."""
        f = self.formes
        for k in f:
            D.s(*k, self.etat(k))
        creux = set()
        for (x, y, z) in f:
            if y > fond and all((x + a, y, z + c) in f and (x + a, y - 1, z + c) in f for a, c in ((1, 0), (-1, 0), (0, 1), (0, -1))) and (x, y - 1, z) in f:
                D.ote(x, y, z)
                creux.add((x, y, z))
        # plat-bord : dernier rang plein, liseré clair au-dessus (dalle, ou escalier là où la tonture monte)
        for (x, y, z) in f:
            if y == self.cret[x] - 1 and (x, y + 1, z) not in f and (x, y, z) not in creux:
                D.s(x, y, z, self.haut[0])
                if not self.lisere:
                    continue
                if self.cret.get(x + 1, 0) == self.cret[x] + 1 and (x + 1, y + 1, z) in f:
                    D.s(x, y + 1, z, self.lisere[1] + "[facing=east]")
                elif self.cret.get(x - 1, 0) == self.cret[x] + 1 and (x - 1, y + 1, z) in f:
                    D.s(x, y + 1, z, self.lisere[1] + "[facing=west]")
                else:
                    D.s(x, y + 1, z, self.lisere[0])
        self.creux = creux
        return creux

    def large(self, x, y):
        """Demi-largeur libre (z maximal dans le creux), -1 si rien."""
        return max((z for z in range(0, 20) if (x, y, z) in self.creux), default=-1)

    def peau(self, D, x, y, cote):
        """Case la plus à l'extérieur du bordé, ou None."""
        q = [z for z in range(0, 20) if (x, y, z * cote) in self.formes and D[x, y, z * cote] not in ("", AIR)]
        return max(q) * cote if q else None

    def rouille(self, D, x, y, cote):
        """Coulure : ce bout de bordé prend la couleur du bas (même forme)."""
        z = self.peau(D, x, y, cote)
        if z is not None and self.haut[0] in D[x, y, z]:
            D.s(x, y, z, D[x, y, z].replace(self.haut[1], self.bas[1]) if self.haut[1] in D[x, y, z] else self.bas[0])


def gabarit(L, B, haut, av=1.6, ar=0.5, elan=0.14, fin_av=0.45, fin_ar=0.30, tableau=0.0, bouchain=1.6, quille=0.45, voute=0.08, plein=2.2, releve=1.8):
    """(demi, bord) d'une coque de longueur L et largeur B ; haut : plat-bord au milieu ; av, ar : releve de la tonture ; elan : élancement de l'étrave ;
    fin_av, fin_ar : part de la longueur où la coque s'affine ; tableau : largeur (0 à 1) d'un arrière coupé droit, 0 = arrière rond."""
    Hm = haut + av

    def bord(w):
        return haut + ar * max(0.0, (L * 0.3 - w) / (L * 0.3)) ** 1.5 + av * max(0.0, (w - L * 0.45) / (L * 0.55)) ** releve

    def demi(w, y):
        if y < 0 or w < 0:
            return -1.0
        we = L * (1 - elan) + L * elan * (min(y, Hm) / Hm) ** 0.75
        ws = max(0.0, (haut * 0.55 - y) / (haut * 0.55)) * L * voute
        if w >= we or w < ws:
            return -1.0
        m = B / 2 * (1 - quille * max(0.0, 1 - y / bouchain) ** 2)
        k = min(y / Hm, 1.0)
        wm = L * (1 - fin_av) + L * 0.12 * k
        b = m
        if w > wm:
            b = m * (1 - ((w - wm) / (we - wm)) ** (1.7 + (plein - 1.7) * k))
        wa = L * fin_ar * (1.25 - 0.6 * k)
        if w < wa:
            x = (wa - w) / max(wa - ws, 1e-6)
            if tableau:
                b = min(b, m * (1 - (1 - tableau) * x ** 1.6))
            else:
                b = min(b, m * ((1 - k) * (1 - x ** 1.8) + k * math.sqrt(max(0.0, 1 - x ** 2.6))))
        return b
    return demi, bord


def pont(D, creux, y, bois, bord=None, x0=-99, x1=999, voisin=None):
    """Plancher dans la coque à la hauteur y (dessus en y + 1) ; bord : autre bois le long du bordé."""
    l = [k for k in creux if k[1] == y and x0 <= k[0] <= x1]
    s = set(l)
    for (x, _, z) in l:
        b = bord and any((x + a, y, z + c) not in s for a, c in ((1, 0), (-1, 0), (0, 1), (0, -1)))
        D.s(x, y, z, bord if b else bois)


def cloison(D, creux, x, y0, y1, bloc):
    for (a, y, z) in creux:
        if a == x and y0 <= y <= y1:
            D.s(a, y, z, bloc)


# ------------------------------------------------------------------------------------------------ aperçu au bord de l'eau
def scene_mer(v, fond, eau=-1, marge=34, sol="sand", haut_sol=None):
    """Scène d'aperçu : le volume posé dans un terrain (fond(x, z) : dernier bloc de sable, en y du volume), l'eau jusqu'à y = eau comprise."""
    import apercu as A
    from volume import Volume  # noqa: F401
    H, P, L = v.a.shape
    m = marge
    zz, xx = np.mgrid[0:P + 2 * m, 0:L + 2 * m]
    F = np.vectorize(fond, otypes=[int])(xx - m, zz - m)
    prof = max(4, int(-F.min()) + 2 - 0, v.cave)
    s = np.zeros((H - v.cave + prof + 8, P + 2 * m, L + 2 * m), np.uint16)
    noms, t = [A.AIR], {A.AIR: 0}

    def nid(k):
        if k not in t:
            t[k] = len(noms)
            noms.append(k)
        return t[k]
    sab, ea = nid(B.etat(sol)), nid(B.etat("water"))
    dess = nid(B.etat(haut_sol)) if haut_sol else sab
    for y in range(s.shape[0]):
        Y = y - prof
        s[y] = np.where(Y < F, sab, np.where(Y == F, np.where(F > eau, dess, sab), np.where(Y <= eau, ea, 0)))
    u = np.unique(v.a)
    lut = np.zeros(int(u.max()) + 1, np.uint16)
    for i in u:
        lut[i] = nid(B.NOMS[i] or A.AIR)
    w = v.a != 0
    z0 = prof - v.cave
    s[z0:z0 + H, m:m + P, m:m + L][w] = lut[v.a][w]
    sc = A.Scene(s, noms, (-m, -prof, -m), "minecraft:beach")
    sc.boite = (0, 0, 0, L, H - v.cave, P)
    return sc


def photos(sc, cams, sortie, titre="", sous="", col=2, L=796, H=448, qualite=88):
    """cams : [(titre, (x, y, z), lacet, tangage[, champ])] en repère du volume ; planche JPEG."""
    import apercu as A
    im = [(c[0], A.vue(sc, c[1], c[2], c[3], L, H, c[4] if len(c) > 4 else 70, 6000, 16)) for c in cams]
    return A.assembler([im[i:i + col] for i in range(0, len(im), col)], sortie, titre, sous, col * L + 6 * (col - 1), qualite)


# ------------------------------------------------------------------------------------------------ maçonnerie
def gros_oeuvre(v, x0, z0, x1, z1, y1, mur, soub="stone_bricks", hs=1, angle=None, harpe=True, corniche=None, cave=3, sol="oak_planks", y0=0):
    """Boîte creuse : fondations, soubassement de `hs` blocs, murs jusqu'à y1 compris, chaînages d'angle (harpe : une assise sur deux plus longue), corniche en y1 ;
    l'intérieur est vidé, le plancher y0 posé."""
    v.vide(x0, y0, z0, x1, y1, z1)
    if y0 == 0 and cave:
        v.boite(x0, -1, z0, x1, -1, z1, soub)
        v.murs(x0, -cave, z0, x1, -1, z1, soub)
    v.murs(x0, y0, z0, x1, y1, z1, mur)
    if sol:
        v.boite(x0 + 1, y0, z0 + 1, x1 - 1, y0, z1 - 1, sol)
    if soub and y0 == 0:
        v.murs(x0, 0, z0, x1, hs, z1, soub)
    if angle:
        for x, sx in ((x0, 1), (x1, -1)):
            for z, sz in ((z0, 1), (z1, -1)):
                for y in range(y0 + (hs + 1 if y0 == 0 else 0), y1 + 1):
                    v.pose(x, y, z, angle)
                    if harpe and y % 2 == 0:
                        v.pose(x + sx, y, z, angle)
                        v.pose(x, y, z + sz, angle)
    if corniche:
        v.murs(x0, y1, z0, x1, y1, z1, corniche)


def fenetre(v, x, y, z, face, l=1, h=2, cadre=None, vitre="glass_pane", appui=None, linteau=None, casse=None, volet=None):
    """Fenêtre dans un mur d'un bloc : (x, y, z) = case en bas à gauche vue de dehors, vers la droite de celui qui regarde la façade ; cadre : matière autour."""
    rx, rz = VEC[GAUCHE[face]]                                             # droite de celui qui regarde la façade
    fx, fz = VEC[face]
    if cadre:
        for i in range(-1, l + 1):
            for j in range(-1, h + 1):
                if i in (-1, l) or j in (-1, h):
                    if linteau is None or j != h:
                        v.pose(x + rx * i, y + j, z + rz * i, cadre)
    if linteau:
        for i in range(-1, l + 1):
            v.pose(x + rx * i, y + h, z + rz * i, linteau)
    for i in range(l):
        for j in range(h):
            v.pose(x + rx * i, y + j, z + rz * i, AIR if casse and (i, j) in casse else vitre)
    if appui:
        for i in range(l):
            p = (x + rx * i + fx, y - 1, z + rz * i + fz)
            if v.dedans(*p) and v.libre(*p):
                v.pose(*p, appui)
    if volet:                                                              # volets ouverts, contre le mur
        for i, c in ((-1, "right"), (l, "left")):
            for j in range(h):
                p = (x + rx * i + fx, y + j, z + rz * i + fz)
                if v.dedans(*p) and v.libre(*p):
                    v.pose(*p, "%s[facing=%s,open=true,half=bottom]" % (volet, face))


def rond(cx, cz, r):
    """Cases d'un disque de rayon r (centre au milieu du bloc cx, cz)."""
    n = int(r + 1)
    return {(cx + a, cz + b) for a in range(-n, n + 1) for b in range(-n, n + 1) if a * a + b * b <= r * r}


def anneau(cx, cz, r):
    """Contour (une case d'épaisseur, sans trou en diagonale) du disque de rayon r."""
    d = rond(cx, cz, r)
    return {(x, z) for x, z in d if any((x + a, z + b) not in d for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))}


def garde_ronde(v, cases, y):
    """Garde-corps sur le bord extérieur d'un ensemble de cases (galerie ronde)."""
    for x, z in cases:
        q = [f for f, (a, b) in VEC.items() if (x + a, z + b) not in cases]
        if q and v.libre(x, y, z):
            v.pose(x, y, z, "d:garde_corps[%s]" % ",".join("%s=true" % f for f in q))


def vers_centre(x, z, cx, cz):
    """Côté (north, east…) qui mène vers le centre."""
    a, b = cx - x, cz - z
    return ("east" if a > 0 else "west") if abs(a) > abs(b) else ("south" if b > 0 else "north")


def colimacon(v, cx, cz, y0, y1, pas, ri, re, dalle, plein, depart=0.0, sens=1, dessous=True):
    """Escalier en colimaçon tout en demi-marches : monte de y0 à y1 (on marche à ces hauteurs), pas = montée par tour ; cases entre les rayons ri et re.
    depart : angle (degrés, 0 = est, 90 = sud) de la première marche. Renvoie {(x, z): [hauteurs]}."""
    H = {}
    for a in range(-int(re + 1), int(re + 2)):
        for b in range(-int(re + 1), int(re + 2)):
            d = math.hypot(a, b)
            if not ri <= d <= re:
                continue
            t = ((math.degrees(math.atan2(b, a)) * sens - depart) % 360) / 360
            k = 0
            while True:
                h = y0 + pas * (t + k)
                k += 1
                if h > y1 + 1e-6:
                    break
                q = math.floor(h * 2 + 0.5) / 2                             # dessus de la marche, au demi-bloc
                if q <= y0:
                    q = y0 + 0.5
                if q > y1:
                    q = y1
                y = math.ceil(q) - 1
                v.pose(cx + a, y, cz + b, "%s[type=bottom]" % dalle if q - y < 0.75 else "%s[type=top]" % dalle if dessous else plein)
                H.setdefault((cx + a, cz + b), []).append(q)
    return H


# ------------------------------------------------------------------------------------------------ petits bateaux et toits
def canot(v, x, y, z, long=5, axe="x", bois="spruce", bache=None):
    """Canot de trois de large, posé (fond à y) : fond, flancs qui s'évasent, étrave et poupe pointues. (x, z) = milieu de la poupe ; il va vers +x (ou +z)."""
    E = "%s_stairs" % bois
    def p(i, j, e, h=0):
        q = (x + i, y + h, z + j) if axe == "x" else (x + j, y + h, z + i)
        v.pose(*q, e)
    fa = {"x": ("east", "west", "north", "south"), "z": ("south", "north", "west", "east")}[axe]        # avant, arrière, vers -j, vers +j
    p(0, 0, "%s[facing=%s,half=top]" % (E, fa[0]))
    p(long - 1, 0, "%s[facing=%s,half=top]" % (E, fa[1]))
    for i in range(1, long - 1):
        p(i, 0, "%s_slab" % bois if not bache else "%s_planks" % bois)
        p(i, -1, "%s[facing=%s,half=top]" % (E, fa[3]))
        p(i, 1, "%s[facing=%s,half=top]" % (E, fa[2]))
        if bache:
            for j in (-1, 0, 1):
                p(i, j, bache, 1)


def lucarne(v, x, z, y, yr, mur, toit, l=3, cadre=None, face="south", vitre="glass_pane", h=2):
    """Lucarne à fronton au ras du mur, sur un toit à 45 degrés : (x, z) = case de gauche de sa façade, l de large (impair), y = bas de la fenêtre,
    yr = hauteur du toit principal au-dessus du mur (à z). Le petit toit va jusqu'au pan, l'intérieur s'ouvre sur la chambre."""
    s = -1 if face == "south" else 1
    dalle = toit.replace("_stairs", "_slab").replace("_escalier", "_dalle")
    for i in range(l):
        for j in range(h):
            v.pose(x + i, y + j, z, (cadre or mur) if i in (0, l - 1) else vitre)
    for c in range(-1, l + 1):
        d = min(c, l - 1 - c)
        Y = y + h + d
        for k in range(-1, 14):
            if k >= 0 and Y <= yr + k:
                break
            zz = z + s * k
            if not v.dedans(x + c, Y, zz):
                continue
            v.pose(x + c, Y, zz, dalle if c == l // 2 else "%s[facing=%s]" % (toit, "east" if c < l / 2 else "west"))
            if k >= 0 and d >= 0:
                for yy in range(y if k else y + h, Y):
                    v.pose(x + c, yy, zz, AIR if k else mur)


def cheminee(v, x, z, y0, y1, mur="stone_bricks", l=1, p=2, mitre="brick_wall"):
    """Souche de cheminée : couronne en dalles et mitrons."""
    v.boite(x, y0, z, x + l - 1, y1, z + p - 1, mur)
    for a in range(l):
        for b in range(p):
            v.pose(x + a, y1 + 1, z + b, mitre)


def combles(v, x0, y0, z0, x1, y1, z1):
    """Vide perdu sous un toit : l'air redevient « rien » (on n'y va pas, le contrôle ne le compte pas)."""
    s = v.boite_vue(x0, y0, z0, x1, y1, z1)
    s[s == 1] = 0


def mouiller(v, eau):
    """Sous la surface (dernier bloc d'eau à y = eau), les escaliers, dalles, murets, échelles et grilles baignés par la mer deviennent « waterlogged » : plus de poches d'air
    autour d'eux. Jamais contre une case d'air à côté ou dessous (l'eau y coulerait)."""
    A = v.a
    haut = min(A.shape[0] - 1, eau + v.cave)
    if haut < 0:
        return 0
    ok = {}
    for i in np.unique(A[:haut + 1]):
        if i > 1 and "waterlogged" in B.DEFS[B.base(int(i))]["p"] and "waterlogged=true" not in B.NOMS[i]:
            ok[int(i)] = B.ID(B.avec(B.NOMS[i], waterlogged=True))
    if not ok:
        return 0
    dur = np.array([False, False] + [B.DEFS[B.base(i)]["plein"] for i in range(2, len(B.NOMS))])
    eaux = np.array([i == 0 or B.base(i) == "minecraft:water" if i != 1 else False for i in range(len(B.NOMS))])
    lieux = [tuple(q) for q in np.argwhere(np.isin(A[:haut + 1], list(ok)))]
    H, P, L = A.shape
    voisins = ((0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1), (-1, 0, 0))
    lire = lambda y, z, x: int(A[y, z, x]) if 0 <= y < H and 0 <= z < P and 0 <= x < L else 0  # noqa: E731
    cand = set(lieux)
    change = True
    while change:                                                          # un bloc qui toucherait de l'air, ou un voisin resté sec et ouvert, reste sec
        change = False
        for q in list(cand):
            for d in voisins:
                n = (q[0] + d[0], q[1] + d[1], q[2] + d[2])
                i = lire(*n)
                if i == 1 or i > 1 and not dur[i] and not eaux[i] and n not in cand and n[0] <= haut:
                    cand.discard(q)
                    change = True
                    break
    # seulement ceux que l'eau atteint
    file = [q for q in cand if any(eaux[lire(q[0] + a, q[1] + b, q[2] + c)] and q[0] + a <= haut for a, b, c in voisins + ((1, 0, 0),))]
    vu = set(file)
    while file:
        y, z, x = file.pop()
        for a, b, c in voisins + ((1, 0, 0),):
            n = (y + a, z + b, x + c)
            if n in cand and n not in vu:
                vu.add(n); file.append(n)
    for q in vu:
        A[q] = ok[int(A[q])]
    return len(vu)


def abimer(v, o, trou=None, mur=None, face="north"):
    """Option commune des bâtiments du port, o["degats"] : 1 lierre, 2 toit crevé en plus, 3 mur ouvert en plus. trou = (x, z, rayon) ; mur = (x, y, z, côté, largeur, hauteur)."""
    k = int(o.get("degats", 0) or 0)
    if k <= 0:
        return
    from _degats import lierre, mur_ouvert, trou_toit, verdure
    if k >= 2 and trou:
        trou_toit(v, trou[0], trou[1], rayon=trou[2], vegetal=0.3)
    if k >= 3 and mur:
        mur_ouvert(v, *mur[:4], largeur=mur[4], hauteur=mur[5], vegetal=0.3)
    lierre(v, face, densite=0.25 + 0.1 * k)
    if k >= 2:
        verdure(v, 1, 0, 1, v.l - 2, 6, v.p - 2, densite=0.2)
