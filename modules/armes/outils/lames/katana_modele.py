#!/usr/bin/env python3
"""Katana HeraliZ : géométrie (dessin à nous). Lame fine à arête (shinogi), légère courbure, gouttière sur le plat, pointe à
facette ; habaki doré ; garde ronde à quatre lobes ajourée de trois secteurs (le trèfle radioactif du serveur) ; manche tressé en
losanges sur peau de raie, embouts de métal sombre. Fourreau laqué dans un os à part, vu seulement par le joueur (os
« 1p_effect ») pendant le tirage et l'inspection."""
import math

import numpy as np

import fabrique
import forme
import pieces as P

COURBE = 0.0062          # flèche de la lame
S_POINTE = 19.4
S_YOKOTE = 17.9          # début de la pointe
DOS_BASE, FIL_BASE = 0.66, -0.72
E_ARETE = 0.215          # demi-épaisseur à l'arête (shinogi)
E_DOS = 0.165            # demi-épaisseur au dos
PLAT = 0.46              # hauteur du plat (dos -> arête)
GORGE = (0.13, 0.33)
PROF = 0.07
S_GORGE = (1.25, 15.9)
FILET = 0.26
Y0, Z0 = 1.9, 0.50
MANCHE = (-0.86, -8.30)
N_TRESSE = 9
LOBES = 2.02
SOIES = ("rouge", "bleu", "violet", "blanc")      # manches assortis à quelques skins (même modèle, autre texture)


def dos_h(s):
    return DOS_BASE + COURBE * max(0.0, s) ** 2


def largeur(s):
    return (DOS_BASE - FIL_BASE) - 0.27 * (max(0.0, s) / 18.0) ** 1.3


