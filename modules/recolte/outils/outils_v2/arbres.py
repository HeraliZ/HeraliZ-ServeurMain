#!/usr/bin/env python3
"""Les deux arbres à abattre (épicéa, bouleau), de la même famille que la forêt de la carte : mêmes rameaux, même écorce, même teinte que les
vraies feuilles du 24/12 (images de maquettes/visuel_24dec/paysage_feuilles et paysage_troncs). Même hauteur, même pivot de chute, mêmes quatre
états de l'entaille qu'avant ; quatre fois moins de faces pour l'épicéa. Une marque de bûcheron (écorce enlevée à la hache, à hauteur d'yeux)
dit qu'on peut l'abattre.

Un rameau est un seul plan, vu des deux côtés, éclairé d'en haut (normales vers le ciel) : RenduArbre le dessine sans éliminer les dos, son
dessous plus sombre. Les images des rameaux restent pâles, comme celles de la forêt : le jeu les multiplie par le vert de l'endroit.

usage : python modules/recolte/outils/outils_v2/arbres.py [epicea bouleau] [--vers DOSSIER]"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

import gisements as G
from gisements import N, Bloc, bruit, marche, mele

DEPOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(DEPOT / "modules/recolte/outils"))


def images(sorte, maquette):
    """Dossier des images de la forêt : celles du mod, sinon leur maquette."""
    fin = "assets/heralisz_utils/textures/block/" + sorte
    lieux = [DEPOT / "modules/monde/src/client/resources/resourcepacks/heraliz_terrain" / fin, DEPOT / "maquettes/visuel_24dec" / maquette / fin]
    return next((d for d in lieux if d.is_dir()), lieux[-1])


FEUILLES, ECORCES = images("leaves", "paysage_feuilles"), images("ecorces", "paysage_troncs")
MOD = DEPOT / "modules/recolte/src/client/resources/assets/heraliz_recolte"
HAUTEUR = {"bouleau": 9.2, "epicea": 12.0}
COUPE, COUPE_HAUT = 0.5, 1.1          # la souche reste sous 0,5 m ; le morceau de coupe va jusqu'à 1,1 m
AVANT = {"bouleau": 648, "epicea": 2008}
CLAIR = 1.06                         # clarté la plus forte des rameaux de la forêt (Touffes.CLAIR) : elle est déjà dans ses images
D_ECORCE, D_HAUT = 64.0, 32.0        # points par mètre : tronc à portée de hache, tronc caché dans les branches
BOIS, COEUR = np.array([0.800, 0.640, 0.420]), np.array([0.640, 0.455, 0.265])


def rayon(e, y):
    """Demi-largeur du tronc (m), comme avant : évasé au pied, dans la boîte du jeu (0,65 m de large, Arbre.LARGEUR_TRONC)."""
    if e == "bouleau":
        return 1.10 * (0.165 * (1 - 0.82 * min(max(y / 9.2, 0), 1)) + 0.03 + 0.07 * np.exp(-max(y, 0) / 0.35))
    return 1.10 * (0.24 * (1 - 0.9 * min(max(y / 12.0, 0), 1)) + 0.02 + 0.09 * np.exp(-max(y, 0) / 0.4))


class Tronc:
    def __init__(self, e):
        import recolte_modeles as rm
        self.e, self.H = e, HAUTEUR[e]
        self.spine = rm._spine_tronc(self.H, 4 if e == "bouleau" else 8, (0.22, 0.12) if e == "bouleau" else (0.06, 0.04))
        self.point = lambda y: np.asarray(rm._point_sur(self.spine, y), float)

    def morceau(self, y0, y1, n, entaille=0.0, tourne=0.0):
        """Tronçon à n pans entre deux hauteurs ; entaille : part du diamètre enlevée côté +x, en biais, au ras de la coupe."""
        p0, p1, r0, r1 = self.point(y0), self.point(y1), rayon(self.e, y0), rayon(self.e, y1)
        k = np.cos(np.pi / n)
        plans = []
        for i in range(n):
            a = 2 * np.pi * (i + 0.5) / n + tourne
            d = np.array([np.cos(a), 0, np.sin(a)])
            t = np.cross(d, (0, 1.0, 0))
            m = N(np.cross((p1 + d * r1 * k) - (p0 + d * r0 * k), t))
            m = m if m @ d > 0 else -m
            plans.append((m, m @ (p0 + d * r0 * k), "ecorce"))
        plans += [(np.array([0, -1.0, 0]), -y0, "bas"), (np.array([0, 1.0, 0]), y1, "haut")]
        if entaille > 0:
            prof = entaille * 2 * r0
            fond = np.array([p0[0] + r0 - prof, y0, p0[2]])                     # fond de l'entaille : une ligne le long de z
            bord = np.array([p0[0] + r0 + 0.01, y0 + 0.17 + prof * 1.02, p0[2]])  # elle remonte haut, tournée vers celui qui frappe
            m = N(np.cross(bord - fond, (0, 0, 1.0)))
            m = m if m[0] > 0 else -m
            plans.append((m, m @ fond, "entaille"))
        return Bloc((p0 + p1) / 2, plans)


class Face:
    __slots__ = ("p", "n4", "sorte", "groupe", "u", "v", "o", "w", "h", "x", "y", "etendue", "dens", "uv", "e")


def plate(q, n4, sorte, groupe, dens, haut=(0, 1.0, 0)):
    f = Face()
    f.p, f.n4, f.sorte, f.groupe, f.dens, f.uv, f.e = np.asarray(q, float), np.asarray(n4, float), sorte, groupe, dens, None, 0
    n = N(sum(np.cross(f.p[k] - f.p[0], f.p[k + 1] - f.p[0]) for k in range(1, len(f.p) - 1)))
    v = np.asarray(haut, float) - (np.asarray(haut, float) @ n) * n
    if np.linalg.norm(v) < 0.2:
        v = np.array([1.0, 0, 0]) - n[0] * n
    f.v = N(v)
    f.u = np.cross(f.v, n)
    a, b = f.p @ f.u, f.p @ f.v
    f.o = (a.min(), b.min(), f.p.mean(0) @ n, n)
    f.w, f.h = int(np.ceil(np.ptp(a) * dens)) + 4, int(np.ceil(np.ptp(b) * dens)) + 4
    return f


def lieux(f):
    i, j = np.meshgrid(np.arange(f.w), np.arange(f.h))
    a, b = f.o[0] + (i - 1.5) / f.dens, f.o[1] + (f.h - 2.5 - j) / f.dens
    return a[..., None] * f.u + b[..., None] * f.v + f.o[2] * f.o[3], a, b


def places(f, L, H):
    a, b = f.p @ f.u, f.p @ f.v
    return np.stack([(f.x + 2 + (a - f.o[0]) * f.dens) / L, (f.y + f.h - 2 - (b - f.o[1]) * f.dens) / H], 1)


class Peintre:
    def __init__(self, t):
        self.t = t
        lit = lambda n: np.asarray(Image.open(ECORCES / (n + ".png")).convert("RGB"), np.float32) / 255
        self.ecorce = lit("bouleau" if t.e == "bouleau" else "sombre")
        self.mousse = lit("sombre_mousse")
        self.noire = lit("sombre")

    def tuile(self, im, u, y):
        """Écorce de la forêt : 32 points par bloc, au point le plus proche (même grain que les arbres voisins)."""
        return im[np.mod(np.floor(-y * 32), 32).astype(int), np.mod(np.floor(u * 32), 32).astype(int)]

    def peindre(self, f):
        p, a, b = lieux(f)
        y = p[..., 1]
        grain, fin = bruit(p, 41.0, 7, 2), bruit(p, 13.0, 9, 3)
        if f.sorte in ("ecorce", "racine"):
            axe = np.array([self.t.point(v) for v in np.linspace(-0.3, self.t.H, 80)])
            cx, cz = np.interp(y, axe[:, 1], axe[:, 0]), np.interp(y, axe[:, 1], axe[:, 2])
            th = np.arctan2(p[..., 2] - cz, p[..., 0] - cx)
            u = th / (2 * np.pi) * 2.0                                          # deux tuiles autour du tronc
            c = self.tuile(self.ecorce, u, y)
            if self.t.e == "bouleau":
                # pied du bouleau : écorce noire et crevassée qui remonte en langues
                k = marche(0.62, 0.30, y + 0.20 * bruit(p * np.array([1, 0.35, 1]), 5.0, 3, 3) - 0.10)
                c = mele(c, self.tuile(self.noire, u, y) * 0.52, k)
            else:
                k = marche(0.05, 0.25, bruit(p, 2.2, 15, 3) + 0.42 - y * 0.62)
                c = mele(c, self.tuile(self.mousse, u, y), k * (y < 1.3))
            c = c * (1 + 0.10 * grain + 0.05 * fin)[..., None]
            # au pied : terre et ombre
            c = mele(c, np.array([0.205, 0.165, 0.110]) * (1 + 0.3 * grain)[..., None], marche(0.16, 0.0, y + 0.05 * fin) * 0.8)
            if f.groupe == "fut":
                c = self.marque(c, th, y, grain, fin)
            if f.groupe.startswith("coupe") or f.groupe == "souche":
                # trait de la coupe : écorce éclatée au ras de l'entaille
                c = c * (1 - 0.35 * marche(0.020, 0.0, np.abs(y - COUPE) + 0.006 * fin))[..., None]
            if y.mean() > 1.7:
                c = c * 0.80                                                    # dans l'ombre des branches
            return np.clip(c, 0, 1)
        # bois : cernes sur la coupe, fil et coups de hache dans l'entaille
        c0 = self.t.point(COUPE)
        if f.sorte in ("bas", "haut"):
            r = np.hypot(p[..., 0] - c0[0], p[..., 2] - c0[2]) / rayon(self.t.e, COUPE)
            cern = 0.5 + 0.5 * np.sin(r * 46 + 2.2 * bruit(p, 6.0, 21, 2))
            c = mele(np.broadcast_to(BOIS, p.shape), np.broadcast_to(COEUR, p.shape), marche(0.62, 0.15, r) * 0.75 + 0.22 * cern)
            # écorce au bord : un liseré sombre, jamais un trait clair entre la souche et le tronc
            q, e = f.p, np.full(p.shape[:-1], 9.0)
            for k in range(len(q)):
                s = q[(k + 1) % len(q)] - q[k]
                e = np.minimum(e, (p - q[k]) @ np.cross(f.o[3], s / max(np.linalg.norm(s), 1e-6)))
            c = mele(c, np.array([0.215, 0.155, 0.105]) * np.ones(p.shape), marche(0.026, 0.014, e + 0.004 * grain))
            return np.clip(c * (1 + 0.09 * grain)[..., None], 0, 1)
        fil = bruit(np.stack([p[..., 0] * 0.4, p[..., 1] * 0.25, p[..., 2]], -1), 26.0, 33, 2)
        c = mele(np.broadcast_to(BOIS * 1.08, p.shape), np.broadcast_to(COEUR, p.shape), np.clip(0.30 + 0.45 * fil, 0, 1))
        t = (b - b.min()) / max(np.ptp(b), 1e-3)
        marches = np.mod(t * 3.2 + 0.25 * bruit(p, 5.0, 37, 2), 1.0)            # éclats successifs des coups
        c = c * (0.80 + 0.30 * marches)[..., None] * (1 + 0.06 * grain)[..., None]
        return np.clip(c, 0, 1)

    def marque(self, c, th, y, grain, fin):
        """Marque de bûcheron : trois plaques d'écorce enlevées à la hache autour du tronc, à hauteur d'yeux (on en voit toujours une)."""
        r = rayon(self.t.e, 1.45)
        for cote, h in ((0.35, 1.50), (0.35 + 2.1, 1.42), (0.35 + 4.2, 1.56)):
            x = np.angle(np.exp(1j * (th - cote))) * r
            dy = y - h
            # bande plus haute que large, franche en haut (coup de hache), effilochée en bas
            large = 0.088 + 0.022 * np.sin(dy * 9 + cote) + 0.020 * fin
            d = np.maximum(np.abs(x + 0.10 * dy) / large, np.where(dy > 0, dy / 0.165, -dy / (0.215 + 0.075 * bruit(np.stack([x * 6, x * 0, x * 0 + cote], -1), 9.0, 45, 2))))
            c = c * (1 - 0.30 * marche(1.26, 1.0, d))[..., None]
            c = mele(c, np.array([0.46, 0.30, 0.18]) * (1 + 0.25 * grain)[..., None], marche(1.10, 1.02, d))
            fil = 0.5 + 0.5 * np.sin(x * 330 + 5 * fin)
            bois = (BOIS * np.array([1.06, 1.08, 1.10]) - (BOIS - COEUR) * 0.22 * fil[..., None]) * (1 + 0.05 * grain - 0.10 * marche(0.4, -1.0, dy / 0.2))[..., None]
            for k, s, w in ((0.052, 0.55, 0.011), (-0.050, 0.42, 0.009), (-0.128, 0.60, 0.007)):      # traits de hache, en biais
                bois = bois * (1 - 0.48 * marche(w, w * 0.25, np.abs(dy - k - x * s)) * marche(-0.5, 0.2, fin + 0.35))[..., None]
            c = mele(c, bois, marche(0.98, 0.90, d))
        return c


# ------------------------------------------------------------------------------------------------------------ feuillage

# ce qui est gardé de chaque image (Touffes.COUPES) : quatre sommets, u à droite, v en haut
DECOUPE = {"rameau": ((0.5, 0.0), (1.0, 0.36), (0.5, 1.0), (0.0, 0.36)), "rideau": ((0.12, 0.15), (0.88, 0.15), (0.99, 0.95), (0.01, 0.95)),
           "bouleau": ((0.01, 0.01), (0.99, 0.01), (0.99, 0.99), (0.01, 0.99))}
FICHIER = {"rameau": "touffe_epicea_rameau", "rideau": "touffe_epicea_rideau", "bouleau": "touffe_bouleau"}


def image_feuilles(sorte, chaud, bas, haut):
    """Image de la forêt, pâle comme elle (le vert vient du jeu) : écart chaud ou froid, de l'attache (bas) à la pointe (haut) plus ou moins claire."""
    im = np.asarray(Image.open(FEUILLES / (FICHIER[sorte] + ".png")).convert("RGBA"), np.float32) / 255
    t = np.array([1 + chaud, 1 + 0.18 * chaud, 1 - chaud]) / CLAIR
    v = (1 - (np.arange(im.shape[0]) + 0.5) / im.shape[0])[:, None, None]
    c = np.clip(im[..., :3] * t * (bas + (haut - bas) * v), 0, 1)
    return np.concatenate([c, (im[..., 3:4] > 0.5).astype(np.float32)], -1)


