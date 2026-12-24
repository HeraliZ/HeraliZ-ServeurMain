"""Épaves de voitures (blocs de heralisz_utils, identifiants et collisions d'origine) : berline bleue emboutie, compacte rouge percutée de côté, break brûlé,
berline retournée, compacte couchée. Voitures d'aujourd'hui, sans marque. Repère d'une voiture : x vers l'avant, y en haut, z vers sa droite (axe en z = 8)."""
from outils_rue2 import *

BAS, AR, AV, R_ = 2.4, -7.4, 22.2, 3.7                                                                       # bas de caisse, essieux, rayon des roues
B_, W_, T_ = 9.9, 10.3, 7.6                                                                                  # demi-largeurs : ceinture, bas de caisse, toit
COUPES = (-12.8, -4.2, 1.0, 6.0, 11.5, 16.6, 26.5)
ceint = lambda x: 10.0 - (x + 12.8) * 0.0254                                                                 # hauteur de la ceinture


class Voiture:
    """Une voiture à monter : couleur, forme (« berline », « compacte », « break »), déformation des tôles, état des vitres, position."""

    def __init__(self, o, coul, forme="berline", tole_=None, vitres="", brulee=False, R=np.eye(3), d=(0, 0, 0), g=1, D=3.6):
        self.o, self.coul, self.forme, self.tole, self.vitres, self.brulee, self.R, self.d, self.g, self.D = o, coul, forme, tole_ or (lambda p: p), vitres, brulee, np.asarray(R, float), np.asarray(d, float), g, D
        self.toit = {"berline": [(10.6, 14.9), (3.0, 15.6), (-3.6, 15.0)], "compacte": [(10.4, 15.1), (3.0, 15.9), (-8.8, 15.0)], "break": [(10.6, 14.9), (1.0, 15.7), (-11.6, 15.0)]}[forme]
        self.lun = {"berline": -10.6, "compacte": -12.8, "break": -12.8}[forme]                                # pied de la lunette arrière

    # ---- repère
    def P(self, x, y, z):
        """Point de la voiture (z compté depuis son axe), tôle froissée comprise, posé dans le monde."""
        return self.R @ self.tole(np.array([x, y, z], float)) + self.d

    def lire(self, T):
        Q = (T.P - self.d) @ self.R; return Q[..., 0], Q[..., 1], Q[..., 2], self.R.T @ T.n

    def q(self, pts, p, cle=None, D=None, double=False, ajour=False):
        """Face à quatre points (haut gauche, haut droit, bas droit, bas gauche vus de dehors) ; coupée en deux triangles si elle est gauchie."""
        P = [self.P(*a) for a in pts]; n = np.cross(P[2] - P[0], P[3] - P[1]); n = n / max(1e-9, np.linalg.norm(n)); L = [P] if abs((P[1] - P[0]) @ n) < 0.10 and abs((P[2] - P[0]) @ n) < 0.10 and abs((P[3] - P[0]) @ n) < 0.10 else [[P[0], P[1], P[2], P[2]], [P[0], P[2], P[3], P[3]]]
        for l in L:
            if np.linalg.norm(np.cross(l[1] - l[0], l[2] - l[0])) < 1e-6: continue
            f = self.o.plan(l, p, cle, D or self.D, double=double)
            if ajour: ajouree(f)

    def cote(self, s, pts, p, **k):
        """Même chose sur un flanc : points donnés vus de la droite (s = 1), retournés pour la gauche."""
        L = [(x, y, z * s) for x, y, z in pts]; self.q(L if s > 0 else [L[1], L[0], L[3], L[2]], p, **k)

    # ---- peinture
    def caisse(self, T):
        X, Y, Z, n = self.lire(T); g = self.g; A = np.abs; seg = lambda x0, y0, x1, y1, u=X, v=Y: np.hypot(u - x0 - (x1 - x0) * np.clip(((u - x0) * (x1 - x0) + (v - y0) * (y1 - y0)) / ((x1 - x0) ** 2 + (y1 - y0) ** 2), 0, 1), v - y0 - (y1 - y0) * np.clip(((u - x0) * (x1 - x0) + (v - y0) * (y1 - y0)) / ((x1 - x0) ** 2 + (y1 - y0) ** 2), 0, 1))
        if self.brulee: self.cendre(T, X, Y, Z)
        else:
            T.fond(self.coul); T.c *= (0.92 + 0.14 * bruit3(T.P, 0.25, g, 3))[..., None]; T.b += 0.25
            if A(n[1]) < 0.7: T.c *= (0.80 + 0.30 * lisse(BAS, 8.4, Y) - 0.10 * lisse(8.2, 9.8, Y))[..., None]
            else: T.c = mel(T.c, hexa("#a89f8c"), 0.22 + 0.22 * bruit3(T.P, 0.18, g + 1, 3))                    # peinture passée et poussière dessus
        flanc, dessus = A(n[2]) > 0.72, A(n[1]) > 0.6; noir = "#141516"
        if flanc and self.ouverte and Z.mean() * self.ouverte > 0: T.a = np.where((X > 6.1) & (X < 16.5) & (Y > 3.3), 0.0, T.a)
        if flanc:
            for x in (16.6, 6.0): T.mettre(np.where(Y > 3.2, A(X - x), 9) - 0.10, noir, 0.85)
            T.mettre(np.minimum(seg(-4.2, 10.2, -3.8, 7.6), seg(-3.8, 7.6, -2.6, 3.3)) - 0.10, noir, 0.85); T.mettre(np.where((X > -2.6) & (X < 16.6), A(Y - 3.3), 9) - 0.09, noir, 0.8)
            T.mettre(np.where((X > -2.4) & (X < 17.2), A(Y - 5.7), 9) - 0.24, "#212325", 0.9); T.mettre(np.where(X > -13.5, A(Y - 7.5), 9) - 0.10, mel(hexa(self.coul), [1, 1, 1], 0.35) if not self.brulee else hexa("#5a4a3c"), 0.35)
            for x in (8.4, -1.8): T.mettre(np.maximum(A(X - x) - 0.85, A(Y - 8.35) - 0.26), "#191a1c", 0.95); T.mettre(np.maximum(A(X - x) - 0.7, A(Y - 8.5) - 0.09), "#8b8d8b", 0.8)
            if Z.mean() > 0: T.mettre(A(np.hypot(X + 9.8, Y - 8.4) - 0.75) - 0.07, noir, 0.7)
        if flanc or (A(n[0]) > 0.4 and not dessus):
            for x in (AR, AV): d = np.hypot(X - x, Y - R_); T.mettre(np.where(A(Z) > 6.5, d - 4.45, 9), "#0b0c0c", 1); T.mettre(np.where(A(Z) > 6.5, A(d - 4.62) - 0.14, 9), "#6f7274" if not self.brulee else "#5d4a3a", 0.5)
        if not dessus:
            f = (X > 27.2) & (A(n[0]) > 0.25)
            T.mettre(np.where(f & (Y < 5.9), 0, 9) - 0.5, "#2a2c2e", 0.92 if not self.brulee else 0.0); T.mettre(np.where(f, A(Y - 5.9), 9) - 0.08, noir, 0.9)
            T.mettre(np.where(f, np.maximum(A(Z) - 3.6, A(Y - 7.2) - 0.75), 9), "#0e0f10", 1); T.mettre(np.where(f & (A(Z) < 3.5) & (A(Y - 7.2) < 0.7), A((Y - 7.2) % 0.5 - 0.25), 9) - 0.07, "#6b6e6f", 0.7); T.mettre(np.where(f, np.maximum(A(Z) - 4.6, A(Y - 3.4) - 0.55), 9), "#0c0d0e", 0.9)
            ph = np.where(X > 26.9, np.maximum(4.4 - A(Z), A(Y - 7.25) - 0.78), 9); T.mettre(ph, "#c2c8c6" if not self.brulee else "#15120f", 1); T.mettre(A(ph) - 0.10, noir, 0.8); T.mettre(np.where(ph < -0.15, np.minimum(A(A(Z) - 6.0), A(Y - 7.1)) - 0.09, 9), "#767e80", 0.7)
            r = (X < -12.9) & (A(n[0]) > 0.25); fe = np.where(r, np.maximum(5.4 - A(Z), A(Y - 8.2) - 1.05), 9); T.mettre(fe, "#7d1c17" if not self.brulee else "#17110e", 1); T.mettre(np.where((fe < 0) & (A(n[0]) > 0.7), A(Y - 7.7) - 0.22, 9), "#b9853a" if not self.brulee else "#17110e", 0.9); T.mettre(A(fe) - 0.10, noir, 0.8); T.mettre(np.where(r & (Y < 6.4), 0, 9) - 0.5, "#2a2c2e", 0.9 if not self.brulee else 0.0); T.mettre(np.where(r, A(Y - 6.4), 9) - 0.08, noir, 0.9)
            for k, y in ((f, 4.7), (r, 8.0)):
                pl = np.where(k, np.maximum(A(Z) - 2.3, A(Y - y) - 0.62), 9); T.mettre(pl, "#c9c5b3" if not self.brulee else "#3a322b", 1); T.mettre(np.where(pl < -0.18, A((Z * 1.25) % 1 - 0.5) - 0.30, 9), "#24262a", 0.75)
        if dessus:
            if X.mean() > 17: T.mettre(np.where(X < 28.9, A(A(Z) - 8.6), 9) - 0.10, noir, 0.85); T.mettre(A(A(Z) - (3.2 + (29 - X) * 0.16)) - 0.12, mel(hexa(self.coul), [0, 0, 0], 0.35), 0.45); T.mettre(np.where(A(Z) < 8.6, A(X - 28.8), 9) - 0.10, noir, 0.8); T.mettre(np.where(A(Z) < 9, A(X - 18.9), 9) - 0.28, "#17181a", 0.8)
            elif X.mean() < -9 and self.forme == "berline": T.mettre(np.where(X < -11, A(A(Z) - 8.3), 9) - 0.10, noir, 0.8)
            a = np.random.default_rng(g + 77)
            for i in range(0 if self.brulee else int(T.w * T.h_ / 26)): x, y, t = a.uniform(0, T.w), a.uniform(0, T.h_), a.uniform(0, 3.1); u, w = (T.s - x) * math.cos(t) + (T.t - y) * math.sin(t), -(T.s - x) * math.sin(t) + (T.t - y) * math.cos(t); T.mettre((np.hypot(u / 0.6, w / 0.3) - 1) * 0.3, ("#6d4a26", "#84602f", "#5b5a2c")[i % 3], 0.95)
        if not self.brulee:
            ro = lisse(0.66, 0.76, bruit3(T.P, 0.34, g + 3, 4) + 0.24 * lisse(5.5, 2.4, Y)); T.c = mel(T.c, hexa("#70452a") * (0.75 + 0.5 * bruit3(T.P, 1.2, g + 4, 3))[..., None], 0.88 * ro); T.c = mel(T.c, hexa("#6b5d47"), 0.55 * lisse(5.2, 2.2, Y + 2 * (bruit3(T.P, 0.5, g + 5, 3) - 0.5)) * (not dessus))

    def cendre(self, T, X, Y, Z):
        """Tôle brûlée : rouille vive, gris de cendre, noir de suie autour des ouvertures."""
        g = self.g; q, r = bruit3(T.P, 0.20, g, 4), bruit3(T.P, 0.55, g + 1, 4); T.fond("#6e4a33"); T.c = mel(T.c, hexa("#8b5a36"), lisse(0.45, 0.65, r)); T.c = mel(T.c, hexa("#77716a"), 0.85 * lisse(0.52, 0.66, q)); T.c = mel(T.c, hexa("#2a2421"), 0.85 * lisse(0.50, 0.36, q)); T.c = mel(T.c, hexa("#1d1916"), 0.6 * lisse(8.6, 11.0, Y) * lisse(0.3, 0.6, r)); T.grain(0.10, 2.4, g + 2, 2); T.h += 0.3 * r

    def verre_sombre(self, T, X, Y, fissures=()):
        T.fond("#1c2326"); t = (X * 0.55 + Y) % 7.0; T.c = mel(T.c, hexa("#50626a"), 0.55 * lisse(1.0, 1.5, t) * lisse(3.4, 2.9, t) + 0.35 * lisse(4.0, 4.2, t) * lisse(4.9, 4.7, t)); T.c = mel(T.c, hexa("#8d8674"), 0.30 * lisse(0.45, 0.8, bruit3(T.P, 0.5, self.g + 11, 3)))
        return T.c.copy()

    def vitrage(self, T, polys, etats):
        """Montants peints, joint noir, vitres : « s » sombre et sale, « f » étoilée, « c » brisée (éclats au bord), « v » disparue."""
        self.caisse(T); X, Y, Z, n = self.lire(T); U = X if abs(n[2]) > 0.5 else Z; s, t = T.s, T.t; corps = T.c.copy(); g = self.g
        for i, (pts, e) in enumerate(zip(polys, etats)):
            T.s, T.t = U, Y; d = T.poly(pts); T.s, T.t = s, t; T.mettre(np.abs(d) - 0.22, "#101112", 0.95); k = d < -0.12
            if e in "sf":
                c0 = T.c.copy(); v = self.verre_sombre(T, U, Y); T.c = np.where(k[..., None], v, c0)
                if e == "f":
                    a = np.random.default_rng(g * 7 + i); cx, cy = np.mean([p[0] for p in pts]) + a.uniform(-2, 2), np.mean([p[1] for p in pts]) + a.uniform(-0.8, 0.8); r, an = np.hypot(U - cx, Y - cy), np.arctan2(Y - cy, U - cx); w = np.abs(((an + 0.18 * np.sin(r * 1.9 + i)) * 15 / (2 * math.pi)) % 1 - 0.5); m = (w * r * 0.42 < 0.075) | (np.abs((r + 0.25 * np.sin(an * 7)) % 1.55 - 0.4) < 0.075) & (r < 5.4); T.c = np.where((k & m)[..., None], hexa("#aebdc0") * np.clip(1.15 - 0.09 * r, 0.35, 1)[..., None], T.c); T.c = np.where((k & (r < 0.45))[..., None], hexa("#c5cfce"), T.c)
            elif e in "cv":
                th = np.arctan2(Y - np.mean([p[1] for p in pts]), U - np.mean([p[0] for p in pts])); z = 0.0 if e == "v" else 0.25 + 1.5 * np.abs(((th * 6.5 / math.pi + 0.3 * np.sin(th * 3 + g)) % 1) - 0.5) * (0.6 + 0.8 * (np.sin(th * 5 + g + i) > 0)); ec = -d < z + 0.12; T.c = np.where((k & ec)[..., None], np.where((-d > z - 0.10)[..., None], hexa("#a9b8b7"), hexa("#4b5a5e")), T.c); T.a = np.where(k & ~ec, 0.0, T.a)

    # ---- montage
    def monter(self, capot=True, avant=True):
        q, cote, b, L = self.q, self.cote, ceint, self.lun; c = self.caisse
        for s in (-1, 1):
            if s != self.froisse: cote(s, [(-12.8, 10.0, B_), (26.5, b(26.5), B_), (26.5, BAS, W_), (-12.8, BAS, W_)], c)
            else:                                                                                            # flanc enfoncé : découpé pour suivre le creux
                for x0, x1 in zip(COUPES[:-1], COUPES[1:]): cote(s, [(x0, b(x0), B_), (x1, b(x1), B_), (x1, 6.4, 10.1), (x0, 6.4, 10.1)], c); cote(s, [(x0, 6.4, 10.1), (x1, 6.4, 10.1), (x1, BAS, W_), (x0, BAS, W_)], c)
            cote(s, [(26.5, b(26.5), B_), (29.4, 8.1, 7.9), (31.0, 6.2, 7.6), (31.0, 6.2, 7.6)], c); cote(s, [(26.5, b(26.5), B_), (31.0, 6.2, 7.6), (30.6, BAS, 7.6), (26.5, BAS, W_)], c)
            yh = 9.8 if self.forme == "berline" else 9.9; cote(s, [(-14.4, yh, 8.4), (-12.8, 10.0, B_), (-15.0, 6.8, 8.0), (-15.0, 6.8, 8.0)], c); cote(s, [(-15.0, 6.8, 8.0), (-12.8, 10.0, B_), (-12.8, BAS, W_), (-14.6, BAS, 8.0)], c)
        q([(29.4, 8.1, 7.9), (29.4, 8.1, -7.9), (31.0, 6.2, -7.6), (31.0, 6.2, 7.6)], c); q([(31.0, 6.2, 7.6), (31.0, 6.2, -7.6), (30.6, BAS, -7.6), (30.6, BAS, 7.6)], c)
        yh = 9.8 if self.forme == "berline" else 9.9; q([(-14.4, yh, -8.4), (-14.4, yh, 8.4), (-15.0, 6.8, 8.0), (-15.0, 6.8, -8.0)], c); q([(-15.0, 6.8, -8.0), (-15.0, 6.8, 8.0), (-14.6, BAS, 8.0), (-14.6, BAS, -8.0)], c)
        if capot: q([(18.2, b(18.2), -B_), (26.5, b(26.5), -B_), (26.5, b(26.5), B_), (18.2, b(18.2), B_)], c); q([(26.5, b(26.5), -B_), (29.4, 8.1, -7.9), (29.4, 8.1, 7.9), (26.5, b(26.5), B_)], c)
        if L > -12.7: q([(-12.8, 10.0, -B_), (L, b(L), -B_), (L, b(L), B_), (-12.8, 10.0, B_)], c)
        q([(-14.4, yh, -8.4), (-12.8, 10.0, -B_), (-12.8, 10.0, B_), (-14.4, yh, 8.4)], c)
        # pavillon et vitres
        (xa, ya), (xm, ym), (xr, yr) = self.toit; q([(xm, ym, -T_), (xa, ya, -T_), (xa, ya, T_), (xm, ym, T_)], c); q([(xr, yr, -T_), (xm, ym, -T_), (xm, ym, T_), (xr, yr, T_)], c); v = self.vitres
        i = lambda x, y: b(x) + 0.45 if y == 0 else y
        av = [(16.0, i(16, 0)), (xa - 0.2, ya - 0.8), (6.9, 14.5), (6.9, i(6.9, 0))]; x1 = xr + (L - xr) * 0.86; ar = [(5.2, i(5.2, 0)), (5.2, 14.6), (xr + 0.6 + (1.0 if self.forme != "berline" else 0), yr - 0.75), (x1 + (1.2 if self.forme != "berline" else 0), i(x1, 0))]
        for s, (e0, e1) in ((-1, v[2:4]), (1, v[4:6])):
            p = lambda T, e0=e0, e1=e1: self.vitrage(T, (av, ar), (e0, e1)); cote(s, [(xm, ym, T_), (xa, ya, T_), (18.2, b(18.2), B_), (xm, b(xm), B_)], p, ajour=True, double=True); cote(s, [(xr, yr, T_), (xm, ym, T_), (xm, b(xm), B_), (L, b(L), B_)], p, ajour=True, double=True)
        pb = [(-8.6, b(18.2) + 0.5), (8.6, b(18.2) + 0.5), (6.7, ya - 0.7), (-6.7, ya - 0.7)]; q([(xa, ya, T_), (xa, ya, -T_), (18.2, b(18.2), -B_), (18.2, b(18.2), B_)], lambda T: self.vitrage(T, (pb,), v[0]), ajour=True, double=True)
        lu = [(-8.2, b(L) + 0.6), (8.2, b(L) + 0.6), (6.5, yr - 0.7), (-6.5, yr - 0.7)]; q([(xr, yr, -T_), (xr, yr, T_), (L, b(L), B_), (L, b(L), -B_)], lambda T: self.vitrage(T, (lu,), v[1]), ajour=True, double=True)
        return self

    ouverte = 0                                                                                             # portière avant ouverte : -1 gauche, 1 droite
    froisse = None                                                                                          # flanc enfoncé : -1 gauche, 1 droite

    def monter_loin(self):
        """Version de loin : une douzaine de grandes faces, roues et vitres peintes par les mêmes règles que de près."""
        q, cote, b, L, B, c = self.q, self.cote, ceint, self.lun, 9.6, self.caisse; self.tole = lambda p: p; y0, y1 = b(-14.6), b(30.4); (xa, ya), (xm, ym), (xr, yr) = self.toit; fer = hexa("#8f9393" if not self.brulee else "#6b4a35")
        def flanc(T):
            c(T); X, Y, Z, n = self.lire(T); T.a = np.where(Y > BAS, 1.0, 0.0)
            for x in (AR, AV): d = np.hypot(X - x, Y - R_); T.a = np.where(d < R_, 1.0, T.a); T.mettre(d - R_, "#232426" if not self.brulee else "#14110f", 1); T.mettre(d - 2.3, fer, 1); T.mettre(d - 0.8, "#33363a", 0.8)
        def vitres(T, polys):
            c(T); X, Y, Z, n = self.lire(T); U = X if abs(n[2]) > 0.5 else Z; s, t = T.s, T.t
            for pts in polys: T.s, T.t = U, Y; d = T.poly(pts); T.s, T.t = s, t; v = T.c.copy(); T.c = np.where((d < 0)[..., None], self.verre_sombre(T, U, Y) if not self.brulee else hexa("#14110f"), v)
        for s in (-1, 1):
            cote(s, [(-14.6, y0, B), (30.4, y1, B), (30.4, 0, B), (-14.6, 0, B)], flanc)
            cote(s, [(xr, yr, T_), (xa, ya, T_), (18.2, b(18.2), B), (L, b(L), B)], lambda T: vitres(T, ([(16.4, b(16.4) + 0.6), (xa, ya - 0.9), (xr + 0.4, yr - 0.9), (L + 2.2, b(L) + 0.6)],)))
        q([(30.4, y1, B), (30.4, y1, -B), (30.4, BAS, -B), (30.4, BAS, B)], c); q([(-14.6, y0, -B), (-14.6, y0, B), (-14.6, BAS, B), (-14.6, BAS, -B)], c); q([(18.2, b(18.2), -B), (30.4, y1, -B), (30.4, y1, B), (18.2, b(18.2), B)], c); q([(-14.6, y0, -B), (L, b(L), -B), (L, b(L), B), (-14.6, y0, B)], c)
        q([(xr, yr, -T_), (xa, ya, -T_), (xa, ya, T_), (xr, yr, T_)], c); q([(xa, ya, T_), (xa, ya, -T_), (18.2, b(18.2), -B), (18.2, b(18.2), B)], lambda T: vitres(T, ([(-8.6, b(18.2) + 0.5), (8.6, b(18.2) + 0.5), (6.7, ya - 0.7), (-6.7, ya - 0.7)],))); q([(xr, yr, -T_), (xr, yr, T_), (L, b(L), B), (L, b(L), -B)], lambda T: vitres(T, ([(-8.2, b(L) + 0.6), (8.2, b(L) + 0.6), (6.5, yr - 0.7), (-6.5, yr - 0.7)],)))
        return self

    def roues(self, plats=(0, 0, 0, 0), jante=None, r=R_, l=2.5, y=None, sauf=(), arriere=False):
        """Quatre roues : avant gauche, avant droite, arrière gauche, arrière droite ; plats : écrasement des pneus crevés."""
        for i, (x, s) in enumerate(((AV, -1), (AV, 1), (AR, -1), (AR, 1))):
            if i in sauf: continue
            C = self.R @ np.array([x, (y if y is not None else r) - plats[i], s * (W_ + 0.12)]) + self.d; roue_voiture(self.o, C, self.R @ np.array([0, 0, float(s)]), r, l, 10, plats[i], self.R @ np.array([0, -1.0, 0]), jante or ("#8f9393" if not self.brulee else "#5d4433"), self.brulee, arriere=arriere)

    def dedans(self, sieges=True):
        """Habitacle sombre, sièges, planche de bord, volant."""
        def nu(T): T.fond("#26262a" if not self.brulee else "#231d19"); T.grain(0.12, 1.6, self.g + 21, 3); T.c = mel(T.c, hexa("#6b5f4c"), 0.25 * lisse(0.5, 0.8, bruit3(T.P, 0.3, self.g + 22, 3)))
        L, q = self.lun + 1.4, self.q
        q([(L, 3.4, -9.4), (17.4, 3.4, -9.4), (17.4, 3.4, 9.4), (L, 3.4, 9.4)], nu, D=1.6); q([(17.4, 9.2, -9.4), (17.4, 9.2, 9.4), (17.4, 3.4, 9.4), (17.4, 3.4, -9.4)], nu, D=1.6); q([(L, 9.8, 9.4), (L, 9.8, -9.4), (L, 3.4, -9.4), (L, 3.4, 9.4)], nu, D=1.6)
        for s in (-1, 1):
            if s != self.froisse: q([(17.4, 9.2, 9.4 * s), (L, 9.8, 9.4 * s), (L, 3.4, 9.4 * s), (17.4, 3.4, 9.4 * s)] if s > 0 else [(L, 9.8, -9.4), (17.4, 9.2, -9.4), (17.4, 3.4, -9.4), (L, 3.4, -9.4)], nu, D=1.6)
        def bord(T): plastique(T, "#2b2c2f" if not self.brulee else "#1c1815", self.g + 23); poussiere(T, 0.35, self.g + 24)
        q([(14.6, 9.7, -9.2), (17.6, 9.3, -9.2), (17.6, 9.3, 9.2), (14.6, 9.7, 9.2)], bord, D=2); q([(14.6, 9.7, 9.2), (14.6, 9.7, -9.2), (15.4, 6.6, -9.2), (15.4, 6.6, 9.2)], bord, D=2)
        def tissu_(T):
            if self.brulee: T.fond("#4a3a2f"); T.a = np.where((np.abs((T.s / 0.9) % 1 - 0.5) < 0.16) | (np.abs((T.t / 0.9) % 1 - 0.5) < 0.16), 1.0, 0.0); T.grain(0.2, 2, 5, 2)
            else: tissu(T, "#4a4a4d", self.g + 25, 0.05, 0.3); T.c = mel(T.c, hexa("#c0a25e"), 0.9 * (bruit3(T.P, 0.5, self.g + 26, 3) > 0.70))
        if sieges:
            for z in (-5.0, 5.0):
                for (xb, a, h) in ((8.0, 2.6, 6.4),):
                    x, w = xb, 3.2; q([(x - 3.6, 6.4, z - w), (x + 2.4, 6.8, z - w), (x + 2.4, 6.8, z + w), (x - 3.6, 6.4, z + w)], tissu_, "assise", 2.5); q([(x + 2.4, 6.8, z + w), (x + 2.4, 6.8, z - w), (x + 2.4, 3.6, z - w), (x + 2.4, 3.6, z + w)], tissu_, "devant", 2)
                    q([(x - 4.6, 12.6, z + w * 0.8), (x - 4.6, 12.6, z - w * 0.8), (x - 2.4, 6.4, z - w), (x - 2.4, 6.4, z + w)], tissu_, "dossier", 2.5); q([(x - 5.6, 12.6, z - w * 0.8), (x - 5.6, 12.6, z + w * 0.8), (x - 3.9, 6.0, z + w), (x - 3.9, 6.0, z - w)], tissu_, "dos", 2); q([(x - 5.6, 12.6, z - w * 0.8), (x - 4.6, 12.6, z - w * 0.8), (x - 4.6, 12.6, z + w * 0.8), (x - 5.6, 12.6, z + w * 0.8)], tissu_, "tete", 2)
            x = self.lun + 5.4; q([(x, 6.6, -8.4), (x + 5.2, 6.8, -8.4), (x + 5.2, 6.8, 8.4), (x, 6.6, 8.4)], tissu_, D=2); q([(x - 1.8, 12.0, 8.0), (x - 1.8, 12.0, -8.0), (x + 0.4, 6.6, -8.4), (x + 0.4, 6.6, 8.4)], tissu_, D=2)

    def dessous(self, relief=False, loin=False):
        """Plancher : tôle noire, traverses ; relief : échappement, essieux, réservoir (voitures retournées)."""
        def pl(T):
            fonte(T, "#3a3936", self.g + 31, 0.75); X, Y, Z, n = self.lire(T); T.mettre(np.minimum(np.abs(X - AV), np.abs(X - AR)) - 1.3, "#201f1d", 0.8, haut=-0.6, rond=0.5)
            for x in (2.0, 9.0, 15.0): T.mettre(np.where(np.abs(Z) < 8.4, np.abs(X - x), 9) - 0.45, "#55514a", 0.7, haut=0.5, rond=0.3)
            T.mettre(np.where((X > -4) & (X < 17), np.abs(np.abs(Z) - 7.6), 9) - 0.6, "#4a4741", 0.8, haut=0.5, rond=0.4); T.mettre(np.where((X > -2) & (X < 18), np.abs(Z), 9) - 1.5, "#23221f", 0.75, haut=-0.6, rond=0.6); T.mettre(np.maximum(np.abs(X - 23.0) - 3.6, np.abs(Z) - 4.4), "#262523", 0.85, haut=0.5, rond=0.6)
            for x in (AR, AV): T.mettre(np.where(np.abs(Z) > 6.0, np.hypot(X - x, 0) - 4.4, 9), "#0b0c0c", 0.9)
            T.c = mel(T.c, hexa("#0f0d0b"), 0.6 * lisse(0.58, 0.75, bruit3(T.P, 0.3, self.g + 32, 3)))
        if loin: self.q([(-14.6, BAS, 9.6), (30.4, BAS, 9.6), (30.4, BAS, -9.6), (-14.6, BAS, -9.6)], pl, D=1.2); return
        D = 2.8 if relief else 1.2; self.q([(-12.8, BAS, W_), (26.5, BAS, W_), (26.5, BAS, -W_), (-12.8, BAS, -W_)], pl, D=D)
        if relief: self.q([(26.5, BAS, W_), (30.6, BAS, 7.6), (30.6, BAS, -7.6), (26.5, BAS, -W_)], pl, D=D); self.q([(-14.6, BAS, 8.0), (-12.8, BAS, W_), (-12.8, BAS, -W_), (-14.6, BAS, -8.0)], pl, D=D)
        if relief:
            ec = avec(fonte, "#6b5b4b", self.g + 33, 0.7); no = avec(fonte, "#2f2f2d", self.g + 34, 0.5); P = lambda x, y, z: tuple(self.P(x, y, z))
            fil(self.o, [P(19.0, 2.0, 1.6), P(10.0, 1.6, 1.2), P(-2.0, 1.6, 1.2)], 0.55, ec, 5, 3); tube(self.o, P(-2.0, 1.6, 1.2), P(-6.0, 1.5, 1.2), 1.25, ec, 6, 3, "ab"); fil(self.o, [P(-6.0, 1.6, 1.2), P(-11.0, 1.9, 4.6), P(-15.4, 2.2, 5.0)], 0.5, ec, 5, 3)
            for x in (AR, AV): tube(self.o, P(x, 2.6, -8.4), P(x, 2.6, 8.4), 0.6, no, 5, 3, cle="essieu")
            def res(T): fonte(T, "#454440", self.g + 35, 0.6); contour(T, 0.5, 0.2, 0.5)
            x0, x1, z0, z1, y = -5.0, 1.0, -7.4, -1.4, 1.4; self.q([(x0, y, z1), (x1, y, z1), (x1, y, z0), (x0, y, z0)], res, D=3); self.q([(x0, BAS, z1), (x1, BAS, z1), (x1, y, z1), (x0, y, z1)], res, D=2)

    def retros(self, sauf=()):
        for s in (-1, 1):
            if s in sauf: continue
            x, y, z = 15.2, 10.3, B_ + 0.1; w = 1.7 * s; p = lambda T: plastique(T, "#232527", 41)
            for c in ([(x + 0.9, y + 1.1, z), (x + 0.9, y + 1.1, z + 1.7), (x + 0.9, y, z + 1.7), (x + 0.9, y, z)], [(x - 0.7, y + 1.1, z + 1.7), (x - 0.7, y + 1.1, z), (x - 0.7, y, z), (x - 0.7, y, z + 1.7)], [(x - 0.7, y + 1.1, z), (x + 0.9, y + 1.1, z), (x + 0.9, y + 1.1, z + 1.7), (x - 0.7, y + 1.1, z + 1.7)], [(x - 0.7, y + 1.1, z + 1.7), (x + 0.9, y + 1.1, z + 1.7), (x + 0.9, y, z + 1.7), (x - 0.7, y, z + 1.7)]):
                L = [(a, b, e * s) for a, b, e in c]; self.q(L if s > 0 else [L[1], L[0], L[3], L[2]], p, "retro", 3)