class Katana:
    def __init__(self, px=20, fourreau=True):
        F = self.F = fabrique.Fabrique("katana", origine=(Y0, Z0), px=px, texture=512)
        S = np.linspace(-0.1, S_POINTE, 900)
        self.dos = forme.Courbe(np.stack([S, [dos_h(s) for s in S]], 1), brut=True)
        self.fil = self.courbe_fil()
        F.ajoute_os("katana", "knife_and_right", F.fichier((-2.4, 0.0, 0)))
        for n in ("lame", "habaki", "garde", "manche", "tresse", "ferrures", "menuki"):
            F.ajoute_os(n, "katana", F.fichier((-2.4, 0.0, 0)))
        d, f = self.dos, self.fil
        self.contour = np.concatenate([d.p[::6], f.p[::-6]])
        self.dedans = P.Pochoir(self.contour, marge=0.02, ech=64)
        self.lame()
        self.habaki()
        self.garde()
        self.manche()
        if fourreau:
            F.ajoute_os("fourreau", "bone5", F.fichier((9.0, 0.6, 0)))
            F.ajoute_os("1p_effect", "fourreau", F.fichier((9.0, 0.6, 0)))
            self.fourreau()
        F.reunir({"ruban_cote": {"e": 1.5, "h": 2.0, "dens": 0.3}})

    def courbe_fil(self):
        S = np.linspace(0.0, S_YOKOTE, 500)
        dos = self.dos
        x = np.interp(S, dos.p[:, 0], dos.l)
        p = dos.en(x) - dos.normale(x) * np.array([[largeur(s)] for s in S])
        # pointe : le tranchant remonte jusqu'au dos (fukura)
        a, t = p[-1], p[-1] - p[-2]
        t = t / np.linalg.norm(t)
        b = np.array([S_POINTE, dos_h(S_POINTE)])
        c1 = a + t * 0.86
        c2 = b + np.array([-0.30, -0.62])
        u = np.linspace(0, 1, 160)[1:, None]
        q = (1 - u) ** 3 * a + 3 * (1 - u) ** 2 * u * c1 + 3 * (1 - u) * u ** 2 * c2 + u ** 3 * b
        return forme.Courbe(np.concatenate([p, q]), brut=True)

    # demi-épaisseurs : dos, arête (la lame s'affine vers la pointe)
    def affine(self, s):
        return 1.0 - 0.34 * np.clip(np.asarray(s, float) / S_POINTE, 0, 1) ** 1.4

    def plat(self, s):
        """Hauteur du plat, du dos à l'arête."""
        return PLAT * (np.vectorize(largeur)(np.asarray(s, float)) / (DOS_BASE - FIL_BASE))

    def e_fil(self, x):
        return 0.080 - 0.022 * np.asarray(x, float) / self.fil.L

    def lame(self):
        F, dos, fil = self.F, self.dos, self.fil
        x0 = float(np.interp(0.24, dos.p[:, 0], dos.l))
        g0, g1 = [float(np.interp(s, dos.p[:, 0], dos.l)) for s in S_GORGE]
        # départ de la pointe : la perpendiculaire au tranchant, prolongée jusqu'au dos
        xf = self.xf = float(np.interp(S_YOKOTE, fil.p[:, 0], fil.l))
        t = np.linspace(0.5, 2.0, 600)
        lig = fil.en(xf)[None] + fil.normale(xf)[None] * t[:, None]
        xl, dl = dos.projette(lig)
        i = int(np.argmin(np.abs(dl)))
        self.S0, xy = lig[i], float(xl[i])
        self.g0, self.g1, self.xy = g0, g1, xy
        b1 = np.array([x0, g0])
        b2 = dos.decoupe(0, g0, g1, tol=0.004, lmax=1.25)
        b3 = np.linspace(g1, xy, 3)
        k = lambda v: float(self.affine(dos.en(v)[0]))
        pl = lambda v: float(self.plat(dos.en(v)[0]))

        def e_a(v, d):
            """Demi-épaisseur du plat à la distance d du dos ; sur la pointe, le dos s'amincit jusqu'à la pointe."""
            if v > xy:
                t = (v - xy) / (dos.L - xy)
                return E_DOS * k(xy) * (1 - t) + 0.005 * t
            return (E_DOS + (E_ARETE - E_DOS) * min(1.0, d / pl(v))) * k(v)
        # dos en toit : deux pans (ceux de la pointe sont faits avec elle)
        P.bande(F, "lame", dos, np.r_[b1[:-1], b2[:-1], b3], -1, -0.075, 0.0, 0.004, lambda v: e_a(v, 0.0), "toit")
        # plat, coupé en trois par la gouttière
        d1, d2 = GORGE
        P.bande(F, "lame", dos, b1, -1, 0.0, pl, lambda v: e_a(v, 0), lambda v: e_a(v, pl(v)), "plat", fin=0.02)
        P.bande(F, "lame", dos, b2, -1, 0.0, d1, lambda v: e_a(v, 0), lambda v: e_a(v, d1), "plat", ep=PROF + 0.02, faces={2: "gorge_haut"})
        P.bande(F, "lame", dos, b2, -1, d1 - 0.02, d2 + 0.02, lambda v: e_a(v, d1) - PROF, lambda v: e_a(v, d2) - PROF, "gorge")
        P.bande(F, "lame", dos, b2, -1, d2, pl, lambda v: e_a(v, d2), lambda v: e_a(v, pl(v)), "plat", ep=PROF + 0.02, faces={-2: "gorge_bas"})
        P.bande(F, "lame", dos, b3, -1, 0.0, pl, lambda v: e_a(v, 0), lambda v: e_a(v, pl(v)), "plat", debut=0.02)
        self.bouts_gorge(e_a)
        # joue (ji) et fil, le long du tranchant
        bf = fil.decoupe(0, 0.24, xf, tol=0.004, lmax=1.25)

        def haut(v):
            s = float(fil.en(v)[0])
            return largeur(s) - float(self.plat(s)) + 0.012

        def e_haut(v):
            s = float(fil.en(v)[0])
            large = largeur(s) - float(self.plat(s))
            tb = float(self.e_fil(v))
            return tb + (haut(v) - FILET) * (E_ARETE * float(self.affine(s)) - 0.006 - tb) / (large - FILET)
        P.bande(F, "lame", fil, bf, 1, FILET, haut, self.e_fil, e_haut, "joue", dens=1.5)
        P.bande(F, "lame", fil, bf, 1, 0.0, FILET + 0.006, 0.003, self.e_fil, "fil", dens=1.5)
        self.pointe(e_a)
        # couvre-joints sous le départ de la pointe : rien ne se voit entre la lame et ses facettes
        P.bande(F, "lame", dos, np.array([xy - 0.10, xy + 0.05]), -1, 0.01, lambda v: float(self.plat(S_YOKOTE)), lambda v: e_a(xy, 0) - 0.018,
                lambda v: e_a(xy, pl(xy)) - 0.018, "plat")
        P.bande(F, "lame", fil, np.array([xf - 0.10, xf + 0.05]), 1, 0.06, lambda v: haut(xf), lambda v: 0.004,
                lambda v: e_haut(xf) - 0.022, "joue")
        # âme, en retrait : rien ne se voit au travers
        ame = P.Pochoir(self.contour, marge=-0.30, ech=48)
        self.ame = lambda q: ame(q) & (((q[..., :2] - self.yokote[0]) @ self.yokote[1]) < -0.30)
        for c in (1, -1):
            F.boite("lame", (S_POINTE / 2, 1.2, c * 0.03), ((1, 0, 0), (0, 1, 0), (0, 0, c)), (S_POINTE, 4.0, 0.01), {3: ("ame", 0.25)}, masque=self.ame)

    def pointe(self, e_a):
        """Kissaki : deux facettes planes par côté, qui se rejoignent sur l'arête, le fil qui remonte et le dos qui s'affine.
        Tout ce qui se voit est un bord franc de pavé (yokote, arête, fil, dos) : la découpe de la texture passe dessous."""
        F, dos, fil, xy, xf = self.F, self.dos, self.fil, self.xy, self.xf
        k = float(self.affine(S_YOKOTE))
        nf, tf = fil.normale(xf), fil.tangente(xf)
        S0 = self.S0                                        # yokote au dos, puis à l'arête, puis au bord du fil
        R0 = S0 - nf * float(self.plat(S_YOKOTE))
        J0 = fil.en(xf) + nf * FILET
        x1 = xy + 0.90 * (dos.L - xy)
        R1 = dos.en(x1)
        self.arete_pointe, self.yokote = (R0, R1), (S0, tf)
        e_s0, e_r0, e_r1 = E_DOS * k - 0.007, E_ARETE * k - 0.007, e_a(x1, 0)
        bord = fil.en(np.linspace(xf, fil.L, 200))
        long_ = np.linalg.norm(R1 - R0)
        u = (R1 - R0) / long_
        v = np.array([u[1], -u[0]])                         # vers le tranchant

        # le fil garde la largeur qu'il a sur la lame ; au bout, il s'arrête au dos
        xs = np.linspace(xf, fil.L, 240)
        t_ = np.linspace(0.0, 1.4, 281)
        reste = []
        for x in xs:
            _, d_ = dos.projette(fil.en(x)[None] + fil.normale(x)[None] * t_[:, None])
            hors = np.nonzero(d_ > 0)[0]
            reste.append(t_[hors[0]] if len(hors) else 1.4)

        def L(x):
            return np.minimum(FILET, np.maximum(0.0, np.interp(np.asarray(x, float), xs, reste)))
        # plan du dessous : par l'arête, à fleur de la joue au yokote
        e_j = float(self.e_fil(xf)) + 0.003
        self.pente = (e_r0 + (e_r1 - e_r0) * ((J0 - R0) @ u) / long_ - e_j) / ((J0 - R0) @ v)

        def e_sous(p):
            q_ = np.asarray(p, float) - R0
            return e_r0 + (e_r1 - e_r0) * (q_ @ u) / long_ - self.pente * (q_ @ v)
        contour = np.concatenate([[fil.en(xf - 0.12)], bord, dos.en(np.linspace(dos.L, xy - 0.12, 40)) - dos.normale(xy) * 0.004])
        plein = P.Pochoir(contour, marge=0.0, ech=160)

        def plaque(o, axe, pts, hauteur, zone, masque, bords, sens):
            """Plaque du plan « hauteur » (e en fonction de (s, h)), un bord franc posé le long de la droite (o, axe), couvrant les
            points ; bords : (débord au début, débord au-delà de la droite) ; sens : le côté de la droite où elle s'étend."""
            for c in (1, -1):
                def leve(p_):
                    return np.array([p_[0], p_[1], c * float(hauteur(p_))])
                a = leve(o)
                e1 = leve(o + axe) - a
                e1 = e1 / np.linalg.norm(e1)
                e2 = leve(o + np.array([axe[1], -axe[0]]) * sens) - a
                e2 = e2 - e1 * (e2 @ e1)
                e2 = e2 / np.linalg.norm(e2)
                nn = np.cross(e1, e2)
                nn = nn if nn[2] * c > 0 else -nn
                rel = np.array([leve(p_) for p_ in pts]) - a
                l1, l2 = rel @ e1, rel @ e2
                a0, a1, b0, b1 = l1.min() - bords[0], l1.max() + 0.01, -bords[1], l2.max() + 0.01
                m = a + e1 * (a0 + a1) / 2 + e2 * (b0 + b1) / 2 - nn * 0.005
                F.boite("lame", m, (e1, e2, nn), (a1 - a0, b1 - b0, 0.01), {3: (zone, 2.4)}, masque=masque)

        # dessus : bord franc le long du dos ; à l'arête, sa découpe passe sous la facette du dessous
        g_ = np.linalg.solve(np.array([S0 - R0, R1 - R0]), np.array([e_s0 - e_r0, e_r1 - e_r0]))
        plaque(S0, (R1 - S0) / np.linalg.norm(R1 - S0), [S0, R0, R1], lambda p: e_r0 + (np.asarray(p, float) - R0) @ g_, "plat",
               lambda q: ((q[..., :2] - R0) @ v) <= 0.004, (0.05, 0.0), 1)

        # dessous : bord franc le long de l'arête ; au yokote et au fil, sa découpe passe sous la baguette et sous le fil
        def m_dessous(q):
            x, d = fil.projette(q[..., :2].reshape(-1, 2))
            return plein(q) & (((q[..., :2] - S0) @ tf) > -0.004) & (np.abs(d) > L(x) - 0.012).reshape(q.shape[:-1])
        plaque(R0, u, np.concatenate([bord, [R0, R1, J0]]), lambda p: e_sous(p) + 0.006, "joue", m_dessous, (0.0, 0.012), 1)

        # yokote : baguette polie, de l'arête au tranchant
        bas = fil.en(xf)
        for A, B, ea, eb, z in ((R0, J0, max(E_ARETE * k - 0.006, e_r0 + 0.006) + 0.002, max(float(self.e_fil(xf)), e_j + 0.006) + 0.003, "joue"),
                                (J0, bas, max(float(self.e_fil(xf)), e_j + 0.006) + 0.003, 0.007, "fil")):
            for c in (1, -1):
                a3, b3 = np.array([*(A + tf * 0.003), c * ea]), np.array([*(B + tf * 0.003), c * eb])
                e1 = (b3 - a3) / np.linalg.norm(b3 - a3)
                e2 = np.array([tf[0], tf[1], 0.0])
                nn = np.cross(e1, e2)
                nn = nn if nn[2] * c > 0 else -nn
                F.boite("lame", (a3 + b3) / 2 - nn * 0.005, (e1, e2, nn), (np.linalg.norm(b3 - a3), 0.046, 0.01), {3: (z, 2.0)})

        # fil : jusqu'au dos, où la découpe (fine) passe sous le toit
        xc = float(np.interp(-FILET, -np.array(reste), xs)) if reste[-1] < FILET else fil.L
        pente_fil = lambda x: float(e_sous(fil.en(x) + fil.normale(x) * FILET) + 0.007) / FILET
        pf = pente_fil(xc)
        for bornes, dens, e_in in ((fil.decoupe(0, xf, xc, tol=0.003, lmin=0.10, lmax=0.34), 1.5, lambda x: 0.003 + FILET * max(0.03, pente_fil(x))),
                                   (np.linspace(xc, fil.L, 3), 3.5, lambda x: 0.003 + FILET * max(0.03, pf))):
            for cube in P.bande(F, "lame", fil, bornes, 1, 0.0, FILET, 0.003, e_in, "fil", dens=dens):
                cube["masque"] = plein
        # dos : le toit s'affine jusqu'à la pointe, sans marche
        n_ = 7
        b = xy + (dos.L - xy) * np.linspace(0, 1, n_ + 1)
        haut_ = lambda x: dos.en(x) + dos.normale(x) * 0.075 * (dos.L - x) / (dos.L - xy)
        for i in range(n_):
            T0, T1, m = haut_(b[i]), haut_(b[i + 1]), (b[i] + b[i + 1]) / 2
            for c in (1, -1):
                t0, t1 = np.array([*T0, 0.0]), np.array([*T1, 0.0])
                e1 = (t1 - t0) / np.linalg.norm(t1 - t0)
                w = np.array([*(dos.en(m) - dos.normale(m) * 0.008), c * (e_a(m, 0.0) + 0.003)]) - (t0 + t1) / 2
                w = w - e1 * (w @ e1)
                l2 = np.linalg.norm(w)
                nn = np.cross(e1, w / l2)
                nn = nn if nn[2] * c > 0 else -nn
                F.boite("lame", (t0 + t1) / 2 + w / 2 - nn * 0.01, (e1, w / l2, nn), (np.linalg.norm(t1 - t0) + 0.006, l2, 0.02), {3: ("toit", 1.0)})

    def bouts_gorge(self, e_a):
        F, dos = self.F, self.dos
        r = (GORGE[1] - GORGE[0]) / 2
        md = (GORGE[0] + GORGE[1]) / 2
        x, sens = self.g1, -1          # le départ de la gouttière est caché sous le habaki
        xm = x + sens * r
        t, n = dos.tangente(xm) * sens, -dos.normale(xm)
        o = dos.en(xm) + n * md
        e = e_a(xm, md)
        masque = lambda q: np.hypot(q[..., 0] - o[0], q[..., 1] - o[1]) > r
        for c in (1, -1):
            m = o - t * r / 2
            F.boite("lame", (m[0], m[1], c * (e - 0.003)), ((t[0], t[1], 0), (n[0], n[1], 0), (0, 0, c)), (r + 0.01, 2 * r + 0.004, 0.01), {3: ("plat", 2.5)}, masque=masque)
            k = 4
            for i in range(k):
                a = math.pi * (i + 0.5) / k - math.pi / 2
                rad = -t * math.cos(a) + n * math.sin(a)
                tan = t * math.sin(a) + n * math.cos(a)
                w = o + rad * (r * math.cos(math.pi / k / 2) + 0.01)
                F.boite("lame", (w[0], w[1], c * (e - PROF / 2)), ((tan[0], tan[1], 0), (0, 0, c), (-rad[0], -rad[1], 0)),
                        (2 * r * math.sin(math.pi / k / 2) + 0.004, PROF, 0.02), {3: "gorge_bout"})

    def habaki(self):
        """Collier de lame doré, à pans, qui serre la lame contre la garde."""
        s0, s1 = 0.30, 1.42
        hd = lambda s: dos_h(s) + 0.045
        hf = lambda s: dos_h(s) - largeur(s) - 0.045
        self.p_habaki = P.extrusion(self.F, "habaki", [
            [(s1, hf(s1)), (s1 + 0.06, (hf(s1) + hd(s1)) / 2), (s1, hd(s1))],
            [(s1, hd(s1)), (s0, hd(s0))],
            [(s0, hf(s0)), (s1, hf(s1))]], 0.30, 0.07, ("habaki", "habaki_arete", "habaki_bord"), dens_face=1.5)

    def garde(self):
        """Tsuba : disque à quatre lobes, trois secteurs ajourés, bord épais ; seppa dorées de part et d'autre."""
        F = self.F
        # repère de la garde : x = h, y = e, épaisseur = s
        R = np.array([[0, 0, 1.0], [1.0, 0, 0], [0, 1.0, 0]])     # colonnes : images de x, y, z dans (s, h, e)
        G = P.Repere(F, R, (0.08, 0.0, 0.0))
        t = np.linspace(0, 2 * math.pi, 241)
        r = LOBES * (1 - 0.045 + 0.045 * np.abs(np.cos(2 * t)) ** 0.7)
        tour = np.stack([r * np.cos(t), r * np.sin(t) * 0.96], 1)
        q = [tour[i * 60:(i + 1) * 60 + 1] for i in range(4)]
        self.trous = []
        ri, re, demi = 1.16, 1.60, math.radians(31)
        for k in range(3):
            a0 = math.pi + k * 2 * math.pi / 3     # un secteur en bas (côté tranchant), deux en haut
            a = np.linspace(a0 - demi, a0 + demi, 24)
            self.trous.append(np.concatenate([np.stack([re * np.cos(a), re * np.sin(a)], 1), np.stack([ri * np.cos(a[::-1]), ri * np.sin(a[::-1])], 1)]))
        self.p_garde = P.extrusion(G, "garde", [forme.Courbe(m, brut=True) for m in q], 0.17, 0.07, ("tsuba", "tsuba_arete", "tsuba_bord"),
                                   dens_face=1.4, tol=0.012, lmax=0.62, trous=self.trous)
        # parois des jours
        for tr in self.trous:
            coins = [tr[0], tr[6], tr[12], tr[17], tr[23], tr[24], tr[32], tr[40], tr[47]]
            c0 = tr.mean(0)
            for i in range(len(coins)):
                a, b = coins[i], coins[(i + 1) % len(coins)]
                u = b - a
                l = np.linalg.norm(u)
                n = np.array([-u[1], u[0]]) / l
                m = (a + b) / 2
                if n @ (c0 - m) < 0:
                    n = -n
                G.boite("garde", (m[0] - n[0] * 0.01, m[1] - n[1] * 0.01, 0), ((u[0], u[1], 0), (0, 0, 1), (n[0], n[1], 0)), (l + 0.006, 0.34, 0.02), {3: "tsuba_jour"})
        # seppa : rondelles ovales dorées
        for s, ep in ((0.275, 0.05), (-0.115, 0.05)):
            S_ = P.Repere(F, R, (s, 0, 0))
            o = np.stack([0.98 * np.cos(t), 0.74 * np.sin(t)], 1)
            P.extrusion(S_, "ferrures", [forme.Courbe(o[i * 60:(i + 1) * 60 + 1], brut=True) for i in range(4)], ep, 0.0,
                        ("seppa", "seppa", "seppa_bord"), dens_face=1.0, tol=0.02, lmax=0.7)

    def ht(self, s):
        """Demi-hauteur du manche : taille fine au milieu."""
        t = np.clip((-s - 0.2) / 8.6, 0, 1)
        return 0.80 - 0.085 * math.sin(math.pi * float(t)) ** 1.0

    def manche(self):
        F = self.F
        E = 0.53
        H, Bb = (lambda s: self.ht(s)), (lambda s: -self.ht(s))
        et = ((0.15, 0.11), (0.38, 0.0))
        # âme en peau de raie
        P.section(F, "manche", MANCHE[0], MANCHE[1], H, Bb, E, "raie", dessus=0.27, etages=et, pas=1.9)
        # collier (fuchi) et embout (kashira)
        P.section(F, "ferrures", -0.16, -0.90, lambda s: 0.90, lambda s: -0.90, 0.68, "fer", dessus=0.30, etages=((0.16, 0.12), (0.40, 0.0)), pas=9,
                  bouts=(("fer_bout", 1.0), ("fer_bout", 1.0)))
        P.section(F, "ferrures", MANCHE[1] + 0.02, MANCHE[1] - 0.58, lambda s: 0.89, lambda s: -0.89, 0.67, "fer", dessus=0.30, etages=((0.16, 0.12), (0.40, 0.0)), pas=9,
                  bouts=(("fer_bout", 1.0), None))
        P.section(F, "ferrures", MANCHE[1] - 0.58, MANCHE[1] - 0.74, lambda s: 0.78, lambda s: -0.78, 0.56, "fer", dessus=0.28, etages=((0.16, 0.12), (0.38, 0.0)), pas=9,
                  bouts=(None, ("fer_bout", 1.0)))
        # épaulement entre les deux gradins de l'embout
        n = 24
        F.boite("ferrures", (MANCHE[1] - 0.575, 0, 0), ((-1, 0, 0), (0, 1, 0), (0, 0, 1)), (0.01, 1.76, 1.32), {1: ("fer_bout", 1.0)},
                masque=lambda q: (np.abs(q[..., 1]) / 0.89) ** 3 + (np.abs(q[..., 2]) / 0.67) ** 3 < 1.0)
        # tresse : deux rubans par losange et par côté, qui se croisent ; ils passent par-dessus les chants
        s0, s1 = MANCHE[0] - 0.05, MANCHE[1] + 0.05
        p = (s0 - s1) / N_TRESSE
        hk, lr = 0.47, 0.32
        for i in range(N_TRESSE):
            sa, sb = s0 - i * p, s0 - (i + 1) * p
            m = (sa + sb) / 2
            for c in (1, -1):
                for j, sg in enumerate((1, -1)):
                    dessus = (j == 0) ^ (i % 2 == 0) ^ (c < 0)
                    u = np.array([-(p), 2 * hk * sg, 0.0])
                    l = np.linalg.norm(u)
                    u = u / l
                    v = np.array([-u[1], u[0], 0.0])
                    e = E + (0.085 if dessus else 0.050)
                    F.boite("tresse", (m, 0, c * (e - 0.045)), (u, v, (0, 0, c)), (l - 0.06, lr, 0.09), {3: "ruban", 2: "ruban_cote", -2: "ruban_cote"})
                # noeud
                F.boite("tresse", (m, 0, c * (E + 0.085)), ((1, 1, 0), (-1, 1, 0), (0, 0, c)), (0.25, 0.25, 0.05), {3: "noeud", 1: "ruban_cote", -1: "ruban_cote", 2: "ruban_cote", -2: "ruban_cote"})
        k = 2 * N_TRESSE
        w = (s0 - s1) / k
        for i in range(k):
            s = s0 - (i + 0.5) * w
            h = self.ht(s) + (0.065 if i % 2 else 0.045)
            for sg in (1, -1):
                F.boite("tresse", (s, sg * (h - 0.02), 0), ((1, 0, 0), (0, sg, 0), (0, 0, 1)), (w - 0.03, 0.04, 0.62), {2: "ruban_chant", 1: "ruban_cote", -1: "ruban_cote"})
                for c in (1, -1):
                    a, b = np.array([sg * h, 0.31]), np.array([sg * (h - 0.36), E + 0.066])
                    d = b - a
                    l = np.linalg.norm(d)
                    nn = np.array([d[1], -d[0]]) / l
                    if nn[1] < 0:
                        nn = -nn
                    ctr = (a + b) / 2 - nn * 0.02
                    F.boite("tresse", (s, ctr[0], c * ctr[1]), ((1, 0, 0), (0, d[0], c * d[1]), (0, nn[0], c * nn[1])), (w - 0.03, l + 0.01, 0.04), {3: "ruban_chant"})
        # menuki : petit ornement doré sous la tresse, un par côté
        for c, s in ((1, s0 - 3.0 * p), (-1, s0 - 6.0 * p)):
            F.boite("menuki", (s, 0.0, c * (E + 0.012)), ((1, 0, 0), (0, 1, 0), (0, 0, c)), (0.95, 0.42, 0.05), {3: ("menuki", 2.0)},
                    masque=lambda q, s=s: np.abs(q[..., 1]) < 0.19 * np.clip(1 - np.abs((q[..., 0] - s) / 0.47) ** 1.6, 0, 1) + 0.0)
        self.E, self.pas_tresse, self.s0_tresse = E, p, s0

    def fourreau(self):
        """Saya laquée : huit pans qui suivent la courbe de la lame, bouche, bagues et bouterolle dorées, bouton du cordon."""
        F = self.F
        o = "1p_effect"
        M_ = 0.165
        H = lambda s: dos_h(s) + M_
        B_ = lambda s: dos_h(s) - largeur(min(s, S_YOKOTE)) - M_
        et = ((0.22, 0.0),)
        P.section(F, o, 19.75, 1.60, H, B_, 0.44, "laque", dessus=0.22, etages=et, pas=1.7, dens=0.6)

        def bague(s, long_, saillie, bouts):
            """Pièce dorée droite, posée d'équerre sur la courbe à l'abscisse s."""
            pente = math.atan(2 * COURBE * s)
            c, z = math.cos(pente), math.sin(pente)
            R = np.array([[c, -z, 0], [z, c, 0], [0, 0, 1.0]])
            demi = (H(s) - B_(s)) / 2 * c + saillie
            G = P.Repere(F, R, (s, (H(s) + B_(s)) / 2, 0))
            P.section(G, o, long_ / 2, -long_ / 2, lambda v: demi, lambda v: -demi, 0.44 + saillie, "saya_or", dessus=0.22, etages=et, pas=99, dens=0.8,
                      bouts=tuple(("saya_or_bout", 1.6) if x else None for x in bouts), rebord=0.05)
        bague(1.52, 0.24, 0.045, (0, 1))          # bouche
        bague(4.35, 0.17, 0.040, (0, 0))
        bague(5.55, 0.17, 0.040, (0, 0))
        bague(19.95, 1.05, 0.045, (1, 0))         # bouterolle
        c = (H(4.95) + B_(4.95)) / 2 + 0.05
        F.boite(o, (4.95, c, 0.52), ((1, 0.06, 0), (-0.06, 1, 0), (0, 0, 1)), (0.56, 0.30, 0.24), {3: "saya_bouton", 1: "saya_bouton", -1: "saya_bouton", 2: "saya_bouton", -2: "saya_bouton"})