def plan(centre, u, w, large, haut, attache, sorte, variante, centre_arbre):
    """Un rameau : centre de l'attache, axes de l'image (u à droite, w en haut), taille ; attache : part de l'image sous ce point."""
    q = np.array([centre + u * (cu - 0.5) * large + w * (cv - attache) * haut for cu, cv in DECOUPE[sorte]])
    d = q.mean(0) - centre_arbre
    d[1] = 0
    n = N(np.array([0, 0.85, 0]) + 0.35 * d / max(np.linalg.norm(d), 0.3))
    return dict(p=q, n=np.tile(n, (4, 1)), im=(sorte, variante), uv=np.array([(cu, 1 - cv) for cu, cv in DECOUPE[sorte]]))


def feuillage_epicea(t, rng):
    out = []
    y, k = 2.40, 0
    while y < 11.55:
        th = (y - 2.40) / 9.15
        nb = 6 if th < 0.42 else 5 if th < 0.78 else 4
        dep = rng.uniform(0, 2 * np.pi)
        for j in range(nb):
            a = dep + 2 * np.pi * (j + rng.uniform(-0.16, 0.16)) / nb
            L = (2.55 * (1 - th) ** 1.02 + 0.46) * rng.uniform(0.84, 1.12)
            d, c = np.array([np.cos(a), 0, np.sin(a)]), np.array([-np.sin(a), 0, np.cos(a)])
            pied = t.point(y) + d * rayon("epicea", y) * 0.4
            e1 = np.radians(-7 + 38 * th ** 1.4 + rng.uniform(-6, 6))
            l1 = min(1.62, max(0.72, L * 0.68))

            def rameau(b, e, l, sombre):
                w = d * np.cos(e) + np.array([0, np.sin(e), 0])
                r = np.radians(rng.uniform(-24, 24))
                u = N(c * np.cos(r) + np.cross(w, c) * np.sin(r))
                out.append(plan(b, u, w, l * rng.uniform(0.90, 1.04), l, 0.0, "rameau", rng.integers(0, 2) + (2 if sombre else 0), t.point(y)))
                return b + w * l * 0.60
            suite = rameau(pied, e1, l1, L > 1.7)
            if L > 1.30:
                rameau(suite, e1 - np.radians(rng.uniform(9, 19) if k > 1 else rng.uniform(2, 9)), min(1.62, L - l1 * 0.60), False)
            if L > 0.95 and k > 1 and (j + k) % 5 != 0:
                # rideau d'aiguilles qui pend sous la branche
                w = d * np.cos(e1 - 0.12) + np.array([0, np.sin(e1 - 0.12), 0])
                m = pied + w * L * 0.52
                v = N(np.array([0, 1.0, 0]) - w * w[1] + c * rng.uniform(-0.45, 0.45))
                s = 1 if rng.random() < 0.5 else -1
                out.append(plan(m + v * 0.05, w * s, v, L * 0.80, min(1.05, 0.34 * L + 0.34), 0.95, "rideau", rng.integers(0, 2), t.point(y)))
        y += 0.47 * (1 - 0.34 * th) * rng.uniform(0.92, 1.08)
        k += 1
    for j in range(3):
        a = np.pi * j / 3 + 0.3
        c = np.array([np.cos(a), 0, np.sin(a)])
        out.append(plan(t.point(11.05), c, np.array([0, 1.0, 0]), 0.62, 1.12, 0.0, "rameau", 0, t.point(11)))
    return out