def roue_voiture(o, C, axe, r, l, N, plat, bas, jante, brulee=False, D=3.6, arriere=False):
    """Roue de voiture ; plat : pneu crevé, écrasé contre le sol."""
    Z = np.asarray(axe, float); b = np.asarray(bas, float); A = b - Z * (Z @ b); A /= np.linalg.norm(A); B = np.cross(Z, A); C = np.asarray(C, float)
    def pt(k, z):
        t = 2 * math.pi * (k - 0.5) / N; p = A * math.cos(t) * r + B * math.sin(t) * r
        if plat and p @ b > r - plat: e = p @ b - (r - plat); p = p - b * e + B * np.sign(p @ B) * e * 0.5
        return C + p + Z * z
    def gomme(T): T.fond("#26272a" if not brulee else "#5a4030"); T.mettre(np.abs((T.t / T.h_ * 4) % 1 - 0.5) - 0.32, None, haut=0.2, rond=0.2); T.c *= (0.75 + 0.35 * (np.abs((T.t / T.h_ * 4) % 1 - 0.5) < 0.34))[..., None]; T.c = mel(T.c, hexa("#6f5f47"), 0.35 * lisse(0.45, 0.8, bruit3(T.P, 0.8, 51, 3))); T.grain(0.08, 4, 52, 2)
    def flanc(T):
        x, y = T.s - T.w / 2, T.t - T.h_ / 2; d = np.hypot(x, y); R = T.w / 2; a = np.arctan2(y, x); T.fond("#232426" if not brulee else "#4d382b"); T.c *= (0.90 + 0.18 * np.sin(d / R * 22) ** 2)[..., None]; k = d < R * 0.64; j = hexa(jante) * (0.80 + 0.35 * bruit3(T.P, 0.9, 53, 3))[..., None]; T.c = np.where(k[..., None], j, T.c); T.mettre(np.abs(d - R * 0.64) - R * 0.04, "#0e0f10", 0.9)
        t = np.abs(((a * 5 / (2 * math.pi)) % 1) - 0.5); T.mettre(np.where((d > R * 0.20) & (d < R * 0.56), 0.20 - t, 9), "#111213", 0.95, haut=-0.4, rond=0.1); T.mettre(d - R * 0.13, "#6b6e6e" if not brulee else "#3d2c22", 1, haut=0.2, rond=0.2); T.c = mel(T.c, hexa("#7a4a28"), (0.30 if not brulee else 0.6) * lisse(0.5, 0.75, bruit3(T.P, 0.8, 54, 3))); T.c = mel(T.c, hexa("#6f5f47"), 0.28 * lisse(0.5, 0.85, bruit3(T.P, 0.6, 55, 3)))
    with o.piece("roue_%d_%d_%s" % (round(r * 10), round(plat * 10), jante)):
        for k in range(N): o.plan([pt(k, 0), pt(k + 1, 0), pt(k + 1, -l), pt(k, -l)], gomme, "gomme", 2.5)
        def revers(T): T.fond("#1f2022"); d = np.hypot(T.s - T.w / 2, T.t - T.h_ / 2); T.mettre(d - r * 0.62, "#3b2f27", 1, haut=-0.5, rond=0.3); T.mettre(np.abs(d - r * 0.34) - 0.25, "#6b5442", 0.8, haut=0.3, rond=0.2); T.grain(0.2, 2, 56, 2)
        for s, p in ((1, flanc), (-1, revers))[:2 if arriere else 1]:
            V = [pt(k, 0) for k in range(N)] if s > 0 else [pt(-k, -l) for k in range(N)]; c = C if s > 0 else C - Z * l
            for i in range((N - 2) // 2 + (N % 2)): q = [V[i], V[i + 1], V[N - 2 - i], V[N - 1 - i]] if N - 2 - i > i + 1 else [V[i], V[i + 1], V[N - 1 - i], V[N - 1 - i]]; o._bout(q, V, p, ("flanc", s), D + 1.0 if s > 0 else 2.5, Z * s, A, c, r, False)


def eclats_sol(o, x0, z0, x1, z1, g, coul="#b9c8c6"):
    """Verre pilé et débris au sol."""
    def f(T): T.fond(coul); k = bruit3(T.P, 1.3, g, 3); d = np.hypot((T.s - T.w / 2) / (T.w / 2), (T.t - T.h_ / 2) / (T.h_ / 2)); T.c *= (0.55 + 0.7 * bruit3(T.P, 2.5, g + 1, 2))[..., None]; T.a = np.where(k > 0.60 + 0.16 * d, 1.0, 0.0) * (d < 1)
    ajouree(o.plan([(x0, 0.12, z0), (x1, 0.12, z0), (x1, 0.12, z1), (x0, 0.12, z1)], f, D=4))


# ------------------------------------------------------------------------------------------------ les cinq épaves
POSE = (0, 0, 8.0)                                                                                           # voiture debout, axe au milieu du bloc


def creux(x, a, b): return float(np.clip((x - a) / (b - a), 0, 1))


def couche(degres):
    """Voiture tournée autour de sa longueur."""
    a = math.radians(degres); return np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]])