def fabriquer(dossier):
    import json
    from pathlib import Path
    from PIL import Image
    import katana_peinture
    k = Katana()
    T = katana_peinture.peindre(k)
    im = T.image()
    c = k.F.cote
    tete, queue = P.squelette((c - 6, c - 6, 4, 4))
    d = Path(dossier)
    d.mkdir(parents=True, exist_ok=True)
    (d / "katana_geo.json").write_text(json.dumps(k.F.json_geo("katana", tete, queue), separators=(",", ":")), encoding="utf-8")
    Image.fromarray(im).save(d / "katana_uv.png", optimize=True)
    Image.fromarray(T.image(eclat=False)).save(d / "katana_skin_uv.png", optimize=True)
    for c in SOIES:
        Image.fromarray(katana_peinture.peindre(k, soie=c, deja=T).image(eclat=False)).save(d / ("katana_%s_uv.png" % c), optimize=True)
    return k, T


if __name__ == "__main__":
    from collections import Counter
    k = Katana()
    F = k.F
    print("faces", len(F.faces), Counter(z for _, _, z, _ in F.faces).most_common())
    print("cubes", sum(len(o["cubes"]) for o in F.os.values()), {n: len(o["cubes"]) for n, o in F.os.items()})
    print("texture occupée jusqu'à", F.ranger(), "sur", F.cote, "| points", F.plein)
    m = F.confondues()
    print("faces confondues", len(m))
    for x in m[:30]:
        print("  ", x)
