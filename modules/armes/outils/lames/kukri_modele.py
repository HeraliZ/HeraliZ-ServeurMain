#!/usr/bin/env python3
"""Kukri HeraliZ : géométrie (dessin à nous). Lame large qui plonge vers l'avant, dos épais, gorge le long du dos, grand biseau
qui remonte sur la joue, fil, entaille « cho » au talon, crans de pouce sur le dos ; manche à trois plaquettes rivetées sur soie
apparente, pommeau large en queue de poisson et anneau de dragonne (le doigt y passe pour le tour de l'inspection)."""
import math

import numpy as np

import fabrique
import forme
import pieces as P

# profil (s vers la pointe, h vers le dos)
DOS = [(-0.2, 0.86), (0.8, 0.90), (1.9, 1.04), (3.0, 1.21), (3.95, 1.16), (4.9, 0.72), (6.0, -0.04), (7.3, -0.96), (8.6, -1.86),
       (9.6, -2.64), (10.25, -3.36)]
FIL = [(1.62, -0.80), (2.3, -0.66), (3.05, -0.72), (3.9, -1.22), (4.85, -2.16), (5.9, -3.18), (7.0, -3.96), (8.1, -4.36),
       (9.1, -4.30), (9.85, -3.90), (10.25, -3.36)]
TALON = -0.80              # dessous du talon (ricasso)
S_TALON = 1.62             # le tranchant commence ici
CHO = (1.17, -0.80, 0.27)  # entaille : centre et rayon

HAUT = [(0.0, 0.94), (-0.7, 0.86), (-1.5, 0.84), (-2.7, 0.88), (-3.8, 0.74), (-4.8, 0.44), (-5.5, 0.32), (-6.05, 0.38), (-6.6, 0.60)]
BAS = [(0.0, -0.98), (-0.45, -0.86), (-1.0, -0.73), (-1.6, -0.78), (-2.8, -1.07), (-3.8, -1.14), (-4.7, -1.08), (-5.4, -1.20),
       (-6.0, -1.54), (-6.6, -2.02)]
PLAQUETTES = [(-0.36, -2.06), (-2.12, -3.86), (-3.92, -5.66)]
BAGUES = [(-0.29, -0.41), (-2.01, -2.17), (-3.81, -3.97), (-5.60, -5.72)]
ANNEAU = (-7.50, -0.66)
R_INT, R_EXT = 0.62, 1.00
RIVETS = [-1.21, -2.99, -4.79]

E_DOS0, E_DOS1 = 0.300, 0.165      # demi-épaisseur du plat, au talon et vers la pointe
CH = 0.10                          # chanfrein du dos
GORGE = (0.47, 0.80)               # gorge : distances au dos
PROF = 0.085                       # profondeur de la gorge
S_GORGE = (1.25, 7.9)              # abscisses s où elle court
FILET = 0.20                       # largeur du fil (second biseau)
RETRAIT = 0.045                    # petite marche de la ligne d'épaule