def epave(nom, coul, forme, **k):
    """Déclare une épave et sa version de loin (nom_loin) : la fonction reçoit l'objet et la voiture prête à monter."""
    def deco(fn):
        def pres(o): v = Voiture(o, coul, forme, **k); fn(o, v)
        def loin(o): v = Voiture(o, coul, forme, **{**k, "D": 1.5}); v.monter_loin(); v.dessous(loin=True) if "R" in k else None
        meuble(nom, (1, 1, 1), matiere="metal")(pres); meuble(nom + "_loin", (1, 1, 1), matiere="metal")(loin); return fn
    return deco


def choc_avant(p):
    x, y, z = p; t = creux(x, 18.2, 31); k = 0.35 + 0.65 * creux(z, 8, -8); return np.array([x - 4.6 * t * t * k, y - 0.7 * t * k * (y < 7), z + 1.0 * t * k * np.sign(-z) * (abs(z) > 5)])


@epave("epave_bleue", "#3c566c", "berline", tole_=choc_avant, vitres="fscfcs", d=POSE, g=101)
def epave_bleue(o, v):
    """Berline emboutie de face : avant gauche enfoncé, capot plié en tente, pare-chocs pendant, pare-brise étoilé, portière ouverte."""
    v.ouverte = 1; v.monter(capot=False); v.dedans(); v.dessous(); v.retros((-1,)); v.roues((1.5, 0, 0, 1.2)); b, c = ceint, v.caisse
    # capot plié : deux pans qui se soulèvent au milieu, moteur dessous
    v.q([(18.2, b(18.2) + 0.3, -9.0), (23.0, 13.6, -8.4), (23.6, 12.2, 8.4), (18.2, b(18.2) + 0.3, 9.0)], c, double=True); v.q([(23.0, 13.6, -8.4), (29.6, 9.0, -7.6), (29.6, 8.6, 7.6), (23.6, 12.2, 8.4)], c, double=True)
    def moteur(T): fonte(T, "#3b3c3b", 102, 0.6); q = bruit3(T.P, 0.42, 103, 3); T.c *= (0.5 + 0.9 * q)[..., None]; T.h += 1.4 * q
    v.q([(18.2, 7.6, -9.6), (29.6, 7.0, -8.0), (29.6, 7.0, 8.0), (18.2, 7.6, 9.6)], moteur, D=2.6); o.coussin((20.0, 7.0, 4.0), (25.6, 10.2, 11.4), moteur, 0.9, "agdr", D=2.6)
    def portiere(T): T.fond("#3c566c"); T.c *= (0.78 + 0.35 * bruit3(T.P, 0.3, 104, 3))[..., None]; contour(T, 0.15, 0.2, 0.7); T.mettre(np.abs(T.t - T.h_ * 0.55) - 0.25, "#212325", 0.9); T.mettre(T.rect(T.w - 2.6, 1.5, T.w - 1.0, 2.0), "#191a1c", 0.95); T.c = mel(T.c, hexa("#70452a"), 0.8 * lisse(0.62, 0.72, bruit3(T.P, 0.4, 105, 4)))
    with o.place(16.4, 0, 8 + B_ + 0.3, ry=50): o.plan([(-10.2, 9.3, 0), (0, 9.2, 0), (0, 2.9, 0.3), (-10.2, 2.9, 0.3)], portiere, D=3.6, double=True)
    def lame(T): plastique(T, "#2a2c2e", 106, 0.15, 0.6); T.crasse(0.4, 107)
    with o.place(27.6, 0, 8, rz=-7, ry=9): o.boite((-0.9, 0.5, -7.4), (0.3, 3.4, 7.9), lame, "agdrh", D=2.6)
    eclats_sol(o, 14, -3, 33, 21, 108)