def feuillage_bouleau(t, rng, bouts):
    """Bouquets au bout et le long des branches, avec du ciel entre eux : on voit à travers la couronne, jusqu'aux branches blanches."""
    out = []
    centre = np.array([0.15, 6.2, 0.10])
    for b, nb, large in bouts:
        d0 = b - t.point(min(b[1], 9.0))
        a0 = np.arctan2(d0[2], d0[0])
        for k in range(nb):
            a = a0 + 2 * np.pi * k / nb + rng.uniform(-0.5, 0.5)
            d, c = np.array([np.cos(a), 0, np.sin(a)]), np.array([-np.sin(a), 0, np.cos(a)])
            e = np.radians(rng.uniform(28, 74))                                # penché, le haut de l'image vers le dehors du bouquet
            w = np.array([0, np.cos(e), 0]) + d * np.sin(e)
            r = np.radians(rng.uniform(-40, 40))
            u = N(c * np.cos(r) + np.cross(w, c) * np.sin(r))
            w = N(np.cross(u, np.cross(w, u)))
            p = b + d * rng.uniform(0.10, 0.34) * large + np.array([0, rng.uniform(-0.22, 0.26), 0])
            s = rng.uniform(1.12, 1.42) * large
            sombre = np.hypot(*(p - centre)[[0, 2]]) < 0.9 or k == nb - 1
            out.append(plan(p, u, w, s, s, 0.5, "bouleau", rng.integers(0, 3) + (3 if sombre else 0), centre))
    return out