class Kukri:
    def __init__(self, px=20):
        F = self.F = fabrique.Fabrique("kukri", origine=(1.4, 0.50), px=px, texture=512)
        self.dos, self.fil = forme.Courbe(DOS), forme.Courbe(FIL)
        self.haut, self.bas = forme.Courbe(HAUT), forme.Courbe(BAS)
        d, f = self.dos, self.fil
        F.ajoute_os("kukri", "knife_and_right", F.fichier((-2.9, -0.06, 0)))
        for n in ("lame", "garde", "soie", "plaquettes", "entretoises", "rivets", "pommeau", "anneau"):
            F.ajoute_os(n, "kukri", F.fichier((-2.9, -0.06, 0)))
        self.contour = np.concatenate([d.p[::8], f.p[::-8], [[S_TALON, TALON], [0.0, TALON], [0.0, d.coupe_s(0.0)]]])
        self.dedans = P.Pochoir(self.contour, marge=0.02)
        self.ame = P.Pochoir(self.contour, marge=-0.34)
        self.lame()
        self.talon()
        self.garde()
        self.manche()
        self.pommeau()
        F.reunir({"gorge_haut": {"e": 1.0}, "gorge_bas": {"e": 1.0}, "talon_bout": {"e": 1.0}, "rivet_bord": {"e": 2.0}, "anneau_dedans": {"*": 0.12}})

    # ---------------------------------------------------------------- lame

    def ep(self, s):
        """Demi-épaisseur du plat d'après l'abscisse s (la lame s'affine vers la pointe)."""
        t = np.clip((np.asarray(s, float) - 0.5) / 9.7, 0, 1)
        return E_DOS0 + (E_DOS1 - E_DOS0) * t ** 1.15

    def largeur_biseau(self, x):
        """Largeur du grand biseau le long du tranchant (abscisse du fil)."""
        t = np.asarray(x, float) / self.fil.L
        return np.interp(t, [0, 0.06, 0.16, 0.30, 0.50, 0.72, 0.88, 1.0], [0.62, 0.66, 0.76, 1.08, 1.46, 1.54, 1.30, 1.0])

    TB = 0.075

    def e_fil(self, x):
        return self.TB - 0.030 * np.asarray(x, float) / self.fil.L

    def relief(self, q):
        """Demi-épaisseur de la lame au point q (n, 2) : plat, ou biseau quand il est plus bas."""
        q = np.asarray(q, float).reshape(-1, 2)
        x, d = self.fil.projette(q)
        w = self.largeur_biseau(x)
        plein = self.ep(q[:, 0])
        tb = self.e_fil(x)
        pente = (plein - RETRAIT - tb) / (w - FILET)
        return np.where(np.abs(d) < w, np.minimum(plein, tb + (np.abs(d) - FILET) * pente), plein)

    def lame(self):
        F, dos, fil = self.F, self.dos, self.fil
        x = np.linspace(0, fil.L, 1400)
        self.epaule = ep_ = forme.Courbe(fil.en(x) + fil.normale(x) * self.largeur_biseau(x)[:, None], brut=True)
        # la ligne d'épaule s'arrête au dos, près de la pointe
        xe = np.linspace(0, ep_.L, 1200)
        _, de = dos.projette(ep_.en(xe))
        self.x_fin = xe[np.nonzero(de < -CH)[0][-1]]
        # place libre sous le dos, jusqu'à la ligne d'épaule
        xd = np.linspace(0, dos.L, 900)
        pd, nd = dos.en(xd), -dos.normale(xd)
        ep = ep_.en(np.linspace(0, self.x_fin, 900))
        libre = np.zeros_like(xd)
        for i in range(len(xd)):
            r = ep - pd[i]
            l, t = r @ nd[i], np.abs(r @ np.array([-nd[i][1], nd[i][0]]))
            ok = (t < 0.05) & (l > 0)
            libre[i] = l[ok].min() if ok.any() else (1.6 if pd[i][0] < 2.6 else 0.0)

        def dispo(v):
            return float(np.interp(v, xd, libre))
        self.dispo = lambda v: np.interp(v, xd, libre)

        # largeur du chanfrein : là où la lame devient mince, il se resserre au lieu de se coucher (il garde le même reflet)
        W = np.full_like(xd, CH)
        for _ in range(8):
            W = np.clip(np.array([float(self.relief(pd[i] + nd[i] * W[i])[0]) for i in range(len(xd))]) - 0.015, 0.060, CH)
        self.chanf = lambda v: np.interp(v, xd, W)
        ch_ = lambda v: float(np.interp(v, xd, W))

        def e_dos(v):
            """Demi-épaisseur juste sous le chanfrein du dos."""
            p, n = dos.en(v), -dos.normale(v)
            return float(self.relief(p + n * ch_(v))[0])
        chf = ch_
        x0 = float(np.interp(0.22, dos.p[:, 0], dos.l))
        g0, g1 = [float(np.interp(s, dos.p[:, 0], dos.l)) for s in S_GORGE]
        self.g0, self.g1 = g0, g1
        b1 = dos.decoupe(0, x0, g0, tol=0.006, lmax=0.62)
        b2 = dos.decoupe(0, g0, g1, tol=0.006, lmax=0.62)
        b3 = dos.decoupe(0, g1, dos.L, tol=0.005, lmin=0.14, lmax=0.36)
        b = np.r_[b1[:-1], b2[:-1], b3]
        P.chant(F, "lame", dos, b, 1, lambda v: max(0.015, e_dos(v) - chf(v)), "dos")
        P.bande(F, "lame", dos, b, -1, 0, ch_, lambda v: max(0.015, e_dos(v) - chf(v)), e_dos, "chanfrein")
        a1, a2 = GORGE
        a3 = a2 + 0.26
        P.bande(F, "lame", dos, b2, -1, CH, a1, e_dos, e_dos, "joue", ep=PROF + 0.02, faces={2: "gorge_haut"})
        P.bande(F, "lame", dos, b1, -1, CH, a3, e_dos, e_dos, "joue", fin=0.03)
        P.bande(F, "lame", dos, b3[:2], -1, CH, a3, e_dos, e_dos, "joue", debut=0.03)
        P.bande(F, "lame", dos, b3[1:], -1, ch_, lambda v: max(ch_(v), min(0.32, dispo(v) - 0.25)), e_dos, e_dos, "joue", fin=0.20)
        P.bande(F, "lame", dos, b2, -1, a1 - 0.02, a2 + 0.02, lambda v: e_dos(v) - PROF, lambda v: e_dos(v) - PROF, "gorge")
        P.bande(F, "lame", dos, b2, -1, a2, a3, e_dos, e_dos, "joue", ep=PROF + 0.02, faces={-2: "gorge_bas"})
        self.bouts_gorge(e_dos)
        # grand biseau et fil, le long du tranchant
        bf = self.bf = fil.decoupe(0, 0.0, fil.L, tol=0.0065, lmin=0.14, lmax=0.6)

        def sous(v):
            """Longueur du biseau cachée sous la joue : courte là où il est raide, pour ne jamais ressortir au travers."""
            w = float(self.largeur_biseau(v))
            p = fil.en(v) + fil.normale(v) * w
            pente = (float(self.ep(p[0])) - RETRAIT - float(self.e_fil(v))) / (w - FILET)
            return min(0.12, 0.013 / pente) if v < 0.7 * fil.L else 0.12

        def haut_biseau(v):
            """Le biseau passe un peu sous la joue ; près de la pointe, le pochoir le coupe au dos."""
            return float(self.largeur_biseau(v)) + sous(v)

        def e_haut(v):
            w = float(self.largeur_biseau(v))
            tb = float(self.e_fil(v))
            p = fil.en(v) + fil.normale(v) * w
            pente = (float(self.ep(p[0])) - RETRAIT - tb) / (w - FILET)
            return tb + (w + sous(v) - FILET) * pente
        P.bande(F, "lame", fil, bf, 1, FILET, haut_biseau, self.e_fil, e_haut, "biseau", dens=1.5, fin=1.1)
        P.bande(F, "lame", fil, bf, 1, 0.0, FILET + 0.008, 0.004, self.e_fil, "fil", dens=1.5)
        # plat de la joue : de la ligne d'épaule jusque sous la bande du dos
        be = ep_.decoupe(0, 0.0, self.x_fin, tol=0.007, lmin=0.22, lmax=0.55)

        def monte(v):
            p = ep_.en(v)
            xq, q = dos.projette(p[None])
            fond = a3 - 0.10 if xq[0] < g1 + 0.05 else CH
            return max(0.0, abs(q[0]) - fond + 0.02)
        ej = lambda v: float(self.ep(ep_.en(v)[0])) - 0.018
        P.bande(F, "lame", ep_, be, 1, 0.0, monte, ej, ej, "plat", fin=0.22)
        for cube, _, zone, _ in F.faces:
            if zone in ("fil", "joue", "chanfrein", "dos"):
                cube["masque"] = cube["masque"] or self.dedans
            elif zone == "plat":
                cube["masque"] = self.masque_plat
            elif zone == "biseau":
                cube["masque"] = self.masque_biseau
        # âme : plaque découpée, en retrait du contour, qui bouche les jours minuscules entre deux pavés
        for c in (1, -1):
            F.boite("lame", (6.0, -1.6, c * 0.03), ((1, 0, 0), (0, 1, 0), (0, 0, c)), (8.8, 5.9, 0.01), {3: ("ame", 0.5)}, masque=self.ame)
        # bouchon mince tout au bout, sous le fil et le chanfrein qui se rejoignent
        v = dos.L - 0.20
        t, n = dos.tangente(v), -dos.normale(v)
        c = dos.en(v) + n * 0.13
        for sg in (1, -1):
            F.boite("lame", (c[0], c[1], sg * 0.010), ((t[0], t[1], 0), (n[0], n[1], 0), (0, 0, sg)), (0.42, 0.24, 0.01), {3: ("fil", 1.5)},
                    masque=lambda q: self.dedans(q) & (np.abs(fil.projette(q[..., :2].reshape(-1, 2))[1]) > 0.10).reshape(q.shape[:-1]))
        # crans de pouce sur le dos
        for i in range(6):
            v = x0 + 0.34 + i * 0.21
            p, t, n = dos.en(v), dos.tangente(v), dos.normale(v)
            w = e_dos(v) - 0.05
            c = p + n * 0.02
            F.boite("lame", (c[0], c[1], 0), ((t[0], t[1], 0), (n[0], n[1], 0), (0, 0, 1)), (0.115, 0.08, 2 * w),
                    {2: "cran", 1: "cran_flanc", -1: "cran_flanc", 3: "cran_flanc", -3: "cran_flanc"})

    def masque_plat(self, q):
        s = q.shape
        x, d = self.dos.projette(q[..., :2].reshape(-1, 2))
        # sous la bande du dos tant qu'elle existe ; plus près de la pointe, jusqu'au chanfrein
        bord = np.where(self.dispo(x) > 0.42, CH + 0.08, np.maximum(0.004, self.chanf(x) - 0.022))
        return self.dedans(q) & (d < -bord).reshape(s[:-1])

    def masque_biseau(self, q):
        """Vers la pointe les plaques du biseau tournent vite et se recouvrent : on enlève ce qui dépasse de la vraie surface."""
        z = q.reshape(-1, 3)
        r = self.relief(z[:, :2])
        _, d = self.fil.projette(z[:, :2])
        x, _ = self.fil.projette(z[:, :2])
        tol = np.interp(x / self.fil.L, [0.55, 0.75, 0.955, 0.985], [0.08, 0.010, 0.010, 0.045])
        ok = np.abs(z[:, 2]) <= r + tol
        return self.masque_plat(q) & ok.reshape(q.shape[:-1])

    def bouts_gorge(self, e_dos):
        """Bouts arrondis de la gorge : plaque percée d'un demi-rond (transparence) et sa paroi."""
        F, dos = self.F, self.dos
        r = (GORGE[1] - GORGE[0]) / 2
        md = (GORGE[0] + GORGE[1]) / 2
        for x, sens in ((self.g0, 1), (self.g1, -1)):
            xm = x + sens * r
            t, n = dos.tangente(x + sens * r / 2) * sens, -dos.normale(x + sens * r / 2)
            o = dos.en(xm) + (-dos.normale(xm)) * md      # centre du demi-rond
            e = e_dos(x + sens * r / 2)

            def masque(q, o=o, t=t):
                v = q[..., :2] - o
                return (np.hypot(v[..., 0], v[..., 1]) > r)
            for c in (1, -1):
                m = o - t * r / 2
                F.boite("lame", (m[0], m[1], c * (e - 0.005)), ((t[0], t[1], 0), (n[0], n[1], 0), (0, 0, c)), (r + 0.004, 2 * r + 0.004, 0.01), {3: ("joue", 2.0)}, masque=masque)
                k = 5
                for i in range(k):
                    a = math.pi * (i + 0.5) / k - math.pi / 2
                    rad = -t * math.cos(a) + n * math.sin(a)
                    tan = t * math.sin(a) + n * math.cos(a)
                    rr = r * math.cos(math.pi / k / 2)
                    w = o + rad * (rr + 0.01)
                    F.boite("lame", (w[0], w[1], c * (e - PROF / 2)), ((tan[0], tan[1], 0), (0, 0, c), (-rad[0], -rad[1], 0)),
                            (2 * r * math.sin(math.pi / k / 2) + 0.004, PROF, 0.02), {3: "gorge_bout"})

    def talon(self):
        F = self.F
        s0, s1 = 0.20, S_TALON
        e = float(self.ep(1.0)) - 0.018
        cx, cy, r = CHO
        dl, dh = 0.085, 0.17      # dent au fond de l'entaille

        def masque(q):
            v0, v1 = q[..., 0] - cx, q[..., 1] - cy
            trou = (np.hypot(v0, v1) < r) & ~(np.abs(v0) < dl * (v1 - (r - dh)) / dh)
            return ~trou
        for c in (1, -1):
            F.boite("lame", ((s0 + s1) / 2, TALON / 2, c * e / 2), ((1, 0, 0), (0, 1, 0), (0, 0, c)), (s1 - s0, -TALON, e),
                    {3: ("talon", 2.0), 1: ("talon_bout", 1.0)}, masque=None)
            F.faces[-2][0]["masque_faces"] = {F.faces[-2][1]: masque}
        for a, b in ((s0, cx - r), (cx + r, s1)):
            F.boite("lame", ((a + b) / 2, TALON + 0.01, 0), ((1, 0, 0), (0, -1, 0), (0, 0, 1)), (b - a, 0.02, 2 * e), {2: "talon_dessous"})
        n = 8
        for i in range(n):
            a = math.pi * (i + 0.5) / n
            rad = np.array([math.cos(a), math.sin(a), 0])
            tan = np.array([-math.sin(a), math.cos(a), 0])
            rr = r * math.cos(math.pi / n / 2)
            F.boite("lame", np.array([cx, cy, 0]) + rad * (rr + 0.01), (tan, (0, 0, 1), -rad), (2 * r * math.sin(math.pi / n / 2) + 0.01, 2 * e, 0.02), {3: "cho"})
        for sg in (1, -1):
            v = np.array([-sg * dl, -dh, 0.0])
            l = np.linalg.norm(v)
            F.boite("lame", (cx + sg * dl / 2, cy + r - dh / 2, 0), (v, (0, 0, 1), (sg * dh, -dl, 0)), (l, 2 * e, 0.012), {3: "cho"})

    # ---------------------------------------------------------------- manche

    def section(self, *a, **k):
        P.section(self.F, *a, **k)

    def e_manche(self, s):
        return float(np.interp(s, [-6.6, -6.0, -5.2, -4.2, -3.0, -1.8, -0.9, 0.0], [0.70, 0.64, 0.60, 0.66, 0.73, 0.68, 0.62, 0.62]))

    def garde(self):
        """Mitre d'acier : corps au dessin légèrement cintré avec arrêt de doigt, et collet en pointe vers la lame."""
        self.p_garde = P.extrusion(self.F, "garde", [
            [(0.10, -1.00), (0.15, -0.45), (0.16, 0.05), (0.15, 0.5), (0.10, 1.00)],
            [(0.10, 1.00), (-0.10, 1.05), (-0.31, 1.00)],
            [(-0.31, 1.00), (-0.31, -1.04)],
            [(-0.31, -1.04), (-0.28, -1.20), (-0.12, -1.35), (0.06, -1.27), (0.10, -1.00)]],
            0.75, 0.12, ("garde", "garde_arete", "garde_bord"))
        self.p_collet = P.extrusion(self.F, "garde", [
            [(0.27, -0.88), (0.40, -0.42), (0.44, 0.04), (0.40, 0.50), (0.27, 0.95)],
            [(0.27, 0.95), (0.06, 0.96)],
            [(0.06, -0.89), (0.27, -0.88)]],
            0.55, 0.09, ("garde", "garde_arete", "garde_bord"))

    def manche(self):
        F = self.F
        H = lambda s: float(np.interp(-s, -self.haut.p[:, 0], self.haut.p[:, 1]))
        Bb = lambda s: float(np.interp(-s, -self.bas.p[:, 0], self.bas.p[:, 1]))
        self.H, self.Bb = H, Bb
        for a, b in PLAQUETTES:
            self.section("plaquettes", a, b, H, Bb, self.e_manche, "bois", rallonge=0.05)
        # bagues de laiton entre les plaquettes : elles dépassent un peu et cachent les bouts du bois
        for a, b in BAGUES:
            m = (a + b) / 2
            self.section("entretoises", a, b, lambda s, m=m: H(m), lambda s, m=m: Bb(m), lambda s, m=m: self.e_manche(m), "laiton", retrait=-0.04,
                         bouts=("laiton_bout", "laiton_bout"))
        # soie apparente : filet d'acier sur le dessus et le dessous du manche, il dépasse un peu du bois
        for c, sg in ((self.haut, -1), (self.bas, 1)):
            x0 = float(np.interp(0.30, -c.p[:, 0], c.l))
            x1 = float(np.interp(5.74, -c.p[:, 0], c.l))
            b = c.decoupe(0, x0, x1, tol=0.006, lmax=0.7)
            P.chant(F, "soie", c, b, sg, 0.13, "soie", recul=-0.022)
            P.bande(F, "soie", c, b, -sg, -0.022, 0.02, 0.13, 0.13, "soie_flanc", ep=0.02)
        for i, s in enumerate(RIVETS):
            h = (H(s) + Bb(s)) / 2
            gros = i == 1
            for c in (1, -1):
                P.disque(F, "rivets", (s, h, c * (self.e_manche(s) - 0.012)), (0, 0, c), (0, 1, 0), 0.30 if gros else 0.23, 0.055,
                         "rivet_mosaique" if gros else "rivet", "rivet_bord", n=12, dens=2.6)

    def pommeau(self):
        F = self.F
        self.p_pommeau = P.extrusion(F, "pommeau", [
            [(-5.70, -1.38), (-5.70, 0.42)],
            [(-5.70, 0.42), (-6.00, 0.47), (-6.28, 0.58), (-6.48, 0.74)],
            [(-6.48, 0.74), (-6.58, 0.72)],
            [(-6.58, 0.72), (-6.71, 0.30), (-6.77, -0.50), (-6.72, -1.30), (-6.56, -2.03)],
            [(-6.56, -2.03), (-6.45, -2.06)],
            [(-6.45, -2.06), (-6.20, -1.74), (-5.95, -1.50), (-5.70, -1.38)]],
            0.74, 0.13, ("pommeau", "pommeau_arete", "pommeau_bord"))
        P.anneau(F, "anneau", ANNEAU, R_INT, R_EXT, 0.20, 16, ("anneau", "anneau_bord", "anneau_dedans"), chanfrein=0.07)