def choc_cote(p):
    x, y, z = p; k = math.exp(-((x - 5.5) / 8.0) ** 2) * creux(z, 3, 9) * (0.55 + 0.45 * creux(y, 13, 7)); return np.array([x, y - 0.5 * k, z - 4.4 * k])


@epave("epave_rouge", "#87302a", "compacte", tole_=choc_cote, vitres="fvsscc", d=POSE, g=121)
def epave_rouge(o, v):
    """Compacte percutée du côté droit : portières enfoncées, vitres pulvérisées."""
    v.froisse = 1; v.monter(); v.dedans(); v.dessous(); v.retros((1,)); v.roues((0, 1.4, 0, 1.6)); eclats_sol(o, -8, 14, 18, 25, 122)


def feu(p): x, y, z = p; return np.array([x, y - 1.3 * creux(y, 13.5, 15) * math.exp(-((x - 1) / 7.0) ** 2) - 0.3 * creux(abs(x - 8), 8, 24), z])


@epave("epave_brulee", "#5a4335", "break", tole_=feu, vitres="vvvvvv", brulee=True, d=(0, -1.35, 8.0), g=141)
def epave_brulee(o, v):
    """Break brûlé : plus de vitres ni de pneus, toit affaissé, sièges réduits à leurs ressorts, cendre autour."""
    v.monter(); v.dedans(); v.dessous(); v.roues(r=2.35, l=2.2, y=3.7)
    def sol(T): T.fond("#1c1a18"); q = bruit3(T.P, 0.22, 142, 4); T.c = mel(T.c, hexa("#6d6862"), 0.6 * lisse(0.55, 0.75, q)); d = np.hypot((T.s - T.w / 2) / (T.w / 2), (T.t - T.h_ / 2) / (T.h_ / 2)); T.a = np.where(d + 0.55 * (bruit3(T.P, 0.35, 143, 3) - 0.5) + 0.25 * (bruit3(T.P, 2.2, 144, 2) - 0.5) < 0.86, 1.0, 0.0)
    ajouree(o.plan([(-17, 0.1, -5), (33, 0.1, -5), (33, 0.1, 21), (-17, 0.1, 21)], sol, D=2.4))


def ecrase(p): x, y, z = p; k = creux(y, 9.6, 15.6); return np.array([x, y - 2.6 * k - 1.0 * k * creux(z, 6, -8), z + 1.2 * k])


@epave("epave_retournee", "#8f938f", "berline", tole_=ecrase, vitres="fcccfc", R=couche(176), d=(0, 13.3, 8.6), g=161)
def epave_retournee(o, v):
    """Berline sur le toit : pavillon écrasé, dessous à l'air, roues en haut."""
    v.monter(); v.dedans(); v.dessous(True); v.retros((1,)); v.roues(y=3.2, arriere=True); eclats_sol(o, -8, -6, 24, 23, 162)


def bosse(p): x, y, z = p; return np.array([x, y, z - 0.6 * creux(z, 7, 10.4)])


@epave("voiture_couchee", "#6d7560", "compacte", tole_=bosse, vitres="fcsccf", R=couche(93), d=(0, 10.5, -1.6), g=181)
def voiture_couchee(o, v):
    """Compacte sur le flanc : le dessous vers le fond, le toit vers nous."""
    v.monter(); v.dedans(); v.dessous(True); v.retros((1,)); v.roues(y=3.3, arriere=True); eclats_sol(o, -8, 2, 24, 22, 182)