VARIANTES = {("rameau", 0): (0.05, 0.80, 1.05), ("rameau", 1): (0.15, 0.84, 1.08), ("rameau", 2): (-0.03, 0.62, 0.88), ("rameau", 3): (0.05, 0.60, 0.90),
             ("rideau", 0): (-0.04, 0.80, 0.56), ("rideau", 1): (0.06, 0.88, 0.60),
             ("bouleau", 0): (0.0, 0.82, 1.06), ("bouleau", 1): (0.10, 0.82, 1.06), ("bouleau", 2): (-0.08, 0.78, 1.02),
             ("bouleau", 3): (0.0, 0.62, 0.86), ("bouleau", 4): (0.08, 0.64, 0.88), ("bouleau", 5): (-0.08, 0.60, 0.84)}


# ------------------------------------------------------------------------------------------------------------ assemblage

def baguette(p0, p1, r0, r1, groupe, dens, n=3, tourne=0.0):
    """Branche : prisme à n pans, normales arrondies ; ses bouts sont cachés."""
    w = N(np.asarray(p1) - p0)
    u = N(np.cross(w, (0.21, 0.35, 0.91)))
    v = np.cross(w, u)
    d = [np.cos(2 * np.pi * i / n + tourne) * u + np.sin(2 * np.pi * i / n + tourne) * v for i in range(n)]
    out = []
    for i in range(n):
        j = (i + 1) % n
        q = np.array([p0 + d[j] * r0, p0 + d[i] * r0, p1 + d[i] * r1, p1 + d[j] * r1])
        g = np.cross(q[1] - q[0], q[2] - q[0])
        nn = np.array([d[j], d[i], d[i], d[j]])
        if g @ (d[i] + d[j]) < 0:
            q, nn = q[::-1], nn[::-1]
        out.append(plate(q, nn, "racine", groupe, dens, haut=w))
    return out