def fabriquer(dossier):
    """Écrit kukri_geo.json et kukri_uv.png."""
    import json
    from pathlib import Path
    from PIL import Image
    import kukri_peinture
    k = Kukri()
    T = kukri_peinture.peindre(k)
    im = T.image()
    c = k.F.cote
    tete, queue = P.squelette((c - 6, c - 6, 4, 4))
    d = Path(dossier)
    d.mkdir(parents=True, exist_ok=True)
    (d / "kukri_geo.json").write_text(json.dumps(k.F.json_geo("kukri", tete, queue), separators=(",", ":")), encoding="utf-8")
    Image.fromarray(im).save(d / "kukri_uv.png", optimize=True)
    Image.fromarray(T.image(eclat=False)).save(d / "kukri_skin_uv.png", optimize=True)
    return k, T


if __name__ == "__main__":
    from collections import Counter
    k = Kukri()
    F = k.F
    print("faces", len(F.faces), Counter(z for _, _, z, _ in F.faces).most_common())
    print("cubes", sum(len(o["cubes"]) for o in F.os.values()))
    print("texture occupée jusqu'à", F.ranger(), "sur", F.cote, "| points", F.plein)
    m = F.confondues()
    print("faces confondues", len(m))
    for x in m[:40]:
        print("  ", x)
