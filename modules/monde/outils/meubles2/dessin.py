"""Peinture des grands panneaux de véhicules, en unités du modèle : x vers la droite, y vers le haut, (0, 0) en bas à gauche.

Un panneau se compose en deux temps : on dessine ses creux et ses bosses dans une carte de hauteur (joints, nervures, poignées), puis
un seul éclairage en tire les arêtes claires, les ombres et l'usure (peinture partie sur les arêtes, coulures sous les joints)."""
import math

import numpy as np

from planches import P, photo

ROUILLE = (0.235, 0.135, 0.082)
POUSSIERE = (0.46, 0.41, 0.32)


class Dessin:
    def __init__(self, h, w, L, H, fond):
        self.h, self.w, self.L, self.H, self.k = h, w, L, H, w / L
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        self.x, self.y = (xx + 0.5) / w * L, (1 - (yy + 0.5) / h) * H
        self.a = P.plat(h, w, fond) if isinstance(fond, tuple) else np.array(fond, np.float32)
        self.z = np.zeros((h, w), np.float32)                         # hauteur, en points de modèle
        self.al = np.ones((h, w), np.float32)

    # ------------------------------------------------------------------ formes : distances signées, négatives dedans
    def rect(self, x0, y0, x1, y1, r=0.0):
        return P.d_rect(self.x, self.y, (x0 + x1) / 2, (y0 + y1) / 2, x1 - x0, y1 - y0, r)

    def rond(self, cx, cy, r):
        return np.hypot(self.x - cx, self.y - cy) - r

    def poly(self, *pts):
        """Polygone convexe (sens inverse des aiguilles)."""
        d = np.full(self.x.shape, -1e9, np.float32)
        for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]):
            l = math.hypot(x1 - x0, y1 - y0)
            d = np.maximum(d, ((self.x - x0) * (y1 - y0) - (self.y - y0) * (x1 - x0)) / l)
        return d

    def seg(self, x0, y0, x1, y1):
        """Distance à un segment."""
        dx, dy = x1 - x0, y1 - y0
        t = np.clip(((self.x - x0) * dx + (self.y - y0) * dy) / max(1e-6, dx * dx + dy * dy), 0, 1)
        return np.hypot(self.x - x0 - dx * t, self.y - y0 - dy * t)

    def couv(self, d):
        return np.clip(0.5 - d * self.k, 0, 1)

    # ------------------------------------------------------------------ gestes
    def peindre(self, d, c, force=1.0):
        self.a = P.meler(self.a, np.asarray(c, np.float32), self.couv(d) * force)

    def trait(self, d, ep, c, force=1.0):
        self.peindre(np.abs(d) - ep / 2, c, force)

    def bosse(self, d, haut=0.35, e=0.35):
        """Ajoute un relief : plein dedans, en pente sur e autour du bord ; haut négatif : creux."""
        self.z += haut * P.lisse(e, -e, d)

    def joint(self, d, ep=0.22, creux=0.28):
        self.z -= creux * P.lisse(ep, ep * 0.35, np.abs(d))

    def rivet(self, x, y, r=0.26):
        self.z += 0.24 * P.lisse(r, r * 0.3, np.hypot(self.x - x, self.y - y))

    def trou(self, d):
        """Vraie ouverture (image trouée)."""
        self.al = np.minimum(self.al, 1 - self.couv(d))

    # ------------------------------------------------------------------ éclairage et usure
    def eclairer(self, force=0.55, ombre=0.75):
        gy, gx = np.gradient(self.z, axis=0) * self.k, np.gradient(self.z, axis=1) * self.k
        l = np.clip(gy * 0.85 - gx * 0.30, -1.3, 1.3)
        o = np.clip(P.flouter(self.z, self.k * 0.75) - self.z, 0, 0.6)
        self.a = np.clip(self.a * ((1 + force * np.where(l > 0, l * 0.65, l * 0.80)) * (1 - ombre * o))[..., None], 0, 1)
        return self

    def user(self, g, ecaille=0.5, coulures=0.5, bas=0.5, grille=1.0):
        """Peinture partie sur les arêtes, coulures brunes sous les joints, poussière en bas. Forces de 0 à 1."""
        h, w = self.h, self.w
        arete = np.hypot(np.gradient(self.z, axis=0), np.gradient(self.z, axis=1)) * self.k
        n = P.bruit(h, w, self.k * 5.5 * grille, g, 5)
        f = P.grain(h, w, g + 1, 1.0) * 0.02
        m = P.lisse(0.0, 0.05, n + f - (0.86 - 0.17 * ecaille) + 0.13 * ecaille * np.clip(P.flouter(arete, self.k * 0.25), 0, 1.2))
        r = photo("Rust009", h, w, 37 * g % 700, 53 * g % 700, 620)
        r = r.mean(-1, keepdims=True) / r.mean() * np.asarray(ROUILLE, np.float32)
        bord = np.clip(P.flouter(m, self.k * 0.22) * 1.5 - m, 0, 1)
        if coulures:
            # la rouille descend : traînées étirées vers le bas
            t = np.zeros_like(m)
            q = m.copy()
            for i in range(1, 9):
                q = np.roll(m, int(i * self.k * 0.55), 0)
                q[:int(i * self.k * 0.55)] = 0
                t = np.maximum(t, q * (1 - i / 9))
            t = P.flouter(t, self.k * 0.18) * P.bruit(h, w, self.k * 1.2, g + 5, 2, 1.0, 0.12)
            self.a = P.meler(self.a, np.asarray(ROUILLE, np.float32) * 1.25, np.clip(t * 0.85 * coulures, 0, 0.7))
        self.a = P.meler(self.a, np.clip(self.a * 1.35 + 0.05, 0, 1), bord * 0.45)
        self.a = P.meler(self.a, r, m)
        if bas:
            p = P.lisse(0.50, 0.0, self.y / self.H + (P.bruit(h, w, self.k * 6, g + 7, 4) - 0.5) * 0.7)
            self.a = P.meler(self.a, np.asarray(POUSSIERE, np.float32) * (0.75 + 0.4 * P.bruit(h, w, self.k * 2, g + 8, 3))[..., None], p * 0.60 * bas)
        return self

    def rayer(self, g, n=10, force=0.12, long=6.0):
        r = np.random.default_rng(g)
        for _ in range(n):
            x, y, t, l = r.random() * self.L, r.random() * self.H, r.normal() * 0.35, long * (0.3 + r.random())
            d = self.seg(x, y, x + l * math.cos(t), y + l * math.sin(t)) - 0.05
            self.a = np.clip(self.a + (force if r.random() < 0.6 else -force) * (self.couv(d) * r.random())[..., None], 0, 1)
        return self

    def impact(self, x, y, g, r=0.42):
        """Trou de balle dans la tôle : trou noir, métal nu, éclat de peinture."""
        q = np.random.default_rng(g)
        t = np.arctan2(self.y - y, self.x - x)
        b = 1 + 0.22 * np.sin(t * 5 + q.random() * 6) + 0.12 * np.sin(t * 9 + q.random() * 6)
        d = np.hypot(self.x - x, self.y - y)
        self.a = P.meler(self.a, (0.40, 0.385, 0.36), self.couv(d - r * 1.75 * b) * 0.85)
        self.a = P.meler(self.a, np.asarray(ROUILLE, np.float32), self.couv(np.abs(d - r * 1.6 * b) - 0.09) * 0.7)
        self.a = P.meler(self.a, (0.02, 0.02, 0.022), self.couv(d - r))
        return self

    def verre(self, d, g, teinte=(0.10, 0.125, 0.13), ciel=1.0):
        """Vitre opaque : fond sombre, reflet du ciel en biais, poussière."""
        t = (self.x * 0.62 + self.y) / max(4.0, self.H * 0.55)
        v = 0.10 + 0.34 * np.exp(-(((t + 0.31) % 1.35 - 0.40) / 0.12) ** 2) + 0.20 * np.exp(-(((t + 0.31) % 1.35 - 0.68) / 0.05) ** 2)
        c = np.asarray(teinte, np.float32) + v[..., None] * np.asarray((0.62, 0.70, 0.74), np.float32) * ciel
        s = P.lisse(0.42, 0.9, P.bruit(self.h, self.w, self.k * 5, g, 4)) * 0.45
        c = P.meler(c, np.asarray(POUSSIERE, np.float32) * 0.9, s)
        self.a = P.meler(self.a, np.clip(c, 0, 1), self.couv(d))

    def fissures(self, d, x, y, g, n=13, long=7.0, trou=0.45):
        """Étoile d'impact dans une vitre, coupée au bord d."""
        r = np.random.default_rng(g)
        m = np.zeros_like(self.x)
        for i in range(n):
            t, l = 2 * math.pi * (i + r.random() * 0.8) / n, long * (0.35 + 0.65 * r.random())
            px, py = x, y
            for s in range(4):
                t += r.normal() * 0.16
                qx, qy = px + l / 4 * math.cos(t), py + l / 4 * math.sin(t)
                m = np.maximum(m, self.couv(self.seg(px, py, qx, qy) - (0.085 - 0.014 * s)) * (0.95 - 0.16 * s))
                px, py = qx, qy
        a = np.arctan2(self.y - y, self.x - x)
        for q in (0.85, 1.7, 2.9):
            if q < long * 0.6:
                m = np.maximum(m, self.couv(np.abs(np.hypot(self.x - x, self.y - y) - q * (1 + 0.10 * np.sin(a * 7 + q))) - 0.05) * (0.5 + 0.5 * np.sin(a * 3 + q * 5)) * 0.75)
        c = self.couv(d)
        self.a = P.meler(self.a, (0.80, 0.84, 0.84), np.clip(m, 0, 1) * c * 0.85)
        self.a = P.meler(self.a, (0.03, 0.03, 0.035), self.couv(np.hypot(self.x - x, self.y - y) - trou) * c)

    def eclats(self, d, g, marge=1.1):
        """Vitre brisée : il ne reste que des éclats le long du cadre (le reste est percé)."""
        r = np.random.default_rng(g)
        a = np.arctan2(self.y - self.H / 2, (self.x - self.L / 2) * self.H / self.L)
        dent = sum(np.abs(((a * f / math.pi + r.random() * 2) % 1) - 0.5) * 2 * c for f, c in ((5, 0.5), (9, 0.32), (17, 0.18)))
        reste = -d - marge * (0.15 + 1.9 * np.clip(dent - 0.30, 0, 1) ** 1.6)   # > 0 : vide
        self.verre(d, g + 1)
        self.a = P.meler(self.a, (0.74, 0.80, 0.80), self.couv(np.abs(reste) - 0.07) * self.couv(d) * 0.7)
        self.trou(np.maximum(d, -reste))

    def rendu(self):
        return (np.clip(self.a, 0, 1), self.al) if (self.al < 0.5).any() else np.clip(self.a, 0, 1)


def soleil(h, w, rgb, g, passe=0.35, k=1.0):
    """Peinture passée au soleil : grandes plages plus claires et plus grises, grain fin."""
    a = P.peinture(h, w, rgb, g, 0.022)
    gris = np.asarray(rgb, np.float32) * 0.45 + float(np.mean(rgb)) * 0.62 + 0.055
    a = P.meler(a, gris, P.lisse(0.35, 0.85, P.bruit(h, w, max(h, w) / 2.2 * k, g + 11, 4)) * passe)
    return np.clip(a * (1 + (P.bruit(h, w, max(h, w) / 9 * k, g + 12, 4)[..., None] - 0.5) * 0.14), 0, 1)