def arbre(e, dossier):
    t = Tronc(e)
    rng = np.random.default_rng({"epicea": 21, "bouleau": 12}[e])
    faces = []

    def tronc(b, groupe, dens, garder=("ecorce",)):
        for q, n, s in b.faces(souder=0.004):
            if s not in garder:
                continue
            if s == "ecorce":
                n4 = []
                for p in q:
                    c = t.point(min(max(p[1], -0.25), t.H - 0.01))
                    n4.append(N(np.array([p[0] - c[0], 0.0, p[2] - c[2]]) + np.array([0, n[1], 0])))
                f = plate(q, n4, s, groupe, dens)
            else:
                clair = N(np.array([n[0], 0.9, n[2]])) if s == "entaille" else n     # le biais regarde le sol : sans cela il serait noir
                f = plate(q, np.tile(clair, (len(q), 1)), s, groupe, dens)
            faces.append(f)
    # souche : elle s'évase vers le sol, bois clair dessus (vu dans l'entaille, puis une fois l'arbre tombé)
    tronc(t.morceau(-0.12, 0.14, 8), "souche", D_ECORCE)
    tronc(t.morceau(0.14, COUPE, 8), "souche", D_ECORCE, ("ecorce", "haut"))
    for k in range(6):
        a = 2 * np.pi * (k + rng.uniform(-0.22, 0.22)) / 6
        d = np.array([np.cos(a), 0, np.sin(a)])
        r = rayon(e, 0.15)
        p0, p1 = t.point(0.17) + d * r * 0.55, t.point(0.0) + d * (r + rng.uniform(0.34, 0.60)) - np.array([0, 0.10, 0])
        c = np.cross(d, (0, 1.0, 0))
        l = r * 0.42
        for s in (1, -1):                                                      # racine en toit : deux pentes
            q = np.array([p0, p0 + c * s * l - np.array([0, 0.22, 0]), p1 + c * s * l * 0.30, p1 + np.array([0, 0.03, 0])])
            n = N(np.cross(q[1] - q[0], q[2] - q[0]))
            if n @ (c * s + np.array([0, 0.6, 0])) < 0:
                q, n = q[::-1], -n
            faces.append(plate(q, np.tile(N(n + np.array([0, 0.5, 0])), (4, 1)), "racine", "souche", D_ECORCE, haut=(0, 1.0, 0)))
    for k, part in enumerate((0.0, 0.22, 0.42, 0.62)):
        tronc(t.morceau(COUPE, COUPE_HAUT, 8, part), "coupe_%d" % k, D_ECORCE, ("ecorce", "bas", "entaille"))
    niv = (COUPE_HAUT, 2.1, 5.0, 8.4, 12.0) if e == "epicea" else (COUPE_HAUT, 2.1, 4.2, 6.6, 9.1)
    for i in range(len(niv) - 1):
        tronc(t.morceau(niv[i], niv[i + 1], 8 if i < 2 else 6), "fut", D_ECORCE if i == 0 else D_HAUT)
    if e == "epicea":
        for k in range(8):                                                     # chicots secs sous la couronne
            y = rng.uniform(1.75, 2.6)
            a = 2.4 * k + rng.uniform(-0.4, 0.4)
            d = np.array([np.cos(a), rng.uniform(-0.18, 0.10), np.sin(a)])
            b = t.point(y)
            faces.extend(baguette(b + d * 0.10, b + d * rng.uniform(0.42, 0.72), 0.018, 0.006, "branches", D_HAUT))
        plans = feuillage_epicea(t, rng)
    else:
        bouts = []
        for k in range(12):
            y = 3.1 + 5.0 * (k / 12) ** 0.9
            a = k * 2.399 + 0.6
            d = np.array([np.cos(a), 0, np.sin(a)])
            L = (2.05 - 1.15 * k / 12) * rng.uniform(0.86, 1.1)
            b = t.point(y)
            m, f = b + d * L * 0.5 + np.array([0, L * 0.40, 0]), b + d * L + np.array([0, L * 0.62, 0])
            r = rayon(e, y) * 0.36
            faces.extend(baguette(b, m, r, r * 0.62, "branches", D_HAUT))
            faces.extend(baguette(m, f, r * 0.62, 0.008, "branches", D_HAUT))
            bouts += [(f, 4, 1.0)] + ([(m + (f - m) * 0.30 + np.array([0, 0.12, 0]), 3, 0.88)] if L > 1.05 else [])
        bouts += [(t.point(8.75) + np.array([0, 0.10, 0]), 4, 0.95), (t.point(8.0) + np.array([0.25, 0, -0.2]), 3, 0.85)]
        plans = feuillage_bouleau(t, rng, bouts)
    # image : îlots des écorces et du bois, puis les images de feuilles
    sortes = sorted({q["im"] for q in plans})
    im_f = []
    for s in sortes:
        i = Face()
        i.w, i.h, i.sorte = 66, 66, s
        im_f.append(i)
    L, H = 512, 512
    for H in (256, 320, 384, 448, 512, 640, 768):
        if G.ranger(faces + im_f, L, H):
            break
    img = np.zeros((H, L, 4), np.float32)
    pt = Peintre(t)
    for f in faces:
        img[f.y:f.y + f.h, f.x:f.x + f.w, :3] = pt.peindre(f)
        img[f.y:f.y + f.h, f.x:f.x + f.w, 3] = 1
    ou = {}
    for i in im_f:
        img[i.y + 1:i.y + 65, i.x + 1:i.x + 65] = image_feuilles(i.sorte[0], *VARIANTES[i.sorte])
        ou[i.sorte] = (i.x + 1, i.y + 1)
    groupes = {}
    for f in faces:
        t4 = places(f, L, H)
        m, k = len(f.p), 1
        while k < m - 1:
            i = [0, k, k + 1, k + 2] if k + 2 < m else [0, k, k + 1, k + 1]
            groupes.setdefault(f.groupe, []).append([x for j in i for x in (*(round(float(v), 5) for v in f.p[j]), *(round(float(v), 6) for v in t4[j]), *(round(float(v), 4) for v in f.n4[j]))])
            k += 2
    for q in plans:
        x, y = ou[q["im"]]
        groupes.setdefault("feuillage", []).append([v for j in range(4) for v in (*(round(float(a), 5) for a in q["p"][j]), round(float((x + 0.05 + q["uv"][j][0] * 63.9) / L), 6),
                                                                                round(float((y + 0.05 + q["uv"][j][1] * 63.9) / H), 6), *(round(float(a), 4) for a in q["n"][j]))])
    nom = "arbre_" + e
    piv = [round(float(v), 4) for v in t.point(COUPE)]
    d = {"texture": "heraliz_recolte:textures/entity/%s.png" % nom, "taille_texture": [L, H], "unite": "metre", "pivots": {"tronc": piv}, "groupes": {k: groupes[k] for k in sorted(groupes)}}
    for s in ("modeles", "textures/entity"):
        (dossier / s).mkdir(parents=True, exist_ok=True)
    (dossier / "modeles" / (nom + ".json")).write_text(json.dumps(d, separators=(",", ":")), encoding="utf-8")
    a = np.clip(img * 255 + 0.5, 0, 255).astype(np.uint8)
    Image.fromarray(a).save(dossier / "textures/entity" / (nom + ".png"), optimize=True)
    n = {k: len(v) for k, v in d["groupes"].items()}
    vu = sum(n.values()) - n["coupe_1"] - n["coupe_2"] - n["coupe_3"]
    print("%s : %d faces dans le fichier (avant %d), %d dessinées debout ; %s ; image %d x %d ; pivot %s" % (nom, sum(n.values()), AVANT[e], vu, n, L, H, piv), flush=True)


def main():
    a = sys.argv[1:]
    dossier = Path(a[a.index("--vers") + 1]) if "--vers" in a else MOD
    for e in [x for x in a if x in HAUTEUR] or ["epicea", "bouleau"]:
        arbre(e, dossier)


if __name__ == "__main__":
    main()
